import hashlib
import json
from pathlib import Path

import os
import time

import requests
from dotenv import load_dotenv
from langchain_core.tools import tool

load_dotenv()

CACHE = Path(".cache")

def _clean(job: dict) -> dict:
    """Keep only the fields the agent needs."""
    return {
        "id": str(job.get("id", "")),
        "title": job.get("title", ""),
        "company": job.get("company", {}).get("display_name", "Unknown"),
        "location": job.get("location", {}).get("display_name", ""),
        "created": job.get("created", ""),
        "description": job.get("description", ""),
        "salary_min": job.get("salary_min"),
        "salary_max": job.get("salary_max"),
        "salary_is_predicted": str(job.get("salary_is_predicted", "0")) == "1",
        "url": job.get("redirect_url", ""),
    }


@tool
def search_jobs(title: str, location: str, country: str = "in",
                max_days_old: int = 30, page: int = 1) -> list[dict]:
    """Search Adzuna for job postings.

    Args:
        title: Job title, e.g. "data analyst".
        location: City or state. Empty string searches the whole country.
        country: Adzuna country code, e.g. "in" or "us".
        max_days_old: Only return ads newer than this many days.
        page: Results page, starting at 1.
    """
    url = f"https://api.adzuna.com/v1/api/jobs/{country}/search/{page}"
    params = {
        "app_id": os.getenv("ADZUNA_APP_ID"),
        "app_key": os.getenv("ADZUNA_APP_KEY"),
        "what": title,
        "results_per_page": 50,
        "max_days_old": max_days_old,
    }
    if location:
        params["where"] = location
    
    key = f"{country}|{page}|{title}|{location}|{max_days_old}".lower()
    cache_file = CACHE / f"{hashlib.md5(key.encode()).hexdigest()}.json"
    if cache_file.exists():
        return json.loads(cache_file.read_text())
    
    error = "unknown error"
    for attempt in range(3):
        try:
            response = requests.get(url, params=params, timeout=15)
            if response.status_code == 200:
                jobs = [_clean(j) for j in response.json().get("results", [])]
                CACHE.mkdir(exist_ok=True)
                cache_file.write_text(json.dumps(jobs))
                return jobs
            error = f"HTTP {response.status_code}"
            # Retry only rate limits and server errors
            if response.status_code != 429 and response.status_code < 500:
                break
        except (requests.RequestException, ValueError):
            error = "network error, timeout or bad response"
        if attempt < 2:
            time.sleep(2 ** attempt)

    # The URL is left out on purpose because it contains your keys
    raise RuntimeError(f"Adzuna search failed: {error}")
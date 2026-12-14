import os
import re

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

from models import SearchPlan
from state import AgentState
from tools import search_jobs

load_dotenv()

MIN_POSTINGS = 20        # fewer than this is too thin to summarise
TARGET_POSTINGS = 100
MAX_CALLS_PER_ROUND = 3  # protects the Adzuna quota
MAX_RETRIES = 2
IGNORE = {"senior", "junior", "lead", "sr", "jr", "intern", "trainee"}


def _llm():
    return ChatGoogleGenerativeAI(model=os.getenv("GEMINI_MODEL"))


def plan_search(state: AgentState) -> dict:
    planner = _llm().with_structured_output(SearchPlan).with_retry(stop_after_attempt=3)
    errors = []
    try:
        variants = planner.invoke(
            f"Role: {state['title']}\nDetails: {state.get('details', '')}\n"
            "List the job titles employers use for this same role. Do not include different roles."
        ).title_variants
    except Exception as error:
        variants = [state["title"]]
        errors.append(f"Search planning failed ({type(error).__name__}); used the title as typed.")
    return {
        "title_variants": variants,
        "search_location": state["location"],
        "max_days_old": 30,
        "postings": [],
        "retries": 0,
        "errors": errors,
    }


def _words(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9+#]+", text.lower()))


def _is_relevant(job: dict, variants: list[str]) -> bool:
    """The ad's title must contain every main word of at least one variant."""
    title = _words(job["title"])
    return any((_words(v) - IGNORE) <= title for v in variants)


def _dedupe(jobs: list[dict]) -> list[dict]:
    seen, unique = set(), []
    for job in jobs:
        key = tuple(" ".join(job[f].lower().split()) for f in ("title", "company", "location"))
        if key not in seen:
            seen.add(key)
            unique.append(job)
    return unique


def fetch_jobs(state: AgentState) -> dict:
    model = _llm().bind_tools([search_jobs]).with_retry(stop_after_attempt=3)
    errors = list(state.get("errors", []))
    try:
        message = model.invoke(
            f"Find job ads by calling search_jobs, at most {MAX_CALLS_PER_ROUND} times.\n"
            f"Title variants: {state['title_variants']}\n"
            f"Location: '{state['search_location']}'\nCountry: {state['country']}\n"
            f"max_days_old: {state['max_days_old']}\nTarget: {TARGET_POSTINGS} ads.\n"
            "Use page 1 of the best titles, and page 2 of the first title if useful."
        )
        calls = [c["args"] for c in message.tool_calls]
    except Exception as error:
        errors.append(f"Tool calling failed ({type(error).__name__}); ran a default search.")
        calls = []
    calls = calls or [{"title": state["title_variants"][0]}]

    found = []
    for args in calls[:MAX_CALLS_PER_ROUND]:
        # The model picks title and page; code enforces the plan for the rest
        args = {
            "title": args.get("title") or state["title_variants"][0],
            "page": args.get("page", 1),
            "location": state["search_location"],
            "country": state["country"],
            "max_days_old": state["max_days_old"],
        }
        try:
            found += search_jobs.invoke(args)
        except Exception as error:  # one failed search must not end the run
            errors.append(str(error))

    relevant = [j for j in found if _is_relevant(j, state["title_variants"])]
    return {"postings": _dedupe(state.get("postings", []) + relevant), "errors": errors}


def broaden_search(state: AgentState) -> dict:
    retries = state["retries"] + 1
    update = {"retries": retries}
    notes = list(state.get("assumptions", []))
    if retries == 1:
        update["max_days_old"] = 90
        notes.append("Too few ads, so included ads up to 90 days old.")
    else:
        update["search_location"] = ""
        notes.append("Still too few ads, so searched the whole country.")
    update["assumptions"] = notes
    return update


def route_after_fetch(state: AgentState) -> str:
    if len(state["postings"]) < MIN_POSTINGS and state["retries"] < MAX_RETRIES:
        return "broaden_search"
    return "done"

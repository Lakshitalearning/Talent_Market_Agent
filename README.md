# Talent Market Scout Agent

A LangGraph agent that turns a hiring request into a short market brief backed by job ads
from Adzuna: demand, pay, skills and hiring outlook.

## Flow

    check_request -> (vague?) ask_user -> check_request
    check_request -> plan_search -> fetch_jobs -> (too few?) broaden_search -> fetch_jobs
    fetch_jobs -> analyse -> write_brief

## Setup

Needs Python 3.10+, an Adzuna app ID and key, and a Gemini API key.

    git clone https://github.com/Lakshitalearning/Talent_Market_Agent
    cd Talent_Market_Agent
    python3 -m venv .venv && source .venv/bin/activate
    pip install -r requirements.txt
    cp .env.example .env    # then fill in your keys

## Run

    python main.py

If the request is vague, the agent asks questions and then resumes. The brief is saved to
`samples/` as JSON and Markdown.

## Test

    python test_batching.py    # 450 fake ads in 9 batches, no API calls

## Design notes

- The model reads text (request, skills, summary). Code does all counting and salary maths.
- Every insight carries a confidence tag and a posting count: High is 30+ postings with no
  widening of the search, Medium is 10+, Low is fewer.
- Under 20 relevant ads triggers up to two retries: older ads first, then the whole country.
- Search results are cached in `.cache/` to save API calls.

## Known limitations

- Adzuna returns short description snippets, so skills are undercounted.
- The posting count is a sample (up to 3 result pages per round), not the whole market.
- Title matching is by words, so some related ads are dropped and some loose ones kept.
- Hourly and monthly pay is detected from the size of the number, which can be wrong.
- No currency conversion. Seniority and remote/on-site are matched on ad text after fetching,
  and applied only if at least 10 ads match.
- Pay conversion is least reliable for currencies with large monthly figures (e.g. MXN, ZAR).
- The hiring outlook is a model judgement: Adzuna has no data on talent supply.
- Memory is in-process, so a paused run is lost if the program exits.
- Skill batches run one after another, not in parallel.
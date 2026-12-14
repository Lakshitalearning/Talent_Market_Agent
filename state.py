from typing import TypedDict


class AgentState(TypedDict, total=False):
    # What the user asked for
    title: str
    location: str
    details: str          # seniority, remote/on-site, currency
    country: str          # Adzuna country code
    seniority: str        # '', junior, senior or lead
    work_mode: str        # any, remote or on-site
    currency: str         # currency the user asked for, '' if none

    # Clarification
    is_clear: bool
    questions: list[str]
    answers: str
    asked_user: bool      # we only pause once
    assumptions: list[str]

    # Search
    title_variants: list[str]
    search_location: str  # can widen; location stays as the user asked
    max_days_old: int
    postings: list[dict]
    retries: int
    errors: list[str]

    # Output
    analysis: dict        # numbers computed in code
    brief: dict           # final MarketBrief

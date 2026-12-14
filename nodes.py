import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.types import interrupt

from models import RequestCheck
from state import AgentState

load_dotenv()

PROMPT = """You check hiring requests before a job-market search.

Role: {title}
Location: {location}
Other details: {details}
Questions already asked: {questions}
User's answers: {answers}

A request is unclear if the role could mean very different jobs ("Engineer")
or the location is too broad or ambiguous to know what the user wants ("Texas").
A specific role with a city is clear. Missing optional details never make it unclear.
If answers are given, use them to fill in the role and location.
If something is still vague, make a sensible guess and list it in assumptions.
Read seniority, remote/on-site and currency from the role and other details if present."""


def check_request(state: AgentState) -> dict:
    llm = ChatGoogleGenerativeAI(model=os.getenv("GEMINI_MODEL"))
    checker = llm.with_structured_output(RequestCheck).with_retry(stop_after_attempt=3)
    result = checker.invoke(PROMPT.format(
        title=state["title"],
        location=state["location"],
        details=state.get("details", ""),
        questions=state.get("questions", []),
        answers=state.get("answers", ""),
    ))
    if result.country == "unsupported":
        # Searching another country would give a misleading brief, so stop here
        raise ValueError(f"Adzuna has no job data for '{result.location or state['location']}'")
    update = {
        "is_clear": result.is_clear,
        "title": result.title,
        "location": result.location,
        "country": result.country,
        "assumptions": result.assumptions,
        "seniority": "" if result.seniority == "none" else result.seniority,
        "work_mode": result.work_mode,
        "currency": result.currency,
    }
    if not state.get("asked_user"):
        update["questions"] = result.questions
    return update


def ask_user(state: AgentState) -> dict:
    # Nothing goes before interrupt(): this whole function re-runs on resume
    answers = interrupt({"questions": state["questions"]})
    return {"answers": answers, "asked_user": True}

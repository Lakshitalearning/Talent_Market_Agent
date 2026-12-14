from typing import Literal

from pydantic import BaseModel, Field

Confidence = Literal["High", "Medium", "Low"]
Outlook = Literal["Favourable", "Competitive", "Hard to fill"]


class RequestCheck(BaseModel):
    """The model's reading of a hiring request."""

    is_clear: bool = Field(description="True only if role and location are specific enough to search")
    questions: list[str] = Field(default_factory=list, max_length=3,
                                 description="1-3 short questions if unclear, else empty")
    title: str = Field(description="Best job title to search for")
    location: str = Field(description="City or state; empty string for the whole country")
    country: Literal["in", "us", "gb", "ca", "au", "at", "be", "br", "ch", "de", "es", "fr",
                     "it", "mx", "nl", "nz", "pl", "sg", "za", "unsupported"] = Field(
        description="Adzuna country code, or 'unsupported' if the location is in none of these")
    seniority: Literal["none", "junior", "senior", "lead"] = Field(
        default="none", description="Seniority the user asked for; none if unstated or mid-level")
    work_mode: Literal["any", "remote", "on-site"] = Field(
        default="any", description="Remote or on-site preference")
    currency: str = Field(default="", description="3-letter code only if the user asked for one")
    assumptions: list[str] = Field(default_factory=list, description="Guesses you had to make")


class SearchPlan(BaseModel):
    """How to search for this role."""

    title_variants: list[str] = Field(min_length=1, max_length=4,
                                      description="Job titles employers use for this role, best first")


class PostingSkills(BaseModel):
    posting_id: str
    skills: list[str] = Field(description="Skills written in this ad, using standard names")


class BatchSkills(BaseModel):
    postings: list[PostingSkills]


class BriefText(BaseModel):
    """The written parts of the brief. All numbers are computed elsewhere."""

    summary: str = Field(description="2-3 sentences on the market for this role and location")
    suggested_title: str
    outlook: Outlook
    outlook_reason: str = Field(description="One line")


class Insight(BaseModel):
    finding: str
    confidence: Confidence
    postings: int = Field(description="Number of postings behind this finding")
    evidence: list[str] = Field(default_factory=list, description="Links to example ads")


class Recommendations(BaseModel):
    job_title: str
    salary_band: str
    top_skills: list[str]


class MarketBrief(BaseModel):
    role: str
    location: str
    summary: str
    insights: list[Insight]
    recommendations: Recommendations
    hiring_outlook: Outlook
    outlook_reason: str
    run_notes: dict

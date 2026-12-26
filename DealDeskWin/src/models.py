from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, Field

class SFAccount(BaseModel):
    Name: str
    Website: str | None = None
    Industry: str | None = None
    NumberOfEmployees: int | None = None
    AnnualRevenue: float | None = None
    BillingCountry: str | None = None

class Opportunity(BaseModel):
    Id: str
    Name: str
    StageName: str
    Amount: float | None = None
    CloseDate: date
    Description: str | None = None
    AI_Qualification_Status__c: str | None = None
    Account: SFAccount | None = None

class Evidence(BaseModel):
    id: str            # e.g. "ev-1"
    claim: str         # one fact
    source_url: str
    retrieved_at: datetime | None = None  
    snippet: str 

class ResearchResult(BaseModel):
    evidence: list[Evidence]
    insufficient_evidence: bool
    summary: str

class Qualification(BaseModel):
    fit_score: int = Field(ge=0, le=100)
    status: Literal["Qualified", "Unqualified", "Needs Review", "Insufficient Evidence"]
    confidence: Literal["Low", "Medium", "High"]
    research_summary: str
    recommended_action: Literal["Send Outreach", "Follow Up", "Nurture", "Disqualify", "Escalate to Rep"]
    pain_points: list[str]
    evidence_ids: list[str]   # which facts support the decision

    
import os

from dotenv import load_dotenv
from simple_salesforce import Salesforce

from models import Opportunity, ResearchResult,Qualification
from qualify import qualify
from research import research_account
from datetime import datetime, timezone

load_dotenv()

WORK_QUEUE_OPPO_SOQL = """
SELECT Id, Name, StageName, Amount, CloseDate, Probability, Type, LeadSource,
       NextStep, Description, AccountId,
       AI_Qualification_Status__c, AI_Last_Researched__c,
       Outreach_Status__c, Next_Follow_Up_Date__c, Follow_Up_Count__c,
       Account.Name, Account.Website, Account.Industry, Account.NumberOfEmployees,
       Account.AnnualRevenue, Account.BillingCity, Account.BillingCountry,
       Account.Type, Account.Description
FROM Opportunity
WHERE IsClosed = false
  AND (AI_Qualification_Status__c = null
       OR AI_Qualification_Status__c = 'Not Researched'
       OR Next_Follow_Up_Date__c <= TODAY)
ORDER BY Amount DESC NULLS LAST
LIMIT {limit}
"""

WORK_QUEUE_OPPO_Id_SOQL = """
SELECT Id, Name, StageName, Amount, CloseDate, Probability, Type, LeadSource,
       NextStep, Description, AccountId,
       AI_Qualification_Status__c, AI_Last_Researched__c,
       Outreach_Status__c, Next_Follow_Up_Date__c, Follow_Up_Count__c,
       Account.Name, Account.Website, Account.Industry, Account.NumberOfEmployees,
       Account.AnnualRevenue, Account.BillingCity, Account.BillingCountry,
       Account.Type, Account.Description
FROM Opportunity
WHERE Id ='{OPP_ID}'
"""


def connect() -> Salesforce:
    return Salesforce(
        consumer_key=os.environ["SF_CLIENT_ID"],
        consumer_secret=os.environ["SF_CLIENT_SECRET"],
        domain=os.environ["SF_DOMAIN"],
    )
    
    
def getOpportuntiy():
    sf = connect()
    return sf.query("SELECT Id, Name, StageName, Amount, CloseDate, Probability, Type, LeadSource,NextStep, Description, AccountId, AI_Qualification_Status__c, AI_Last_Researched__c,Outreach_Status__c, Next_Follow_Up_Date__c, Follow_Up_Count__c,Account.Name, Account.Website, Account.Industry, Account.NumberOfEmployees,Account.AnnualRevenue, Account.BillingCity, Account.BillingCountry,Account.Type, Account.Description FROM Opportunity WHERE IsClosed = false AND (AI_Qualification_Status__c = null OR AI_Qualification_Status__c = 'Not Researched' OR Next_Follow_Up_Date__c <= TODAY) ORDER BY Amount DESC NULLS LAST LIMIT 50")


def get_work_queue(sf: Salesforce, limit:int = 5):
    if not 1<=limit<=200:
        raise ValueError("limit must be between 1 and 200")
    result = sf.query(WORK_QUEUE_OPPO_SOQL.format(limit=limit))
    return result

def get_opportunity(sf: Salesforce, OPP_ID:str):
    limit = 1
    if OPP_ID is None:
        raise ValueError("opportunity id is empty")
    result = sf.query(WORK_QUEUE_OPPO_Id_SOQL.format(OPP_ID=OPP_ID))
    return result

def write_qualification(sf, opp_id: str, q: Qualification, research: ResearchResult, run_id: str) -> None:
    sf.Opportunity.update(opp_id, {
        "AI_Fit_Score__c": q.fit_score,
        "AI_Qualification_Status__c": q.status,
        "AI_Confidence__c": q.confidence,
        "AI_Research_Summary__c": q.research_summary,
        "AI_Recommended_Action__c": q.recommended_action,
        "Pain_Points__c": "\n".join(q.pain_points),
        "AI_Evidence_Sources__c": "\n".join(
            f"[{e.id}] {e.claim} — {e.source_url}" for e in research.evidence),
        "AI_Last_Researched__c": datetime.now(timezone.utc).isoformat(),
        "Agent_Run_ID__c": run_id,
    })

def build_qualification_payload(opp_id: str, q: Qualification,
                                research: ResearchResult, run_id: str) -> dict:
    return {
        "attributes": {"type": "Opportunity"},
        "Id": opp_id,
        "AI_Fit_Score__c": q.fit_score,
        "AI_Qualification_Status__c": q.status,
        "AI_Confidence__c": q.confidence,
        "AI_Research_Summary__c": q.research_summary,
        "AI_Recommended_Action__c": q.recommended_action,
        "Pain_Points__c": "\n".join(q.pain_points),
        "AI_Evidence_Sources__c": "\n".join(
            f"[{e.id}] {e.claim} — {e.source_url}" for e in research.evidence),
        "AI_Last_Researched__c": datetime.now(timezone.utc).isoformat(),
        "Agent_Run_ID__c": run_id,
    }


def bulk_update_opportunities(sf: Salesforce, payloads: list[dict]) -> list[dict]:
    """Update up to 200 records per call; one bad record doesn't fail the rest."""
    results = []
    for i in range(0, len(payloads), 200):
        chunk = payloads[i:i + 200]
        resp = sf.restful("composite/sobjects", method="PATCH",
                          json={"allOrNone": False, "records": chunk})
        results.extend(resp)
    return results
    


def main() -> None:
   
    result = getOpportuntiy()
    print(result)
    
if __name__ == "__main__":
    for name, site in [("Stripe", "stripe.com"), ("Zoho", "zoho.com"), ("Acme Robotics 4821", None)]:
        r = research_account(name, site)
        print(name, "| insufficient:", r.insufficient_evidence, "| facts:", len(r.evidence))
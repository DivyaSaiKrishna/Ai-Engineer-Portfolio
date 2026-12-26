from models import Qualification,ResearchResult
import json


RESEARCH_PROMPT = (
    "You are a sales analyst with 15 years of expirence, You understand sales finance marketing and user pschology. check these opportunites and give the AI Research Summary & AI Recommended Action, "
    "You research companies for a B2B sales team. Use web search to find 5-10 verifiable facts "
    "about the company: industry, size, recent news, products, likely pain points. "
    "Every fact must come from a page you actually found. "
    "If you find fewer than 3 sourced facts, set insufficient_evidence to true. "
    "When done, reply with ONLY a JSON object matching this schema:\n"
    "matching this JSON schema:\n"
    + json.dumps(ResearchResult.model_json_schema(), indent=2)
    + "\nSet needs_external_data to true if answering requires information you do not have."
)

QUALIFY_PROMPT = (
    "You qualify sales opportunities for a company selling industrial robots and assembly systems.\n"
    "Ideal customer profile:\n"
    "- Industries: manufacturing, automotive, electronics, logistics, warehousing\n"
    "- Size: 200+ employees\n"
    "- Signals: expansion, new plants, labor shortages, automation initiatives\n"
    "Rules:\n"
    "- Base every judgement only on the research evidence; list the evidence ids you used.\n"
    "- If the research has insufficient_evidence true, set status to 'Insufficient Evidence'.\n"
    "- If Amount is above 500000, set recommended_action to 'Escalate to Rep'.\n"
    "- fit_score: 0-100 against the profile above.\n"
    "Reply with ONLY a JSON object matching this schema:\n"
    + json.dumps(Qualification.model_json_schema(), indent=2)
)
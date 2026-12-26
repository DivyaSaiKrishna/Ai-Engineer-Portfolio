from ddw_config import ask_structured
from models import Opportunity, Qualification, ResearchResult
from prompts import QUALIFY_PROMPT


def qualify(opp: Opportunity, research: ResearchResult) -> Qualification:
    user_text = (
        f"Opportunity:\n{opp.model_dump_json(indent=2)}\n\n"
        f"Research:\n{research.model_dump_json(indent=2)}"
    )
    return ask_structured(QUALIFY_PROMPT, user_text, Qualification)
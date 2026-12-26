from datetime import datetime, timezone

from ddw_config import MODEL, get_client, strip_fences
from models import ResearchResult
from prompts import RESEARCH_PROMPT


def research_account(name: str, website: str | None) -> ResearchResult:
    client = get_client()
    response = client.messages.create(
        model=MODEL,
        max_tokens=4000,
        system=RESEARCH_PROMPT,
        messages=[{"role": "user", "content": f"Company: {name}\nWebsite: {website or 'unknown'}"}],
        tools=[{"type": "web_search_20250305", "name": "web_search", "max_uses": 5}],
    )
    found_urls = {
        r.url
        for block in response.content
        if block.type == "web_search_tool_result" and isinstance(block.content, list)
        for r in block.content
    }
    texts = [b.text for b in response.content if b.type == "text"]
    result = ResearchResult.model_validate_json(strip_fences(texts[-1]))

    result.evidence = [e for e in result.evidence if e.source_url in found_urls]
    if len(result.evidence) < 3:
        result.insufficient_evidence = True
    now = datetime.now(timezone.utc)
    for e in result.evidence:
        e.retrieved_at = now
    return result


if __name__ == "__main__":
    for name, site in [("Stripe", "stripe.com"), ("Zoho", "zoho.com"), ("Acme Robotics 4821", None)]:
        r = research_account(name, site)
        print(name, "| insufficient:", r.insufficient_evidence, "| facts:", len(r.evidence))
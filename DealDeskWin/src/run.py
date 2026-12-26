from models import Opportunity
from qualify import qualify
from research import research_account
from sfconfig import connect, get_work_queue, write_qualification, bulk_update_opportunities,build_qualification_payload
import uuid

sf = connect()
records = get_work_queue(sf, limit=1)
run_id = str(uuid.uuid4())    
payloads, failures = [],[]

for record in records.get("records"):
    print(record)
    opp = Opportunity.model_validate(record)
    print("Opportunity:", opp.Name, "|", opp.Account.Name if opp.Account else "no account")
    if not opp.Account:
        failures.append((opp.Id, "no account"))
        continue
    try:
        research = research_account(opp.Account.Name, opp.Account.Website)
        print("Facts:", len(research.evidence), "| insufficient:", research.insufficient_evidence)

        result = qualify(opp, research)
        print(result.model_dump_json(indent=2))

        payloads.append(build_qualification_payload(opp.Id, result, research, run_id))
        print(f"{opp.Name}: {result.status} ({result.fit_score})")
    except Exception as e:
        failures.append((opp.Id, str(e)))
        print(f"{opp.Name}: FAILED {e}")

results = bulk_update_opportunities(sf, payloads)

for r in results:
    if not r["success"]:
        print("Update failed:", r["id"], r["errors"])

print(f"Updated {sum(r['success'] for r in results)} | Failed before update {len(failures)}")
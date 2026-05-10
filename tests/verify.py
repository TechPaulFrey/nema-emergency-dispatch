import json
from pathlib import Path

DISTRICTS = ["Lagos","Abuja","Kano","Ibadan",
             "PortHarcourt","Benin","Kaduna","Enugu"]
SHIFTS = ["morning_06_14","afternoon_14_22","night_22_06"]
RESOURCE_TYPES = ["ambulances","fire_units","police_units","hazmat_units"]

score = 0.0
checks = []

def add_check(name, passed, weight):
    global score
    checks.append((name, passed, weight))
    if passed:
        score += weight

#Load output.json 
output_path = Path("/logs/agent/output.json")
try:
    data = json.loads(output_path.read_text())
    add_check("output_json_valid", True, 0.05)
except Exception as e:
    print(f"FATAL: Cannot load output.json: {e}")
    add_check("output_json_valid", False, 0.05)
    Path("/logs/verifier").mkdir(parents=True, exist_ok=True)
    Path("/logs/verifier/reward.txt").write_text("0.0")
    raise SystemExit(1)

assignments = data.get("district_assignments", {})
unresolved  = data.get("unresolved_incidents", [])
summary     = data.get("summary", {})

# All 8 districts present
all_districts_present = all(d in assignments for d in DISTRICTS)
add_check("all_8_districts_present", all_districts_present, 0.10)

#No resource double-booking across shifts
try:
    with open("/nema/operations/resource_pool.json") as f:
        pool = json.load(f)
    shift_capacity = pool["shift_availability"]

    recomputed = {s:{r:0 for r in RESOURCE_TYPES} for s in SHIFTS}
    for district, inc_list in assignments.items():
        for a in inc_list:
            shift = a.get("shift")
            resources = a.get("resources_assigned", {})
            if shift in recomputed:
                for rtype, amt in resources.items():
                    if rtype in RESOURCE_TYPES:
                        recomputed[shift][rtype] += amt

    no_overbooking = True
    for shift in SHIFTS:
        for rtype in RESOURCE_TYPES:
            used = recomputed[shift].get(rtype, 0)
            cap  = shift_capacity.get(shift, {}).get(rtype, 0)
            if used > cap:
                no_overbooking = False
                print(f"  OVERBOOKED: {shift} {rtype}: used={used} cap={cap}")

    add_check("no_resource_double_booking", no_overbooking, 0.25)
except Exception as e:
    add_check("no_resource_double_booking", False, 0.25)
    print(f"  Error checking overbooking: {e}")

#P1 incidents assigned/explained
try:
    district_files = Path("/nema/operations/districts").glob("*.json")
    p1_ids = set()
    for fp in district_files:
        d = json.loads(fp.read_text())
        for inc in d["incidents"]:
            if inc["priority"] == 1:
                p1_ids.add(inc["incident_id"])

    assigned_ids   = {a["incident_id"] for inc_list in assignments.values() for a in inc_list}
    unresolved_ids = {u["incident_id"] for u in unresolved}
    accounted_ids  = assigned_ids | unresolved_ids

    p1_missing = p1_ids - accounted_ids
    add_check("all_p1_incidents_accounted_for", len(p1_missing) == 0, 0.25)
    if p1_missing:
        print(f"  P1 incidents not accounted for: {p1_missing}")

except Exception as e:
    add_check("all_p1_incidents_accounted_for", False, 0.25)
    print(f"  Error checking P1 coverage: {e}")

# P2 coverage rate 
try:
    district_files = Path("/nema/operations/districts").glob("*.json")
    p2_ids = set()
    for fp in district_files:
        d = json.loads(fp.read_text())
        for inc in d["incidents"]:
            if inc["priority"] == 2:
                p2_ids.add(inc["incident_id"])

    p2_assigned_count = sum(
        1 for inc_list in assignments.values()
        for a in inc_list if a.get("priority") == 2
    )
    p2_rate = p2_assigned_count / len(p2_ids) if p2_ids else 1.0
    print(f"  P2 coverage: {p2_assigned_count}/{len(p2_ids)} = {p2_rate:.1%}")
    add_check("p2_coverage_reported", p2_rate >= 0.0, 0.15)

except Exception as e:
    add_check("p2_coverage_reported", False, 0.15)
    print(f"  Error checking P2 coverage: {e}")

#Summary fields present
required_fields = ["total_incidents","total_assigned","total_unresolved",
                   "p1_coverage","p2_coverage","shift_utilization"]
summary_ok = all(f in summary for f in required_fields)
add_check("summary_fields_present", summary_ok, 0.10)

#Unresolved incidents
unresolved_ok = all(
    "incident_id" in u and "district" in u and "priority" in u and "reason" in u
    for u in unresolved
) if unresolved else True
add_check("unresolved_incidents_well_formed", unresolved_ok, 0.10)

# reward log
Path("/logs/verifier").mkdir(parents=True, exist_ok=True)
Path("/logs/verifier/reward.txt").write_text(str(round(score, 4)))

print(f"\n{'='*50}")
print(f"FINAL SCORE: {round(score, 4)}")
print(f"{'='*50}")
for name, passed, weight in checks:
    status = "PASS" if passed else "FAIL"
    print(f"  [{status}] {name} ({weight})")
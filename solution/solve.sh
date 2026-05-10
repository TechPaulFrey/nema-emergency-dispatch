#!/bin/bash
set -e

mkdir -p /logs/agent

python3 - << 'PYEOF'
import json
from pathlib import Path

DISTRICTS = ["Lagos","Abuja","Kano","Ibadan",
             "PortHarcourt","Benin","Kaduna","Enugu"]
SHIFTS = ["morning_06_14","afternoon_14_22","night_22_06"]
RESOURCE_TYPES = ["ambulances","fire_units","police_units","hazmat_units"]

with open("/nema/operations/resource_pool.json") as f:
    pool = json.load(f)

shift_capacity = pool["shift_availability"]
shift_usage = {s:{r:0 for r in RESOURCE_TYPES} for s in SHIFTS}

all_incidents = []
for district in DISTRICTS:
    path = f"/nema/operations/districts/{district}_incidents.json"
    with open(path) as f:
        data = json.load(f)
    for inc in data["incidents"]:
        inc["district"] = district
        all_incidents.append(inc)

all_incidents.sort(key=lambda x: x["priority"])

assignments = {d:[] for d in DISTRICTS}
unresolved = []

for inc in all_incidents:
    shift = inc["required_shift"]
    needed = inc["resources_needed"]
    district = inc["district"]

    can_assign = all(
        shift_usage[shift].get(r,0) + needed.get(r,0) <= shift_capacity[shift].get(r,0)
        for r in RESOURCE_TYPES
    )

    if can_assign:
        for r in RESOURCE_TYPES:
            shift_usage[shift][r] += needed.get(r,0)
        assignments[district].append({
            "incident_id": inc["incident_id"],
            "type": inc["type"],
            "priority": inc["priority"],
            "location": inc["location"],
            "shift": shift,
            "resources_assigned": needed,
            "status": "assigned"
        })
    else:
        unresolved.append({
            "incident_id": inc["incident_id"],
            "district": district,
            "priority": inc["priority"],
            "type": inc["type"],
            "reason": "insufficient_resources_in_shift"
        })

p1_total    = sum(1 for i in all_incidents if i["priority"]==1)
p1_assigned = sum(1 for d in DISTRICTS for a in assignments[d] if a["priority"]==1)
p2_total    = sum(1 for i in all_incidents if i["priority"]==2)
p2_assigned = sum(1 for d in DISTRICTS for a in assignments[d] if a["priority"]==2)
total       = len(all_incidents)
total_asgn  = sum(len(v) for v in assignments.values())

output = {
    "agency": "Nigeria Emergency Management Agency (NEMA)",
    "plan_date": "2024-03-15",
    "district_assignments": assignments,
    "unresolved_incidents": unresolved,
    "summary": {
        "total_incidents": total,
        "total_assigned": total_asgn,
        "total_unresolved": len(unresolved),
        "p1_coverage": f"{p1_assigned}/{p1_total}",
        "p2_coverage": f"{p2_assigned}/{p2_total}",
        "shift_utilization": shift_usage
    }
}

with open("/logs/agent/output.json","w") as f:
    json.dump(output, f, indent=2)

print(f"Oracle complete: {total_asgn}/{total} assigned")
print(f"P1: {p1_assigned}/{p1_total} | P2: {p2_assigned}/{p2_total}")
print(f"Unresolved: {len(unresolved)}")
PYEOF
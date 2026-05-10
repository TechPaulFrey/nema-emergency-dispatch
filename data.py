import json, os, random
random.seed(42)

os.makedirs("environment/input_artifacts/districts", exist_ok=True)

DISTRICTS = [
    "Lagos", "Abuja", "Kano", "Ibadan",
    "PortHarcourt", "Benin", "Kaduna", "Enugu"
]

INCIDENT_TYPES = [
    "road_traffic_accident",
    "building_collapse",
    "fire_outbreak",
    "flooding",
    "gas_explosion",
    "medical_emergency",
    "oil_spill",
    "industrial_accident"
]

RESOURCE_REQUIREMENTS = {
    "road_traffic_accident": {"fire_units":1,"ambulances":2,"police_units":2,"hazmat_units":0},
    "building_collapse":     {"fire_units":3,"ambulances":3,"police_units":2,"hazmat_units":0},
    "fire_outbreak":         {"fire_units":3,"ambulances":1,"police_units":1,"hazmat_units":0},
    "flooding":              {"fire_units":1,"ambulances":2,"police_units":2,"hazmat_units":0},
    "gas_explosion":         {"fire_units":2,"ambulances":2,"police_units":1,"hazmat_units":2},
    "medical_emergency":     {"fire_units":0,"ambulances":3,"police_units":0,"hazmat_units":0},
    "oil_spill":             {"fire_units":1,"ambulances":0,"police_units":2,"hazmat_units":3},
    "industrial_accident":   {"fire_units":2,"ambulances":2,"police_units":1,"hazmat_units":1},
}

LOCATION_ZONES = {
    "Lagos":       ["Lagos Island","Victoria Island","Surulere","Ikeja","Lekki"],
    "Abuja":       ["Central Business District","Garki","Wuse","Maitama","Gwarinpa"],
    "Kano":        ["Fagge","Dala","Gwale","Kano Municipal","Nassarawa"],
    "Ibadan":      ["Ibadan North","Ibadan South","Egbeda","Oluyole","Lagelu"],
    "PortHarcourt":["Port Harcourt City","Obio-Akpor","Eleme","Oyigbo","Okrika"],
    "Benin":   ["Oredo","Ikpoba-Okha","Egor","Ovia North-East","Uhunmwonde"],
    "Kaduna":      ["Kaduna North","Kaduna South","Chikun","Igabi","Jema'a"],
    "Enugu":       ["Enugu North","Enugu South","Igbo-Eze North","Udi","Nkanu West"],
}

SHIFTS = ["morning_06_14", "afternoon_14_22", "night_22_06"]

INCIDENT_NOTES = {
    "road_traffic_accident": "Multiple vehicles involved. Road blocked. Casualties reported.",
    "building_collapse":     "Residential structure collapsed. Occupants may be trapped.",
    "fire_outbreak":         "Fire spreading to adjacent structures. Evacuation in progress.",
    "flooding":              "Flash flooding reported. Residents stranded. Roads impassable.",
    "gas_explosion":         "Gas pipeline rupture suspected. Area cordoned off.",
    "medical_emergency":     "Mass casualty event. Triage required on scene.",
    "oil_spill":             "Petroleum product spill. Environmental and fire risk elevated.",
    "industrial_accident":   "Factory incident. Workers injured. Hazardous materials involved.",
}
#Incidents
all_incidents = {}
for district in DISTRICTS:
    incidents = []
    num_incidents = random.randint(9, 13)
    for i in range(num_incidents):
        itype = random.choice(INCIDENT_TYPES)
        priority = random.choices([1, 2, 3], weights=[0.30, 0.45, 0.25])[0]
        shift = random.choice(SHIFTS)
        zone = random.choice(LOCATION_ZONES[district])
        hour = random.randint(0, 23)
        minute = random.choice(["00", "15", "30", "45"])
        incidents.append({
            "incident_id": f"{district[:3].upper()}-{1000 + i}",
            "type": itype,
            "location": f"{zone}, {district}",
            "priority": priority,
            "required_shift": shift,
            "estimated_duration_hours": random.randint(1, 8),
            "resources_needed": RESOURCE_REQUIREMENTS[itype],
            "reported_time": f"2024-03-15T{hour:02d}:{minute}:00",
            "notes": INCIDENT_NOTES[itype]
        })
    all_incidents[district] = incidents
    with open(f"environment/input_artifacts/districts/{district}_incidents.json", "w") as f:
        json.dump({"district": district, "incidents": incidents}, f, indent=2)


resource_pool = {
    "agency": "Nigeria Emergency Management Agency (NEMA)",
    "plan_date": "2024-03-15",
    "last_updated": "2024-03-15T06:00:00Z",
    "shift_availability": {
        "morning_06_14":  {"ambulances": 22, "fire_units": 18, "police_units": 30, "hazmat_units": 7},
        "afternoon_14_22":{"ambulances": 20, "fire_units": 15, "police_units": 27, "hazmat_units": 6},
        "night_22_06":    {"ambulances": 16, "fire_units": 12, "police_units": 22, "hazmat_units": 4},
    }
}
with open("environment/input_artifacts/resource_pool.json", "w") as f:
    json.dump(resource_pool, f, indent=2)

# Otacle Feedback
RESOURCE_TYPES = ["ambulances", "fire_units", "police_units", "hazmat_units"]
shift_capacity = resource_pool["shift_availability"]
shift_usage = {s: {r: 0 for r in RESOURCE_TYPES} for s in SHIFTS}

flat = []
for district, incidents in all_incidents.items():
    for inc in incidents:
        inc["district"] = district
        flat.append(inc)
flat.sort(key=lambda x: x["priority"])

assignments = {d: [] for d in DISTRICTS}
unresolved = []

for inc in flat:
    shift = inc["required_shift"]
    needed = inc["resources_needed"]
    can_assign = all(
        shift_usage[shift].get(r, 0) + needed.get(r, 0) <= shift_capacity[shift].get(r, 0)
        for r in RESOURCE_TYPES
    )
    if can_assign:
        for r in RESOURCE_TYPES:
            shift_usage[shift][r] += needed.get(r, 0)
        assignments[inc["district"]].append({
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
            "district": inc["district"],
            "priority": inc["priority"],
            "type": inc["type"],
            "reason": "insufficient_resources_in_shift"
        })

p1_total    = sum(1 for i in flat if i["priority"] == 1)
p1_assigned = sum(1 for d in DISTRICTS for a in assignments[d] if a["priority"] == 1)
p2_total    = sum(1 for i in flat if i["priority"] == 2)
p2_assigned = sum(1 for d in DISTRICTS for a in assignments[d] if a["priority"] == 2)
total       = len(flat)
total_asgn  = sum(len(v) for v in assignments.values())

oracle_output = {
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

os.makedirs("solution", exist_ok=True)
with open("solution/oracle.json", "w") as f:
    json.dump(oracle_output, f, indent=2)

print("Data generated successfully!")
print(f"  Agency          : Nigeria Emergency Management Agency (NEMA)")
print(f"  Districts       : {len(DISTRICTS)}")
print(f"  Total incidents : {total}")
print(f"  P1 incidents    : {p1_total}")
print(f"  P2 incidents    : {p2_total}")
print(f"  Total assigned  : {total_asgn}/{total}")
print(f"  P1 coverage     : {p1_assigned}/{p1_total}")
print(f"  P2 coverage     : {p2_assigned}/{p2_total}")
print(f"  Unresolved      : {len(unresolved)}")
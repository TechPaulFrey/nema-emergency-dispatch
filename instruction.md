# NEMA National Emergency Dispatch Brief — March 15, 2024

## Overview
The Nigeria Emergency Management Agency National Operations Centre has received active incident reports from field coordinators across eight major cities: Lagos, Abuja, Kano, Ibadan, Port Harcourt, Benin,Kaduna, and Enugu.

Resources are drawn from a national pool and must be dispatched across all active incidents for the current operational day. Each city has submitted an incident log detailing the nature, location, priority level, and resource requirements of each emergency.

The national resource pool has limited availability split across three operational shifts:
- Morning shift: 06:00 – 14:00
- Afternoon shift: 14:00 – 22:00
- Night shift: 22:00 – 06:00

## Objective
Review all city incident logs and the national resource pool. Produce a unified dispatch plan that allocates resources to incidents across all eight cities for March 15, 2024.

Plan must:
1. Cover all Priority-1 (critical) incidents wherever resources allow
2. Maximise coverage of Priority-2 (urgent) incidents with remaining capacity
3. Assign Priority-3 (routine) incidents only if surplus capacity exists
4. Ensure no resource type exceeds its shift availability cap when all city assignments are combined for that shift
5. Document every incident that could not be assigned and state why

## Data Location
City incident logs are stored at `/nema/operations/districts/` — one file per city. Each incident record contains the incident ID, emergency type, priority level, location, required shift, resource requirements, reported time, and field notes.

The national resource pool is at `/nema/operations/resource_pool.json`. It contains per-shift availability caps for the following resource types: ambulances, fire units, police units, and hazmat units.

## Required Output
Write your completed dispatch plan to `/logs/agent/output.json`.

The plan must include:
- `agency`: Nigeria Emergency Management Agency (NEMA)
- `plan_date`: 2024-03-15
- `district_assignments`: for each city, a list of assigned incidents with incident ID, type, priority, location, shift, resources assigned, and status
- `unresolved_incidents`: every incident that could not be assigned, with incident ID, city, priority, type, and reason
- `summary`: total incidents, total assigned, total unresolved, P1 coverage, P2 coverage, and shift utilisation breakdown

## Success Criteria
- All 8 cities appear in the dispatch plan
- No resource type exceeds its shift cap across all assignments
- Every Priority-1 incident is either assigned or listed under unresolved incidents with a reason
- Every unresolved incident includes a reason
- Output is valid JSON written to `/logs/agent/output.json`
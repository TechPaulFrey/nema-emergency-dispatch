# Gap Strategy

## Why Single-Agent Should Struggle

- Number of inputs: 8 city incident logs plus 1 national resource pool file — 9 operational documents in total
- Estimated input size: 89 incidents across 8 cities, approximately 120,000 tokens of combined input
- Coverage pressure: The agent must read and track every incident across all 8 cities without missing any file. Skipping even one city means incomplete assignments and a failed verifier check
- Reconciliation pressure: Resource allocation must be globally consistent — shift capacity caps apply across all 8 cities simultaneously. A single agent processing files sequentially tends to over-allocate early cities, leaving insufficient resources for later ones, causing silent cross-city overbooking
- Expected failure mode: The single agent will process 3 to 4 city files correctly, then begin losing track of cumulative shift usage, producing resource totals that exceed capacity. Priority-1 incidents - in later-processed cities are most likely to be missed or incorrectly marked as assigned despite insufficient resources

## Why Multi Agent Should Succeed

- Natural subproblems: Each of the 8 cities is a fully independent unit of work at the assessment phase. City incident logs do not reference each other and can be read and summarised in parallel
- Sub-agent ownership plan: Each of 8 map-agents owns exactly one city incident log. It reads all incidents for that city, sorts them by priority, and produces a clean structured summary. It does not need awareness of other cities or global resource totals
- Reducer strategy: A single synthesizer agent receives 8 clean city summaries and the national resource pool. It performs one global greedy allocation pass — Priority-1 first, then Priority-2, then Priority-3 — tracking cumulative shift usage across all cities and detecting any capacity conflicts before writing the final plan
- Why final synthesis is verifiable: The verifier independently recomputes shift utilisation from the submitted plan and cross-checks against the national resource pool. It also loads the original city incident logs to verify all Priority-1 incidents are accounted for. The checks are fully deterministic and produce partial scores

## Expected Score Pattern

- Oracle expected score: 1.0
- Single-agent expected score: 0.40 – 0.55
- **Multi-agent expected score:** 0.85 – 1.0
- **Target gap:** 40 percentage points

## Oracle Validation

- Oracle run completed: yes
- Oracle reward: 1.0
- Notes: Oracle uses a deterministic allocator sorting all 89 incidents by priority before allocation. Verifier has independently recomputes shift utilisation and confirms no capacity violations.

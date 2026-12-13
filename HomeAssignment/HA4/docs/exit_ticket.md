# Exit Ticket — PATH source view and seminar run

The seminar output is a working score with visible components, adjustable weights and three contrasts (Class 05 slides 33–41 and the syllabus). The compact PATH extension below is Role 1's contribution, not a substitute for the case graphs, mappings, scores or report-out.

## Compact source view (8 nodes, 8 directed relations)

The draft had 12 nodes and 13 edges. The revised view keeps the traveller `S02`, the route `C07` and their `traverses` edge from the team's `Два графа.pdf`, p. 1. Both alternatives are explicit nodes. Origin, destination, milestone and obstacle are still represented in the existing `C02` source graph; they are outside this extension view to keep it within the seminar's 5–8 node and 4–8 edge bounds (slide 35). The draft's IDs are retained for the included rows; gaps are intentional.

| Addition | Source structure | Existing scored case to review |
|---|---|---|
| Companion `S05` | `S05 travels_with S02`. Co-travel alone does not entail helping the traveller. | `C05_S04`: accompanying the patient is distinct from supporting rehabilitation. |
| Turning point `S06` | `S06 redirects C07`. This is a change in direction, not necessarily a choice between branches. | `C01_S03`–`C01_S04`: the context must support the change in career direction. |
| Intermediate stop `S07` | `S02 pauses_at S07` and `S02 resumes_from S07`. These express interruption and continuation, not arrival. | `C06_S02`–`C06_S03`: the break in rehabilitation is temporary. |
| Fork `S08`, routes `S09` and `S10` | `C07 branches_at S08`; `S08 offers S09` and `S08 offers S10`. Two alternatives are available; neither is automatically chosen. | `C04_S02`–`C04_S03`: two career options; check any separate claim of actual choice. |

Use [`exit_ticket_source_nodes.csv`](../data/exit_ticket_source_nodes.csv) and [`exit_ticket_source_edges.csv`](../data/exit_ticket_source_edges.csv) for the extension view. `scope=extension_view` distinguishes these structural examples from the per-case `selected` scoring edges. Each edge has evidence, a source and an `existing` or `exit_ticket_addition` status. “Stop” is taken as a temporary pause, not necessarily planned, long or overnight. “Fork” is taken as a junction with two available routes, distinct from a bend. These are modelling assumptions from the team brief, not claims about the unverified shared-chat page.

## Seminar comparison

The simulator scores the case graphs. The compact eight-node PATH view above supplies the separate source extension. Each ratio below shows its numerator and denominator. H profiles use weights in P/Cov/NC order.

| Case | P | Cov | NC | B | H balanced 0.40/0.30/0.30 | H preservation 0.70/0.15/0.15 | H coverage 0.15/0.70/0.15 |
|---|---:|---:|---:|---:|---:|---:|---:|
| C02 coherent PATH → CAREER | 5/5 | 5/5 | 5/5 | 6/6 | 1.0000 | 1.0000 | 1.0000 |
| C12 deliberately poor CLEANLINESS → CAREER SALARY | 0/4 | 0/4 | 0/0 (undefined) | 4/6 | undefined | undefined | undefined |
| C08 figurative pressure | 3/4 | 3/4 | 3/3 | 5/5 | 0.8250 | 0.7875 | 0.7875 |
| C13 literal pressure | 3/4 | 3/4 | 3/3 | 4/5 | 0.8250 | 0.7875 | 0.7875 |

[Case scores](../results/case_scores.csv) · [Edge trace](../results/edge_level_trace.csv) · [Source nodes](../data/source_nodes.csv) · [Target nodes](../data/target_nodes.csv) · [Node mappings](../data/mappings.csv)

### C02 — Coherent career path

“She is on the right track for promotion.” Her current work advances her career toward promotion. The traveller maps to the employee, the starting point to the current role, the route to the career trajectory, the destination to promotion, the milestone to the qualification, and the obstacle to the setback.

| Source relation | Target relation | Outcome |
|---|---|---|
| S01 `traveller —starts_at→ origin` | T01 `person —begins_at→ entry` | Preserved |
| S02 `traveller —traverses→ route` | T02 `person —progresses_through→ career` | Preserved |
| S03 `route —leads_to→ goal` | T03 `career —leads_to→ goal` | Preserved |
| S04 `marker —marks_progress_on→ route` | T04 `certificate —marks_progress_on→ career` | Preserved |
| S05 `obstacle —hinders→ route` | T05 `setback —hinders→ career` | Preserved |

### C12 — Deliberately poor cleanliness mapping

“A clean salary package was discussed at the review.” The topic is compensation. The imposed cleanliness mapping yields no supported inference about the salary package. Its node-only associations are `surface → salary`, `stain → bonus`, `cleaning → review` and `clean_surface → contract`, all at confidence 1.

| Source relation | Outcome |
|---|---|
| S01 `stain —marks→ surface` | Omitted |
| S02 `stain —contaminates→ surface` | Omitted |
| S03 `cleaner —removes→ stain` | Omitted |
| S04 `cleaning —restores→ clean_surface` | Omitted |

The four uncovered target relations are T01 `employer —pays→ salary`, T02 `bonus —supplements→ salary`, T03 `review —evaluates→ employee` and T04 `contract —specifies→ salary`.

### C08 and C13 — Context shift for “pressure”

**C08.** “She is under pressure to accept the offer.” Social expectations constrain the decision, and refusal remains possible. The node alignments are `force_source → society`, `person → woman`, `pressure → expectation`, `choice → offer` and `resistance → refusal`.

| Source relation | Target relation | Outcome |
|---|---|---|
| S01 `force_source —exerts_pressure_on→ person` | T01 `society —pressures→ woman` | Preserved |
| S02 `pressure —constrains→ choice` | T02 `expectation —constrains→ offer` | Preserved |
| S03 `person —resists→ pressure` | T04 `woman —resists→ expectation` | Preserved |
| S04 `pressure —requires_greater_counterforce→ resistance` | — | Omitted |

Target extension T03 `woman —may_reject→ offer` remains uncovered. The eventual response is unspecified.

**C13.** “The mechanic checked the pressure inside the tank.” Pressure is a measurable physical condition. The node alignments are `fluid → fluid2`, `pressure → pressure2`, `wall → wall2` and `tank → tank2`.

| Source relation | Target relation | Outcome |
|---|---|---|
| S01 `fluid —exerts_force_on→ wall` | T01 `fluid2 —exerts_pressure_on→ wall2` | Preserved |
| S02 `pressure —acts_on→ wall` | T02 `pressure2 —acts_on→ wall2` | Preserved |
| S03 `gauge —measures→ pressure` | — | Omitted |
| S04 `tank —contains→ fluid` | T04 `tank2 —contains→ fluid2` | Preserved |

Target extension T03 `mechanic —checks→ pressure2` remains uncovered. The gauge is an instrument, and the mechanic is the observer.

**Counterexample.** The original draft gave C13 balanced H = 1.0000 after counting the gauge-to-mechanic comparison. Fixing the alignment lowers H to 0.8250, which matches the figurative C08. A high score can reflect the structural fit of a literal sentence. [Draft-score analysis](interpretation.md#c13-and-the-draft-score)

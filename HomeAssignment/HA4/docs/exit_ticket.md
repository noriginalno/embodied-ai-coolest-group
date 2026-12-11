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

## Use the existing simulator for the three contrast conditions

After applying this update, run `python run_simulator.py` from the team's integrated draft project root and use `results/case_scores.csv` and `results/edge_level_trace.csv`. The simulator is not part of this Role 1 directory. It scores the existing per-case source and target graphs, **not** the extension-only CSVs. For seminar review, use these rows from the same run:

| Condition | Existing case(s) | What to check in the trace |
|---|---|---|
| Coherent PATH → CAREER | `C02` | The route, destination, obstacle and milestone have target counterparts; compare progress along the route with progress toward promotion. |
| Deliberately poor CLEANLINESS → CAREER SALARY | `C12` | The same physical source graph as `C10` yields no relation match for salary. Node overlap may still be nonzero. No tested pair is not evidence of non-conflict. |
| Context shift for “pressure” | `C08` figurative; `C13` literal | The offer sentence licenses a social-demand constraining a choice. The tank sentence licenses physical pressure and measurement, not a constrained decision. The draft uses different physical subgraphs, so a score difference alone does not isolate a context effect. |

For each condition show context and intended inference, the two graphs, node/edge alignment, `P`, `Cov`, `NC` with their counts, `H` under the three weight profiles and the relation-blind baseline `B`. Use the same scoring rules. Review the flagged annotations and the `NC` denominator before treating draft scores as final (see [Role 1 handoff](role1_handoff.md)).

**Counterexample candidate for peer review.** The unchanged draft scores `C13` at `P=4/4`, `Cov=4/4`, `NC=4/4` and `H=1.0000` with the balanced weights `(0.40, 0.30, 0.30)`. We would not judge every relation preserved: `C13_S03` says a gauge measures pressure, while `C13_T03` says a mechanic checks it, and the node map has no counterpart for the gauge. The issue is the unsupported alignment, not the literal use of “pressure”. Keep the original result visible next to this critique.

> Our score is most likely to fail when an instrument is treated as equivalent to its observer, because the simulator can count a relation as preserved even when a participant is not aligned.

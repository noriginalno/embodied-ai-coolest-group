# HA4 — Metaphor-Coherence Simulator

## Scope

This project implements the Class 05 HA4 brief as a reproducible, graph-based experiment. It contains **14 cases: 12 figurative cases, one deliberately poor mapping, and one literal control**. Each case has a source graph, a target graph, an explicit node mapping, context, edge-level mapping tests, and an evaluation trace.

The dataset reuses the PATH/JOURNEY source structure and the career/recovery contexts in the team's `Два графа.pdf`. It also includes the lecture's PATH, FORCE, CONTAINER, CLEANLINESS, and BALANCE examples, the deliberately poor CLEANLINESS → CAREER SALARY contrast, and a literal-pressure control for context sensitivity.

## Run

Python 3.10+ is recommended. The simulator uses only the Python standard library.

From this directory:

```bash
python run_simulator.py
python -B -m unittest discover -s tests -v
python -B validate_role2_graphs.py
```

The checked-in CSVs are the inputs for a clean run. The simulator validates graph sizes, node references, one test per selected source edge, and the mapped direction of preserved edges. It regenerates `results/case_scores.csv`, `results/edge_level_trace.csv`, and `results/run_summary.txt`.

## Input files

- `data/cases.csv` — expressions, sentence contexts, source and target domains, case types.
- `data/source_nodes.csv`, `data/source_edges.csv` — source graphs.
- `data/target_nodes.csv`, `data/target_edges.csv` — target graphs.
- `data/mappings.csv` — source-to-target node correspondences with rationale and confidence.
- `data/edge_tests.csv` — relation-level tests and outcomes.
- `data/weight_profiles.csv` — three weight settings.
- `data/exit_ticket_source_nodes.csv`, `data/exit_ticket_source_edges.csv` — the extended PATH source graph for the exit ticket.

## Scoring definitions

- **P (preservation)** = preserved selected source edges / selected source edges.
- **Cov (target coverage)** = unique in-scope target edges covered by preserved relations / target edges in scope.
- **NC (non-conflict)** = preserved correspondences / (preserved + conflicted correspondences). Omitted source edges still count in P's denominator.
- **H (coherence)** = αP + βCov + γNC, with α + β + γ = 1.
- **B (baseline)** = mapped target nodes / target nodes. This baseline ignores edge relations, direction, role, and polarity.

The three profiles are balanced (0.40/0.30/0.30), preservation-heavy (0.70/0.15/0.15), and coverage-heavy (0.15/0.70/0.15). Edit `data/weight_profiles.csv` to adjust the profiles. The case scores report the weights used and the numerator and denominator for each ratio. A zero denominator produces `undefined`. H is `undefined` when P, Cov or NC is undefined.

## Important interpretation rule

The score measures the quality of a supplied graph mapping. The literal-pressure control C13 has the same balanced score as the figurative pressure case C08. The results and the three seminar contrasts are documented in the [interpretation](docs/interpretation.md) and [Exit Ticket](docs/exit_ticket.md).

## Evidence and provenance

Case-level provenance is recorded in `data/cases.csv` and on graph edges. Lecture examples cite the relevant Class 05 slide. The two PATH target contexts cite the team's `Два графа.pdf`. New exit-ticket nodes are explicitly marked `exit_ticket_addition`.

## Files

- `run_simulator.py` — executable simulator.
- `build_data.py` — historical draft generator. Running it overwrites the reviewed input CSVs with draft tables.
- `tests/test_simulator.py` — graph validation and scoring regression tests.
- `validate_role2_graphs.py` — target graph structure and handoff checks.
- `docs/interpretation.md` — results and qualitative discussion.
- `docs/limitations.md` — scope and limitations.
- `docs/exit_ticket.md` — the source-graph extension and seminar results.

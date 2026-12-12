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
```

The script validates that every case has 5–8 source and target nodes, 4–8 typed relations in each graph, explicit node mappings, and one relation test for every selected source edge. It writes `results/case_scores.csv`, `results/edge_level_trace.csv`, and `results/run_summary.txt`.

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
- **Cov (target coverage)** = target edges covered by preserved mapped relations / target edges in scope.
- **NC (non-conflict)** = 1 − conflicting correspondence tests / all tested correspondences.
- **H (coherence)** = αP + βCov + γNC, with α + β + γ = 1.
- **B (baseline)** = mapped target nodes / target nodes. This baseline ignores edge relations, direction, role, and polarity.

The three profiles are balanced (0.40/0.30/0.30), preservation-heavy (0.70/0.15/0.15), and coverage-heavy (0.15/0.70/0.15). All component numerators and denominators are written to the results table. Undefined zero-denominator components are not replaced with zero or one.

## Important interpretation rule

The score evaluates the quality of a supplied graph mapping. It does **not** identify metaphors. Case C13 is a literal-pressure control: the source and target physical graphs align closely and score highly, but the sentence is literal. This is an intentional limitation/counterexample, not a result to hide.

## Evidence and provenance

Case-level provenance is recorded in `data/cases.csv` and on graph edges. Lecture examples cite the relevant Class 05 slide. The two PATH target contexts cite the team's `Два графа.pdf`. New exit-ticket nodes are explicitly marked `exit_ticket_addition`.

## Files

- `run_simulator.py` — executable simulator.
- `build_data.py` — reproducible builder for the supplied case/graph CSVs.
- `tests/test_simulator.py` — input validation, zero-denominator, and weight-sum tests.
- `docs/interpretation.md` — results and qualitative discussion.
- `docs/limitations.md` — scope and limitations.
- `docs/exit_ticket.md` — the separate source-graph extension.

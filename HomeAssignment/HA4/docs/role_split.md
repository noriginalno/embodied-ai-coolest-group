# Four-role division — HA4 + Exit Ticket

## Role 1 — Source-domain graphs and Exit Ticket

- Maintain the common source graph library for PATH, FORCE, CONTAINER, CLEANLINESS, and BALANCE.
- Extend PATH/JOURNEY with companion, turning point, stopover, and fork/crossroads.
- Deliver `source_nodes.csv`, `source_edges.csv`, `exit_ticket_source_nodes.csv`, and `exit_ticket_source_edges.csv`.
- Keep each source graph to 5–8 nodes and 4–8 typed relations. Record evidence and provenance for every edge.

## Role 2 — Cases, contexts, and target graphs

- Own the 14-case register and ensure each case has an expression, complete sentence context, source domain, target domain, and intended inference.
- Build the target graph for each case, reusing the supplied career and recovery graph where appropriate.
- Deliver `cases.csv`, `target_nodes.csv`, and `target_edges.csv`.
- Keep each target graph to 5–8 nodes and 4–8 typed relations. Mark target-only extensions rather than forcing them into the source mapping.

## Role 3 — Node mapping and edge-level decisions

- Produce explicit source-node → target-node mappings for every case.
- Test every selected source edge against a target edge or mark it omitted/conflicted.
- Supply a short rationale and confidence for every node mapping, plus a rationale for each edge outcome.
- Deliver `mappings.csv` and `edge_tests.csv`.
- Check relation role, direction, polarity, and context. Distinguish omitted, extended, and contradicted relations.

## Role 4 — Simulator, baseline, evaluation, and integration

- Implement and test P, Cov, NC, H, and the node-overlap baseline B.
- Include three weight profiles that sum to one and expose all numerators and denominators.
- Run all cases, compare the coherent, deliberately poor, and context-shifted conditions, and write the interpretation and limitations.
- Deliver `run_simulator.py`, `results/`, `docs/interpretation.md`, `docs/limitations.md`, and the final integrated package.
- Verify reproducibility from a clean run and preserve at least one counterexample where the score should be questioned.

## Shared review

All four roles review the same final tables. Role 1 checks source graph structure and the exit-ticket extension. Role 2 checks contexts and target scope. Role 3 checks mappings and edge outcomes. Role 4 checks formulas, execution, and result traceability. No one should silently change graph scope after seeing the scores.

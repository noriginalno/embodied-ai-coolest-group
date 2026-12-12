# HA4 team status — 12 December 2026

## Completed

### Role 1 — source graphs and Exit Ticket
The Role 1 source files and handoff are present on GitHub `main` under `HomeAssignment/HA4/`. The source graphs contain 74 nodes and 58 typed edges across 14 cases. Every case is within the Class 05 seminar bounds of 5–8 nodes and 4–8 edges. The separate Exit Ticket source view contains 8 nodes and 8 directed relations. Both source graph sets have no dangling edge endpoints.

Relevant files on GitHub:
- `data/source_nodes.csv`
- `data/source_edges.csv`
- `data/exit_ticket_source_nodes.csv`
- `data/exit_ticket_source_edges.csv`
- `docs/exit_ticket.md`
- `docs/role1_handoff.md`
- `role1-build_data.patch` (optional builder patch; apply only if `build_data.py` matches the hash in the handoff)

The original branch ref `ha4-role1-source-graphs` is not currently listed. The Role 1 commit `f9694bad85cedceb09799f70207ef77f099085bf` is in the ancestry of current `main`, and its files are present there.

### Role 2 — cases, contexts and target graphs
The Role 2 update is prepared in this overlay archive. It updates only:
- `data/cases.csv`
- `data/target_nodes.csv`
- `data/target_edges.csv`
- `data/target_graph_audit.csv`
- `docs/role2_handoff.md`
- `docs/role2_mapping_review.md`
- `validate_role2_graphs.py`

All 14 target graphs pass the structural checks: 79 nodes, 63 typed edges, 5–8 nodes and 4–8 edges per case, and no dangling endpoints. The four targeted context/graph corrections (C04, C05, C09, C14) pass validation.

**Role 2 is not yet pushed to GitHub.** The GitHub integration could not create a new branch, so the ZIP is an upload/overlay artifact for the team to apply in its local clone.

## Remaining work

### Role 3 — mappings and edge-level decisions
Review/update `mappings.csv` and `edge_tests.csv` using `docs/role2_mapping_review.md` and `docs/role1_handoff.md`. In particular:
- C04: do not infer that a particular branch was selected.
- C05: remove the unsupported companion-to-therapist mapping.
- C09: map `interior → community` and `member → community_member`.
- C11: add `unequal_weights → unequal_consideration` and `equal_weights → equal_consideration`.
- C13: do not map `gauge → mechanic`; mark the gauge relation omitted.
- C14: map `heavy_side → wealthy_party`.
- C07: distinguish opposition from overcoming. Do not mark an unrepresented “overcomes” relation as a contradiction by default.

### Role 4 — simulator, denominator, scores and final validation
- Fix NC to use tested correspondences only. In C12, all four source edges are omitted and no pair was tested. Therefore NC and H should be undefined, not 1.0 and 0.30.
- Rerun simulator and tests after Role 3 updates.
- Keep P, Cov, NC, H and baseline numerators/denominators visible.
- Retain the C13 literal-control counterexample and explain the invalid gauge/mechanic match in the previous score.
- Check the three weight profiles and produce the final interpretation/limitations.

Do not treat the current `results/` outputs or old `edge_tests.csv` as final after the Role 2 overlay. The mapping and score review is still pending.

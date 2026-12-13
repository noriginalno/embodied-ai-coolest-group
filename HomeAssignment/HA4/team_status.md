# HA4 team status

## Integrated deliverables

| Role | Deliverables and verification |
|---|---|
| 1 — Source graphs | 74 nodes and 58 typed edges across 14 cases. The separate PATH extension has 8 nodes and 8 directed relations. [Handoff](docs/role1_handoff.md) |
| 2 — Cases and target graphs | 14 contexts, 79 target nodes and 63 typed edges. The target audit and C04/C05/C09/C14 content checks pass. [Handoff](docs/role2_handoff.md) |
| 3 — Mapping review | 69 node mappings and 58 edge decisions. The reviewed annotations record 49 preserved correspondences and nine omissions. [Role 3 branch](https://github.com/noriginalno/embodied-ai-coolest-group/tree/ha4-role3-mapping-review) |
| 4 — Evaluation and integration | Checked scoring formulas, regenerated outputs, scoring regressions, interpretation, limitations and the Exit Ticket comparison. [Results](results/run_summary.txt) · [Interpretation](docs/interpretation.md) · [Exit Ticket](docs/exit_ticket.md) |

The case data and source and target graphs from Roles 1 and 2 are in the shared base on `main`. The Role 4 branch includes the Role 3 mapping review. [Integration commit](https://github.com/noriginalno/embodied-ai-coolest-group/commit/a603d94e5d7a5f881bb0285dc489d6e18c109f4d)

C12 has zero tested correspondence pairs and reports undefined NC and H. C13 retains the literal control and the original scoring counterexample for comparison. [Verification commands](README.md#run)

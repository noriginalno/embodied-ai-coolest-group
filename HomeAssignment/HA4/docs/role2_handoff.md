# Role 2 handoff — cases, contexts and target graphs

## Files updated by Role 2

- `data/cases.csv`
- `data/target_nodes.csv`
- `data/target_edges.csv`
- `data/target_graph_audit.csv`

Role 2 made target-side and context corrections only. It did not edit `mappings.csv`, `edge_tests.csv`, the source graph CSVs, the simulator or the score outputs. Target-only relations C04_T04, C05_T04 and C13_T03 are marked `extended_or_uncovered`, not preserved. Existing annotations and scores therefore remain provisional until Roles 3 and 4 complete their review.

## Decisions made

### C04 — Career crossroads
The context says the person **had to choose** between alternative career directions. It does not say which direction she actually selected. The target graph now represents a decision point offering two alternatives and concerns the next career direction. It no longer asserts that she chose option A. Role 3 should therefore review `C04_S04` and avoid marking a specific-branch choice as preserved.

### C05 — Recovery as a journey
The team PDF describes Irina's hand injury, increased pain, slowed/interrupted rehabilitation and goal of playing the violin again. It does not identify a therapist or companion. The target graph now contains the hand injury as the cause of pain and removes the unsupported therapist node/edge. Role 3 should not map the source `companion` to a therapist in this case. If the source companion edge remains in C05, it has no evidenced target counterpart in this context.

### C09 — Container and belonging
The target graph now uses `community` as the social interior and `community_member` as the contained/member role. `network` was removed because it created a mismatch between the mapped interior and the target endpoint of the joining relation. Suggested mappings for Role 3: `boundary → membership`, `interior → community`, `person → researcher`, `member → community_member`, `outsider → nonmember`. The existing draft mapping `member → researcher` should be replaced because the researcher is already the entrant/agent, not the contained member role.

### C14 — Balance and bias
The former `favor` node represented a favorable outcome, while the source node `heavy_side` represents the party on the heavier side. The target node is now `wealthy_party`, and the bias relation points to that party. Role 3 should map `heavy_side → wealthy_party`.

## Items intentionally left to Roles 3 and 4

- C11 already has target nodes and relations for `unequal_consideration` and `equal_consideration`. Role 3 needs to add the missing mappings `unequal_weights → unequal_consideration` and `equal_weights → equal_consideration`. These nodes already exist in C11 target graph and are endpoints of `C11_T03` and `C11_T04`; the current map omits both source condition nodes.
- C13's `mechanic` is not a valid counterpart for the source `gauge`. Do not map `gauge → mechanic`. The current `edge_tests.csv` incorrectly marks `C13_S03 → C13_T03` preserved even though a gauge (instrument) is not a mechanic (observer). Change it to omitted and leave `C13_T03` as a target-only relation unless a genuine target instrument is added with evidence.
- C07's `force overcomes resistance` is not automatically contradicted by a target relation saying that an objection resists a demand. Role 3 should distinguish a relation that is not represented from an explicit reversal. The source opposition edge `C07_S03` can map to `C07_T04`. The separate overcoming edge `C07_S04` is not shown in the target context and should be omitted, not marked conflicted merely because the target still contains opposition.
- C08's mechanical counterforce requirement does not determine whether the woman rejects the offer. Keep the corresponding target-side option as an extension/uncovered relation, not as a preserved source mapping.
- C12 has four omitted source relations and no tested correspondence. Role 4 must not count these omitted rows in the NC denominator. With zero tested correspondences, NC and H are undefined for C12. P, Cov and the node-only baseline can still be reported with their own denominators.

## Validation

`target_graph_audit.csv` checks each target graph's node/edge count against the Class 05 seminar range (5–8 nodes, 4–8 typed relations) and checks that every edge endpoint exists. It does not validate whether each mapping is conceptually correct; that remains a human review task.

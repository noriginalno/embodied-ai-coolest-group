# Role 1 handoff — source graphs and Exit Ticket

## Apply to the shared draft

This directory contains the Role 1 update, not the integrated draft or simulator. Copy the four `data/*source*.csv` files into the matching `data/` directory of the team's HA4 draft; copy `docs/exit_ticket.md` and this handoff into its `docs/`. Do not replace collaborators' case, target, mapping, simulator or result files.

The [optional builder patch](../role1-build_data.patch) has no context lines and is only for the original draft's `build_data.py`. Before applying it, check that `shasum -a 256 build_data.py` returns `7eea05b61d8eda3bf1c8492145ff375341c27a67c67b445d9f19d91bf5508564`. On that exact base, from the draft project root:

```sh
patch -p1 -F 0 < /path/to/role1-build_data.patch
python build_data.py --source-only
```

If the builder has changed, merge the relevant hunks manually or copy the generated CSVs without rebuilding. A bare `python build_data.py` still regenerates the other tables and can overwrite their reviews.

Role 1 checked all 14 HA4 source graphs (74 nodes, 58 edges) and the separate 8-node/8-edge seminar view. HA4 case IDs, node IDs, edge IDs, edge counts and selected source scope are unchanged. Some node meanings and six directed relation triples were clarified; the corresponding annotations still need review. The previous five tests pass; the builder and simulator reproduce the draft CSVs and result files. That verifies compatibility, not the correctness of the unchanged annotation decisions.

## Source decisions and lineage

| Source family | Reuse and corrections |
|---|---|
| PATH (`C01`–`C06`) | The base comes from `Два графа.pdf`, p. 1, and Class 05 slide 10. The PDF explicitly specializes HA2 `C01` (`точка`) as origin, `C07` (`путь`) as route and `C13` (`место`) as destination. The full base is represented in the `C02` variant (`origin`, `route`, `goal`); the compact extension retains `C07`. The turning-point motif uses direction, not a second decision node. `C02_S05` now says `hinders`, matching the team PDF; the roadblock in `C03` can actually `block`. |
| FORCE (`C07`, `C08`, `C13`) | The source is physical (push/displacement, contact pressure, tank pressure), not a copy of the social target. `C07_S02` now represents a pushed body changing position. `C08_S04` is the opposing force required to resist compression, not the social cost of refusal. `C13` distinguishes pressure, force and the gauge. |
| CONTAINER (`C09`) | Physical boundary and enclosure are anchored in HA2 `C03` (`граница`) and `C08` (`вместилище`). This is concept reuse, not reuse of an HA2 taxonomy edge. `C09_S03` is literal containment; `C09_S04` is a closed barrier keeping something out, not a claim about group membership. |
| CLEANLINESS (`C10`, `C12`) | Both cases use exactly the same physical set of nodes and edges (Class 05 slide 26). The contrast changes the context, target graph and mapping, not the source. A visible mark and material contamination are distinguished in the evidence; review possible overlap as a modelling limitation, not as a reason to tune only one case. |
| BALANCE (`C11`, `C14`) | The beam is idealized with equal moment arms. The tilt is toward the more heavily loaded side (`C14_S04`); the whole beam does not translate toward the load. Mechanical equilibrium does not establish fairness. |

Prior coursework: [HA2 nodes](https://github.com/noriginalno/embodied-ai-coolest-group/blob/main/HomeAssignment/HA2/nodes.csv) supply concepts, not the new typed event edges. [HA3 working annotations](https://github.com/noriginalno/embodied-ai-coolest-group/blob/a792f58af45a166acd2ceeabac2adce51985552b/HomeAssignment/HA3/role3_baseline/data/annotations_reference.csv) supply provisional schema links: `EXP_12` has the same span “cleared her name” → CLEANLINESS; `EXP_06` (PATH), `EXP_02` (FORCE), `EXP_09` (CONTAINER) and `EXP_11` (BALANCE) are related examples, not identical Class 05 contexts. Neither HA3 labels nor `C`/`S` count as evidence that an HA4 edge was preserved.

## Review before merging results

- **Cases/targets:** `C04` says the person *had to choose*, not that she selected option A (`C04_T04`). Either add licensed context or leave actual choice unconfirmed. In `C05`, the team PDF supports the rehabilitation endpoint and slowdown; the therapist-as-companion is an authored extension. Do not treat supporting rehabilitation as identical to travelling with the patient.
- **Mappings:** The old `preserved` rows `C09_S02`, `C11_S03`, `C11_S04`, `C14_S04` and `C13_S03` do not have aligned endpoints. In `C09`, the proposed map lands on `network` whereas `C09_T02` ends at `community`. `C11` lacks maps for the equal/unequal loading conditions, `C14` lacks a map for `heavy_side`, and `C13` lacks a gauge counterpart. Align the actual roles if the context supports it; otherwise record omission instead of counting preservation. Do not map the gauge to the mechanic just to make the endpoints line up.
- **Relation judgements affected by the source edit:** Recheck `C02_S05`, `C07_S02`, `C08_S04`, `C09_S03`, `C09_S04` and `C14_S04`. Also, `C07_S04` (“overcomes”) and `C07_T04` (“resists”) are not automatically a contradiction: opposition can occur even if it is overcome. `C08_S04` does not predict whether the woman rejects the offer. Keep the existing isolated draft nodes `C01:milestone`, `C04:destination` and `C14:level` out of relation evidence; review their role in node coverage before changing the declared scope.
- **Scoring/integration:** The draft counts all four omitted rows in `C12` as non-conflicting (`NC=4/4`) despite no tested pair. Agree on and implement the denominator of tested correspondences; if there are none, report `NC`/`H` as undefined and retain `P`, `Cov` and `B`. After mapping and denominator review, rerun the existing simulator, keep the initial counterexample for comparison, and report the three seminar contrasts in [Exit Ticket](exit_ticket.md).

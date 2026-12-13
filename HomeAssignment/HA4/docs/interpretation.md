# Results and interpretation

The run evaluated 14 cases and 58 selected source relations. It recorded 49 preserved correspondences and nine omissions. The 12 figurative cases have balanced scores from 0.8250 to 1.0000. Every case with tested correspondences has NC = 1.0000 because the reviewed annotations contain zero conflicts. The edge trace shows which relations contribute to these scores. [Case scores](../results/case_scores.csv) · [Edge trace](../results/edge_level_trace.csv)

## Comparison conditions

- **Coherent PATH → CAREER (C02).** All five relations align. For example, an obstacle hindering a route corresponds to a setback hindering career progress, and a route leading to a destination corresponds to a career path leading to promotion. P, Cov, NC, B and all three H profiles report 1.0000.
- **Deliberately poor CLEANLINESS → CAREER SALARY (C12).** Four low-confidence node associations give B = 4/6 = 0.6667. All four source edges are omitted. P and Cov are 0/4, and NC and all three H profiles are undefined because zero correspondence pairs were tested. The draft's balanced score of 0.3000 came from counting those omissions as non-conflicting tests.
- **Context shift (C08 and C13).** In C08, social expectations constrain an offer decision. In C13, fluid pressure acts on a tank wall. Each preserves three of four source edges, covers three of four target edges and yields balanced H = 0.8250. B is 5/5 for C08 and 4/5 for C13. The identical H scores show that structural fit alone cannot distinguish the figurative sentence from the literal control.

The [Exit Ticket](exit_ticket.md#seminar-comparison) gives the contexts, inferences, graph alignments and score components for all four rows.

## C13 and the draft score

The original draft gave C13 balanced H = 1.0000 by counting all four edges as preserved. It paired `C13_S03` (a gauge measures pressure) with `C13_T03` (a mechanic checks pressure) even though the gauge had no mapped counterpart. The review omits the source gauge edge and leaves the target mechanic edge uncovered. P and Cov therefore fall from 4/4 to 3/4. The revised simulator rejects the old pairing because the directed endpoints lack a node mapping. [Original run](https://github.com/noriginalno/embodied-ai-coolest-group/blob/a603d94e5d7a5f881bb0285dc489d6e18c109f4d/HomeAssignment/HA4/results/run_summary.txt) · [Reviewed edge decisions](../data/edge_tests.csv)

## Reading the scores

C04 and C05 each preserve three of four source edges. C04 supplies alternatives and leaves the selected branch unspecified. C05 supplies progress, a goal and a slowdown, with no companion evidenced. In C07 the target objection opposes a demand. The separate source relation about overcoming opposition is omitted because the target leaves that outcome unspecified.

C01 illustrates weight sensitivity. Its four selected source edges are preserved and cover four of the five target edges. The mentor relation remains uncovered. With P = 4/4, Cov = 4/5 and NC = 4/4, H is 0.9400 under balanced weights, 0.9700 under preservation-heavy weights and 0.8600 under coverage-heavy weights. Giving coverage more weight increases the effect of the uncovered target relation.

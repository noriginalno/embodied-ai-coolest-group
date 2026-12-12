# Limitations

1. The graphs and mappings are manually authored, compact examples. Results depend on the selected nodes, relations, context, mapping decisions, and declared scope.
2. The 14 cases form a small illustrative set, not a representative benchmark. The scores should not be described as general model accuracy.
3. Relation equivalence is judged manually. Different annotators could disagree about whether two predicates preserve the same role, direction, or polarity.
4. A high coherence score does not establish that an expression is metaphorical. The literal-pressure control demonstrates this directly.
5. The node-coverage baseline can reward superficial node matches because it ignores relation structure. It is included as a deliberately simple comparison, not as an equivalent measure to H.
6. Target-only extensions reduce target coverage but are not contradictions. Unmapped source details are omissions, not automatically conflicts.
7. A zero denominator must be reported as undefined. The current cases avoid zero denominators, while the implementation includes a safe-ratio function and a unit test for this edge case.
8. The team-provided target graph covers two contexts, career and recovery. The additional metaphor families and test contexts are included to reach the HA4 minimum and to cover the contrast conditions specified in Class 05.

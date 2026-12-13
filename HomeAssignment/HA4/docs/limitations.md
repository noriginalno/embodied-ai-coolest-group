# Limitations

1. The 12 core expressions were authored for an ML/software-engineering domain, but the corpus is small and not representative of metaphor use across the field.
2. Source and target graphs, mappings and edge judgements are manually authored first-pass annotations. Independent/team review is required; confidence values are not inter-annotator reliability estimates.
3. ImageSchemaNet lookups produced 13 HTTP 200 no-match responses and one HTTP 400 error. FrameNet lookups were verified on 2026-12-13 through the official mirror's static `luIndex.xml` (HTTP 200, application/xml; 13,686 LUs). All 14 cases have at least one exact LU lemma match; unmatched terms are recorded per case. These lexical matches do not validate the authored mappings.
4. H is sensitive to graph scope, node correspondences, selected edges and weights. Three weight profiles expose but do not solve this dependence.
5. NC excludes omissions and is undefined when there are no preserved or conflicted correspondences. This separates missing evidence from actual contradiction.
6. Structural coherence is not a metaphor classifier. The literal control can score highly; context and domain interpretation remain necessary.
7. The conflict example is a designed stress test. Its conflict label should be checked by an independent annotator. Mapping review is outstanding, so this dataset is a draft and is not ready to claim final verification.

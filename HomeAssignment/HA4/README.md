# HA4 — Metaphor-Coherence Simulator

The revised corpus contains 12 original ML/software-engineering domain expressions, one deliberately poor mapping and one literal control. Each case has a complete context, 5–8 node source and target graphs, 4–8 typed edges, explicit node mappings and one decision for each selected source edge.

## Run

```powershell
python run_simulator.py
python -B -m unittest discover -s tests -p "test_*.py" -v
python run_simulator.py --require-live-lookups
```

Python 3.10+ is required. The simulator and tests use the Python standard library. The JSON file `HA4_input_data.json` is the canonical data source. `data/*.csv` tables are exported from it; do not run the historical `build_data.py`, which overwrites reviewed CSV tables with draft content.

## Scores

- P = preserved selected source edges / selected source edges.
- Cov = unique in-scope target edges covered by preserved mapped relations / target edges in scope.
- NC = preserved correspondences / (preserved + conflicted correspondences); omissions are excluded.
- H = alpha × P + beta × Cov + gamma × NC; weights sum to 1.
- B = unique mapped target nodes / target nodes (relation-blind baseline).

Profiles: balanced 0.40/0.30/0.30; preservation-heavy 0.70/0.15/0.15; coverage-heavy 0.15/0.70/0.15. Zero denominators are undefined.

## External grounding

ImageSchemaNet has 13 HTTP 200 no-match results and one HTTP 400 error. FrameNet lookups were verified on 2026-12-13 through the official mirror's static `luIndex.xml` (HTTP 200, application/xml; 13,686 LUs). All 14 cases have at least one exact LU lemma match; unmatched terms are recorded per case. These lexical matches do not by themselves establish metaphoricity or validate mappings. No match is semantic evidence by itself. Do not mark external lookup as fully reviewed.

## Review status

The revised graph and node mappings are an authored first pass. Another team member must review the mappings, confidence values, context spans and edge decisions. They are not represented as teammate-validated in the data.

# Rule-based schema-assignment baseline

`rules.py` defines transparent ordered regex rules. `run_baseline.py` applies them to `expression_span` only and compares the predictions with `data/annotations_reference.csv`.

## Files

- `rules.py` — rule inventory and deterministic predictor.
- `run_baseline.py` — reproducible runner.
- `rule_inventory.csv` — exported rules with schema, pattern, priority, and rationale.
- `predictions.csv` — predicted primary/secondary schemas and evaluation flags.
- `error_analysis.csv` — per-expression audit, rationales, alternatives, provenance, and categorized discrepancies.

## Run

From the `role3_baseline` folder:

```bash
python baseline/run_baseline.py
```

Only Python's standard library is required. Dataset-level summary outputs are written to `results/`.

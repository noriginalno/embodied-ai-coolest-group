# HA3 Role 3 — Rule-based schema-assignment baseline

## Scope

This package implements a transparent lexical rule baseline and a row-by-row audit against the provisional annotation tables supplied in the conversation.

- Batch 1 source: the 11-row `schemas` table tentatively identified as Batch 1 by the team. Its provenance and assignment are still pending team confirmation.
- Batch 2 source: 10 rows `EXP_13`–`EXP_22` supplied with detailed annotations and source-page provenance.
- The current evaluated set therefore has 21 annotated expressions.
- The seminar's Batch 1 contains 12 expressions. The provided table omits `EXP_10`, “The policy created a barrier to entry.” The placeholder is recorded in `data/missing_annotation.csv` and deliberately excluded from metrics until the team supplies/approves an approved reference annotation.

This also means the dataset is not yet a final 20-expression HA3 subset. Do not silently drop one annotation or add an unapproved label just to reach 20.

## Method

`baseline/rules.py` defines ordered regex rules. Predictions use only `expression_span`; they do not use the target, reference annotations, rationales, confidence, or context span. Multiple matching labels are preserved. The first matched label under explicit rule priority is the predicted primary; subsequent distinct labels are candidate secondary predictions.

The baseline includes the seven Class 04 core labels (`CONTAINER`, `PATH`, `FORCE`, `BALANCE`, `UP-DOWN`, `LINK`, `PART-WHOLE`) and preserves outside-core labels found in the current reference annotations (`BURDEN`, `DISTANCE`, `CLEANLINESS`, `SUPPORT/FOUNDATION`) as explicit findings. They are not force-mapped to one of the seven core schemas.

The Batch 2 provenance explicitly says the annotation is AI-assisted; the proposed Batch 1 table is not yet confirmed as the team's final annotation. Thus this is a comparison with the current reference labels, not agreement with independently validated human ground truth. It is an in-sample descriptive baseline, not a held-out performance estimate. Its purpose is transparency and error inspection, not a claim of generalization.

## Outputs

- `baseline/predictions.csv` — model outputs and comparison flags for all 21 annotated expressions.
- `baseline/error_analysis.csv` — per-expression rule explanation, reference rationale, alternative interpretation, provenance, and categorized discrepancy.
- `baseline/rule_inventory.csv` — all regex cues, priorities, and rule rationales.
- `results/schema_metrics.csv` — per-schema multi-label precision, recall, and F1.
- `results/metrics.csv` and `results/metrics.json` — overall and per-batch summary metrics.
- `data/annotations_reference.csv` — normalized working copy of the supplied annotations.
- `data/missing_annotation.csv` — explicit record of the missing Batch 1 item.

## Reproduce

From this directory, using Python 3.10+ and the standard library only:

```bash
python baseline/run_baseline.py
python -m unittest discover -s tests -v
```

No third-party packages or internet access are required.

## Decisions requiring team confirmation

1. Confirm that the 11-row `schemas` table is indeed Batch 1.
2. Supply/approve the missing annotation for “The policy created a barrier to entry.”
3. Confirm the final 20-expression HA3 subset. The current 21-row metrics must not be presented as metrics for a final 20-row submission.
4. Review the four outside-core labels and preserve the course's distinction between the seven canonical schemas and outside-repertoire findings.

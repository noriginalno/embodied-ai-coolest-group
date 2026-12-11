"""Run the HA3 lexical rule baseline and produce prediction/error-audit tables."""
from __future__ import annotations

import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from rules import predict, classify_error  # noqa: E402

INPUT = ROOT / "data" / "annotations_reference.csv"
OUTPUT = ROOT / "results"
OUTPUT.mkdir(parents=True, exist_ok=True)


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, rows: list[dict[str, object]], fieldnames: list[str] | None = None) -> None:
    if fieldnames is None:
        fieldnames = list(rows[0]) if rows else []
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def normalize_reference(row: dict[str, str]) -> set[str]:
    values = {row["primary_schema"]}
    if row.get("secondary_schema", "") not in {"", "NA", "NONE"}:
        values.add(row["secondary_schema"])
    return values


def safe_div(a: int, b: int) -> float:
    return round(a / b, 4) if b else 0.0


annotations = read_csv(INPUT)
assert annotations, f"No annotation rows found in {INPUT}"
assert len({r['expression_id'] for r in annotations}) == len(annotations), "Duplicate expression_id"

prediction_rows: list[dict[str, object]] = []
audit_rows: list[dict[str, object]] = []
per_batch: dict[str, list[tuple[dict[str, str], dict[str, object]]]] = defaultdict(list)

for row in annotations:
    pred = predict(row["expression_span"])
    category, explanation = classify_error(row["primary_schema"], row.get("secondary_schema", ""), pred)
    reference_set = normalize_reference(row)
    pred_set = set(pred["predicted_schemas"])
    primary_match = pred["predicted_primary"] == row["primary_schema"]
    any_overlap = bool(reference_set & pred_set)
    exact_set = reference_set == pred_set
    common = {
        "expression_id": row["expression_id"],
        "batch": row["batch"],
        "sentence": row["sentence"],
        "expression_span": row["expression_span"],
        "reference_primary": row["primary_schema"],
        "reference_secondary": row.get("secondary_schema", ""),
        "reference_inventory": row["primary_inventory"],
        "predicted_primary": pred["predicted_primary"],
        "predicted_secondary": pred["predicted_secondary"],
        "predicted_schemas": "; ".join(pred_set_ordered for pred_set_ordered in pred["predicted_schemas"]),
        "matched_rules": "; ".join(pred["matched_rules"]),
        "matched_cues": "; ".join(pred["matched_cues"]),
        "primary_match": primary_match,
        "any_schema_overlap": any_overlap,
        "exact_schema_set_match": exact_set,
        "error_category": category,
        "error_analysis": explanation,
    }
    prediction_rows.append(common)
    audit_rows.append({**common, "rule_explanations": " || ".join(pred["rule_explanations"]),
                       "reference_primary_rationale": row["primary_rationale"],
                       "reference_secondary_rationale": row.get("secondary_rationale", ""),
                       "alternative_interpretation": row.get("alternative_interpretation", ""),
                       "provenance": row.get("provenance", "")})
    per_batch[row["batch"]].append((row, pred))

# Primary/secondary and multilabel metrics.
n = len(annotations)
primary_correct = sum(r["primary_match"] is True for r in prediction_rows)
any_overlap_count = sum(r["any_schema_overlap"] is True for r in prediction_rows)
exact_set_count = sum(r["exact_schema_set_match"] is True for r in prediction_rows)
outside_reference = sum(r["reference_inventory"] == "outside_core" for r in prediction_rows)
outside_pred_primary = sum(r["predicted_primary"] in {"BURDEN", "DISTANCE", "CLEANLINESS", "SUPPORT/FOUNDATION"} for r in prediction_rows)

schema_labels = sorted({s for row in annotations for s in normalize_reference(row)} |
                       {s for p in prediction_rows for s in p["predicted_schemas"].split("; ") if s})
schema_rows = []
for schema in schema_labels:
    tp = fp = fn = 0
    for ann, prediction in zip(annotations, prediction_rows):
        reference = normalize_reference(ann)
        predicted = set(prediction["predicted_schemas"].split("; ")) if prediction["predicted_schemas"] else set()
        tp += int(schema in reference and schema in predicted)
        fp += int(schema not in reference and schema in predicted)
        fn += int(schema in reference and schema not in predicted)
    precision = safe_div(tp, tp + fp)
    recall = safe_div(tp, tp + fn)
    f1 = safe_div(2 * precision * recall, precision + recall) if precision + recall else 0.0
    support = tp + fn
    schema_rows.append({"schema": schema, "tp": tp, "fp": fp, "fn": fn,
                        "precision": precision, "recall": recall, "f1": f1, "reference_support": support})

batch_metrics = {}
for batch, pairs in sorted(per_batch.items()):
    size = len(pairs)
    p_correct = sum(pred["predicted_primary"] == row["primary_schema"] for row, pred in pairs)
    overlap = sum(bool(normalize_reference(row) & set(pred["predicted_schemas"])) for row, pred in pairs)
    set_correct = sum(normalize_reference(row) == set(pred["predicted_schemas"]) for row, pred in pairs)
    batch_metrics[str(batch)] = {
        "n": size,
        "primary_exact_match": p_correct,
        "primary_agreement_rate": safe_div(p_correct, size),
        "any_schema_overlap": overlap,
        "any_schema_overlap_rate": safe_div(overlap, size),
        "exact_schema_set_match": set_correct,
        "exact_schema_set_agreement_rate": safe_div(set_correct, size),
    }

metrics = {
    "dataset": INPUT.name,
    "n_annotated_expressions": n,
    "batch_counts": {b: len(v) for b, v in sorted(per_batch.items())},
    "missing_batch1_annotation": {
        "expression_id": "EXP_10",
        "sentence": "The policy created a barrier to entry.",
        "included_in_metrics": False,
        "reason": "Absent from the supplied Batch 1 annotation table; do not score against an unapproved reference label."
    },
    "primary_exact_match": primary_correct,
    "primary_agreement_rate": safe_div(primary_correct, n),
    "any_schema_overlap": any_overlap_count,
    "any_schema_overlap_rate": safe_div(any_overlap_count, n),
    "exact_schema_set_match": exact_set_count,
    "exact_schema_set_agreement_rate": safe_div(exact_set_count, n),
    "outside_core_reference_primary_count": outside_reference,
    "outside_core_rule_primary_count": outside_pred_primary,
    "error_categories": dict(Counter(r["error_category"] for r in prediction_rows)),
    "per_batch": batch_metrics,
    "schema_level_micro": {
        "tp": sum(r["tp"] for r in schema_rows),
        "fp": sum(r["fp"] for r in schema_rows),
        "fn": sum(r["fn"] for r in schema_rows),
    },
    "interpretation": (
        "In-sample descriptive baseline over the 21 currently supplied annotations; not a held-out estimate. "
        "Rules use expression_span only and are intentionally transparent lexical heuristics."
    )
}

write_csv(HERE / "predictions.csv", prediction_rows)
write_csv(HERE / "error_analysis.csv", audit_rows)
write_csv(OUTPUT / "schema_metrics.csv", schema_rows)
write_csv(HERE / "rule_inventory.csv", [
    {"rule_id": r.rule_id, "schema": r.schema, "pattern": r.pattern, "priority": r.priority, "description": r.description}
    for r in __import__("rules").RULES
])
(OUTPUT / "metrics.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

# A simple line-oriented metrics table is convenient for spreadsheets.
metric_rows = [
    {"metric": "n_annotated_expressions", "value": n},
    {"metric": "primary_exact_match", "value": primary_correct},
    {"metric": "primary_agreement_rate", "value": safe_div(primary_correct, n)},
    {"metric": "any_schema_overlap", "value": any_overlap_count},
    {"metric": "any_schema_overlap_rate", "value": safe_div(any_overlap_count, n)},
    {"metric": "exact_schema_set_match", "value": exact_set_count},
    {"metric": "exact_schema_set_agreement_rate", "value": safe_div(exact_set_count, n)},
]
for batch, data in batch_metrics.items():
    for key, value in data.items():
        if key != "n":
            metric_rows.append({"metric": f"batch_{batch}_{key}", "value": value})
write_csv(OUTPUT / "metrics.csv", metric_rows)

print(json.dumps(metrics, ensure_ascii=False, indent=2))

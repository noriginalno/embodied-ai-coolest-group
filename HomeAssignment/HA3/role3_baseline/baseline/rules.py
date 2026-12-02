"""Transparent lexical rules for the HA3 image-schema baseline.

The baseline deliberately uses only visible expression-span cues. It does not
use the reference labels, target concept, rationale, or context span when predicting.
Rules are ordered by explicit priority; multiple matched labels are retained.
"""
from __future__ import annotations

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Rule:
    rule_id: str
    schema: str
    pattern: str
    priority: int
    description: str


RULES: tuple[Rule, ...] = (
    # Outside-core schemas are retained as explicit findings rather than forced
    # into the seven canonical labels.
    Rule("BURDEN_CARRY_GUILT", "BURDEN", r"\bcarrying\b.*\bguilt\b", 5,
         "A person carrying guilt is assigned the outside-core BURDEN pattern."),
    Rule("DISTANCE_SOCIAL", "DISTANCE", r"\bdistance\s+(?:himself|herself|themselves)\s+from\b", 5,
         "Increasing social remoteness is assigned the outside-core DISTANCE pattern."),
    Rule("CLEANLINESS_NAME", "CLEANLINESS", r"\bcleared\s+(?:her|his|their)\s+name\b", 5,
         "Clearing a person's name is assigned the outside-core CLEANLINESS pattern."),

    Rule("PATH_DEAD_END", "PATH", r"\bdead\s+end\b", 10,
         "A dead end is a route with no continuation."),
    Rule("PATH_ROUGH_PATCH", "PATH", r"\brough\s+patch\b", 10,
         "A rough patch is a difficult segment on an ongoing route."),
    Rule("PATH_MOVING_TOWARD", "PATH", r"\bmoving\s+toward\b", 10,
         "Moving toward a goal profiles directed progress along a path."),
    Rule("PATH_CYCLE", "PATH", r"\bcycle\b", 20,
         "A cycle is treated as a recurring route; this is a deliberately broad cue."),
    Rule("PATH_RISE_TO_POSITION", "PATH", r"\brose\s+to\s+(?:a|the)\s+position\b", 20,
         "A rise to a destination can also evoke a trajectory toward a goal."),
    Rule("PATH_THROUGH_RESISTANCE", "PATH", r"\bthrough\s+the\s+resistance\b", 20,
         "Through profiles traversal of an obstruction."),

    Rule("FORCE_PRESSURE", "FORCE", r"\bpressure\b", 10,
         "Pressure is treated as an externally acting load or force."),
    Rule("FORCE_WEIGHT", "FORCE", r"\bweight\b", 10,
         "Weight is treated as a load exerting force."),
    Rule("FORCE_PUSH_RESIST", "FORCE", r"\bpush(?:ed)?\b|\bresistance\b", 10,
         "A push meeting resistance is treated as force interaction."),
    Rule("FORCE_AGAINST_CHALLENGE", "FORCE", r"\bagainst\s+the\s+criticism\b", 20,
         "Acting against criticism is treated as resistance to an opposing force."),
    Rule("FORCE_COMPETING", "FORCE", r"\bcompeting\s+priorities\b", 20,
         "Competing demands may be construed as opposing forces."),

    Rule("CONTAINER_TRAPPED", "CONTAINER", r"\btrapped\s+in\b", 10,
         "Trapped in profiles confinement within a bounded region."),
    Rule("CONTAINER_TIGHT_SPOT", "CONTAINER", r"\bin\s+a\s+tight\s+spot\b", 10,
         "A tight spot profiles a constrained spatial region."),
    Rule("CONTAINER_CROSSED_LINE", "CONTAINER", r"\bcrossed\s+a\s+line\b", 10,
         "A normative line is treated as a boundary that can be crossed."),
    Rule("CONTAINER_OUT_OF_FAVOR", "CONTAINER", r"\bout\s+of\s+favor\b", 10,
         "Being out of favor is treated as being outside a bounded state or region."),
    Rule("CONTAINER_BARRIER", "CONTAINER", r"\bbarrier\s+to\s+entry\b", 10,
         "An entry barrier blocks passage across a boundary."),

    Rule("UPDOWN_ROSE", "UP-DOWN", r"\brose\b", 10,
         "Rose is a vertical upward-motion cue."),
    Rule("UPDOWN_FELL", "UP-DOWN", r"\bfell\b", 20,
         "Fell is a vertical downward-motion cue."),
    Rule("UPDOWN_UNDER_PRESSURE", "UP-DOWN", r"\bunder\s+(?:enormous\s+)?pressure\b", 20,
         "Under may weakly activate vertical orientation in the pressure construction."),

    Rule("BALANCE_EQUILIBRIUM", "BALANCE", r"\bbalance\b", 10,
         "Balance explicitly names an equilibrium pattern."),

    Rule("LINK_CONNECTION", "LINK", r"\bconnected\b", 10,
         "Connected explicitly names a relation joining entities."),
    Rule("LINK_SHARED_GOAL", "LINK", r"\bcommon\s+goal\b", 20,
         "A shared goal can connect group members around one objective."),
    Rule("LINK_CLOSED_RANKS", "LINK", r"\bclosed\s+ranks\b", 10,
         "Closing ranks profiles members becoming more tightly connected."),

    Rule("PART_WHOLE_FALLING_APART", "PART-WHOLE", r"\bfalling\s+apart\b", 10,
         "Falling apart profiles a whole disintegrating into parts."),

    Rule("SUPPORT_FOUNDATION", "SUPPORT/FOUNDATION", r"\bfoundation\b|\bsolid\s+ground\b|\bhold\s+up\b|\bcollapsed\b", 10,
         "Foundation, solid ground, holding up, and collapse invoke structural support."),
)


def predict(expression_span: str) -> dict[str, object]:
    """Return ordered matched schemas/rules using expression span only."""
    hits: list[tuple[int, int, Rule, str]] = []
    for rule in RULES:
        match = re.search(rule.pattern, expression_span, flags=re.IGNORECASE)
        if match:
            hits.append((rule.priority, match.start(), rule, match.group(0)))
    hits.sort(key=lambda hit: (hit[0], hit[1], hit[2].rule_id))

    ordered_schemas: list[str] = []
    by_schema: dict[str, list[str]] = {}
    for _, _, rule, cue in hits:
        if rule.schema not in ordered_schemas:
            ordered_schemas.append(rule.schema)
        by_schema.setdefault(rule.schema, []).append(f"{rule.rule_id}:{cue}")

    return {
        "predicted_primary": ordered_schemas[0] if ordered_schemas else "NONE",
        "predicted_secondary": ordered_schemas[1] if len(ordered_schemas) > 1 else "",
        "predicted_schemas": ordered_schemas,
        "matched_rules": [rule.rule_id for _, _, rule, _ in hits],
        "matched_cues": [f"{rule.schema}:{cue}" for _, _, rule, cue in hits],
        "rule_explanations": [rule.description for _, _, rule, _ in hits],
    }


def classify_error(reference_primary: str, reference_secondary: str, prediction: dict[str, object]) -> tuple[str, str]:
    """Describe prediction-vs-annotation outcome for each expression."""
    pred_primary = str(prediction["predicted_primary"])
    pred_schemas = set(prediction["predicted_schemas"])
    reference_schemas = {reference_primary}
    if reference_secondary and reference_secondary not in {"", "NA", "NONE"}:
        reference_schemas.add(reference_secondary)

    if pred_primary == "NONE":
        return "missed_expression", "No lexical rule fired; the relevant bodily pattern is implicit or absent from the baseline lexicon."
    if pred_primary != reference_primary and reference_primary in pred_schemas:
        return "primary_secondary_order_error", (
            f"The reference primary {reference_primary} was detected but ranked after {pred_primary}; the baseline does not resolve contextual salience."
        )
    if pred_primary != reference_primary and not (pred_schemas & reference_schemas):
        return "wrong_schema", f"Predicted {pred_primary}; neither reference label ({'; '.join(sorted(reference_schemas))}) was detected."
    if pred_primary != reference_primary:
        return "partial_overlap_wrong_primary", (
            f"Prediction overlaps the reference set ({'; '.join(sorted(pred_schemas & reference_schemas))}) but selects {pred_primary} instead of {reference_primary}."
        )
    if pred_schemas != reference_schemas:
        missing = sorted(reference_schemas - pred_schemas)
        extra = sorted(pred_schemas - reference_schemas)
        details = []
        if missing:
            details.append("missed " + ", ".join(missing))
        if extra:
            details.append("added " + ", ".join(extra))
        return "primary_match_set_mismatch", "Primary matches; " + " and ".join(details) + "."
    return "exact_match", "Predicted primary and all annotated schema labels match."

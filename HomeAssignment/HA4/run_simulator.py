"""Transparent metaphor-coherence simulator for the Class 05 HA4 task.

Uses only the Python standard library. Run from the project root:
    python run_simulator.py
"""
from __future__ import annotations
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
RESULTS = ROOT / "results"


def read_csv(name: str) -> list[dict[str, str]]:
    with (DATA / name).open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        raise ValueError(f"Refusing to write an empty result: {path.name}")
    fields = list(rows[0])
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def safe_ratio(numerator: int, denominator: int) -> float | None:
    """Return None for a zero denominator; never silently use 0 or 1."""
    return numerator / denominator if denominator else None


def fmt(value: float | None) -> str:
    return "undefined" if value is None else f"{value:.4f}"


def validate_inputs(cases, snodes, sedges, tnodes, tedges, mappings, tests):
    if len(cases) < 12:
        raise ValueError(f"HA4 requires at least 12 cases; found {len(cases)}")
    case_ids = {r['case_id'] for r in cases}
    if len(case_ids) != len(cases):
        raise ValueError("Case IDs must be unique")
    for name, rows in [('source_nodes', snodes), ('source_edges', sedges),
                       ('target_nodes', tnodes), ('target_edges', tedges),
                       ('mappings', mappings), ('edge_tests', tests)]:
        unknown = sorted({r['case_id'] for r in rows} - case_ids)
        if unknown:
            raise ValueError(f"{name} contains unknown case IDs: {unknown}")
    for case in cases:
        cid = case['case_id']
        sids = {r['node_id'] for r in snodes if r['case_id'] == cid}
        tids = {r['node_id'] for r in tnodes if r['case_id'] == cid}
        se = [r for r in sedges if r['case_id'] == cid]
        te = [r for r in tedges if r['case_id'] == cid]
        if not (5 <= len(sids) <= 8):
            raise ValueError(f"{cid}: source graph must have 5-8 nodes, got {len(sids)}")
        if not (5 <= len(tids) <= 8):
            raise ValueError(f"{cid}: target graph must have 5-8 nodes, got {len(tids)}")
        if not (4 <= len(se) <= 8):
            raise ValueError(f"{cid}: source graph must have 4-8 typed relations, got {len(se)}")
        if not (4 <= len(te) <= 8):
            raise ValueError(f"{cid}: target graph must have 4-8 typed relations, got {len(te)}")
        for side, edges, nodes in [('source', se, sids), ('target', te, tids)]:
            if len({edge['edge_id'] for edge in edges}) != len(edges):
                raise ValueError(f"{cid}: {side} edge IDs must be unique")
            for edge in edges:
                if edge['source_node'] not in nodes or edge['target_node'] not in nodes:
                    raise ValueError(f"{cid}: {side} edge {edge['edge_id']} references a missing node")
                if not edge['relation'].strip():
                    raise ValueError(f"{cid}: {side} edge {edge['edge_id']} has no relation type")
        mapping_rows = [m for m in mappings if m['case_id'] == cid]
        if not mapping_rows:
            raise ValueError(f"{cid}: at least one node mapping is required")
        for m in mapping_rows:
            if m['source_node'] not in sids or m['target_node'] not in tids:
                raise ValueError(f"{cid}: mapping references a missing node: {m}")
        test_rows = [t for t in tests if t['case_id'] == cid]
        mapped_pairs = {(m['source_node'], m['target_node']) for m in mapping_rows}
        selected_source = {e['edge_id']: e for e in se if e.get('scope', 'selected') == 'selected'}
        target_by_id = {e['edge_id']: e for e in te}
        tested_source = {t['source_edge_id'] for t in test_rows}
        if len(test_rows) != len(selected_source) or tested_source != selected_source.keys():
            raise ValueError(f"{cid}: every selected source edge must have exactly one relation test")
        for t in test_rows:
            if t['status'] not in {'preserved', 'omitted', 'conflicted'}:
                raise ValueError(f"{cid}: invalid edge-test status {t['status']}")
            target_id = t['target_edge_id']
            if target_id and target_id not in target_by_id:
                raise ValueError(f"{cid}: edge test references missing target edge {target_id}")
            if t['status'] != 'omitted' and not target_id:
                raise ValueError(f"{cid}: {t['status']} test {t['source_edge_id']} requires a target edge")
            if t['status'] == 'preserved':
                source_edge = selected_source[t['source_edge_id']]
                target_edge = target_by_id[target_id]
                if any((source_edge[end], target_edge[end]) not in mapped_pairs
                       for end in ('source_node', 'target_node')):
                    raise ValueError(
                        f"{cid}: preserved edge {t['source_edge_id']} does not align with "
                        f"the mapped endpoints of {target_id}"
                    )


def validate_profiles(rows: list[dict[str, str]]) -> dict[str, tuple[float, float, float]]:
    profiles = {}
    if not rows:
        raise ValueError("At least one weight profile is required")
    for row in rows:
        name = row['profile']
        if not name or name in profiles:
            raise ValueError(f"Weight profile names must be nonempty and unique: {name!r}")
        weights = (float(row['alpha']), float(row['beta']), float(row['gamma']))
        if not all(0 <= weight <= 1 for weight in weights) or abs(sum(weights) - 1) > 1e-9:
            raise ValueError(f"Weights in {name} must be in [0, 1] and sum to 1")
        profiles[name] = weights
    return profiles


def main():
    cases = read_csv('cases.csv')
    snodes = read_csv('source_nodes.csv')
    sedges = read_csv('source_edges.csv')
    tnodes = read_csv('target_nodes.csv')
    tedges = read_csv('target_edges.csv')
    mappings = read_csv('mappings.csv')
    tests = read_csv('edge_tests.csv')
    profiles = validate_profiles(read_csv('weight_profiles.csv'))
    validate_inputs(cases, snodes, sedges, tnodes, tedges, mappings, tests)
    weight_labels = {
        name: '/'.join(f"{weight:.2f}" if round(weight, 2) == weight else str(weight) for weight in weights)
        for name, weights in profiles.items()
    }

    case_results = []
    test_trace = []
    for c in cases:
        cid = c['case_id']
        s_edges = [
            r for r in sedges
            if r['case_id'] == cid and r.get('scope', 'selected') == 'selected'
        ]
        t_edge_ids = {
            r['edge_id'] for r in tedges
            if r['case_id'] == cid and r.get('scope', 'in_scope') == 'in_scope'
        }
        t_nodes = [r for r in tnodes if r['case_id'] == cid]
        maps = [r for r in mappings if r['case_id'] == cid]
        case_tests = [r for r in tests if r['case_id'] == cid]

        preserved = [t for t in case_tests if t['status'] == 'preserved']
        conflicts = [t for t in case_tests if t['status'] == 'conflicted']
        omitted = [t for t in case_tests if t['status'] == 'omitted']
        P = safe_ratio(len(preserved), len(s_edges))
        covered_target_ids = {t['target_edge_id'] for t in preserved} & t_edge_ids
        Cov = safe_ratio(len(covered_target_ids), len(t_edge_ids))
        tested_count = len(preserved) + len(conflicts)
        NC = safe_ratio(len(preserved), tested_count)
        mapped_target_nodes = {m['target_node'] for m in maps}
        B = safe_ratio(len(mapped_target_nodes), len(t_nodes))

        row = {
            'case_id': cid, 'case_name': c['case_name'], 'case_type': c['case_type'],
            'source_domain': c['source_domain'], 'target_domain': c['target_domain'],
            'expression': c['expression'], 'context': c['context'],
            'P_numerator_preserved_edges': len(preserved), 'P_denominator_selected_source_edges': len(s_edges), 'P': fmt(P),
            'Cov_numerator_covered_target_edges': len(covered_target_ids), 'Cov_denominator_target_edges_in_scope': len(t_edge_ids), 'Cov': fmt(Cov),
            'NC_numerator_nonconflicting_tests': len(preserved), 'NC_denominator_tested_correspondences': tested_count, 'NC': fmt(NC),
            'baseline_matched_target_nodes': len(mapped_target_nodes), 'baseline_target_nodes': len(t_nodes), 'B_node_coverage_baseline': fmt(B),
            'preserved_edges': len(preserved), 'omitted_edges': len(omitted), 'conflicting_edges': len(conflicts),
            'qualitative_note': c['qualitative_note']
        }
        for name, (alpha, beta, gamma) in profiles.items():
            h = None if P is None or Cov is None or NC is None else alpha * P + beta * Cov + gamma * NC
            row[f'H_{name}'] = fmt(h)
            row[f'weights_{name}'] = weight_labels[name]
        case_results.append(row)

        for t in case_tests:
            test_trace.append({**t, 'case_name':c['case_name'], 'expression':c['expression']})

    RESULTS.mkdir(parents=True, exist_ok=True)
    write_csv(RESULTS / 'case_scores.csv', case_results)
    write_csv(RESULTS / 'edge_level_trace.csv', test_trace)

    header = [
        f"Cases evaluated: {len(case_results)}",
        "Weights (alpha/beta/gamma): " + ", ".join(
            f"{name.replace('_', '-')} {weight_labels[name]}" for name in profiles
        ) + ".",
        "P = preserved selected source edges / selected source edges.",
        "Cov = target edges covered by preserved mapped relations / target edges in scope.",
        "NC = preserved correspondences / (preserved + conflicted correspondences).",
        "H = alpha * P + beta * Cov + gamma * NC.",
        "B = mapped target nodes / target nodes (relation-blind baseline).",
        "Zero denominators and coherence scores with undefined components are reported as undefined.",
    ]
    metric_keys = ['P', 'Cov', 'NC'] + [f'H_{name}' for name in profiles]
    lines = header + [""]
    for r in case_results:
        scores = ', '.join(f'{key}={r[key]}' for key in metric_keys)
        lines.append(f"{r['case_id']} {r['case_name']}: {scores}, B={r['B_node_coverage_baseline']}")
    (RESULTS / 'run_summary.txt').write_text('\n'.join(lines) + '\n', encoding='utf-8', newline='\n')
    print('\n'.join(header))
    print(f"Results written to {RESULTS}")


if __name__ == '__main__':
    main()

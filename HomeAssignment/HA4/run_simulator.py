"""Transparent metaphor-coherence simulator for the Class 05 HA4 task.

Uses only the Python standard library. Run from the project root:
    python run_simulator.py
"""
from __future__ import annotations
import csv
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
RESULTS = ROOT / "results"
RESULTS.mkdir(exist_ok=True)


def read_csv(name: str) -> list[dict[str, str]]:
    with (DATA / name).open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        raise ValueError(f"Refusing to write an empty result: {path.name}")
    fields = list(rows[0])
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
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
        for e in se:
            if e['source_node'] not in sids or e['target_node'] not in sids:
                raise ValueError(f"{cid}: source edge {e['edge_id']} references a missing node")
        for e in te:
            if e['source_node'] not in tids or e['target_node'] not in tids:
                raise ValueError(f"{cid}: target edge {e['edge_id']} references a missing node")
        mapping_rows = [m for m in mappings if m['case_id'] == cid]
        for m in mapping_rows:
            if m['source_node'] not in sids or m['target_node'] not in tids:
                raise ValueError(f"{cid}: mapping references a missing node: {m}")
        test_rows = [t for t in tests if t['case_id'] == cid]
        tested_source = {t['source_edge_id'] for t in test_rows}
        expected_source = {e['edge_id'] for e in se}
        if tested_source != expected_source:
            raise ValueError(f"{cid}: every selected source edge must have exactly one relation test")
        for t in test_rows:
            if t['status'] not in {'preserved', 'omitted', 'conflicted'}:
                raise ValueError(f"{cid}: invalid edge-test status {t['status']}")
            if t['target_edge_id'] and t['target_edge_id'] not in {e['edge_id'] for e in te}:
                raise ValueError(f"{cid}: edge test references missing target edge {t['target_edge_id']}")


def main():
    cases = read_csv('cases.csv')
    snodes = read_csv('source_nodes.csv')
    sedges = read_csv('source_edges.csv')
    tnodes = read_csv('target_nodes.csv')
    tedges = read_csv('target_edges.csv')
    mappings = read_csv('mappings.csv')
    tests = read_csv('edge_tests.csv')
    profiles = read_csv('weight_profiles.csv')
    validate_inputs(cases, snodes, sedges, tnodes, tedges, mappings, tests)

    case_results = []
    test_trace = []
    for c in cases:
        cid = c['case_id']
        s_edges = [r for r in sedges if r['case_id'] == cid]
        t_edges = [r for r in tedges if r['case_id'] == cid]
        t_nodes = [r for r in tnodes if r['case_id'] == cid]
        maps = [r for r in mappings if r['case_id'] == cid]
        case_tests = [r for r in tests if r['case_id'] == cid]

        preserved = [t for t in case_tests if t['status'] == 'preserved']
        conflicts = [t for t in case_tests if t['status'] == 'conflicted']
        omitted = [t for t in case_tests if t['status'] == 'omitted']
        P = safe_ratio(len(preserved), len(s_edges))
        covered_target_ids = {t['target_edge_id'] for t in preserved if t['target_edge_id']}
        Cov = safe_ratio(len(covered_target_ids), len(t_edges))
        NC = None if not case_tests else 1 - len(conflicts) / len(case_tests)
        mapped_target_nodes = {m['target_node'] for m in maps}
        B = safe_ratio(len(mapped_target_nodes), len(t_nodes))

        row = {
            'case_id': cid, 'case_name': c['case_name'], 'case_type': c['case_type'],
            'source_domain': c['source_domain'], 'target_domain': c['target_domain'],
            'expression': c['expression'], 'context': c['context'],
            'P_numerator_preserved_edges': len(preserved), 'P_denominator_selected_source_edges': len(s_edges), 'P': fmt(P),
            'Cov_numerator_covered_target_edges': len(covered_target_ids), 'Cov_denominator_target_edges_in_scope': len(t_edges), 'Cov': fmt(Cov),
            'NC_numerator_nonconflicting_tests': len(case_tests)-len(conflicts), 'NC_denominator_tested_correspondences': len(case_tests), 'NC': fmt(NC),
            'baseline_matched_target_nodes': len(mapped_target_nodes), 'baseline_target_nodes': len(t_nodes), 'B_node_coverage_baseline': fmt(B),
            'preserved_edges': len(preserved), 'omitted_edges': len(omitted), 'conflicting_edges': len(conflicts),
            'qualitative_note': c['qualitative_note']
        }
        for p in profiles:
            alpha, beta, gamma = float(p['alpha']), float(p['beta']), float(p['gamma'])
            if abs(alpha + beta + gamma - 1.0) > 1e-9:
                raise ValueError(f"Weights in {p['profile']} do not sum to 1")
            h = None if P is None or Cov is None or NC is None else alpha*P + beta*Cov + gamma*NC
            row[f"H_{p['profile']}"] = fmt(h)
            row[f"weights_{p['profile']}"] = f"{alpha:.2f}/{beta:.2f}/{gamma:.2f}"
        case_results.append(row)

        for t in case_tests:
            test_trace.append({**t, 'case_name':c['case_name'], 'expression':c['expression']})

    write_csv(RESULTS/'case_scores.csv', case_results)
    write_csv(RESULTS/'edge_level_trace.csv', test_trace)

    lines = [
        f"Cases evaluated: {len(case_results)}",
        "Weights: balanced 0.40/0.30/0.30; preservation-heavy 0.70/0.15/0.15; coverage-heavy 0.15/0.70/0.15.",
        "P = preserved selected source edges / selected source edges.",
        "Cov = target edges covered by preserved mapped relations / target edges in scope.",
        "NC = 1 - conflicting correspondence tests / all tested correspondences.",
        "B = mapped target nodes / target nodes (relation-blind baseline).",
        "Zero-denominator values are reported as undefined, not silently set to zero or one.",
        ""
    ]
    for r in case_results:
        lines.append(f"{r['case_id']} {r['case_name']}: P={r['P']}, Cov={r['Cov']}, NC={r['NC']}, B={r['B_node_coverage_baseline']}, H_balanced={r['H_balanced']}, H_preservation={r['H_preservation_heavy']}, H_coverage={r['H_coverage_heavy']}")
    (RESULTS/'run_summary.txt').write_text('\n'.join(lines)+'\n', encoding='utf-8')
    print('\n'.join(lines[:7]))
    print(f"Results written to {RESULTS}")


if __name__ == '__main__':
    main()

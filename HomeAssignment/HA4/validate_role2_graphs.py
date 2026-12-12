"""Validate the Role 2 target-graph overlay using only Python's standard library."""
from collections import Counter, defaultdict
from pathlib import Path
import csv

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"

def read(name):
    with (DATA / name).open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

cases = read("cases.csv")
nodes = read("target_nodes.csv")
edges = read("target_edges.csv")
case_ids = {row["case_id"] for row in cases}
node_counts = Counter(row["case_id"] for row in nodes)
edge_counts = Counter(row["case_id"] for row in edges)
node_ids = defaultdict(set)
for row in nodes:
    node_ids[row["case_id"]].add(row["node_id"])

errors = []
if len(cases) < 12:
    errors.append(f"Only {len(cases)} cases; at least 12 are required.")
if len(case_ids) != len(cases):
    errors.append("Duplicate case IDs in cases.csv.")
for cid in sorted(case_ids):
    n, e = node_counts[cid], edge_counts[cid]
    if not 5 <= n <= 8:
        errors.append(f"{cid}: target graph has {n} nodes (required 5–8).")
    if not 4 <= e <= 8:
        errors.append(f"{cid}: target graph has {e} edges (required 4–8).")
for row in edges:
    cid = row["case_id"]
    for key in ("source_node", "target_node"):
        if row[key] not in node_ids[cid]:
            errors.append(f"{cid}/{row['edge_id']}: missing {key} {row[key]!r}.")

# Content checks for the Role 2 corrections.
case04 = [r for r in edges if r["case_id"] == "C04"]
if any(r["source_node"] == "person" and r["relation"] == "chooses" for r in case04):
    errors.append("C04 still asserts an actual selected career option.")
case05_nodes = {r["node_id"] for r in nodes if r["case_id"] == "C05"}
if "therapist" in case05_nodes or "hand_injury" not in case05_nodes:
    errors.append("C05 target graph must remove therapist and include hand_injury.")
case09_nodes = {r["node_id"] for r in nodes if r["case_id"] == "C09"}
if "network" in case09_nodes or "community_member" not in case09_nodes:
    errors.append("C09 must use community/community_member, not network.")
case14_nodes = {r["node_id"] for r in nodes if r["case_id"] == "C14"}
if "favor" in case14_nodes or "wealthy_party" not in case14_nodes:
    errors.append("C14 must use wealthy_party, not favor.")
edge_status = {(r["case_id"], r["edge_id"]): r["coverage_status"] for r in edges}
for key in (("C04", "C04_T04"), ("C05", "C05_T04"), ("C13", "C13_T03")):
    if edge_status.get(key) != "extended_or_uncovered":
        errors.append(f"{key[0]}/{key[1]} should remain a target-side extension/uncovered relation.")

if errors:
    raise SystemExit("ROLE 2 VALIDATION FAILED\n- " + "\n- ".join(errors))
print(f"ROLE 2 TARGET GRAPHS VALID: {len(cases)} cases, {len(nodes)} nodes, {len(edges)} edges.")
print("All target graphs have 5–8 nodes and 4–8 typed edges, with no dangling endpoints.")
print("C04/C05/C09/C14 content checks passed.")

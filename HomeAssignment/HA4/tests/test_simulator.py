import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import run_simulator

class SimulatorTests(unittest.TestCase):
    def test_denominator_zero_is_undefined(self):
        self.assertIsNone(run_simulator.safe_ratio(0, 0))
        self.assertEqual(run_simulator.safe_ratio(3, 4), 0.75)

    def test_all_cases_and_graphs_validate(self):
        r = run_simulator
        r.validate_inputs(r.read_csv('cases.csv'), r.read_csv('source_nodes.csv'),
                          r.read_csv('source_edges.csv'), r.read_csv('target_nodes.csv'),
                          r.read_csv('target_edges.csv'), r.read_csv('mappings.csv'),
                          r.read_csv('edge_tests.csv'))

    def test_weight_profiles_sum_to_one(self):
        for p in run_simulator.read_csv('weight_profiles.csv'):
            self.assertAlmostEqual(float(p['alpha'])+float(p['beta'])+float(p['gamma']), 1.0)

    def test_exit_ticket_graph_has_no_dangling_nodes(self):
        nodes = {r['node_id'] for r in run_simulator.read_csv('exit_ticket_source_nodes.csv')}
        edges = run_simulator.read_csv('exit_ticket_source_edges.csv')
        self.assertTrue({'S05','S06','S07','S08'} <= nodes)
        for e in edges:
            self.assertIn(e['source_node'], nodes)
            self.assertIn(e['target_node'], nodes)

    def test_twelve_figurative_cases_plus_two_contrasts(self):
        cases = run_simulator.read_csv('cases.csv')
        figurative = [c for c in cases if c['case_type'] not in {'context_shift_literal_control', 'deliberately_poor'}]
        self.assertGreaterEqual(len(figurative), 12)
        self.assertEqual(len(cases), 14)

if __name__ == '__main__':
    unittest.main()

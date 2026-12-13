import csv
import io
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import run_simulator

class SimulatorTests(unittest.TestCase):
    def run_outputs(self):
        with TemporaryDirectory() as directory:
            results = Path(directory)
            with patch.object(run_simulator, 'RESULTS', results), redirect_stdout(io.StringIO()):
                run_simulator.main()
            with (results / 'case_scores.csv').open(encoding='utf-8-sig', newline='') as stream:
                scores = {row['case_id']: row for row in csv.DictReader(stream)}
            with (results / 'edge_level_trace.csv').open(encoding='utf-8-sig', newline='') as stream:
                trace = list(csv.DictReader(stream))
            return scores, trace, (results / 'run_summary.txt').read_text(encoding='utf-8')

    def graph_inputs(self):
        return [run_simulator.read_csv(name) for name in (
            'cases.csv', 'source_nodes.csv', 'source_edges.csv', 'target_nodes.csv',
            'target_edges.csv', 'mappings.csv',
        )]

    def test_denominator_zero_is_undefined(self):
        self.assertIsNone(run_simulator.safe_ratio(0, 0))
        self.assertEqual(run_simulator.safe_ratio(3, 4), 0.75)

    def test_all_cases_and_graphs_validate(self):
        r = run_simulator
        r.validate_inputs(*self.graph_inputs(), r.read_csv('edge_tests.csv'))

    def test_weight_profiles_sum_to_one(self):
        profiles = run_simulator.validate_profiles(run_simulator.read_csv('weight_profiles.csv'))
        self.assertEqual(set(profiles), {'balanced', 'preservation_heavy', 'coverage_heavy'})
        for weights in profiles.values():
            self.assertAlmostEqual(sum(weights), 1.0)

    def test_invalid_weight_profiles_are_rejected(self):
        profiles = run_simulator.read_csv('weight_profiles.csv')
        for invalid in (
            {'alpha': '-0.1', 'beta': '0.5', 'gamma': '0.6'},
            {'alpha': 'nan'},
            {'alpha': '0.5'},
            {'profile': 'coverage_heavy'},
        ):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                run_simulator.validate_profiles([{**profiles[0], **invalid}, *profiles[1:]])

    def test_duplicate_edge_test_is_rejected(self):
        tests = run_simulator.read_csv('edge_tests.csv')
        with self.assertRaisesRegex(ValueError, 'exactly one relation test'):
            run_simulator.validate_inputs(*self.graph_inputs(), [*tests, tests[0]])

    def test_preserved_edge_requires_aligned_target_endpoints(self):
        tests = run_simulator.read_csv('edge_tests.csv')
        test = next(row for row in tests if row['source_edge_id'] == 'C13_S03')
        test['status'] = 'preserved'
        inputs = self.graph_inputs()
        for target, reason in (('', 'requires a target edge'), ('C13_T03', 'mapped endpoints')):
            with self.subTest(target=target), self.assertRaisesRegex(ValueError, reason):
                test['target_edge_id'] = target
                run_simulator.validate_inputs(*inputs, tests)

    def test_run_scores_contrasts_and_writes_complete_trace(self):
        scores, trace, summary = self.run_outputs()
        self.assertEqual(len(scores), 14)
        self.assertEqual(len(trace), 58)
        self.assertEqual(len({row['source_edge_id'] for row in trace}), 58)
        metrics = ('P', 'Cov', 'NC', 'B_node_coverage_baseline', 'H_balanced',
                   'H_preservation_heavy', 'H_coverage_heavy')
        expected = {
            'C01': ('1.0000', '0.8000', '1.0000', '0.8000', '0.9400', '0.9700', '0.8600'),
            'C02': ('1.0000', '1.0000', '1.0000', '1.0000', '1.0000', '1.0000', '1.0000'),
            'C08': ('0.7500', '0.7500', '1.0000', '1.0000', '0.8250', '0.7875', '0.7875'),
            'C12': ('0.0000', '0.0000', 'undefined', '0.6667', 'undefined', 'undefined', 'undefined'),
            'C13': ('0.7500', '0.7500', '1.0000', '0.8000', '0.8250', '0.7875', '0.7875'),
        }
        for case, values in expected.items():
            with self.subTest(case=case):
                self.assertEqual(tuple(scores[case][metric] for metric in metrics), values)
        self.assertEqual(scores['C12']['NC_numerator_nonconflicting_tests'], '0')
        self.assertEqual(scores['C12']['NC_denominator_tested_correspondences'], '0')
        self.assertEqual(scores['C08']['NC_denominator_tested_correspondences'], '3')
        self.assertIn('C12 Deliberately poor mapping: P=0.0000, Cov=0.0000, NC=undefined', summary)

    def test_nc_counts_conflicts_and_excludes_omissions_with_candidate_targets(self):
        read_csv = run_simulator.read_csv
        tests = read_csv('edge_tests.csv')
        by_source = {row['source_edge_id']: row for row in tests}
        by_source['C08_S03']['status'] = 'conflicted'
        by_source['C08_S04']['target_edge_id'] = 'C08_T03'
        with patch.object(run_simulator, 'read_csv',
                          side_effect=lambda name: tests if name == 'edge_tests.csv' else read_csv(name)):
            scores, _, _ = self.run_outputs()
        score = scores['C08']
        self.assertEqual(score['NC_numerator_nonconflicting_tests'], '2')
        self.assertEqual(score['NC_denominator_tested_correspondences'], '3')
        self.assertEqual(score['NC'], '0.6667')
        self.assertEqual(score['H_balanced'], '0.5500')

    def test_scope_and_unique_target_coverage(self):
        read_csv = run_simulator.read_csv
        source_edges = read_csv('source_edges.csv')
        source_edges.append({
            **next(row for row in source_edges if row['edge_id'] == 'C02_S02'),
            'edge_id': 'C02_S06',
            'relation': 'advances_along',
        })
        next(row for row in source_edges if row['edge_id'] == 'C08_S04')['scope'] = 'unselected'
        target_edges = read_csv('target_edges.csv')
        next(row for row in target_edges if row['edge_id'] == 'C08_T01')['scope'] = 'out_of_scope'
        tests = [row for row in read_csv('edge_tests.csv') if row['source_edge_id'] != 'C08_S04']
        tests.append({
            **next(row for row in tests if row['source_edge_id'] == 'C02_S02'),
            'source_edge_id': 'C02_S06',
        })
        inputs = {'source_edges.csv': source_edges, 'target_edges.csv': target_edges, 'edge_tests.csv': tests}
        with patch.object(run_simulator, 'read_csv',
                          side_effect=lambda name: inputs[name] if name in inputs else read_csv(name)):
            scores, _, _ = self.run_outputs()
        self.assertEqual(scores['C02']['P_numerator_preserved_edges'], '6')
        self.assertEqual(scores['C02']['Cov_numerator_covered_target_edges'], '5')
        self.assertEqual(scores['C08']['P_denominator_selected_source_edges'], '3')
        self.assertEqual(scores['C08']['Cov_denominator_target_edges_in_scope'], '3')
        self.assertEqual(scores['C08']['Cov_numerator_covered_target_edges'], '2')

    def test_custom_weight_profile_is_used_in_outputs(self):
        read_csv = run_simulator.read_csv
        profiles = read_csv('weight_profiles.csv')
        profiles[0] = {'profile': 'custom', 'alpha': '0.225', 'beta': '0.475', 'gamma': '0.3'}
        with patch.object(run_simulator, 'read_csv',
                          side_effect=lambda name: profiles if name == 'weight_profiles.csv' else read_csv(name)):
            scores, _, summary = self.run_outputs()
        self.assertEqual(scores['C01']['weights_custom'], '0.225/0.475/0.30')
        self.assertEqual(scores['C01']['H_custom'], '0.9050')
        self.assertIn('custom 0.225/0.475/0.30', summary)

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

import unittest
import sys
import tempfile
import csv
import json
import urllib.error
from unittest.mock import patch
from pathlib import Path
ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
try:
    from HA4_simulator import load_data, validate, score_case, ratio, write_csv
    import HA4_simulator as simulator
except ImportError:
    from run_simulator import load_data, validate, score_case, ratio, write_csv
    import run_simulator as simulator

class HA4PackageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data=load_data()
        validate(cls.data)
    def test_fourteen_cases_including_controls(self):
        self.assertEqual(len(self.data['cases']),14)
        kinds=[c['case_type'] for c in self.data['cases']]
        self.assertEqual(kinds.count('custom_domain_figurative'),12)
        self.assertEqual(kinds.count('deliberately_poor'),1)
        self.assertEqual(kinds.count('literal_control'),1)
    def test_all_graphs_obey_size_and_provenance_rules(self):
        for c in self.data['cases']:
            for side in ('source_graph','target_graph'):
                g=c[side]
                self.assertTrue(5<=len(g['nodes'])<=8)
                self.assertTrue(4<=len(g['edges'])<=8)
                for e in g['edges']:
                    self.assertTrue(e['evidence']); self.assertTrue(e['provenance'])
    def test_every_source_edge_has_one_decision(self):
        for c in self.data['cases']:
            self.assertEqual(len(c['source_graph']['edges']),len(c['edge_decisions']))
            self.assertEqual({e['edge_id'] for e in c['source_graph']['edges']},{d['source_edge_id'] for d in c['edge_decisions']})
    def test_all_edge_decisions_carry_evidence_and_provenance(self):
        for case in self.data['cases']:
            for decision in case['edge_decisions']:
                self.assertTrue(decision['rationale'])
                self.assertTrue(decision['evidence'])
                self.assertTrue(decision['provenance'])
    def test_csv_export_uses_real_line_endings(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            path=Path(temp_dir)/'rows.csv'
            write_csv(path,[{'a':'one','b':'two'},{'a':'three','b':'four'}])
            with path.open(encoding='utf-8-sig',newline='') as f:
                rows=list(csv.DictReader(f))
            self.assertEqual(len(rows),2)
            self.assertEqual(rows[1]['a'],'three')
    def test_weight_profiles_sum_to_one(self):
        for p in self.data['weight_profiles']:
            self.assertAlmostEqual(p['alpha']+p['beta']+p['gamma'],1.0)
    def test_mappings_have_context_rationale_confidence_and_review_status(self):
        for case in self.data['cases']:
            for m in case['node_mappings']:
                self.assertTrue(m['rationale']); self.assertTrue(m['context_span']); self.assertTrue(m['source'])
                self.assertIn(m['confidence'],range(1,4))
                self.assertEqual(m['annotator'],'project_author')
    def test_custom_cases_are_not_seminar_examples(self):
        custom=[c for c in self.data['cases'] if c['case_type']=='custom_domain_figurative']
        self.assertEqual(len(custom),12)
        self.assertTrue(all('Original ML' in c['qualitative_note'] or 'Original NLP' in c['qualitative_note'] or 'Original ML-systems' in c['qualitative_note'] or 'Original ML operations' in c['qualitative_note'] for c in custom))
    def test_poor_mapping_is_zero_edges_and_undefined_nc(self):
        c=next(c for c in self.data['cases'] if c['case_type']=='deliberately_poor')
        s=score_case(c,self.data['weight_profiles'])
        self.assertEqual((s['P'],s['Cov'],s['NC']),('0.0000','0.0000','undefined'))
        self.assertEqual(s['H_balanced'],'undefined')
    def test_literal_control_can_score_high(self):
        c=next(c for c in self.data['cases'] if c['case_type']=='literal_control')
        s=score_case(c,self.data['weight_profiles'])
        self.assertEqual(s['H_balanced'],'1.0000')
        self.assertEqual(c['case_type'],'literal_control')
    def test_conflict_is_counted_but_omission_is_not(self):
        c=next(c for c in self.data['cases'] if c['case_id']=='C12')
        s=score_case(c,self.data['weight_profiles'])
        self.assertEqual(s['NC_denominator'],4)
        self.assertEqual(s['NC_numerator'],3)
        self.assertEqual(s['NC'],'0.7500')
    def test_exit_ticket_is_eight_nodes_eight_edges_without_dangling_endpoints(self):
        ex=self.data['exit_ticket']; self.assertEqual((len(ex['nodes']),len(ex['edges'])),(8,8))
        ids={n['node_id'] for n in ex['nodes']}
        for e in ex['edges']:
            self.assertIn(e['source_node'],ids); self.assertIn(e['target_node'],ids)
    def test_zero_denominator_is_undefined(self):
        self.assertIsNone(ratio(0,0))
    def test_framenet_successful_match_and_no_match(self):
        xml=b'<luIndex><lu ID="42" name="flow.v" POS="V" frame="Motion"/></luIndex>'
        records=simulator.parse_framenet_lu_index(xml,'application/xml')
        self.assertEqual(simulator.match_framenet_lus(records,['flow'])[0]['frame'],'Motion')
        self.assertEqual(simulator.match_framenet_lus(records,['unlisted']),[])
    def test_framenet_rejects_html_and_malformed_xml(self):
        with self.assertRaisesRegex(ValueError,'content type'):
            simulator.parse_framenet_lu_index(b'<html>shell</html>','text/html')
        with self.assertRaises(Exception):
            simulator.parse_framenet_lu_index(b'<!doctype html>','application/xml')
    def test_framenet_live_lookup_records_failure_without_fabricating_match(self):
        case={'case_id':'C00','resource_query_terms':['flow'],'source_graph':{'edges':[]},'edge_decisions':[],'target_graph':{'edges':[],'nodes':[]},'node_mappings':[]}
        data={'cases':[case],'resource_lookup':{}}
        isn=b'{"results":{"bindings":[]}}'
        def fake_get(url,timeout=30):
            if url==simulator.FN_LU_INDEX:
                raise urllib.error.URLError('simulated unavailable')
            return 200,'application/sparql-results+json',isn
        with tempfile.TemporaryDirectory() as temp_dir:
            temp=Path(temp_dir)
            with patch.object(simulator,'_http_get',side_effect=fake_get), patch.object(simulator,'HERE',temp), patch.object(simulator,'DATA_PATH',temp/'input.json'):
                (temp/'input.json').write_text(json.dumps(data),encoding='utf-8')
                rows=simulator.run_live_lookups(data)
        fn=next(r for r in rows if r['resource']=='FrameNet LU Index')
        self.assertEqual(fn['status'],'unavailable_or_error')
        self.assertEqual(fn['result_frame'],'')
        self.assertIn('simulated unavailable',fn['raw_result'])

if __name__=='__main__': unittest.main(verbosity=2)

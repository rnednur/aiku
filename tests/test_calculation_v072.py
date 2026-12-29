import json
import unittest
from copy import deepcopy
from pathlib import Path
from qos_contract_helpers import QosContract
from aiku.calculation import calculate_evidence
from aiku.core import PackError
from aiku.integration import compile_plan,_digest
from scripts.build_qos_session import load as load_session,snapshot
from scripts.build_qos_calculation import output_folder

class AccountingQosTests(QosContract,unittest.TestCase):
    release=72
    def test_accounting(self):
        self.check('pdb-exceedance','e1',[('pkt','pdb_exceedance_observation_unknown',[1]*10)])
        self.check('rate-denominator','e2',[('flow','rate_denominator_corroboration_independent_bytes',[0]*10)])
        self.assertEqual(self.measure('tail-statistic-mix','e1','mean_reconstructed_nearest_rank_p90'),10)
        self.check('tail-statistic-mix','e2',[('measurement','tail_statistic_mix_corroboration_independent_count',[0]*10)])
        self.assertEqual(self.measure('deadline-accounting','e2','mean_expected_violation_count'),4)
        self.check('deadline-accounting','e1',[('pkt','deadline_accounting_observation_unknown',[1]*10)])
    def test_coverage_union(self):
        folder=output_folder(72)
        d=json.loads((folder/'definition-pdb.json').read_text())
        targets={(x['unit_id'],x['evidence_id']) for x in d['targets']}
        self.assertEqual(targets,{('qos.lat.pdb-exceedance','e2'),('qos.lat.pdb-exceedance','e3')})
        self.assertFalse(targets & set(self.R.family['target_map']))
        coverage=json.loads((folder/'coverage-summary.json').read_text())
        q=next(x for x in coverage['domains'] if x['pack']=='qos-latency')
        self.assertEqual((q['implemented_routes'],q['required_routes'],q['complete_hypotheses']),(216,216,54))
        self.assertEqual(coverage['implemented_routes'],1711)

class HistoricalSessionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        f=output_folder(72)
        read=lambda n:json.loads((f/(n+'.json')).read_text())
        cls.definition=read('definition-pdb');cls.overlay=read('overlay-pdb');cls.requests={d:read('request-'+d.lower()+'-pdb') for d in ('DL','UL')}
        cls.expected=read('expected-session-summary');cls.stored=read('pdb-session');cls.packs,cls.routes,cls.catalog=load_session()
    def report(self,name,edits=None):
        d=self.expected[name]['direction'];req=self.requests[d]
        s=deepcopy(self.stored) if name=='positive' else snapshot(self.definition,compile_plan(self.overlay,req,self.packs,self.routes),name,d)
        self.assertEqual(_digest(s),self.expected[name]['digest'])
        if edits:edits(s)
        return calculate_evidence(self.definition,s,self.overlay,req,self.packs,self.routes,self.catalog)
    def test_replays_and_scope(self):
        for name,expected in self.expected.items():
            with self.subTest(scenario=name):
                r=self.report(name);self.assertEqual([t['state'] for t in r['traces']],expected['states'])
                self.assertFalse(any(x['all_required_supported'] for x in r['replay']['assessments']))
                self.assertFalse(r['collection_authorized']);self.assertFalse(r['execution_authorized'])
        self.assertEqual(self.report('positive')['traces'][0]['measurements']['per_bin'][0]['over_budget_delivered']['numerator'],10)
    def test_unknown_and_scope_integrity(self):
        def change(s,code,field,value):
            src=next(x for x in s['sources'] if x['source']['id']=='synthetic.'+code)
            src['records'][0]['values'][field]['value']=value
        for code,field,value in [('bearer_inventory','profile_id',[2]*10),('demand','sample_ids',[1]*10),('packet_timing','clock_error_ms',[25]*10)]:
            with self.subTest(field=field):
                self.assertEqual([t['state'] for t in self.report('positive',lambda s:change(s,code,field,value))['traces']],['unknown','unknown'])
        with self.assertRaises(PackError):
            self.report('positive',lambda s:s['sources'][0]['scope'].update(session_token='synthetic-another-session'))
        with self.assertRaises(PackError):
            self.report('positive',lambda s:s['sources'][0]['records'][0].update(phase='baseline'))
if __name__=='__main__':unittest.main()

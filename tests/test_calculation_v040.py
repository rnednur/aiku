"""Resource efficiency capacity route coverage and fail-closed comparisons."""
from copy import deepcopy
from fractions import Fraction
import json
from pathlib import Path
import unittest
from aiku.calculation import calculate_evidence,load_pilot_contracts
from aiku.calculation_v040 import TARGETS,CALCULATORS,FIELDS,SLUGS,NEW_SLUGS
from aiku.calculation_v039 import TARGETS as OLD_TARGETS
from aiku.core import PackError,validate_data
from aiku.integration import replay_results
ROOT=Path(__file__).resolve().parents[1];EX=ROOT/'examples';FIX=EX/'evidence-calculation-v040';OLD=EX/'evidence-calculation-v039'
def read(folder,name):return json.loads((folder/(name+'.json')).read_text())
class ResourceEfficiencyCapacityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.packs,cls.routes,cls.catalog=load_pilot_contracts(ROOT/'knowledge/packs/nr-capacity',EX/'evidence-bindings/nr-capacity-v024-catalog.yaml',EX/'capabilities/telecom-v0.10.yaml')
        cls.definition=read(FIX,'definition');cls.overlay=read(FIX,'overlay');cls.requests={d:read(FIX,'request-'+d.lower()) for d in ('DL','UL')}
        cls.expected=read(FIX,'expected-summary');cls.snapshots={s:read(FIX,s) for s in cls.expected};cls.reports={}
    def run_case(self,s,snapshot=None,request=None):
        return calculate_evidence(self.definition,self.snapshots[s] if snapshot is None else snapshot,self.overlay,
            self.requests[self.expected[s]['direction']] if request is None else request,self.packs,self.routes,self.catalog)
    def report(self,s):
        if s not in self.reports:self.reports[s]=self.run_case(s)
        return self.reports[s]
    def trace(self,r,s,e):return next(t for t in r['traces'] if (t['unit_id'],t['evidence_id'])==('nr.cap.'+s,e))
    def check(self,s,edits,e,state='unknown'):
        snap=deepcopy(self.snapshots[s])
        for code,field,val,*rest in edits:
            every=rest[0] if rest else False;phase=rest[1] if len(rest)>1 else 'current'
            rows=[r for src in snap['sources'] if src['source']['id'].endswith('.'+code) for r in src['records'] if r['phase']==phase]
            for row in rows if every else rows[:1]:
                if val is None:row['values'].pop(field)
                else:row['values'][field]['value']=val
        self.assertEqual(self.trace(self.run_case(s,snap),s,e)['state'],state)
    def measure(self,s,e,key):
        v=self.trace(self.report(s),s,e)['measurements']['per_bin'][0][key];return Fraction(v['numerator'],v['denominator'])
    def test_exact_targets_and_prior_pins(self):
        units=next(iter(self.packs.values())).units;req={(u,e['id']) for u,v in units.items() for e in v['evidence'] if e['required']}
        self.assertEqual((len(units),len(req),len(TARGETS),len(CALCULATORS),len(FIELDS)),(48,192,124,96,32))
        self.assertEqual(set(TARGETS),{(u,e) for u,e in req if u.split('.')[-1] in SLUGS})
        self.assertEqual({k:TARGETS[k] for k in OLD_TARGETS},OLD_TARGETS)
        old=read(OLD,'definition');new={(t['unit_id'],t['evidence_id']):t for t in self.definition['targets']}
        for t in old['targets']:self.assertEqual(t,new[t['unit_id'],t['evidence_id']])
        self.assertEqual(old['criteria']['values'],self.definition['criteria']['values'])
        r=calculate_evidence(old,read(OLD,'rach-contention'),read(OLD,'overlay'),read(OLD,'request-ul'),self.packs,self.routes,self.catalog)
        self.assertEqual({t['unit_id']+'/'+t['evidence_id']:t['state'] for t in r['traces']},read(OLD,'expected-summary')['rach-contention']['predicate_states'])
    def test_exact_scenarios_and_direction(self):
        for s,v in self.expected.items():
            with self.subTest(s=s):
                r=self.report(s);self.assertEqual(len(r['traces']),124)
                self.assertEqual({t['unit_id']+'/'+t['evidence_id']:t['state'] for t in r['traces']},v['predicate_states'])
                complete=[a['unit_id'] for a in r['replay']['assessments'] if a['all_required_supported']]
                self.assertEqual(complete,['nr.cap.'+s] if s in SLUGS else [])
                if v['direction']=='DL':
                    for e in ('e1','e2','e3'):self.assertEqual(self.trace(r,'ul-grant-wait',e)['state'],'unknown')
                self.assertEqual(r['replay'],replay_results(self.overlay,self.requests[v['direction']],r['evidence_results'],self.packs,self.routes))
                validate_data(r['evidence_results'],'evidence-results')
                self.assertFalse(r['collection_authorized']);self.assertFalse(r['execution_authorized'])
        self.assertGreater(self.expected['incomplete']['result_counts']['unknown'],0)
        with self.assertRaises(PackError):self.run_case('retransmission-tax',request=self.requests['DL'])
    def test_harq_resource_and_link_partition(self):
        self.assertEqual(self.measure('retransmission-tax','e2','repeat_resource_share'),Fraction(10,19))
        self.check('retransmission-tax',[('budget','retransmission_tax_corroboration_repeat',501)],'e2')
        self.check('retransmission-tax',[('rf','retransmission_tax_corroboration_bad',8),('rf','retransmission_tax_corroboration_other',2)],'e2')
        self.check('retransmission-tax',[('rate','retransmission_tax_observation_delivered',10000,True)],'e1','refuted')
    def test_rlc_workload_not_harq_only(self):
        self.assertEqual(self.measure('rlc-repeat-tax','e1','repeat_bytes_per_unique_delivered_byte'),Fraction(4,5))
        self.check('rlc-repeat-tax',[('rlc','rlc_repeat_tax_corroboration_repeat_resource',950)],'e2')
        self.check('rlc-repeat-tax',[('rlc','rlc_repeat_tax_observation_unresolved',1)],'e1')
        self.check('rlc-repeat-tax',[('pdcp','rlc_repeat_tax_discriminator_bad',5,True),('pdcp','rlc_repeat_tax_discriminator_other',5,True)],'e3','refuted')
    def test_rank_mcs_histograms_and_matched_strata(self):
        self.assertEqual(self.measure('rank-mix','e1','weighted_scheduled_mix'),2)
        self.check('rank-mix',[('sched','rank_mix_observation_hist',[0,999,0,0,0,0,0,0])],'e1')
        self.check('rank-mix',[('sched','rank_mix_corroboration_layer_weight',[1500,1000])],'e2')
        self.assertEqual(self.measure('mcs-mix','e1','weighted_scheduled_mix'),8)
        self.check('mcs-mix',[('sched','mcs_mix_corroboration_table','synthetic-other-mcs-table')],'e2')
        self.check('mcs-mix',[('hproc','mcs_mix_corroboration_delivered',[3000,2000])],'e2')
    def test_overhead_and_grid_accounting(self):
        self.assertEqual(self.measure('overhead-expansion','e2','overhead_share'),Fraction(1,2))
        self.check('overhead-expansion',[('ctrl','overhead_expansion_corroboration_reference',201)],'e2')
        self.check('overhead-expansion',[('measurement','overhead_expansion_discriminator_bad',5,True),('measurement','overhead_expansion_discriminator_other',5,True)],'e3','refuted')
        self.assertEqual(self.measure('usable-symbol-loss','e2','usable_resource_decline'),Fraction(4,9))
        self.check('usable-symbol-loss',[('conf','usable_symbol_loss_corroboration_usable',501)],'e2')
    def test_edge_cost_and_allocation_distribution(self):
        self.assertEqual(self.measure('edge-load-cost','e1','resource_payload_excess'),Fraction(1,2))
        self.check('edge-load-cost',[('rf','edge_load_cost_observation_allocated',[700,300])],'e1')
        self.check('edge-load-cost',[('cap','edge_load_cost_corroboration_id','synthetic-other-cohort')],'e2')
        self.assertEqual(self.measure('allocation-disparity','e2','allocation_disparity'),Fraction(3,4))
        self.check('allocation-disparity',[('demand','allocation_disparity_corroboration_closing',[7999,2000])],'e2')
        self.check('allocation-disparity',[('sched','allocation_disparity_corroboration_a_samples',[20]*9)],'e2')
    def test_ca_stage_and_secondary_headroom(self):
        self.assertEqual(self.measure('carrier-aggregation-unused','e2','inactive_share'),Fraction(7,10))
        self.assertEqual(self.measure('carrier-aggregation-unused','e1','secondary_payload_share'),Fraction(1,20))
        self.check('carrier-aggregation-unused',[('paths','carrier_aggregation_unused_corroboration_unresolved',1)],'e2')
        self.check('carrier-aggregation-unused',[('budget','carrier_aggregation_unused_observation_allocated',950,True)],'e1','refuted')
    def test_symptom_and_lineage_independence(self):
        self.check('rank-mix',[('service','resource_efficiency_anomaly_unresolved',1)],'symptom')
        self.check('rank-mix',[('service','resource_efficiency_anomaly_allocated',701)],'symptom')
        self.check('rank-mix',[('sched','rank_mix_corroboration_lineage','synthetic-other-lineage')],'e2')
        self.check('rank-mix',[('sched','rank_mix_observation_complete',False)],'e1')

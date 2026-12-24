"""Control/access capacity route coverage and fail-closed comparisons."""
from copy import deepcopy
from fractions import Fraction
import json
from pathlib import Path
import unittest
from aiku.calculation import calculate_evidence,load_pilot_contracts
from aiku.calculation_v039 import TARGETS,CALCULATORS,FIELDS,SLUGS,NEW_SLUGS
from aiku.calculation_v038 import TARGETS as OLD_TARGETS
from aiku.core import PackError,validate_data
from aiku.integration import replay_results
ROOT=Path(__file__).resolve().parents[1];EX=ROOT/'examples';FIX=EX/'evidence-calculation-v039';OLD=EX/'evidence-calculation-v038'
def read(folder,name):return json.loads((folder/(name+'.json')).read_text())
class ControlAccessCapacityTests(unittest.TestCase):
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
        self.assertEqual((len(units),len(req),len(TARGETS),len(CALCULATORS),len(FIELDS)),(48,192,88,68,29))
        self.assertEqual(set(TARGETS),{(u,e) for u,e in req if u.split('.')[-1] in SLUGS})
        self.assertEqual({k:TARGETS[k] for k in OLD_TARGETS},OLD_TARGETS)
        old=read(OLD,'definition');new={(t['unit_id'],t['evidence_id']):t for t in self.definition['targets']}
        for t in old['targets']:self.assertEqual(t,new[t['unit_id'],t['evidence_id']])
        self.assertEqual(old['criteria']['values'],self.definition['criteria']['values'])
        r=calculate_evidence(old,read(OLD,'ul-demand-saturation'),read(OLD,'overlay'),read(OLD,'request-ul'),self.packs,self.routes,self.catalog)
        self.assertEqual({t['unit_id']+'/'+t['evidence_id']:t['state'] for t in r['traces']},read(OLD,'expected-summary')['ul-demand-saturation']['predicate_states'])
    def test_exact_scenarios_and_direction(self):
        for s,v in self.expected.items():
            with self.subTest(s=s):
                r=self.report(s);self.assertEqual(len(r['traces']),88)
                self.assertEqual({t['unit_id']+'/'+t['evidence_id']:t['state'] for t in r['traces']},v['predicate_states'])
                complete=[a['unit_id'] for a in r['replay']['assessments'] if a['all_required_supported']]
                self.assertEqual(complete,['nr.cap.'+s] if s in SLUGS else [])
                if v['direction']=='DL':
                    for e in ('e1','e2','e3'):self.assertEqual(self.trace(r,'ul-grant-wait',e)['state'],'unknown')
                self.assertEqual(r['replay'],replay_results(self.overlay,self.requests[v['direction']],r['evidence_results'],self.packs,self.routes))
                validate_data(r['evidence_results'],'evidence-results')
                self.assertFalse(r['collection_authorized']);self.assertFalse(r['execution_authorized'])
        self.assertGreater(self.expected['incomplete']['result_counts']['unknown'],0)
        with self.assertRaises(PackError):self.run_case('ul-grant-wait',request=self.requests['DL'])
    def test_control_anomaly_and_headroom(self):
        self.assertEqual(self.measure('control-capacity','e1','traffic_headroom'),Fraction(1,2))
        self.check('control-capacity',[('service','control_access_anomaly_unresolved',1)],'symptom')
        self.check('control-capacity',[('budget','control_capacity_corroboration_used',39)],'e2')
        self.check('control-capacity',[('budget','control_capacity_observation_allocated',950,True)],'e1','refuted')
    def test_aggregation_cost_and_histogram(self):
        self.assertEqual(self.measure('aggregation-level-pressure','e2','cce_per_dci'),4)
        self.check('aggregation-level-pressure',[('ctrl','aggregation_level_pressure_corroboration_hist',[10,0,0,0,0])],'e2')
        self.check('aggregation-level-pressure',[('conf','aggregation_level_pressure_discriminator_occasions',9)],'e3')
    def test_candidate_failure_not_global_cce_exhaustion(self):
        self.assertEqual(self.measure('searchspace-constraint','e2','candidate_block_share'),Fraction(4,5))
        self.check('searchspace-constraint',[('ctrl','searchspace_constraint_corroboration_candidates',[1]*10)],'e2')
        self.check('searchspace-constraint',[('ctrl','searchspace_constraint_corroboration_id','synthetic-other-searchspace')],'e2')
    def test_rach_stages_and_opportunity(self):
        self.assertEqual(self.measure('rach-contention','e2','contention_failure_share'),Fraction(7,10))
        self.check('rach-contention',[('rach','rach_contention_corroboration_unresolved',1)],'e2')
        self.check('rach-opportunity-pressure',[('conf','rach_opportunity_pressure_corroboration_configured',9)],'e2')
        self.assertEqual(self.measure('rach-response-pressure','e1','wait_increase'),50)
        self.check('rach-response-pressure',[('rach','rach_response_pressure_observation_wait',[60]*9)],'e1')
    def test_admission_and_context_explicit_failure(self):
        self.check('admission-pressure',[('proc','admission_pressure_corroboration_bad',7)],'e2')
        self.check('admission-pressure',[('budget','admission_pressure_observation_used',50,True)],'e1','refuted')
        self.assertEqual(self.measure('context-pressure','e1','resource_utilization'),Fraction(1,2))
        self.check('context-pressure',[('access','context_pressure_observation_unresolved',1)],'e1')
        self.check('context-pressure',[('transport','context_pressure_discriminator_bad',5,True),('transport','context_pressure_discriminator_other',5,True)],'e3','refuted')
    def test_control_link_quality_and_timing(self):
        self.check('control-link-impairment',[('rf','control_link_impairment_corroboration_weak',2)],'e2')
        self.check('control-link-impairment',[('sync','control_link_impairment_discriminator_uncertainty',6,True)],'e3','refuted')
    def test_ul_grant_wait_timing_conservation(self):
        self.assertEqual(self.measure('ul-grant-wait','e2','request_to_assignment_excess'),45)
        self.check('ul-grant-wait',[('sched','ul_grant_wait_corroboration_end',[59]*10)],'e2')
        self.check('ul-grant-wait',[('ctrl','ul_grant_wait_corroboration_pre',[40]*10)],'e2')

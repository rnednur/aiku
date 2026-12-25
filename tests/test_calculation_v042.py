"""Complete capacity route coverage and fail-closed comparisons."""
from copy import deepcopy
from fractions import Fraction
import json
from pathlib import Path
import unittest
from aiku.calculation import calculate_evidence,load_pilot_contracts
from aiku.calculation_v042 import TARGETS,CALCULATORS,FIELDS,SLUGS,NEW_SLUGS
from aiku.calculation_v041 import TARGETS as OLD_TARGETS
from aiku.core import PackError,validate_data
from aiku.integration import replay_results,compile_plan,_key
ROOT=Path(__file__).resolve().parents[1];EX=ROOT/'examples';FIX=EX/'evidence-calculation-v042';OLD=EX/'evidence-calculation-v041'
def read(folder,name):return json.loads((folder/(name+'.json')).read_text())
class CompleteCapacityTests(unittest.TestCase):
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
        # Replay only the selected exact route, keeping required sources and full definition pins.
        req=deepcopy(self.requests[self.expected[s]['direction']]);req['requests']=[x for x in req['requests'] if x['unit_id']=='nr.cap.'+s and x['evidence_id']==e]
        plan=compile_plan(self.overlay,req,self.packs,self.routes);needed={_key(x) for x in plan['requests'][0]['route']['source_contracts']}
        snap['sources']=[x for x in snap['sources'] if _key(x['source']) in needed];snap['plan_digest']=plan['plan_digest']
        self.assertEqual(self.trace(self.run_case(s,snap,req),s,e)['state'],state)
    def measure(self,s,e,key):
        v=self.trace(self.report(s),s,e)['measurements']['per_bin'][0][key];return Fraction(v['numerator'],v['denominator'])
    def test_exact_targets_and_prior_pins(self):
        units=next(iter(self.packs.values())).units;req={(u,e['id']) for u,v in units.items() for e in v['evidence'] if e['required']}
        self.assertEqual((len(units),len(req),len(TARGETS),len(CALCULATORS),len(FIELDS)),(48,192,192,147,34))
        self.assertEqual(set(TARGETS),req)
        self.assertEqual(set(SLUGS),{u.split('.')[-1] for u in units})
        self.assertEqual({k:TARGETS[k] for k in OLD_TARGETS},OLD_TARGETS)
        old=read(OLD,'definition');new={(t['unit_id'],t['evidence_id']):t for t in self.definition['targets']}
        for t in old['targets']:self.assertEqual(t,new[t['unit_id'],t['evidence_id']])
        self.assertEqual(old['criteria']['values'],self.definition['criteria']['values'])
        r=calculate_evidence(old,read(OLD,'transport-feed'),read(OLD,'overlay'),read(OLD,'request-ul'),self.packs,self.routes,self.catalog)
        self.assertEqual({t['unit_id']+'/'+t['evidence_id']:t['state'] for t in r['traces']},read(OLD,'expected-summary')['transport-feed']['predicate_states'])
    def test_exact_scenarios_and_direction(self):
        for s,v in self.expected.items():
            with self.subTest(s=s):
                r=self.report(s);self.assertEqual(len(r['traces']),192)
                self.assertEqual({t['unit_id']+'/'+t['evidence_id']:t['state'] for t in r['traces']},v['predicate_states'])
                complete=[a['unit_id'] for a in r['replay']['assessments'] if a['all_required_supported']]
                self.assertEqual(complete,['nr.cap.'+s] if s in SLUGS else [])
                if v['direction']=='DL':
                    for e in ('e1','e2','e3'):self.assertEqual(self.trace(r,'ul-grant-wait',e)['state'],'unknown')
                else:
                    for e in ('e1','e2','e3'):self.assertEqual(self.trace(r,'dl-buffer-starvation',e)['state'],'unknown')
                self.assertEqual(r['replay'],replay_results(self.overlay,self.requests[v['direction']],r['evidence_results'],self.packs,self.routes))
                validate_data(r['evidence_results'],'evidence-results')
                self.assertFalse(r['collection_authorized']);self.assertFalse(r['execution_authorized'])
        self.assertGreater(self.expected['incomplete']['result_counts']['unknown'],0)
        with self.assertRaises(PackError):self.run_case('transport-feed',request=self.requests['DL'])
    def test_three_complete_packs(self):
        from aiku.calculation_v032 import TARGETS as DL,CALCULATORS as DLC
        from aiku.calculation_v037 import TARGETS as UL,CALCULATORS as ULC
        for direction,targets,calcs,n,unit_count,calc_count in [('dl',DL,DLC,140,34,74),('ul',UL,ULC,203,48,105)]:
            pack,routes,catalog=load_pilot_contracts(ROOT/('knowledge/packs/nr-'+direction+'-throughput'),EX/('evidence-bindings/nr-'+direction+'-throughput-v023-catalog.yaml'),EX/'capabilities/telecom-v0.9.yaml')
            units=next(iter(pack.values())).units
            required={(uid,e['id']) for uid,u in units.items() for e in u['evidence'] if e['required']}
            self.assertEqual((len(required),len(units),len(calcs)),(n,unit_count,calc_count))
            self.assertEqual(set(targets),required)
        self.assertEqual((len(DL)+len(UL)+len(TARGETS),len(DLC)+len(ULC)+len(CALCULATORS)),(535,326))
    def test_cohort_mix_weighted_decomposition(self):
        self.assertEqual(self.measure('cohort-mix','e2','within_mix_residual'),0)
        self.assertEqual(self.measure('cohort-mix','e2','resource_mix_shift'),Fraction(3,5))
        self.check('cohort-mix',[('rate','cohort_mix_corroboration_delivered',[1000,1600])],'e2')
        self.check('cohort-mix',[('rf','cohort_mix_observation_exposure',[600,400])],'e1')
        self.check('cohort-mix',[('measurement','cohort_mix_discriminator_bad',5,True),('measurement','cohort_mix_discriminator_other',5,True)],'e3','refuted')
    def test_directional_bounds_and_transferability(self):
        self.assertEqual(self.measure('direction-mismatch','e1','opposite_headroom'),Fraction(3,5))
        self.assertEqual(self.measure('direction-mismatch','e2','primary_shortfall'),Fraction(3,5))
        self.check('direction-mismatch',[('budget','direction_mismatch_observation_primary_dl',True)],'e1')
        self.check('direction-mismatch',[('conf','direction_mismatch_discriminator_transferable',601)],'e3')
        self.check('direction-mismatch',[('conf','direction_mismatch_discriminator_transferable',100,True)],'e3','refuted')
    def test_efficiency_residual_reference_and_ledger(self):
        self.assertEqual(self.measure('efficiency-residual','e2','relative_residual'),Fraction(-1,2))
        self.check('efficiency-residual',[('sched','efficiency_residual_corroboration_repeat',[49,50])],'e2')
        self.check('efficiency-residual',[('model','efficiency_residual_observation_expected',80)],'e1')
        self.check('efficiency-residual',[('sched','efficiency_residual_corroboration_reference',[90,80])],'e2')
    def test_spillover_directed_transition_not_correlation(self):
        self.assertEqual(self.measure('spillover','e2','migration_share_of_increase'),1)
        self.check('spillover',[('flow','spillover_corroboration_released',5999)],'e2')
        self.check('spillover',[('demand','spillover_discriminator_bad',5,True),('demand','spillover_discriminator_other',5,True)],'e3','refuted')
    def test_denominator_change_reconstructs_reported_and_normalized(self):
        self.assertEqual(self.measure('denominator-change','e2','reported_utilization_increase'),Fraction(3,10))
        self.assertEqual(self.measure('denominator-change','e2','normalized_utilization_increase'),0)
        self.check('denominator-change',[('measurement','denominator_change_corroboration_reported',.81)],'e2')
        self.check('denominator-change',[('availability','denominator_change_discriminator_available',625,True),('conf','denominator_change_discriminator_available',625,True)],'e3','refuted')
    def test_fine_grain_alias_resource_time_coverage(self):
        self.assertEqual(self.measure('aggregation-alias','e2','weighted_utilization'),Fraction(1,2))
        self.assertEqual(self.measure('aggregation-alias','e2','high_utilization_resource_share'),Fraction(2,5))
        self.check('aggregation-alias',[('measurement','aggregation_alias_corroboration_total_allocated',499)],'e2')
        self.check('aggregation-alias',[('measurement','aggregation_alias_observation_reported',.95,True)],'e1','refuted')
    def test_headroom_not_nominal_idle(self):
        self.assertEqual(self.measure('headroom-residual','e1','relative_margin_residual'),Fraction(-1,2))
        self.assertEqual(self.measure('headroom-residual','e2','reconciled_margin'),2500)
        self.check('headroom-residual',[('budget','headroom_residual_corroboration_eligible_spare',501)],'e2')
        self.check('headroom-residual',[('rate','headroom_residual_corroboration_marginal_efficiency',81)],'e2')
        self.check('headroom-residual',[('model','headroom_residual_discriminator_bad',5,True),('model','headroom_residual_discriminator_other',5,True)],'e3','refuted')
    def test_regression_requires_recorded_change_and_matched_control(self):
        self.assertEqual(self.measure('capacity-regression','e2','observed_margin_decline'),Fraction(3,5))
        self.check('capacity-regression',[('conf','capacity_regression_observation_post_change',False)],'e1')
        self.check('capacity-regression',[('rate','capacity_regression_corroboration_control_delivered',2500,True)],'e2','refuted')
        self.check('capacity-regression',[('availability','capacity_regression_discriminator_bad',5,True),('availability','capacity_regression_discriminator_other',5,True)],'e3','refuted')

"""Service and accessibility capacity route coverage and fail-closed comparisons."""
from copy import deepcopy
from fractions import Fraction
import json
from pathlib import Path
import unittest
from aiku.calculation import calculate_evidence,load_pilot_contracts
from aiku.calculation_v041 import TARGETS,CALCULATORS,FIELDS,SLUGS,NEW_SLUGS
from aiku.calculation_v040 import TARGETS as OLD_TARGETS
from aiku.core import PackError,validate_data
from aiku.integration import replay_results,compile_plan,_key
ROOT=Path(__file__).resolve().parents[1];EX=ROOT/'examples';FIX=EX/'evidence-calculation-v041';OLD=EX/'evidence-calculation-v040'
def read(folder,name):return json.loads((folder/(name+'.json')).read_text())
class ServiceAccessibilityCapacityTests(unittest.TestCase):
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
        self.assertEqual((len(units),len(req),len(TARGETS),len(CALCULATORS),len(FIELDS)),(48,192,160,123,33))
        self.assertEqual(set(TARGETS),{(u,e) for u,e in req if u.split('.')[-1] in SLUGS})
        self.assertEqual({k:TARGETS[k] for k in OLD_TARGETS},OLD_TARGETS)
        old=read(OLD,'definition');new={(t['unit_id'],t['evidence_id']):t for t in self.definition['targets']}
        for t in old['targets']:self.assertEqual(t,new[t['unit_id'],t['evidence_id']])
        self.assertEqual(old['criteria']['values'],self.definition['criteria']['values'])
        r=calculate_evidence(old,read(OLD,'retransmission-tax'),read(OLD,'overlay'),read(OLD,'request-ul'),self.packs,self.routes,self.catalog)
        self.assertEqual({t['unit_id']+'/'+t['evidence_id']:t['state'] for t in r['traces']},read(OLD,'expected-summary')['retransmission-tax']['predicate_states'])
    def test_exact_scenarios_and_direction(self):
        for s,v in self.expected.items():
            with self.subTest(s=s):
                r=self.report(s);self.assertEqual(len(r['traces']),160)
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
        with self.assertRaises(PackError):self.run_case('retransmission-tax',request=self.requests['DL'])
    def test_gbr_objective_and_demand_population(self):
        self.assertEqual(self.measure('gbr-shortfall','e1','deficient_flow_share'),1)
        self.check('gbr-shortfall',[('rate','gbr_shortfall_observation_seconds',[99]*10)],'e1')
        self.check('gbr-shortfall',[('demand','gbr_shortfall_observation_offered',[5000]*10,True)],'e1','refuted')
        self.check('gbr-shortfall',[('qos','gbr_shortfall_corroboration_objective',[700]*10)],'e2')
        self.check('gbr-shortfall',[('flow','gbr_shortfall_discriminator_bad',6,True),('flow','gbr_shortfall_discriminator_other',4,True)],'e3','refuted')
    def test_concurrent_classes_conserve_queues_and_policy(self):
        self.assertEqual(self.measure('qos-contention','e1','deficit_gap'),Fraction(5,8))
        self.check('qos-contention',[('demand','qos_contention_corroboration_closing',[8999,4000])],'e2')
        self.check('qos-contention',[('qos','qos_contention_observation_priority',[1,1])],'e1')
        self.check('qos-contention',[('qos','qos_contention_discriminator_bad',5,True),('qos','qos_contention_discriminator_other',5,True)],'e3','refuted')
    def test_rate_ceiling_scope_and_backlog(self):
        self.assertEqual(self.measure('ambr-mix','e1','near_ceiling_scope_share'),1)
        self.check('ambr-mix',[('demand','ambr_mix_observation_backlogged',[5]*10,True)],'e1','refuted')
        self.check('ambr-mix',[('rate','ambr_mix_corroboration_observed_cap',[900]*10)],'e2')
        self.check('ambr-mix',[('app','ambr_mix_discriminator_bad',5,True),('app','ambr_mix_discriminator_other',5,True)],'e3','refuted')
    def test_application_demand_and_dl_buffer_separate(self):
        self.assertEqual(self.measure('application-demand','e2','offered_rate_decline'),Fraction(4,5))
        self.check('application-demand',[('flow','application_demand_corroboration_egress',1999)],'e2')
        self.assertEqual(self.measure('dl-buffer-starvation','e1','observed_empty_buffer_share'),Fraction(4,5))
        self.check('dl-buffer-starvation',[('flow','dl_buffer_starvation_corroboration_target_delivered',2001)],'e2')
        self.check('dl-buffer-starvation',[('sched','dl_buffer_starvation_observation_bad',7),('sched','dl_buffer_starvation_observation_other',3)],'e1')
    def test_transport_boundary_conservation_and_headroom(self):
        self.assertEqual(self.measure('transport-feed','e2','boundary_undelivered_share'),Fraction(7,10))
        self.check('transport-feed',[('transport','transport_feed_corroboration_closing',6999)],'e2')
        self.check('transport-feed',[('budget','transport_feed_observation_allocated',950,True)],'e1','refuted')
    def test_carrier_availability_migration_and_exclusion(self):
        self.assertEqual(self.measure('carrier-unavailability','e2','affected_cohort_migration_share'),Fraction(4,5))
        self.check('carrier-unavailability',[('availability','carrier_unavailability_corroboration_unavailable',499)],'e2')
        self.check('carrier-unavailability',[('mob','carrier_unavailability_corroboration_unresolved',1)],'e2')
    def test_actual_eligibility_intersection_not_independent_percentages(self):
        self.assertEqual(self.measure('band-eligibility','e2','ineligible_intersection_share'),Fraction(4,5))
        self.check('band-eligibility',[('rf','band_eligibility_corroboration_eligible',[0]*4+[1]*6,True)],'e2','refuted')
        self.check('band-eligibility',[('conf','band_eligibility_corroboration_id','synthetic-other-cohort')],'e2')
    def test_smallcell_actual_transition_scope(self):
        self.assertEqual(self.measure('smallcell-offload','e2','eligible_retained_macro_share'),Fraction(4,5))
        self.check('smallcell-offload',[('service','smallcell_offload_corroboration_bad',9),('service','smallcell_offload_corroboration_other',1)],'e2')
        self.check('smallcell-offload',[('topo','smallcell_offload_observation_bad',1,True),('topo','smallcell_offload_observation_other',9,True)],'e1','refuted')

"""Directional first capacity route family and fail-closed arithmetic."""
from copy import deepcopy
from fractions import Fraction
import json
from pathlib import Path
import unittest
from aiku.calculation import calculate_evidence,load_pilot_contracts
from aiku.calculation_v038 import TARGETS,CALCULATORS,FIELDS,SLUGS
from aiku.core import PackError,validate_data
from aiku.integration import replay_results
ROOT=Path(__file__).resolve().parents[1];EX=ROOT/'examples';FIX=EX/'evidence-calculation-v038'
def read(name):return json.loads((FIX/(name+'.json')).read_text())
class CapacityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.packs,cls.routes,cls.catalog=load_pilot_contracts(ROOT/'knowledge/packs/nr-capacity',EX/'evidence-bindings/nr-capacity-v024-catalog.yaml',EX/'capabilities/telecom-v0.10.yaml')
        cls.definition=read('definition');cls.overlay=read('overlay');cls.requests={d:read('request-'+d.lower()) for d in ('DL','UL')}
        cls.expected=read('expected-summary');cls.snapshots={s:read(s) for s in cls.expected};cls.reports={}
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
            phase=rest[1] if len(rest)>1 else 'current';every=rest[0] if rest else False
            rows=[r for src in snap['sources'] if src['source']['id'].endswith('.'+code) for r in src['records'] if r['phase']==phase]
            for row in rows if every else rows[:1]:
                if val is None:row['values'].pop(field)
                else:row['values'][field]['value']=val
        self.assertEqual(self.trace(self.run_case(s,snap),s,e)['state'],state)
    def measure(self,s,e,key):
        v=self.trace(self.report(s),s,e)['measurements']['per_bin'][0][key];return Fraction(v['numerator'],v['denominator'])
    def test_exact_routes_and_source_families(self):
        units=next(iter(self.packs.values())).units;req={(u,e['id']) for u,v in units.items() for e in v['evidence'] if e['required']}
        self.assertEqual((len(units),len(req),len(TARGETS),len(CALCULATORS),len(FIELDS)),(48,192,48,37,22))
        self.assertEqual(set(TARGETS),{(u,e) for u,e in req if u.split('.')[-1] in SLUGS})
        self.assertEqual(len(self.definition['targets']),48)
    def test_cases_replay_and_direction(self):
        for s,v in self.expected.items():
            with self.subTest(scenario=s):
                r=self.report(s);self.assertEqual(len(r['traces']),48)
                self.assertEqual({t['unit_id']+'/'+t['evidence_id']:t['state'] for t in r['traces']},v['predicate_states'])
                full=[a['unit_id'] for a in r['replay']['assessments'] if a['all_required_supported']]
                self.assertEqual(full,['nr.cap.'+s] if s in SLUGS else [])
                opposite='ul-demand-saturation' if v['direction']=='DL' else 'dl-demand-saturation'
                for e in ('e1','e2','e3'):self.assertEqual(self.trace(r,opposite,e)['state'],'unknown')
                self.assertEqual(r['replay'],replay_results(self.overlay,self.requests[v['direction']],r['evidence_results'],self.packs,self.routes))
                validate_data(r['evidence_results'],'evidence-results')
                self.assertFalse(r['collection_authorized']);self.assertFalse(r['execution_authorized'])
        self.assertEqual(self.expected['incomplete']['result_counts']['unknown'],46)
        with self.assertRaises(PackError):self.run_case('ul-demand-saturation',request=self.requests['DL'])
    def test_symptom_and_saturation_partition(self):
        self.assertEqual(self.measure('dl-demand-saturation','e1','utilization'),Fraction(19,20))
        self.check('dl-demand-saturation',[('service','anomaly_closing',999)],'symptom')
        self.check('dl-demand-saturation',[('budget','dl_demand_saturation_observation_allocated',1001)],'e1')
        self.check('dl-demand-saturation',[('hproc','dl_demand_saturation_discriminator_allocated',500)],'e3')
        self.check('ul-demand-saturation',[('conf','ul_demand_saturation_discriminator_usable',0,True)],'e3','refuted')
    def test_busy_and_offpeak_qualifications(self):
        self.check('busy-hour-pressure',[('demand','busy_hour_pressure_observation_days',9)],'e1')
        self.check('busy-hour-pressure',[('budget','busy_hour_pressure_corroboration_available',[1000]*9)],'e2')
        self.check('offpeak-pressure',[('sync','offpeak_pressure_discriminator_uncertainty',6,True)],'e3','refuted')
    def test_density_and_burst(self):
        self.check('connected-density',[('rrc','connected_density_corroboration_active',140)],'e2')
        self.check('connected-density',[('rrc','connected_density_discriminator_unknown',1)],'e3')
        self.assertEqual(self.measure('burst-queue','e1','tail_queue_age_excess'),50)
        self.check('burst-queue',[('demand','burst_queue_corroboration_closing',[0]*10)],'e2')
        self.check('burst-queue',[('measurement','burst_queue_discriminator_duration',51,True)],'e3','refuted')
    def test_alternative_intersection_and_identity(self):
        for s in ('sector-imbalance','band-imbalance','site-imbalance','latent-capacity'):
            op=s.replace('-','_')
            self.assertEqual(self.measure(s,'e1','target_headroom'),Fraction(3,4))
            self.check(s,[('demand',op+'_corroboration_joint',10)],'e2')
        self.check('band-imbalance',[('demand','band_imbalance_corroboration_id','synthetic-other-pair')],'e1')
        self.check('site-imbalance',[('rf','site_imbalance_discriminator_unresolved',1)],'e3')
    def test_offered_demand_shift_not_served_rate(self):
        self.assertEqual(self.measure('demand-shift','e1','offered_target_share_change'),Fraction(1,2))
        self.check('demand-shift',[('mob','demand_shift_corroboration_bad',7)],'e2')
        self.check('demand-shift',[('demand','demand_shift_observation_offered',[750,250],True)],'e1','refuted')
    def test_growth_margin_productivity_comparison(self):
        self.assertEqual(self.measure('growth-pressure','e2','conditional_margin_loss'),Fraction(2,5))
        self.check('growth-pressure',[('rate','growth_pressure_corroboration_seconds',299)],'e2')
        self.check('growth-pressure',[('rate','growth_pressure_corroboration_delivered',500,True)],'e2','refuted')

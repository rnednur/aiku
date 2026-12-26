"""Foundational coverage route calculations and fail-closed comparisons."""
from copy import deepcopy
from fractions import Fraction
import json
from pathlib import Path
import unittest
from aiku.calculation import calculate_evidence,load_pilot_contracts
from aiku.calculation_v043 import TARGETS,CALCULATORS,FIELDS,SLUGS
from aiku.core import PackError,validate_data
from aiku.integration import replay_results,compile_plan,_key
ROOT=Path(__file__).resolve().parents[1];EX=ROOT/'examples';FIX=EX/'evidence-calculation-v043'
def read(folder,name):return json.loads((folder/(name+'.json')).read_text())
class FoundationalRFTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.packs,cls.routes,cls.catalog=load_pilot_contracts(ROOT/'knowledge/packs/nr-rf-coverage',EX/'evidence-bindings/nr-rf-coverage-v023-catalog.yaml',EX/'capabilities/telecom-v0.9.yaml')
        cls.definition=read(FIX,'definition');cls.overlay=read(FIX,'overlay');cls.requests={d:read(FIX,'request-'+d.lower()) for d in ('DL','UL')}
        cls.expected=read(FIX,'expected-summary');cls.snapshots={s:read(FIX,s) for s in cls.expected};cls.reports={}
    def run_case(self,s,snapshot=None,request=None):
        return calculate_evidence(self.definition,self.snapshots[s] if snapshot is None else snapshot,self.overlay,
            self.requests[self.expected[s]['direction']] if request is None else request,self.packs,self.routes,self.catalog)
    def report(self,s):
        if s not in self.reports:self.reports[s]=self.run_case(s)
        return self.reports[s]
    def trace(self,r,s,e):return next(t for t in r['traces'] if (t['unit_id'],t['evidence_id'])==('nr.rf.'+s,e))
    def check(self,s,edits,e,state='unknown'):
        snap=deepcopy(self.snapshots[s])
        for code,field,val,*rest in edits:
            every=rest[0] if rest else False;phase=rest[1] if len(rest)>1 else 'current'
            rows=[r for src in snap['sources'] if src['source']['id'].endswith('.'+code) for r in src['records'] if r['phase']==phase]
            for row in rows if every else rows[:1]:
                if val is None:row['values'].pop(field)
                else:row['values'][field]['value']=val
        # Replay only the selected exact route, keeping required sources and full definition pins.
        req=deepcopy(self.requests[self.expected[s]['direction']]);req['requests']=[x for x in req['requests'] if x['unit_id']=='nr.rf.'+s and x['evidence_id']==e]
        plan=compile_plan(self.overlay,req,self.packs,self.routes);needed={_key(x) for x in plan['requests'][0]['route']['source_contracts']}
        snap['sources']=[x for x in snap['sources'] if _key(x['source']) in needed];snap['plan_digest']=plan['plan_digest']
        self.assertEqual(self.trace(self.run_case(s,snap,req),s,e)['state'],state)
    def measure(self,s,e,key):
        v=self.trace(self.report(s),s,e)['measurements']['per_bin'][0][key];return Fraction(v['numerator'],v['denominator'])
    def test_exact_live_contract_targets_and_all_four_packs(self):
        units=next(iter(self.packs.values())).units
        required={(u,e['id']) for u,v in units.items() for e in v['evidence'] if e['required']}
        self.assertEqual((len(units),len(required),len(TARGETS),len(CALCULATORS)),(62,248,60,46))
        self.assertEqual(set(TARGETS),{(u,e) for u,e in required if u.removeprefix('nr.rf.') in SLUGS})
        from aiku.calculation_v032 import TARGETS as DL,CALCULATORS as DLC
        from aiku.calculation_v037 import TARGETS as UL,CALCULATORS as ULC
        from aiku.calculation_v042 import TARGETS as CAP,CALCULATORS as CAPC
        self.assertEqual(tuple(map(len,(DL,UL,CAP))), (140,203,192))
        self.assertEqual((len(DL)+len(UL)+len(CAP)+len(TARGETS),len(DLC)+len(ULC)+len(CAPC)+len(CALCULATORS)),(595,372))
    def test_exact_scenario_replays(self):
        self.assertEqual(set(self.expected),set(SLUGS)|{'normal','normal-ul','incomplete'})
        for s,v in self.expected.items():
            with self.subTest(s=s):
                r=self.report(s);self.assertEqual(len(r['traces']),60)
                self.assertEqual({t['unit_id']+'/'+t['evidence_id']:t['state'] for t in r['traces']},v['predicate_states'])
                self.assertEqual([a['unit_id'] for a in r['replay']['assessments'] if a['all_required_supported']],['nr.rf.'+s] if s in SLUGS else [])
                if v['direction']=='DL':
                    for e in ('e1','e2','e3'):self.assertEqual(self.trace(r,'uplink-coverage',e)['state'],'unknown')
                self.assertEqual(r['replay'],replay_results(self.overlay,self.requests[v['direction']],r['evidence_results'],self.packs,self.routes))
                validate_data(r['evidence_results'],'evidence-results')
                self.assertFalse(r['collection_authorized']);self.assertFalse(r['execution_authorized'])
        self.assertGreater(self.expected['incomplete']['result_counts']['unknown'],0)
        with self.assertRaises(PackError):self.run_case('uplink-coverage',request=self.requests['DL'])
    def test_power_pairs_and_spatial_depth(self):
        self.assertEqual(self.measure('weak-indoor','e1','paired_power_decrement_share'),Fraction(4,5))
        self.assertEqual(self.measure('weak-indoor','e1','mean_paired_decrement'),13)
        self.check('weak-indoor',[('survey','weak_indoor_observation_observed',[-80]*10)],'e1')
        self.check('weak-indoor',[('rf','weak_indoor_observation_reference',None)],'e1')
        self.check('deep-indoor',[('spatial','deep_indoor_observation_deep_depth',[2]*10)],'e1')
        self.check('weak-outdoor',[('rf','weak_outdoor_observation_observed',[-85]*10,True)],'e1','refuted')
        self.check('vertical-coverage',[('spatial','vertical_coverage_observation_upper_height',[2]*10)],'e1')
    def test_eligible_candidate_assessment_not_absence(self):
        self.check('dead-zone',[('rf','dead_zone_corroboration_assessed',[1]*10)],'e2')
        self.check('dead-zone',[('survey','dead_zone_corroboration_viable',[2]*10)],'e2')
        self.check('dead-zone',[('access','dead_zone_discriminator_nonrf_failure',[1]*10),('paths','dead_zone_discriminator_nonrf_failure',[1]*10)],'e3')
        self.check('weak-outdoor',[('rf','weak_outdoor_corroboration_viable',[2]*10,True),('topo','weak_outdoor_corroboration_viable',[2]*10,True)],'e2','refuted')
        self.check('redundancy-gap',[('measurement','redundancy_gap_discriminator_qualified',[0]*10)],'e3')
    def test_geometry_and_model_not_diagnosis(self):
        self.check('terrain-shadow',[('model','terrain_shadow_observation_qualified',[0]*10)],'e1')
        self.check('terrain-shadow',[('spatial','terrain_shadow_observation_matched',[0]*10)],'e1')
        self.check('redundancy-gap',[('model','redundancy_gap_corroboration_artifact',None)],'e2')
        self.check('indoor-system-gap',[('availability','indoor_system_gap_observation_contributing',[3]*10)],'e1')
        self.check('clutter-shadow',[('availability','clutter_shadow_discriminator_confounder',[1]*10,True)],'e3','refuted')
    def test_route_continuity_and_eligibility(self):
        self.assertEqual(self.measure('corridor-gap','e1','bounded_poor_interval'),70)
        self.check('corridor-gap',[('spatial','corridor_gap_observation_distance',[0,10,20,30,80,90,100,110,120,130])],'e1')
        self.check('coverage-gap',[('rf','coverage_gap_observation_bad',[1]*10,True),('service','coverage_gap_observation_bad',[1]*10,True)],'e1','refuted')
        self.assertEqual(self.measure('high-band-eligibility','e1','missing_ineligible_share'),1)
        self.assertEqual(self.measure('high-band-eligibility','e2','eligible_comparison_count'),8)
        self.check('high-band-eligibility',[('rf','high_band_eligibility_corroboration_present',[1]*16)],'e2')
        self.check('low-band-only',[('measurement','low_band_only_discriminator_qualified',[0]*10)],'e3')
    def test_ul_power_and_boundary(self):
        self.assertEqual(self.measure('uplink-coverage','e3','mean_tx_margin'),Fraction(17,5))
        self.check('uplink-coverage',[('power','uplink_coverage_discriminator_tx_power',[24]*10)],'e3')
        self.check('uplink-coverage',[('power','uplink_coverage_discriminator_tx_power',[10]*10,True)],'e3','refuted')
        self.check('uplink-coverage',[('interf','uplink_coverage_discriminator_observed',[-90]*10,True)],'e3','refuted')
    def test_source_identity_quality_and_sustained_comparison(self):
        self.check('weak-outdoor',[('rf','weak_outdoor_observation_id','synthetic-other-population')],'e1')
        self.check('weak-indoor',[('survey','weak_indoor_observation_lineage','synthetic-wrong-alignment')],'e1')
        self.check('weak-indoor',[('rf','weak_indoor_observation_complete',False)],'e1')
        self.check('weak-outdoor',[('rf','weak_outdoor_observation_observed',[-85]*10)],'e1','supported')
        self.check('weak-outdoor',[('ctx','comparison_eligible',False)],'e1')
        self.check('weak-outdoor',[('ctx','baseline_approved',False,True,'baseline')],'symptom')
        self.check('weak-indoor',[('spatial','weak_indoor_observation_matched',[1]*9)],'e1')

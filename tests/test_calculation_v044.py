"""RF geometry and footprint route calculations and fail-closed comparisons."""
from copy import deepcopy
from fractions import Fraction
import json
from pathlib import Path
import unittest
from aiku.calculation import calculate_evidence,load_pilot_contracts
from aiku.calculation_v044 import TARGETS,CALCULATORS,FIELDS,SLUGS,NEW_SLUGS
from aiku.core import PackError,validate_data
from aiku.integration import replay_results,compile_plan,_key
ROOT=Path(__file__).resolve().parents[1];EX=ROOT/'examples';FIX=EX/'evidence-calculation-v044'
def read(folder,name):return json.loads((folder/(name+'.json')).read_text())
class FootprintRFTests(unittest.TestCase):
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
    def test_exact_registry_and_prior_pins(self):
        from aiku.calculation_v043 import TARGETS as OLD,CALCULATORS as OLD_CALC
        from aiku.calculation_v032 import TARGETS as DL,CALCULATORS as DLC
        from aiku.calculation_v037 import TARGETS as UL,CALCULATORS as ULC
        from aiku.calculation_v042 import TARGETS as CAP,CALCULATORS as CAPC
        units=next(iter(self.packs.values())).units
        required={(u,e['id']) for u,v in units.items() for e in v['evidence'] if e['required']}
        self.assertEqual((len(units),len(required),len(TARGETS),len(CALCULATORS)),(62,248,116,88))
        self.assertEqual(set(TARGETS),{(u,e) for u,e in required if u.removeprefix('nr.rf.') in SLUGS})
        self.assertEqual({k:TARGETS[k] for k in OLD},OLD)
        self.assertEqual({k:CALCULATORS[k] for k in OLD_CALC},OLD_CALC)
        old=read(EX/'evidence-calculation-v043','definition');new={(t['unit_id'],t['evidence_id']):t for t in self.definition['targets']}
        for t in old['targets']:self.assertEqual(t,new[t['unit_id'],t['evidence_id']])
        self.assertEqual({k:self.definition['criteria']['values'][k] for k in old['criteria']['values']},old['criteria']['values'])
        self.assertEqual((len(DL)+len(UL)+len(CAP)+len(TARGETS),len(DLC)+len(ULC)+len(CAPC)+len(CALCULATORS)),(651,414))
    def test_exact_fixtures_and_direction(self):
        self.assertEqual(set(self.expected),set(NEW_SLUGS)|{'weak-indoor','uplink-coverage','high-band-eligibility','normal','normal-ul','incomplete'})
        for s,v in self.expected.items():
            with self.subTest(s=s):
                r=self.report(s);self.assertEqual(len(r['traces']),116)
                self.assertEqual({t['unit_id']+'/'+t['evidence_id']:t['state'] for t in r['traces']},v['predicate_states'])
                self.assertEqual([a['unit_id'] for a in r['replay']['assessments'] if a['all_required_supported']],['nr.rf.'+s] if s in SLUGS else [])
                if v['direction']=='DL':
                    for e in ('e1','e2','e3'):self.assertEqual(self.trace(r,'uplink-coverage',e)['state'],'unknown')
                else:
                    for h in ('tx-path-loss','reference-power-shift'):
                        for e in ('e1','e2','e3'):self.assertEqual(self.trace(r,h,e)['state'],'unknown')
                self.assertEqual(r['replay'],replay_results(self.overlay,self.requests[v['direction']],r['evidence_results'],self.packs,self.routes))
                validate_data(r['evidence_results'],'evidence-results')
                self.assertFalse(r['collection_authorized']);self.assertFalse(r['execution_authorized'])
        self.assertGreater(self.expected['incomplete']['result_counts']['unknown'],0)
    def test_footprint_extent_and_candidate_ledger(self):
        self.assertEqual(self.measure('overshoot','e1','mean_signed_extent_delta'),480)
        self.assertEqual(self.measure('undershoot','e1','mean_signed_extent_delta'),-320)
        self.check('overshoot',[('spatial','overshoot_observation_observed_extent',[1000]*10)],'e1')
        self.check('overshoot',[('rf','overshoot_corroboration_assessed',[1]*10)],'e2')
        self.check('overshoot',[('rf','overshoot_corroboration_target_power',[-110]*10,True)],'e2','refuted')
        self.check('undershoot',[('measurement','undershoot_discriminator_qualified',[0]*10)],'e3')
        self.check('undershoot',[('availability','undershoot_discriminator_qualified',[0]*10,True)],'e3','refuted')
    def test_circular_azimuth_tilt_and_uncertainty(self):
        self.assertEqual(self.measure('azimuth-mismatch','e1','mean_signed_geometry_delta'),20)
        self.assertEqual(self.measure('azimuth-mismatch','e2','mean_observed_shift'),20)
        self.assertEqual(self.measure('downtilt-mismatch','e1','mean_signed_geometry_delta'),7)
        self.check('azimuth-mismatch',[('asset','azimuth_mismatch_observation_actual',[360]*10),('conf','azimuth_mismatch_observation_actual',[360]*10)],'e1')
        self.check('azimuth-mismatch',[('asset','azimuth_mismatch_observation_uncertainty',[30]*10,True),('conf','azimuth_mismatch_observation_uncertainty',[30]*10,True)],'e1','refuted')
        self.check('azimuth-mismatch',[('rf','azimuth_mismatch_corroboration_observed_heading',[330]*10,True),('spatial','azimuth_mismatch_corroboration_observed_heading',[330]*10,True)],'e2','refuted')
        self.check('downtilt-mismatch',[('asset','downtilt_mismatch_observation_actual',[100]*10),('conf','downtilt_mismatch_observation_actual',[100]*10)],'e1')
    def test_height_held_out_model_and_identity(self):
        self.assertEqual(self.measure('height-mismatch','e2','original_mean_absolute_residual'),15)
        self.assertEqual(self.measure('height-mismatch','e2','corrected_mean_absolute_residual'),1)
        self.check('height-mismatch',[('model','height_mismatch_corroboration_artifact','synthetic-other-artifact')],'e2')
        self.check('height-mismatch',[('model','height_mismatch_corroboration_qualified',[0]*10)],'e2')
        self.check('height-mismatch',[('model','height_mismatch_corroboration_corrected_prediction',[-75]*10,True),('spatial','height_mismatch_corroboration_corrected_prediction',[-75]*10,True)],'e2','refuted')
        self.check('height-mismatch',[('topo','height_mismatch_discriminator_datum','synthetic-unmatched-datum')],'e3')
        self.assertEqual(self.measure('sector-identity-mismatch','e2','alternative_mean_combined_signature_error'),0)
        self.check('sector-identity-mismatch',[('topo','sector_identity_mismatch_observation_actual_a','synthetic-unrelated-panel')],'e1')
        self.check('sector-identity-mismatch',[('measurement','sector_identity_mismatch_discriminator_qualified',[0]*10,True)],'e3','refuted')
    def test_calibrated_path_branch_power(self):
        self.assertEqual(self.measure('tx-path-loss','e1','mean_excess_path_loss'),Fraction(32,5))
        self.check('tx-path-loss',[('asset','tx_path_loss_observation_actual_loss',[-1]*10),('rf','tx_path_loss_observation_actual_loss',[-1]*10)],'e1')
        self.check('tx-path-loss',[('rf','tx_path_loss_corroboration_control_observed',[-101]*10,True)],'e2','refuted')
        self.assertEqual(self.measure('branch-imbalance','e1','mean_signed_branch_residual'),8)
        self.check('branch-imbalance',[('beam','branch_imbalance_corroboration_b_quality_delta',[0]*10)],'e2')
        self.check('branch-imbalance',[('conf','branch_imbalance_discriminator_expected_branch_delta',[8]*10)],'e3')
        self.assertEqual(self.measure('reference-power-shift','e2','mean_measured_power_shift'),6)
        self.check('reference-power-shift',[('rf','reference_power_shift_corroboration_observed',[-85]*10,True)],'e2','refuted')
        self.check('reference-power-shift',[('rate','reference_power_shift_discriminator_observed_rate',[10]*10,True)],'e3','refuted')
    def test_unavailable_layer_actual_timing_and_resolved_path(self):
        self.assertEqual(self.measure('unavailable-layer','e1','mean_resolved_outage_duration'),216)
        self.assertEqual(self.measure('unavailable-layer','e3','mean_impact_overlap_fraction'),Fraction(4,5))
        self.check('unavailable-layer',[('availability','unavailable_layer_observation_outage_end',[301]*10)],'e1')
        self.check('unavailable-layer',[('service','unavailable_layer_corroboration_no_service',[1]*10)],'e2')
        self.check('unavailable-layer',[('paths','unavailable_layer_discriminator_impact_start',[275]*8+[0]*2,True),('paths','unavailable_layer_discriminator_impact_end',[290]*8+[0]*2,True)],'e3','refuted')
    def test_overlap_and_candidate_context(self):
        self.assertEqual(self.measure('insufficient-overlap','e1','observed_two_viable_extent'),0)
        self.check('insufficient-overlap',[('spatial','insufficient_overlap_observation_distance',[0,10,20,30,80,90,100,110,120,130])],'e1')
        self.check('excess-overlap',[('rf','excess_overlap_observation_viable',[4]*10)],'e1')
        self.check('excess-overlap',[('sched','excess_overlap_discriminator_resource_overlap',[.1]*10,True)],'e3','refuted')
        self.check('dominance-tie',[('rf','dominance_tie_corroboration_repeat_alternate',[-110]*10,True)],'e2','refuted')
        self.check('better-neighbor',[('conf','better_neighbor_discriminator_qualified',[0]*10,True)],'e3','refuted')
        self.check('better-neighbor',[('topo','better_neighbor_observation_signal_type','synthetic-unmatched-signal')],'e1')
    def test_lineage_completeness_and_prior_version_replay(self):
        self.check('overshoot',[('spatial','overshoot_observation_lineage','synthetic-other-bin')],'e1')
        self.check('branch-imbalance',[('asset','branch_imbalance_observation_complete',False)],'e1')
        self.check('height-mismatch',[('model','height_mismatch_corroboration_corrected_prediction',None)],'e2')
        self.check('azimuth-mismatch',[('asset','azimuth_mismatch_observation_actual',[10]*9)],'e1')
        old=EX/'evidence-calculation-v043';r=calculate_evidence(read(old,'definition'),read(old,'weak-indoor'),read(old,'overlay'),read(old,'request-dl'),self.packs,self.routes,self.catalog)
        self.assertEqual({t['unit_id']+'/'+t['evidence_id']:t['state'] for t in r['traces']},read(old,'expected-summary')['weak-indoor']['predicate_states'])

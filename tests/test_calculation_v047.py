"""RF measurement, cohort, spatial and model validation route calculations and fail-closed comparisons."""
from copy import deepcopy
from fractions import Fraction
import json
from pathlib import Path
import unittest
from aiku.calculation import calculate_evidence,load_pilot_contracts
from aiku.calculation_v047 import TARGETS,CALCULATORS,FIELDS,SLUGS,NEW_SLUGS
from aiku.core import PackError,validate_data
from aiku.integration import replay_results,compile_plan,_key,_digest
import runpy
ROOT=Path(__file__).resolve().parents[1];EX=ROOT/'examples';FIX=EX/'evidence-calculation-v047'
def read(folder,name):return json.loads((folder/(name+'.json')).read_text())
class CompleteRFTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.packs,cls.routes,cls.catalog=load_pilot_contracts(ROOT/'knowledge/packs/nr-rf-coverage',EX/'evidence-bindings/nr-rf-coverage-v023-catalog.yaml',EX/'capabilities/telecom-v0.9.yaml')
        cls.definition=read(FIX,'definition');cls.overlay=read(FIX,'overlay');cls.requests={d:read(FIX,'request-'+d.lower()) for d in ('DL','UL')}
        cls.expected=read(FIX,'expected-summary');cls.manifest=read(FIX,'scenario-manifest');cls.reports={};cls.snapshots={}
        generator=runpy.run_path(str(ROOT/'scripts/build_rf_calculation_v047.py'))
        plans={d:compile_plan(cls.overlay,req,cls.packs,cls.routes) for d,req in cls.requests.items()}
        for name,row in cls.manifest.items():
            cls.snapshots[name]=read(FIX,name) if row['stored'] else generator['make_snapshot'](name,plans[row['direction']],cls.definition,row['direction'])
            if _digest(cls.snapshots[name])!=row['digest']:raise AssertionError('Scenario digest mismatch: '+name)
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
        from aiku.calculation_v046 import TARGETS as OLD,CALCULATORS as OLD_CALC
        from aiku.calculation_v032 import TARGETS as DL,CALCULATORS as DLC
        from aiku.calculation_v037 import TARGETS as UL,CALCULATORS as ULC
        from aiku.calculation_v042 import TARGETS as CAP,CALCULATORS as CAPC
        units=next(iter(self.packs.values())).units
        required={(u,e['id']) for u,v in units.items() for e in v['evidence'] if e['required']}
        self.assertEqual((len(units),len(required),len(TARGETS),len(CALCULATORS)),(62,248,248,187))
        self.assertEqual(set(TARGETS),required)
        self.assertEqual(set(SLUGS),{u.removeprefix('nr.rf.') for u in units})
        self.assertEqual({k:TARGETS[k] for k in OLD},OLD)
        self.assertEqual({k:CALCULATORS[k] for k in OLD_CALC},OLD_CALC)
        old=read(EX/'evidence-calculation-v046','definition');new={(t['unit_id'],t['evidence_id']):t for t in self.definition['targets']}
        for t in old['targets']:self.assertEqual(t,new[t['unit_id'],t['evidence_id']])
        self.assertEqual({k:self.definition['criteria']['values'][k] for k in old['criteria']['values']},old['criteria']['values'])
        self.assertEqual((len(DL)+len(UL)+len(CAP)+len(TARGETS),len(DLC)+len(ULC)+len(CAPC)+len(CALCULATORS)),(783,513))
    def test_all_scenario_replays_and_direction(self):
        self.assertEqual(set(self.expected),set(NEW_SLUGS)|{'csi-aging','srs-beam-quality','normal','normal-ul','incomplete','missing-csi','missing-model-beam','sparse-cohort','opposing-residual'})
        for s,v in self.expected.items():
            with self.subTest(s=s):
                r=self.report(s);self.assertEqual(len(r['traces']),248)
                self.assertEqual({t['unit_id']+'/'+t['evidence_id']:t['state'] for t in r['traces']},v['predicate_states'])
                self.assertEqual([a['unit_id'] for a in r['replay']['assessments'] if a['all_required_supported']],['nr.rf.'+s] if s in SLUGS else [])
                if v['direction']=='DL':
                    for h in ('uplink-coverage','ul-interference','crosslink-interference','synchronization-mismatch','srs-beam-quality'):
                        for e in ('e1','e2','e3'):self.assertEqual(self.trace(r,h,e)['state'],'unknown')
                else:
                    for h in ('tx-path-loss','reference-power-shift','data-beam-mismatch','csi-aging'):
                        for e in ('e1','e2','e3'):self.assertEqual(self.trace(r,h,e)['state'],'unknown')
                self.assertEqual(r['replay'],replay_results(self.overlay,self.requests[v['direction']],r['evidence_results'],self.packs,self.routes))
                validate_data(r['evidence_results'],'evidence-results')
                self.assertFalse(r['collection_authorized']);self.assertFalse(r['execution_authorized'])
        self.assertGreater(self.expected['incomplete']['result_counts']['unknown'],0)


    def test_measurement_context_and_qualified_recomputation(self):
        self.assertEqual(self.measure('measurement-scope','e1','mismatched_definition_dimensions'),1)
        self.assertEqual(self.measure('measurement-scope','e2','mean_corrected_adverse_share_reduction'),Fraction(12,25))
        self.check('measurement-scope',[('measurement','measurement_scope_observation_signal_observed',
                 'synthetic-v047-measurement-scope-signal_reference',True)],'e1','refuted')
        self.check('measurement-scope',[(c,'measurement_scope_corroboration_resolved',[7]*10) for c in ('rf','measurement')],'e2')
        self.check('measurement-scope',[('survey','measurement_scope_discriminator_quality',[2]*10)],'e3')
        self.check('measurement-scope',[(c,'measurement_scope_discriminator_quality',[2]*10,True) for c in ('rf','survey')],'e3','supported')
    def test_sampling_explicit_observation_vs_no_observation(self):
        self.assertEqual(self.measure('sampling-gap','e1','mean_representative_shortfall'),Fraction(1,2))
        self.assertEqual(self.measure('sampling-gap','e3','mean_unobserved_share'),Fraction(1,2))
        self.assertEqual(self.measure('sampling-gap','e3','mean_observed_no_service_share'),Fraction(2,9))
        self.check('sampling-gap',[('measurement','sampling_gap_observation_representative',None)],'e1')
        self.check('sampling-gap',[('survey','sampling_gap_corroboration_qualified',[0]*10)],'e2')
        self.check('sampling-gap',[(c,'sampling_gap_discriminator_unobserved',[0]*10) for c in ('access','measurement')],'e3')
        # Explicitly verified zero observations remain an unobserved population, not no-service.
        from types import SimpleNamespace
        from aiku.calculation_v047 import RULES
        generator=runpy.run_path(str(ROOT/'scripts/build_rf_calculation_v047.py'))
        x={'resource':'synthetic-a','area':'synthetic-b','population':'synthetic-pop','eligible':[10]*10,'assessed':[0]*10,
           'service_observed':[0]*10,'no_service_observed':[0]*10,'unobserved':[10]*10,'qualified':[1]*10}
        ok,metrics=RULES['sampling_gap_discriminator'](SimpleNamespace(criteria=generator['CRITERIA']),
            {'access':{**x,'separate':[1]*10},'measurement':{**x,'censoring_documented':[1]*10}})
        self.assertTrue(ok);self.assertNotIn('mean_observed_no_service_share',metrics)
        self.assertEqual(metrics['mean_unobserved_share']['numerator'],1)
    def test_composition_reweighting_and_sparse_guard(self):
        self.assertEqual(self.measure('cohort-selection','e1','mean_total_variation_mix'),Fraction(12,25))
        self.assertEqual(self.measure('cohort-selection','e2','mean_raw_adverse_share_change'),Fraction(36,125))
        self.assertEqual(self.measure('cohort-selection','e2','mean_fixed_mix_residual'),0)
        for e in ('e1','e2','e3'):self.assertEqual(self.trace(self.report('sparse-cohort'),'cohort-selection',e)['state'],'unknown')
        self.check('cohort-selection',[('cap','cohort_selection_observation_total_observed',[101]*10)],'e1')
        self.check('cohort-selection',[('measurement','cohort_selection_corroboration_bad_a_observed',[99]*10)],'e2')
        self.check('cohort-selection',[('survey','cohort_selection_discriminator_bad_a_observed',[10]*10)],'e3')
    def test_location_independent_coordinates_and_record_partitions(self):
        self.assertEqual(self.measure('location-error','e1','mean_squared_location_displacement'),720)
        self.assertEqual(self.measure('location-error','e2','mean_affected_feature_share_change'),Fraction(2,5))
        self.check('location-error',[('measurement','location_error_observation_verified_x',None)],'e1')
        self.check('location-error',[(c,'location_error_corroboration_corrected_unresolved',[0]*10) for c in ('rf','measurement','spatial')],'e2')
        self.check('location-error',[('survey','location_error_discriminator_verified_x',[180]*10)],'e3')
    def test_actual_spatial_deterioration_with_independent_impact(self):
        self.assertEqual(self.measure('spatial-deterioration','e1','mean_power_change'),Fraction(-52,5))
        self.assertEqual(self.measure('spatial-deterioration','e2','mean_service_adverse_share_increase'),Fraction(2,5))
        self.check('spatial-deterioration',[('rf','spatial_deterioration_'+p+'_'+k,[v]*10,True)
          for p in ('observation','corroboration') for k,v in [('power_observed',-85),('quality_observed',12)]],'e1','refuted')
        self.check('spatial-deterioration',[('service','spatial_deterioration_corroboration_eligible_observed',[0]*10)],'e2')
        self.check('spatial-deterioration',[('measurement','spatial_deterioration_discriminator_same_semantics',[0]*10,True)],'e3','refuted')
    def test_model_signed_residual_uncertainty_and_timing(self):
        self.assertEqual(self.measure('prediction-power-residual','e1','mean_signed_residual'),-8)
        for e in ('e1','e2'):self.assertEqual(self.trace(self.report('opposing-residual'),'prediction-power-residual',e)['state'],'refuted')
        self.check('prediction-power-residual',[(c,'prediction_power_residual_'+p+'_uncertainty',[20]*10,True)
              for c,p in [('rf','observation'),('rf','corroboration'),('model','observation')]],'e1','refuted')
        self.check('prediction-power-residual',[('survey','prediction_power_residual_corroboration_measured',[-70]*10)],'e2')
        self.check('prediction-power-residual',[('sync','prediction_power_residual_discriminator_clock_uncertainty',[3]*10)],'e3')
        self.check('prediction-power-residual',[(c,'prediction_power_residual_discriminator_model_offset_ms',[100]*10,True)
              for c in ('model','measurement')],'e3','refuted')
    def test_quality_residual_not_power_or_missing_beam(self):
        self.assertEqual(self.measure('prediction-quality-residual','e1','mean_signed_residual'),Fraction(-28,5))
        self.assertEqual(self.trace(self.report('missing-model-beam'),'prediction-quality-residual','e3')['state'],'unknown')
        self.check('prediction-quality-residual',[('rf','prediction_quality_residual_corroboration_wanted_observed',[-100]*10,True)],'e2','refuted')
        self.check('prediction-quality-residual',[(c,'prediction_quality_residual_discriminator_model_signal','synthetic-v047-different-signal',True) for c in ('beam','model')],'e3','refuted')
    def test_model_geometry_and_independent_holdout(self):
        self.assertEqual(self.measure('model-miscalibration','e2','mean_geometry_input_discrepancy'),8)
        self.assertEqual(self.measure('model-miscalibration','e3','mean_holdout_mae_improvement'),Fraction(44,5))
        self.check('model-miscalibration',[('asset','model_miscalibration_corroboration_verified_height',[100]*10)],'e2')
        self.check('model-miscalibration',[(c,'model_miscalibration_discriminator_holdout_population','synthetic-v047-model-miscalibration-calibration_population')
                    for c in ('model','measurement','rf')],'e3')
        self.check('model-miscalibration',[('measurement','model_miscalibration_discriminator_authorized',[0]*10)],'e3')
        self.check('model-miscalibration',[('rf','model_miscalibration_discriminator_network_power_observed',[-110]*10,True)],'e3','refuted')

if __name__=='__main__':unittest.main()

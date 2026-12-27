"""RF interference and timing route calculations and fail-closed comparisons."""
from copy import deepcopy
from fractions import Fraction
import json
from pathlib import Path
import unittest
from aiku.calculation import calculate_evidence,load_pilot_contracts
from aiku.calculation_v045 import TARGETS,CALCULATORS,FIELDS,SLUGS,NEW_SLUGS
from aiku.core import PackError,validate_data
from aiku.integration import replay_results,compile_plan,_key
ROOT=Path(__file__).resolve().parents[1];EX=ROOT/'examples';FIX=EX/'evidence-calculation-v045'
def read(folder,name):return json.loads((folder/(name+'.json')).read_text())
class InterferenceRFTests(unittest.TestCase):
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
        from aiku.calculation_v044 import TARGETS as OLD,CALCULATORS as OLD_CALC
        from aiku.calculation_v032 import TARGETS as DL,CALCULATORS as DLC
        from aiku.calculation_v037 import TARGETS as UL,CALCULATORS as ULC
        from aiku.calculation_v042 import TARGETS as CAP,CALCULATORS as CAPC
        units=next(iter(self.packs.values())).units
        required={(u,e['id']) for u,v in units.items() for e in v['evidence'] if e['required']}
        self.assertEqual((len(units),len(required),len(TARGETS),len(CALCULATORS)),(62,248,164,124))
        self.assertEqual(set(TARGETS),{(u,e) for u,e in required if u.removeprefix('nr.rf.') in SLUGS})
        self.assertEqual({k:TARGETS[k] for k in OLD},OLD)
        self.assertEqual({k:CALCULATORS[k] for k in OLD_CALC},OLD_CALC)
        old=read(EX/'evidence-calculation-v044','definition');new={(t['unit_id'],t['evidence_id']):t for t in self.definition['targets']}
        for t in old['targets']:self.assertEqual(t,new[t['unit_id'],t['evidence_id']])
        self.assertEqual({k:self.definition['criteria']['values'][k] for k in old['criteria']['values']},old['criteria']['values'])
        self.assertEqual((len(DL)+len(UL)+len(CAP)+len(TARGETS),len(DLC)+len(ULC)+len(CAPC)+len(CALCULATORS)),(699,450))
    def test_all_scenario_replays_and_direction(self):
        self.assertEqual(set(self.expected),set(NEW_SLUGS)|{'weak-indoor','uplink-coverage','azimuth-mismatch','reference-power-shift','normal','normal-ul','incomplete'})
        for s,v in self.expected.items():
            with self.subTest(s=s):
                r=self.report(s);self.assertEqual(len(r['traces']),164)
                self.assertEqual({t['unit_id']+'/'+t['evidence_id']:t['state'] for t in r['traces']},v['predicate_states'])
                self.assertEqual([a['unit_id'] for a in r['replay']['assessments'] if a['all_required_supported']],['nr.rf.'+s] if s in SLUGS else [])
                if v['direction']=='DL':
                    for h in ('uplink-coverage','ul-interference','crosslink-interference','synchronization-mismatch'):
                        for e in ('e1','e2','e3'):self.assertEqual(self.trace(r,h,e)['state'],'unknown')
                else:
                    for h in ('tx-path-loss','reference-power-shift'):
                        for e in ('e1','e2','e3'):self.assertEqual(self.trace(r,h,e)['state'],'unknown')
                self.assertEqual(r['replay'],replay_results(self.overlay,self.requests[v['direction']],r['evidence_results'],self.packs,self.routes))
                validate_data(r['evidence_results'],'evidence-results')
                self.assertFalse(r['collection_authorized']);self.assertFalse(r['execution_authorized'])
        self.assertGreater(self.expected['incomplete']['result_counts']['unknown'],0)
    def test_cochannel_and_pollution_distinct_resource_context(self):
        self.assertEqual(self.measure('cochannel-interference','e1','mean_energy_rise'),Fraction(32,5))
        self.assertEqual(self.measure('cochannel-interference','e2','mean_resolved_overlap_fraction'),Fraction(17,25))
        self.check('cochannel-interference',[('interf','cochannel_interference_corroboration_overlap_count',[11]*10),('sched','cochannel_interference_corroboration_overlap_count',[11]*10)],'e2')
        self.check('cochannel-interference',[('sync','cochannel_interference_corroboration_clock_uncertainty',[3]*10)],'e2')
        self.check('cochannel-interference',[('interf','cochannel_interference_discriminator_adjacent_observed',[-90]*10,True)],'e3','refuted')
        self.check('reference-pollution',[('topo','reference_pollution_observation_competitor_b','synthetic-v045-reference-pollution-competitor_a')],'e1')
        self.check('reference-pollution',[('topo','reference_pollution_discriminator_ambiguity',[0]*10,True),('sched','reference_pollution_discriminator_source_count',[2]*10,True),('sched','reference_pollution_discriminator_overlap_count',[2]*10,True)],'e3','refuted')
    def test_adjacent_and_blocking_frequency_and_controls(self):
        self.assertEqual(self.measure('adjacent-interference','e3','mean_signed_band_gap'),200)
        self.check('adjacent-interference',[('interf','adjacent_interference_discriminator_source_low',[3499000]*10,True),('topo','adjacent_interference_discriminator_source_low',[3499000]*10,True)],'e3','refuted')
        self.check('adjacent-interference',[('sched','adjacent_interference_corroboration_cochannel_load_observed',[.9]*10,True)],'e2','refuted')
        self.check('receiver-blocking',[('asset','receiver_blocking_discriminator_qualified',[0]*10)],'e3')
        self.check('receiver-blocking',[('interf','receiver_blocking_corroboration_inband_observed',[-90]*10,True)],'e2','refuted')
    def test_ul_power_and_crosslink_actual_direction(self):
        self.assertEqual(self.measure('ul-interference','e1','mean_energy_rise'),Fraction(36,5))
        self.assertEqual(self.measure('ul-interference','e3','mean_tx_margin'),11)
        self.check('ul-interference',[('power','ul_interference_discriminator_tx_limit',[11]*10)],'e3')
        self.check('ul-interference',[('power','ul_interference_corroboration_phr_observed',[0]*10,True),('power','ul_interference_discriminator_phr_observed',[0]*10,True)],'e2','refuted')
        self.check('crosslink-interference',[('sched','crosslink_interference_corroboration_nonoverlap_count',[0]*10)],'e2')
        self.check('crosslink-interference',[('sync','crosslink_interference_discriminator_clock','synthetic-wrong-clock')],'e3')
        self.check('crosslink-interference',[('conf','crosslink_interference_discriminator_actual_source',[2]*10)],'e3')
    def test_sync_phase_uncertainty_and_valid_directions(self):
        self.assertEqual(self.measure('synchronization-mismatch','e1','mean_absolute_phase_discrepancy'),Fraction(81,5))
        edits=[(c,'synchronization_mismatch_'+suffix+'_phase_uncertainty',[30]*10,True) for c,suffix in [('measurement','observation'),('sync','observation'),('sync','corroboration'),('measurement','discriminator'),('sync','discriminator')]]
        self.check('synchronization-mismatch',edits,'e1','refuted')
        self.check('synchronization-mismatch',[('conf','synchronization_mismatch_discriminator_intended_source',[1]*10,True),('measurement','synchronization_mismatch_discriminator_intended_source',[1]*10,True)],'e3','refuted')
    def test_external_and_mixing_not_source_attribution(self):
        self.assertEqual(self.measure('external-interference','e2','mean_unexplained_observed_event_fraction'),Fraction(16,25))
        self.check('external-interference',[(c,'external_interference_corroboration_assessed_count',[2]*10) for c in ('interf','sched','topo')],'e2')
        self.check('external-interference',[('measurement','external_interference_discriminator_observation_site','synthetic-v045-external-interference-interf-observation_site'),('measurement','external_interference_discriminator_observation_interval','synthetic-v045-external-interference-interf-observation_interval')],'e3')
        self.assertEqual(self.measure('intermodulation','e1','mean_product_frequency_residual'),5)
        self.check('intermodulation',[('interf','intermodulation_observation_coef_a',[4]*16)],'e1')
        self.check('intermodulation',[('interf','intermodulation_observation_f_a',[3501000]*16,True)],'e1','refuted')
        self.check('intermodulation',[('sched','intermodulation_corroboration_source_b_active',[0]*16)],'e2')
        self.check('intermodulation',[('asset','intermodulation_discriminator_artifact','synthetic-v045-intermodulation-interf-artifact')],'e3')
    def test_noise_and_receiver_branch(self):
        self.assertEqual(self.measure('noise-floor-shift','e1','mean_energy_rise'),Fraction(32,5))
        self.check('noise-floor-shift',[(c,'noise_floor_shift_discriminator_gain_observed',[30]*10,True) for c in ('interf','measurement')],'e3','refuted')
        self.assertEqual(self.measure('receiver-branch','e1','mean_signed_receive_branch_residual'),-8)
        self.check('receiver-branch',[('beam','receiver_branch_discriminator_expected_delta',[6]*10)],'e3')
        self.check('receiver-branch',[('interf','receiver_branch_discriminator_undesired_observed',[-90]*10,True)],'e3','refuted')
    def test_intermittent_bounded_events_and_alignment(self):
        self.assertEqual(self.measure('intermittent-interference','e1','bounded_episode_count'),2)
        self.assertEqual(self.measure('intermittent-interference','e2','event_quality_drop_share'),1)
        self.assertEqual(self.measure('intermittent-interference','e2','non_event_quality_drop_share'),0)
        self.check('intermittent-interference',[('interf','intermittent_interference_observation_sample_time',[0]*16)],'e1')
        self.check('intermittent-interference',[('measurement','intermittent_interference_discriminator_sample_time',[1+10*i for i in range(16)])],'e3')
        self.check('intermittent-interference',[('measurement','intermittent_interference_discriminator_calibration','synthetic-v045-intermittent-interference-interf-calibration')],'e3')
        edits=[('interf','intermittent_interference_'+s+'_burst_energy_observed',[-90]*16,True) for s in ('observation','corroboration','discriminator')]
        self.check('intermittent-interference',edits,'e1','refuted')
    def test_missing_lineage_calibration_and_old_replay(self):
        self.check('cochannel-interference',[('interf','cochannel_interference_observation_calibration',None)],'e1')
        self.check('noise-floor-shift',[('interf','noise_floor_shift_observation_complete',False)],'e1')
        self.check('adjacent-interference',[('rf','adjacent_interference_observation_lineage','synthetic-invalid-bin')],'e1')
        old=EX/'evidence-calculation-v044';r=calculate_evidence(read(old,'definition'),read(old,'azimuth-mismatch'),read(old,'overlay'),read(old,'request-dl'),self.packs,self.routes,self.catalog)
        self.assertEqual({t['unit_id']+'/'+t['evidence_id']:t['state'] for t in r['traces']},read(old,'expected-summary')['azimuth-mismatch']['predicate_states'])

"""UL sounding, spatial, repetition, timing and connectivity evidence tests."""
from copy import deepcopy
from fractions import Fraction
from pathlib import Path
import unittest
from aiku.calculation import calculate_evidence,load_pilot_contracts
from aiku.calculation_v035 import TARGETS,CALCULATORS,FIELDS
from aiku.calculation_v034 import TARGETS as OLD_TARGETS
from aiku.core import PackError,read_yaml,validate_data
from aiku.integration import _digest,replay_results
ROOT=Path(__file__).resolve().parents[1];EX=ROOT/'examples';FIX=EX/'evidence-calculation-v035';OLD=EX/'evidence-calculation-v034'

class SpatialConnectivityULTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.packs,cls.routes,cls.catalog=load_pilot_contracts(ROOT/'knowledge/packs/nr-ul-throughput',
            EX/'evidence-bindings/nr-ul-throughput-v023-catalog.yaml',EX/'capabilities/telecom-v0.9.yaml')
        cls.definition,cls.overlay,cls.request=(read_yaml(FIX/(n+'.json')) for n in ('definition','overlay','request'))
        cls.expected=read_yaml(FIX/'expected-summary.json')
        cls.snapshots={n:read_yaml(FIX/(n+'.json')) for n in cls.expected}
        cls.reports={}
    def run_case(self,scenario,snap=None,definition=None):
        return calculate_evidence(self.definition if definition is None else definition,self.snapshots[scenario] if snap is None else snap,
                                  self.overlay,self.request,self.packs,self.routes,self.catalog)
    def report(self,scenario):
        if scenario not in self.reports:self.reports[scenario]=self.run_case(scenario)
        return self.reports[scenario]
    def trace(self,r,slug,eid):return next(t for t in r['traces'] if (t['unit_id'],t['evidence_id'])==('nr.ul.'+slug,eid))
    def state(self,r,slug,eid):return self.trace(r,slug,eid)['state']
    def val(self,d):return Fraction(d['numerator'],d['denominator'])
    def measure(self,r,slug,eid,key):return self.trace(r,slug,eid)['measurements'][key]
    def edit(self,snap,source,field,value,phase='current',all_bins=False):
        src=next(s for s in snap['sources'] if s['source']['id'].endswith('.'+source))
        rows=[r for r in src['records'] if r['phase']==phase]
        for row in rows if all_bins else rows[:1]:
            if value is None:row['values'].pop(field)
            else:row['values'][field]['value']=value
        return snap
    def check_unknown(self,scenario,edits,eids):
        snap=deepcopy(self.snapshots[scenario])
        for edit in edits:self.edit(snap,*edit)
        r=self.run_case(scenario,snap)
        for e in eids:self.assertEqual(self.state(r,scenario,e),'unknown')
    def test_exact_target_pins_and_historical_replay(self):
        pack=next(iter(self.packs.values()));required={(u,e['id']) for u,v in pack.units.items() for e in v['evidence'] if e['required']}
        chosen={u for u,e in TARGETS}
        self.assertEqual((len(pack.units),len(required)),(48,203))
        self.assertEqual(set(TARGETS),{(u,e) for u,e in required if u in chosen})
        self.assertEqual((len(TARGETS),len(CALCULATORS),len(FIELDS),len(chosen)),(120,63,17,27))
        for k,v in OLD_TARGETS.items():self.assertEqual(TARGETS[k],v)
        old,overlay,request=(read_yaml(OLD/(n+'.json')) for n in ('definition','overlay','request'))
        new={(t['unit_id'],t['evidence_id']):t for t in self.definition['targets']}
        for t in old['targets']:self.assertEqual(t,new[t['unit_id'],t['evidence_id']])
        self.assertEqual(old['criteria']['values'],{k:self.definition['criteria']['values'][k] for k in old['criteria']['values']})
        r=calculate_evidence(old,read_yaml(OLD/'crosslink.json'),overlay,request,self.packs,self.routes,self.catalog)
        self.assertEqual({t['unit_id']+'/'+t['evidence_id']:t['state'] for t in r['traces']},read_yaml(OLD/'expected-summary.json')['crosslink']['predicate_states'])
    def test_scenarios_replay(self):
        for scenario,expected in self.expected.items():
            with self.subTest(scenario=scenario):
                r=self.report(scenario)
                self.assertEqual(len(r['traces']),120)
                self.assertEqual({t['unit_id']+'/'+t['evidence_id']:t['state'] for t in r['traces']},expected['predicate_states'])
                self.assertEqual(sorted(a['unit_id'] for a in r['replay']['assessments'] if a['all_required_supported']),
                                 [] if scenario in ('normal','incomplete') else ['nr.ul.'+scenario])
                self.assertEqual(r['snapshot_digest'],_digest(self.snapshots[scenario]))
                self.assertEqual(r['replay'],replay_results(self.overlay,self.request,r['evidence_results'],self.packs,self.routes))
                validate_data(r['evidence_results'],'evidence-results')
                self.assertFalse(r['collection_authorized']);self.assertFalse(r['execution_authorized'])
        self.assertGreater(self.expected['incomplete']['result_counts']['unknown'],0)
    def test_sounding_missing_not_unobserved(self):
        r=self.report('srs-quality')
        self.assertEqual(self.val(self.measure(r,'srs-quality','e1','poor_or_confirmed_missing_srs_share')[0]),Fraction(2,5))
        self.assertEqual(self.val(self.measure(r,'srs-quality','e2','material_sounding_prediction_error_share')[0]),1)
        self.check_unknown('srs-quality',[('sound','srs_unresolved_occasions',1),('sched','srs_prediction_occasions',7)],('e1','e2'))
    def test_channel_variation_and_actual_estimate_aging(self):
        r=self.report('channel-aging')
        self.assertEqual(self.val(self.measure(r,'channel-aging','e1','change')),Fraction(45,100))
        m=self.measure(r,'channel-aging','e2','matched_age_strata')[0]
        self.assertEqual(self.val(m['age_difference']),18);self.assertEqual(self.val(m['prediction_error_increase']),6)
        self.check_unknown('channel-aging',[('rf','variation_lag_ms',6),('sound','age_applied_estimate_known',False)],('e1','e2'))
        self.check_unknown('channel-aging',[('harq','age_late_unresolved',1)],('e2',))
    def test_reference_selection_independent_link_and_confounders(self):
        self.check_unknown('pathloss-reference',[('power','ref_selected_identity','synthetic-other-reference'),
                                                 ('interf','ref_after_interference_dbm',[-88]*6)],('e1','e2'))
        self.check_unknown('pathloss-reference',[('conf','ref_switch_qualified',False)],('e2',))
    def test_rank_distinguishes_supported_and_measured_viable(self):
        r=self.report('ul-rank-low')
        self.assertEqual(self.val(self.measure(r,'ul-rank-low','e1','actual_layers_below_verified_viable_share')[0]),1)
        self.check_unknown('ul-rank-low',[('cap','layers_supported',[1]*6),('beam','spatial_beam_matched',False)],('e1','e2'))
        snap=deepcopy(self.snapshots['ul-rank-low']);self.edit(snap,'rf','spatial_min_layer_sinr_db',[0]*6,all_bins=True)
        self.assertEqual(self.state(self.run_case('ul-rank-low',snap),'ul-rank-low','e2'),'refuted')
    def test_repetition_is_not_harq(self):
        r=self.report('pusch-repetition');m=self.measure(r,'pusch-repetition','e2','repetition_resource_decomposition')[0]
        self.assertEqual(self.val(m['repetition_resource_share_increase']),Fraction(3,10))
        self.assertEqual(self.val(m['nonrep_efficiency_residual']),0)
        self.check_unknown('pusch-repetition',[('harq','rep_unresolved_occasions',1),('harq','rep_cost_unresolved',1)],('e1','e2'))
        snap=deepcopy(self.snapshots['pusch-repetition']);self.edit(snap,'harq','rep_cost_retx',1600);self.edit(snap,'harq','rep_cost_new',4400)
        self.assertEqual(self.state(self.run_case('pusch-repetition',snap),'pusch-repetition','e2'),'unknown')
    def test_timing_arrival_uncertainty_and_grant_population(self):
        r=self.report('timing-alignment')
        self.assertEqual(self.val(self.measure(r,'timing-alignment','e2','abnormal_timing_failure_excess')[0]),Fraction(35,100))
        self.check_unknown('timing-alignment',[('sync','timing_uncertainty_us',1),('ctrl','timing_abnormal_issued',99)],('e1','e2'))
        self.check_unknown('timing-alignment',[('sync','timing_error_us',[2]*6)],('e1',))
    def test_active_bwp_and_power_margin(self):
        self.check_unknown('narrow-ul-bwp',[('conf','bwp_configured_active_prbs',[49]*6),
                                           ('sched','bwp_ceiling_allocated_prbs',[51]*6)],('e1','e2'))
        snap=deepcopy(self.snapshots['narrow-ul-bwp']);self.edit(snap,'power','bwp_ceiling_margin_db',[0]*6,all_bins=True)
        self.assertEqual(self.state(self.run_case('narrow-ul-bwp',snap),'narrow-ul-bwp','e2'),'refuted')
    def test_carrier_inactive_is_not_unsupported(self):
        r=self.report('ul-ca-inactive');self.assertEqual(self.val(self.measure(r,'ul-ca-inactive','e2','actual_to_expected_additional_carrier_rate')[0]),0)
        self.assertEqual(self.state(r,'ul-ca-unsupported','e1'),'refuted')
        self.check_unknown('ul-ca-inactive',[('sched','ca_state_carrier','synthetic-other-carrier'),('rate','contrib_eligible_seconds',299)],('e1','e2'))
        r=self.report('ul-ca-unsupported');self.assertEqual(self.state(r,'ul-ca-inactive','e1'),'refuted')
        self.check_unknown('ul-ca-unsupported',[('cap','ca_capability_known',False),('cap','ca_ref_combo','synthetic-other-combo')],('e1','e2'))
    def test_device_comparable_cohorts_and_actual_capability(self):
        r=self.report('device-capability')
        self.assertEqual(self.val(self.measure(r,'device-capability','e2','matched_feature_cohort_gap')[0]['gap_to_observed_decline']),1)
        self.check_unknown('device-capability',[('cap','device_capability_known',False),('rf','device_supported_sinr_db',[25]*6)],('e1','e2'))
        self.check_unknown('device-capability',[('rate','device_lacking_bytes',300000000)],('e2',))
    def test_scope_typed_fields_and_lineage(self):
        snap=deepcopy(self.snapshots['srs-quality']);snap['sources'][0]['scope']['direction']='DL'
        with self.assertRaises(PackError):self.run_case('srs-quality',snap)
        snap=deepcopy(self.snapshots['srs-quality']);self.edit(snap,'sound','variation_similarity',[True]*6)
        with self.assertRaises(PackError):self.run_case('srs-quality',snap)
        self.check_unknown('srs-quality',[('sound','srs_expected_lineage','synthetic-v035-srs_expected-current-1'),('rf','srs_disparity_complete',False)],('e1','e2'))

if __name__=='__main__':unittest.main()

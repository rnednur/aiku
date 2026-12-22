"""Radio feature and connectivity calculation tests with adversarial normalized evidence."""
from copy import deepcopy
from fractions import Fraction
from pathlib import Path
import runpy
import unittest

from aiku.calculation import calculate_evidence,load_pilot_contracts
from aiku.calculation_v030 import TARGETS,CALCULATORS,FIELDS
from aiku.core import PackError,read_yaml,validate_data
from aiku.integration import _digest,replay_results

ROOT=Path(__file__).resolve().parents[1];EX=ROOT/'examples';FIX=EX/'evidence-calculation-v030'
R='nr.dl.low-rank';B='nr.dl.beam-quality';C='nr.dl.stale-csi'
W='nr.dl.narrow-bwp';S='nr.dl.scell-inactive';A='nr.dl.ca-unsupported'
D='nr.dl.device-capability';DC='nr.dl.secondary-leg-loss'

class RadioFeatureCalculationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.packs,cls.routes,cls.catalog=load_pilot_contracts(ROOT/'knowledge/packs/nr-dl-throughput',
            EX/'evidence-bindings/nr-dl-throughput-v023-catalog.yaml',EX/'capabilities/telecom-v0.9.yaml')
        cls.definition,cls.overlay,cls.request=(read_yaml(FIX/(n+'.json')) for n in ('definition','overlay','request'))
        cls.expected=read_yaml(FIX/'expected-summary.json')
        cls.scenarios={n:read_yaml(FIX/(n+'.json')) for n in cls.expected}

    def calculate(self,scenario='low-rank',snapshot=None,definition=None):
        return calculate_evidence(self.definition if definition is None else definition,
            self.scenarios[scenario] if snapshot is None else snapshot,self.overlay,self.request,
            self.packs,self.routes,self.catalog)

    def trace(self,report,uid,eid):
        return next(t for t in report['traces'] if (t['unit_id'],t['evidence_id'])==(uid,eid))

    def state(self,report,uid,eid):
        return self.trace(report,uid,eid)['state']

    def measure(self,report,uid,eid,name):
        n=self.trace(report,uid,eid)['measurements'][name]
        return Fraction(n['numerator'],n['denominator'])

    def change(self,scenario,source,field,value,phase='current',index=0,snapshot=None,all_bins=False):
        snap=deepcopy(self.scenarios[scenario]) if snapshot is None else snapshot
        env=next(s for s in snap['sources'] if s['source']['id'].endswith('.'+source))
        records=[r for r in env['records'] if r['phase']==phase]
        for record in records if all_bins else [records[index]]:
            record['values'][field]['value']=value
        return snap

    def unknown(self,scenario,source,field,value,unit,eid,**kwargs):
        r=self.calculate(scenario,self.change(scenario,source,field,value,**kwargs))
        self.assertEqual(self.state(r,unit,eid),'unknown')

    def test_target_pins_and_old_families(self):
        self.assertEqual(len(TARGETS),82);self.assertEqual(len(CALCULATORS),45)
        self.assertEqual(len({u for u,e in TARGETS}),20)
        self.assertEqual(len(FIELDS),17)
        new={(t['unit_id'],t['evidence_id']):t for t in self.definition['targets']}
        for dirname in ('evidence-calculation','evidence-calculation-v029'):
            old=EX/dirname;definition=read_yaml(old/'definition.json')
            for t in definition['targets']:
                self.assertEqual(t,new[t['unit_id'],t['evidence_id']])
            self.assertEqual(definition['criteria']['values'],
                {k:self.definition['criteria']['values'][k] for k in definition['criteria']['values']})
            overlay,req=(read_yaml(old/(n+'.json')) for n in ('overlay','request'))
            for scenario,expected in read_yaml(old/'expected-summary.json').items():
                report=calculate_evidence(definition,read_yaml(old/(scenario+'.json')),overlay,req,self.packs,self.routes,self.catalog)
                self.assertEqual({t['unit_id']+'/'+t['evidence_id']:t['state'] for t in report['traces']},expected['predicate_states'])

    def test_all_nine_scenarios_and_replay(self):
        expected={'low-rank':[R],'beam-quality':[B],'stale-csi':[C],'narrow-bwp':[W],
                  'scell-inactive':[S],'ca-limited':[A,D],'device-limited':[D],
                  'secondary-leg-loss':[DC],'incomplete':[]}
        for scenario,fully in expected.items():
            with self.subTest(scenario=scenario):
                r=self.calculate(scenario)
                self.assertEqual(len(r['traces']),82)
                self.assertEqual(len({t['calculator']['id'] for t in r['traces']}),45)
                self.assertEqual({t['unit_id']+'/'+t['evidence_id']:t['state'] for t in r['traces']},self.expected[scenario]['predicate_states'])
                self.assertEqual(sorted(a['unit_id'] for a in r['replay']['assessments'] if a['all_required_supported']),sorted(fully))
                self.assertEqual(r['snapshot_digest'],_digest(self.scenarios[scenario]))
                self.assertEqual(r['replay'],replay_results(self.overlay,self.request,r['evidence_results'],self.packs,self.routes))
                validate_data(r['evidence_results'],'evidence-results')
                self.assertFalse(r['collection_authorized']);self.assertFalse(r['execution_authorized'])
        self.assertEqual(self.expected['incomplete']['result_counts']['unknown'],14)

    def test_rank_medians_and_configured_limits(self):
        r=self.calculate()
        self.assertEqual(self.measure(r,R,'e1','current'),2)
        self.assertEqual(self.measure(r,R,'e1','baseline'),4)
        self.assertEqual(self.measure(r,R,'e2','current'),2)
        self.assertEqual(self.measure(r,R,'e3','supported_layers'),4)
        self.unknown('low-rank','sched','scheduled_rank_count',99,R,'e1')
        self.unknown('low-rank','rf','ri_complete',False,R,'e2')
        self.unknown('low-rank','rf','rank_stratum_matched',False,R,'e1')
        self.unknown('low-rank','cap','supported_layers',2,R,'e1',all_bins=True)
        snap=self.change('low-rank','conf','configured_layers',2,all_bins=True)
        self.assertEqual(self.state(self.calculate('low-rank',snap),R,'e3'),'refuted')
        self.unknown('low-rank','cap','capability_complete',False,R,'e3')

    def test_beam_events_are_conditional_outcomes_not_cause(self):
        r=self.calculate('beam-quality')
        self.assertEqual(self.measure(r,B,'e1','event_impairment_fraction'),Fraction(4,5))
        self.assertEqual(self.measure(r,B,'e1','non_event_impairment_fraction'),Fraction(1,5))
        self.assertEqual(self.measure(r,B,'e2','current'),10)
        self.assertEqual(self.measure(r,B,'e2','baseline'),1)
        self.unknown('beam-quality','rate','beam_event_impaired_intervals',15,B,'e1')
        self.unknown('beam-quality','beam','beam_event_intervals',0,B,'e1')
        self.unknown('beam-quality','beam','actual_data_beam_qualified',False,B,'e2')
        self.unknown('beam-quality','rf','alternate_beam_quality_db',[1,2],B,'e2')
        self.unknown('beam-quality','spatial','matched_location_band_device',False,B,'e2')

    def test_csi_applied_timestamp_and_fixed_lag(self):
        r=self.calculate('stale-csi')
        self.assertEqual(self.measure(r,C,'e1','current'),30)
        self.assertEqual(self.measure(r,C,'e1','baseline'),5)
        self.assertEqual(self.measure(r,C,'e2','fixed_pair_lag'),10)
        self.assertEqual(self.measure(r,C,'e2','change'),6)
        self.assertEqual(self.measure(r,C,'e3','current'),Fraction(1,4))
        self.unknown('stale-csi','rf','csi_age_join_qualified',False,C,'e1')
        self.unknown('stale-csi','rf','csi_age_eligible_count',7,C,'e1')
        self.unknown('stale-csi','rf','channel_sample_lag_ms',20,C,'e2')
        self.unknown('stale-csi','rf','channel_pairs_complete',False,C,'e2')
        # Reusing a lineage token across phases, even if both independent sources agree.
        token='synthetic-v030-csi-current-0'
        snap=self.change('stale-csi','rf','csi_age_lineage',token,phase='baseline')
        snap=self.change('stale-csi','sched','csi_age_lineage',token,phase='baseline',snapshot=snap)
        self.assertEqual(self.state(self.calculate('stale-csi',snap),C,'e1'),'unknown')

    def test_bwp_effective_and_wider_eligible_not_nominal_carrier(self):
        r=self.calculate('narrow-bwp')
        self.assertEqual(self.measure(r,W,'e1','expected_prbs'),100)
        self.assertEqual(self.measure(r,W,'e2','configured_wide_prbs'),100)
        self.assertEqual(self.measure(r,W,'e1','narrow_bin_fraction'),1)
        self.unknown('narrow-bwp','sched','active_bwp_prbs',100,W,'e1')
        self.unknown('narrow-bwp','sched','bwp_state_complete',False,W,'e1')
        self.unknown('narrow-bwp','cap','bwp_compatible',False,W,'e1')
        self.unknown('narrow-bwp','conf','configured_wide_bwp_prbs',200,W,'e2',all_bins=True)
        snap=self.change('narrow-bwp','conf','wide_bwp_eligible',False,all_bins=True)
        self.assertEqual(self.state(self.calculate('narrow-bwp',snap),W,'e2'),'refuted')

    def test_scell_actual_state_backlog_and_signal_quality(self):
        r=self.calculate('scell-inactive')
        self.assertEqual(self.measure(r,S,'e2','qualified_inactive_bin_fraction'),1)
        self.assertEqual(self.measure(r,S,'e3','current_rsrp_median'),-89)
        self.assertEqual(self.measure(r,S,'e3','current_sinr_median'),14)
        self.unknown('scell-inactive','sched','scell_backlogged_data_bytes',1,S,'e2')
        self.unknown('scell-inactive','demand','scell_backlogged_seconds',0,S,'e2')
        self.unknown('scell-inactive','sched','scell_scheduled_backlogged_seconds',20,S,'e2')
        self.unknown('scell-inactive','conf','scell_configured_eligible',False,S,'e2',all_bins=True)
        snap=self.change('scell-inactive','rf','scell_sinr_samples',[-2]*6,all_bins=True)
        self.assertEqual(self.state(self.calculate('scell-inactive',snap),S,'e3'),'refuted')
        self.unknown('scell-inactive','beam','scell_measurement_qualified',False,S,'e3')
        self.unknown('scell-inactive','rf','scell_context','synthetic-wrong-carrier',S,'e3')

    def test_ca_absence_requires_complete_applicable_exchange(self):
        r=self.calculate('ca-limited')
        self.assertEqual(self.state(r,A,'e1'),'supported')
        self.assertEqual(self.state(r,S,'e1'),'refuted')
        self.unknown('ca-limited','cap','capability_complete',False,A,'e1',all_bins=True)
        self.unknown('ca-limited','cap','desired_combo','synthetic-other',A,'e1')
        snap=self.change('ca-limited','cap','combo_supported',True,all_bins=True)
        self.assertEqual(self.state(self.calculate('ca-limited',snap),A,'e1'),'refuted')

    def test_cohort_match_and_independent_source_routes(self):
        r=self.calculate('device-limited')
        self.assertEqual(self.measure(r,D,'e2','target_drop'),Fraction(1,2))
        self.assertEqual(self.measure(r,D,'e2','peer_drop'),0)
        self.assertEqual(self.measure(r,D,'e2','peer_current'),80)
        self.unknown('device-limited','rate','peer_active_seconds',0,D,'e2')
        self.unknown('device-limited','cap','distinct_capability_cohorts',False,D,'e2')
        snap=self.change('device-limited','spatial','device_peer_spatial_matched',False)
        r=self.calculate('device-limited',snap)
        self.assertEqual(self.state(r,A,'e2'),'unknown')
        self.assertEqual(self.state(r,D,'e2'),'supported')
        snap=self.change('device-limited','rate','peer_payload_bytes',1500000000,all_bins=True)
        self.assertEqual(self.state(self.calculate('device-limited',snap),D,'e2'),'unknown')

    def test_feature_envelope_exact_not_observed_throughput(self):
        r=self.calculate('device-limited')
        # 120000 RE/s × 150 PRB × 4 layers × 6 bits × 0.9 / 1e6.
        self.assertEqual(self.measure(r,D,'e1','target_ceiling'),Fraction(1944,5))
        self.assertEqual(self.measure(r,D,'e1','peer_ceiling'),Fraction(2592,5))
        self.assertEqual(self.measure(r,D,'e1','relative_deficit'),Fraction(1,4))
        self.unknown('device-limited','cap','simultaneous_features_qualified',False,D,'e1',all_bins=True)
        self.unknown('device-limited','cap','target_cap_layers',[4],D,'e1',all_bins=True)
        self.unknown('device-limited','cap','target_code_rate_permille',[1001,900],D,'e1',all_bins=True)
        self.unknown('device-limited','conf','data_re_per_prb_second',[0,120000],D,'e1',all_bins=True)

    def test_secondary_leg_not_scell_and_actual_prior_delivery(self):
        r=self.calculate('secondary-leg-loss')
        self.assertEqual(self.measure(r,DC,'e1','aligned_loss_fraction'),Fraction(4,5))
        self.assertEqual(self.measure(r,DC,'e2','baseline_secondary_unique_bytes'),1800000000)
        self.assertEqual(self.state(r,S,'e2'),'refuted')
        self.unknown('secondary-leg-loss','mob','dc_event_order_qualified',False,DC,'e1')
        self.unknown('secondary-leg-loss','paths','secondary_unique_bytes',1,DC,'e1')
        self.unknown('secondary-leg-loss','paths','secondary_unique_bytes',4000000000,DC,'e1',phase='baseline')
        self.unknown('secondary-leg-loss','rate','dc_aligned_loss_intervals',15,DC,'e1')
        self.unknown('secondary-leg-loss','cap','capability_complete',False,DC,'e2',phase='baseline')
        self.unknown('secondary-leg-loss','paths','dc_path_complete',False,DC,'e2',phase='baseline')

    def test_version_and_type_rejection(self):
        wrong=deepcopy(self.definition);wrong['version']='0.2.0'
        with self.assertRaises(PackError):self.calculate(definition=wrong)
        wrong=deepcopy(self.definition);wrong['targets'][0]['calculator']['id']='synthetic.calculator.dl.rank_low'
        with self.assertRaises(PackError):self.calculate(definition=wrong)
        for scenario,source,field,value in [
            ('low-rank','rf','ri_histogram',[1,2]),
            ('low-rank','sched','scheduled_layer_histogram',[True]*8),
            ('device-limited','cap','peer_cap_layers',[4.5,4]),
            ('stale-csi','rf','channel_change_db',[-1,1]),
        ]:
            with self.subTest(field=field),self.assertRaises(PackError):
                self.calculate(scenario,self.change(scenario,source,field,value))

    def test_reproducible_artifacts(self):
        generated=runpy.run_path(str(ROOT/'scripts/build_dl_calculation_v030.py'))['build']()
        self.assertEqual(set(generated),{p.name for p in FIX.glob('*.json')})
        for n,data in generated.items():self.assertEqual(data,read_yaml(FIX/n))

if __name__=='__main__':unittest.main()

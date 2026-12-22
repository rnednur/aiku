"""Numerical, lineage, censoring and incompatible-input tests for v0.31."""
from copy import deepcopy
from fractions import Fraction
from pathlib import Path
import runpy
import unittest

from aiku.calculation import calculate_evidence,load_pilot_contracts
from aiku.calculation_v031 import TARGETS,CALCULATORS,FIELDS
from aiku.core import PackError,read_yaml,validate_data
from aiku.integration import _digest,replay_results

ROOT=Path(__file__).resolve().parents[1];EX=ROOT/'examples';FIX=EX/'evidence-calculation-v031'
I='nr.dl.interference';T='nr.dl.tdd-crosslink';D='nr.dl.drx-latency';G='nr.dl.measurement-gap'
H='nr.dl.handover-interruption';P='nr.dl.pingpong'


class TemporalCalculationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.packs,cls.routes,cls.catalog=load_pilot_contracts(ROOT/'knowledge/packs/nr-dl-throughput',
            EX/'evidence-bindings/nr-dl-throughput-v023-catalog.yaml',EX/'capabilities/telecom-v0.9.yaml')
        cls.definition,cls.overlay,cls.request=(read_yaml(FIX/(n+'.json')) for n in ('definition','overlay','request'))
        cls.expected=read_yaml(FIX/'expected-summary.json')
        cls.scenarios={n:read_yaml(FIX/(n+'.json')) for n in cls.expected}

    def calculate(self,scenario='interference',snapshot=None,definition=None):
        return calculate_evidence(self.definition if definition is None else definition,
            self.scenarios[scenario] if snapshot is None else snapshot,self.overlay,self.request,
            self.packs,self.routes,self.catalog)

    def trace(self,report,uid,eid):
        return next(t for t in report['traces'] if (t['unit_id'],t['evidence_id'])==(uid,eid))

    def state(self,report,uid,eid):return self.trace(report,uid,eid)['state']
    def read_metric(self,datum):return Fraction(datum['numerator'],datum['denominator'])
    def measure(self,report,uid,eid,name):return self.read_metric(self.trace(report,uid,eid)['measurements'][name])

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

    def test_exact_target_coverage_previous_pins_and_replay(self):
        self.assertEqual(len(TARGETS),106);self.assertEqual(len(CALCULATORS),57)
        self.assertEqual(len({u for u,e in TARGETS}),26);self.assertEqual(len(FIELDS),20)
        targets={(t['unit_id'],t['evidence_id']):t for t in self.definition['targets']}
        for dirname,scenario in [('evidence-calculation','congestion'),
                  ('evidence-calculation-v029','aggressive-mcs'),('evidence-calculation-v030','low-rank')]:
            old=EX/dirname;definition=read_yaml(old/'definition.json')
            for t in definition['targets']:self.assertEqual(t,targets[t['unit_id'],t['evidence_id']])
            self.assertEqual(definition['criteria']['values'],
                {k:self.definition['criteria']['values'][k] for k in definition['criteria']['values']})
            overlay,req=(read_yaml(old/(n+'.json')) for n in ('overlay','request'))
            expected=read_yaml(old/'expected-summary.json')[scenario]['predicate_states']
            r=calculate_evidence(definition,read_yaml(old/(scenario+'.json')),overlay,req,self.packs,self.routes,self.catalog)
            self.assertEqual({t['unit_id']+'/'+t['evidence_id']:t['state'] for t in r['traces']},expected)

    def test_seven_scenarios_and_typed_replay(self):
        expected={'interference':[I],'tdd-crosslink':[T],'drx-latency':[D],'measurement-gap':[G],
                  'handover-interruption':[H],'pingpong':[P],'incomplete':[]}
        for scenario,units in expected.items():
            with self.subTest(scenario=scenario):
                r=self.calculate(scenario)
                self.assertEqual(len(r['traces']),106)
                self.assertEqual(len({t['calculator']['id'] for t in r['traces']}),57)
                self.assertEqual({t['unit_id']+'/'+t['evidence_id']:t['state'] for t in r['traces']},self.expected[scenario]['predicate_states'])
                self.assertEqual(sorted(a['unit_id'] for a in r['replay']['assessments'] if a['all_required_supported']),units)
                self.assertEqual(r['snapshot_digest'],_digest(self.scenarios[scenario]))
                self.assertEqual(r['replay'],replay_results(self.overlay,self.request,r['evidence_results'],self.packs,self.routes))
                validate_data(r['evidence_results'],'evidence-results')
                self.assertFalse(r['collection_authorized']);self.assertFalse(r['execution_authorized'])
        self.assertEqual(self.expected['incomplete']['result_counts']['unknown'],12)

    def test_serving_sinr_stable_power_and_matching(self):
        r=self.calculate()
        self.assertEqual(self.measure(r,I,'e1','current'),5)
        self.assertEqual(self.measure(r,I,'e1','baseline'),15)
        self.assertEqual(self.measure(r,I,'e1','change'),10)
        self.assertEqual(self.measure(r,I,'e2','absolute_change'),0)
        self.unknown('interference','rf','reference_signal_type','synthetic-different-reference',I,'e1')
        self.unknown('interference','rf','serving_rf_compare_qualified',False,I,'e2')
        self.unknown('interference','rf','serving_sinr_db_samples',[5,6],I,'e1')
        snap=self.change('interference','rf','rsrp_dbm_samples',[-110]*6,all_bins=True)
        self.assertEqual(self.state(self.calculate('interference',snap),I,'e2'),'refuted')

    def test_neighbor_correlation_exact_and_independent_qualification(self):
        r=self.calculate()
        details=self.trace(r,I,'e3')['measurements']
        self.assertEqual(details['per_bin_correlations'][0]['sinr_sign'],-1)
        self.assertEqual(details['per_bin_correlations'][0]['undesired_sign'],1)
        self.assertEqual(self.read_metric(details['per_bin_correlations'][0]['undesired_r_squared']),1)
        self.assertEqual(self.measure(r,I,'e3','qualified_correlated_bin_fraction'),1)
        self.unknown('interference','sched','neighbor_load_fraction',[.5]*8,I,'e3')
        self.unknown('interference','demand','neighbor_compare_backlog_fraction',[.1,.9]*4,I,'e3')
        self.unknown('interference','topo','neighbor_cochannel_plausible',False,I,'e3')
        self.unknown('interference','spatial','neighbor_corr_complete',False,I,'e3')
        self.unknown('interference','interf','neighbor_corr_lineage','synthetic-wrong-pair',I,'e3')
        snap=self.change('interference','rf','neighbor_serving_sinr_db',[1,2,3,4,5,6,7,8],all_bins=True)
        self.assertEqual(self.state(self.calculate('interference',snap),I,'e3'),'refuted')

    def test_tdd_effective_pattern_direction_and_clock(self):
        r=self.calculate('tdd-crosslink')
        m=self.trace(r,T,'e1')['measurements']
        self.assertEqual(m['opposite_symbol_counts'],[30]*3)
        self.assertEqual(self.read_metric(m['per_bin_opposite_fraction'][0]),Fraction(1,2))
        self.assertEqual(self.measure(r,T,'e2','event_impairment_fraction'),Fraction(4,5))
        self.assertEqual(self.measure(r,T,'e2','non_event_impairment_fraction'),Fraction(1,5))
        self.unknown('tdd-crosslink','sync','tdd_clock_uncertainty_us',2,T,'e1')
        self.unknown('tdd-crosslink','sync','tdd_clock_uncertainty_us',2,T,'e2')
        self.unknown('tdd-crosslink','topo','tdd_grid_qualified',False,T,'e2')
        self.unknown('tdd-crosslink','conf','tdd_neighbor_directions',[1]*80,T,'e1')
        self.unknown('tdd-crosslink','sched','tdd_neighbor_actual_tx',[1]*80,T,'e2')
        self.unknown('tdd-crosslink','interf','tdd_interference_events',[1]*80,T,'e2')
        self.unknown('tdd-crosslink','sched','tdd_actual_tx_complete',False,T,'e2')
        snap=self.change('tdd-crosslink','sched','tdd_neighbor_actual_tx',[0]*80,all_bins=True)
        self.assertEqual(self.state(self.calculate('tdd-crosslink',snap),T,'e2'),'unknown')
        self.assertEqual(self.state(self.calculate('tdd-crosslink',snap),T,'e1'),'supported')

    def test_drx_conditioned_on_actual_backlog_and_monitoring(self):
        r=self.calculate('drx-latency')
        self.assertEqual(self.measure(r,D,'e1','excess'),Fraction(3,5))
        self.assertEqual(self.measure(r,D,'e3','change'),20)
        self.unknown('drx-latency','ctrl','drx_complete',False,D,'e1')
        self.unknown('drx-latency','sched','drx_event_impaired',15,D,'e1')
        self.unknown('drx-latency','demand','drx_eligible',99,D,'e1')
        self.unknown('drx-latency','conf','drx_configured',False,D,'e1',all_bins=True)
        self.unknown('drx-latency','demand','backlogged_bearer_seconds',0,D,'e1',all_bins=True)
        # Complete group counts but insufficient inactive exposure.
        snap=None
        for source in ('sched','ctrl'):
            for field,val in [('drx_event',5),('drx_event_impaired',2)]:
                snap=self.change('drx-latency',source,field,val,snapshot=snap)
        self.assertEqual(self.state(self.calculate('drx-latency',snap),D,'e1'),'unknown')

    def test_measurement_gap_joint_observations_and_capability(self):
        r=self.calculate('measurement-gap')
        self.assertEqual(self.measure(r,G,'e1','excess'),Fraction(3,5))
        self.assertEqual(self.state(r,G,'e2'),'supported')
        self.unknown('measurement-gap','mob','gap_event',19,G,'e1')
        self.unknown('measurement-gap','rate','gap_event_impaired',15,G,'e1')
        self.unknown('measurement-gap','ctrl','gap_complete',False,G,'e1')
        self.unknown('measurement-gap','cap','capability_complete',False,G,'e2',all_bins=True)
        snap=self.change('measurement-gap','cap','gap_interrupts_serving',False,all_bins=True)
        self.assertEqual(self.state(self.calculate('measurement-gap',snap),G,'e2'),'refuted')

    def test_handover_interruption_vs_event_frequency(self):
        r=self.calculate('handover-interruption')
        self.assertEqual(self.measure(r,H,'e1','event_impairment_fraction'),Fraction(4,5))
        self.assertEqual(self.measure(r,H,'e2','current'),24)
        self.assertEqual(self.measure(r,H,'e2','baseline'),12)
        self.unknown('handover-interruption','mob','completed_serving_changes',19,H,'e1')
        self.unknown('handover-interruption','mob','eligible_mobility_ue_seconds',0,H,'e2')
        self.unknown('handover-interruption','rate','ho_complete',False,H,'e1')
        self.unknown('handover-interruption','mob','ho_trace_complete',False,H,'e2')

    def test_pingpong_actual_qualified_return_and_motion_uncertainty(self):
        r=self.calculate('pingpong')
        self.assertEqual(self.measure(r,P,'e1','current'),Fraction(9,20))
        self.assertEqual(self.measure(r,P,'e1','baseline'),Fraction(1,20))
        self.assertEqual(self.measure(r,P,'e1','change'),Fraction(2,5))
        self.assertEqual(self.measure(r,P,'e3','certain_low_motion_bin_fraction'),1)
        self.unknown('pingpong','mob','pingpong_followup_seconds',30,P,'e1')
        self.unknown('pingpong','mob','pingpong_outward_changes',19,P,'e1')
        self.unknown('pingpong','mob','pingpong_complete',False,P,'e1')
        self.unknown('pingpong','mob','pingpong_return_seconds',[100]+[0]*19,P,'e1')
        self.unknown('pingpong','mob','pingpong_lineage','synthetic-v031-return-current-0',P,'e1',phase='baseline')
        self.unknown('pingpong','spatial','motion_displacement_uncertainty_m',[100]*6,P,'e3')
        snap=self.change('pingpong','spatial','motion_speed_mps',[1.5]*6,all_bins=True)
        self.assertEqual(self.state(self.calculate('pingpong',snap),P,'e3'),'unknown')
        snap=self.change('pingpong','spatial','motion_speed_mps',[5]*6,all_bins=True)
        self.assertEqual(self.state(self.calculate('pingpong',snap),P,'e3'),'refuted')

    def test_conditional_pooled_and_bin_consistency(self):
        # One large event-heavy bin supports; two ordinary bins refute. The
        # pooled result must not override disagreement with sustained-bin evidence.
        snap=None
        for code,values in [('mob',{'ho_eligible':1000,'ho_event':200,'ho_event_impaired':160,'completed_serving_changes':200}),
                            ('rate',{'ho_eligible':1000,'ho_event':200,'ho_event_impaired':160,'ho_impaired':320})]:
            for f,v in values.items():snap=self.change('interference',code,f,v,snapshot=snap)
        self.assertEqual(self.state(self.calculate('interference',snap),H,'e1'),'unknown')

    def test_type_and_definition_version_rejection(self):
        wrong=deepcopy(self.definition);wrong['version']='0.3.0'
        with self.assertRaises(PackError):self.calculate(definition=wrong)
        for scenario,code,field,value in [
            ('interference','sched','neighbor_load_fraction',[1.1]*8),
            ('tdd-crosslink','sched','tdd_neighbor_directions',[3]*80),
            ('tdd-crosslink','interf','tdd_interference_events',[2]*80),
            ('tdd-crosslink','sched','tdd_victim_dl_observed',[True]*80),
            ('pingpong','mob','pingpong_return_seconds',[-1]*20),
        ]:
            with self.subTest(field=field),self.assertRaises(PackError):
                self.calculate(scenario,self.change(scenario,code,field,value))

    def test_reproducibility(self):
        generated=runpy.run_path(str(ROOT/'scripts/build_dl_calculation_v031.py'))['build']()
        self.assertEqual(set(generated),{p.name for p in FIX.glob('*.json')})
        for n,data in generated.items():self.assertEqual(data,read_yaml(FIX/n))


if __name__=='__main__':unittest.main()

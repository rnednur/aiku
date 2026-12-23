"""UL exact bindings, arithmetic, negative-path behavior and direction isolation."""
from copy import deepcopy
from fractions import Fraction
from pathlib import Path
import unittest

from aiku.calculation import calculate_evidence,load_pilot_contracts,QualifiedBins
from aiku.calculation_v033 import TARGETS,CALCULATORS,FIELDS,CALC_PREFIX
from aiku.core import PackError,read_yaml,validate_data
from aiku.integration import _digest,_key,compile_plan,replay_results

ROOT=Path(__file__).resolve().parents[1];EX=ROOT/'examples';FIX=EX/'evidence-calculation-v033'
def uid(slug):return 'nr.ul.'+slug

class ULCalculationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.packs,cls.routes,cls.catalog=load_pilot_contracts(ROOT/'knowledge/packs/nr-ul-throughput',
            EX/'evidence-bindings/nr-ul-throughput-v023-catalog.yaml',EX/'capabilities/telecom-v0.9.yaml')
        cls.definition,cls.overlay,cls.request=(read_yaml(FIX/(n+'.json')) for n in ('definition','overlay','request'))
        cls.expected=read_yaml(FIX/'expected-summary.json')
        cls.snapshots={n:read_yaml(FIX/(n+'.json')) for n in cls.expected}
        cls.reports={}
    def run_case(self,scenario,snapshot=None,definition=None,overlay=None,request=None):
        return calculate_evidence(self.definition if definition is None else definition,
            self.snapshots[scenario] if snapshot is None else snapshot,self.overlay if overlay is None else overlay,
            self.request if request is None else request,self.packs,self.routes,self.catalog)
    def report(self,scenario):
        if scenario not in self.reports:self.reports[scenario]=self.run_case(scenario)
        return self.reports[scenario]
    def trace(self,r,slug,eid):
        return next(t for t in r['traces'] if (t['unit_id'],t['evidence_id'])==(uid(slug),eid))
    def state(self,r,slug,eid):return self.trace(r,slug,eid)['state']
    def value(self,d):return Fraction(d['numerator'],d['denominator'])
    def metric(self,r,slug,eid,k):return self.value(self.trace(r,slug,eid)['measurements'][k])
    def modify(self,snap,code,field,val,phase='current',all_bins=False):
        source=next(s for s in snap['sources'] if s['source']['id'].endswith('.'+code))
        bins=[r for r in source['records'] if r['phase']==phase]
        for row in bins if all_bins else bins[:1]:
            if val is None:row['values'].pop(field)
            else:row['values'][field]['value']=val
        return snap
    def test_exact_ul_route_coverage(self):
        pack=next(iter(self.packs.values()))
        required={(u,e['id']) for u,v in pack.units.items() for e in v['evidence'] if e['required']}
        self.assertEqual(len(required),203)
        self.assertEqual(len(pack.units),48)
        selected={u for u,e in TARGETS}
        self.assertEqual(set(TARGETS),{(u,e) for u,e in required if u in selected})
        self.assertEqual((len(TARGETS),len(CALCULATORS),len(FIELDS),len(selected)),(36,23,10,8))
        self.assertTrue(all(t['calculator']['id'].startswith(CALC_PREFIX) for t in self.definition['targets']))
        self.assertTrue(all(r['scope']['direction']=='UL' for r in self.request['requests']))
    def test_scenario_isolation_and_review_only_replay(self):
        for scenario,expected in self.expected.items():
            with self.subTest(scenario=scenario):
                r=self.report(scenario)
                self.assertEqual(len(r['traces']),36)
                self.assertEqual({t['unit_id']+'/'+t['evidence_id']:t['state'] for t in r['traces']},expected['predicate_states'])
                actual=sorted(a['unit_id'] for a in r['replay']['assessments'] if a['all_required_supported'])
                self.assertEqual(actual,[] if scenario in ('normal','incomplete') else [uid(scenario)])
                self.assertEqual(r['snapshot_digest'],_digest(self.snapshots[scenario]))
                self.assertEqual(r['replay'],replay_results(self.overlay,self.request,r['evidence_results'],self.packs,self.routes))
                validate_data(r['evidence_results'],'evidence-results')
                self.assertFalse(r['collection_authorized']);self.assertFalse(r['execution_authorized'])
        self.assertEqual(self.expected['incomplete']['result_counts']['unknown'],14)
    def test_power_margin_psd_and_actual_phr(self):
        r=self.report('power-limited')
        self.assertEqual(self.metric(r,'power-limited','symptom','current_goodput'),20)
        self.assertEqual(self.metric(r,'power-limited','symptom','baseline_goodput'),40)
        m=self.trace(r,'power-limited','e2')['measurements']['paired_allocation_comparisons'][0]
        self.assertEqual(self.value(m['paired_psd_drop']),5)
        self.assertEqual(self.value(m['constrained_stable_tx_share']),1)
        snap=deepcopy(self.snapshots['power-limited'])
        self.modify(snap,'power','tx_ceiling_dbm',[20]*6)
        self.modify(snap,'rate','psd_pairs',7)
        self.modify(snap,'power','phr_actual_applicable',False)
        r=self.run_case('power-limited',snap)
        for e in ('e1','e2','e3'):self.assertEqual(self.state(r,'power-limited',e),'unknown')
        snap=deepcopy(self.snapshots['power-limited'])
        self.modify(snap,'power','phr_age_ms',[41]*6)
        self.assertEqual(self.state(self.run_case('power-limited',snap),'power-limited','e3'),'unknown')
    def test_prb_and_joint_queue_exposure(self):
        r=self.report('ul-prb-congestion')
        self.assertEqual(self.value(self.trace(r,'ul-prb-congestion','e1')['measurements']['utilization_per_bin'][0]),Fraction(19,20))
        self.assertEqual(self.value(self.trace(r,'ul-prb-congestion','e2')['measurements']['joint_exposure'][0]),Fraction(49,60))
        snap=deepcopy(self.snapshots['ul-prb-congestion'])
        self.modify(snap,'sched','allocated_prb_symbols',10001)
        self.modify(snap,'demand','multiue_backlogged_occupied_seconds',270)
        r=self.run_case('ul-prb-congestion',snap)
        for e in ('e1','e2'):self.assertEqual(self.state(r,'ul-prb-congestion',e),'unknown')
        r=self.report('grant-underallocation')
        self.assertEqual(self.metric(r,'grant-underallocation','e1','change'),Fraction(1,2))
        snap=deepcopy(self.snapshots['grant-underallocation'])
        self.modify(snap,'sched','grant_backlogged_seconds',269)
        self.modify(snap,'sched','queue_headroom_opportunities',31)
        self.modify(snap,'demand','ue_queue_authorized',False)
        self.modify(snap,'conf','resource_definition','synthetic-unrelated-eligible-resources')
        r=self.run_case('grant-underallocation',snap)
        for e in ('e1','e2','e3','e4'):self.assertEqual(self.state(r,'grant-underallocation',e),'unknown')
    def test_interference_distinct_from_desired_signal(self):
        r=self.report('interference')
        self.assertEqual(self.metric(r,'interference','e1','change'),10)
        self.assertEqual(self.trace(r,'interference','e1')['measurements']['current']['unit'],'dBm')
        self.assertEqual(self.trace(r,'interference','e1')['measurements']['change']['unit'],'dB')
        self.assertEqual(self.metric(r,'interference','e3','change'),9)
        snap=deepcopy(self.snapshots['interference'])
        self.modify(snap,'power','signal_tx_dbm',[20]*6)
        self.modify(snap,'rf','rx_sinr_db',[1])
        r=self.run_case('interference',snap)
        self.assertEqual(self.state(r,'interference','e2'),'unknown');self.assertEqual(self.state(r,'interference','e3'),'unknown')
        self.assertEqual(self.state(r,'interference','e1'),'supported')
    def test_harq_dtx_and_repetition_are_not_retx(self):
        r=self.report('harq-retransmission')
        self.assertEqual(self.metric(r,'harq-retransmission','e1','current'),Fraction(2,5))
        self.assertEqual(self.metric(r,'harq-retransmission','e3','current'),Fraction(5,19))
        self.assertEqual(self.trace(r,'harq-retransmission','e3')['measurements']['separately_excluded_dtx_counts'],[15,15])
        snap=deepcopy(self.snapshots['harq-retransmission'])
        self.modify(snap,'harq','retx_unresolved',1)
        self.modify(snap,'harq','retx_payload_repetition',501)
        self.modify(snap,'harq','first_unresolved',1)
        r=self.run_case('harq-retransmission',snap)
        for e in ('e1','e2','e3'):self.assertEqual(self.state(r,'harq-retransmission',e),'unknown')
        # Repartition increased configured repetitions, not retransmissions.
        snap=deepcopy(self.snapshots['harq-retransmission'])
        self.modify(snap,'harq','retx_repeat',1000,all_bins=True)
        self.modify(snap,'harq','retx_configured_repetition',3500,all_bins=True)
        self.assertEqual(self.state(self.run_case('harq-retransmission',snap),'harq-retransmission','e1'),'refuted')
    def test_sr_pending_and_first_useful_grant_alignment(self):
        r=self.report('sr-delay')
        self.assertEqual(self.metric(r,'sr-delay','e1','change'),30)
        m=self.trace(r,'sr-delay','e2')['measurements']['paired_sr_grant_bins'][0]
        self.assertEqual(self.value(m['non_sr_residual_change']),0)
        snap=deepcopy(self.snapshots['sr-delay'])
        self.modify(snap,'demand','sr_new_backlog_events',7)
        self.modify(snap,'ctrl','sr_grant_pending_ms',[60]*6)
        r=self.run_case('sr-delay',snap)
        self.assertEqual(self.state(r,'sr-delay','e1'),'unknown');self.assertEqual(self.state(r,'sr-delay','e2'),'unknown')
    def test_bsr_quantization_timing_and_lcg(self):
        snap=deepcopy(self.snapshots['bsr-stale'])
        self.modify(snap,'demand','bsr_queue_bytes',[650]*6,all_bins=True)
        r=self.run_case('bsr-stale',snap)
        self.assertEqual(self.state(r,'bsr-stale','e1'),'supported')
        self.assertEqual(self.state(r,'bsr-stale','e2'),'refuted')
        self.modify(snap,'ctrl','bsr_lcg_applicable',False)
        self.assertEqual(self.state(self.run_case('bsr-stale',snap),'bsr-stale','e2'),'unknown')
    def test_missing_grant_cannot_be_inferred_from_no_pusch(self):
        r=self.report('missed-ul-grant')
        self.assertEqual(self.value(self.trace(r,'missed-ul-grant','e2')['measurements']['verified_failed_grant_share'][0]),Fraction(1,5))
        snap=deepcopy(self.snapshots['missed-ul-grant'])
        self.modify(snap,'ctrl','unresolved_grants',1)
        r=self.run_case('missed-ul-grant',snap)
        for e in ('e1','e2'):self.assertEqual(self.state(r,'missed-ul-grant',e),'unknown')
        snap=deepcopy(self.snapshots['missed-ul-grant'])
        self.modify(snap,'sched','failed_grant_unresolved',1)
        r=self.run_case('missed-ul-grant',snap)
        self.assertEqual(self.state(r,'missed-ul-grant','e1'),'supported');self.assertEqual(self.state(r,'missed-ul-grant','e2'),'unknown')
    def test_wrong_direction_recipe_family_and_typed_field_rejected(self):
        snap=deepcopy(self.snapshots['normal'])
        snap['sources'][0]['scope']['direction']='DL'
        with self.assertRaises(PackError):self.run_case('normal',snap)
        definition=deepcopy(self.definition);definition['targets'][0]['calculator']['id']='synthetic.calculator.dl.throughput_drop'
        with self.assertRaises(PackError):self.run_case('normal',definition=definition)
        snap=deepcopy(self.snapshots['power-limited'])
        self.modify(snap,'power','tx_dbm',[True]*6)
        with self.assertRaises(PackError):self.run_case('power-limited',snap)
        plan=compile_plan(self.overlay,self.request,self.packs,self.routes)
        declared={_key(s['source']):s for s in self.definition['sources']}
        with self.assertRaisesRegex(PackError,'exact DL comparison scope'):
            QualifiedBins(self.snapshots['normal'],plan,self.definition,declared,FIELDS,'calculation-snapshot-v033')
    def test_alignment_quality_and_duplicate_lineage(self):
        snap=deepcopy(self.snapshots['power-limited'])
        self.modify(snap,'sched','tx_context','synthetic-unrelated-scope')
        self.modify(snap,'rate','psd_complete',False)
        self.modify(snap,'power','phr_lineage','synthetic-v033-phr-current-1')
        r=self.run_case('power-limited',snap)
        for e in ('e1','e2','e3'):self.assertEqual(self.state(r,'power-limited',e),'unknown')

if __name__=='__main__':unittest.main()

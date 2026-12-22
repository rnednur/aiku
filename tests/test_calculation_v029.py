"""Independent numerical and negative-path tests for expanded DL calculators."""
from copy import deepcopy
from fractions import Fraction
from pathlib import Path
import runpy
import unittest

from aiku.calculation import calculate_evidence,load_pilot_contracts
from aiku.calculation_v029 import TARGETS,CALCULATORS
from aiku.core import PackError,read_yaml,validate_data
from aiku.integration import _digest,compile_plan,replay_results

ROOT=Path(__file__).resolve().parents[1]
EX=ROOT/'examples';FIX=EX/'evidence-calculation-v029'
A='nr.dl.aggressive-mcs'; C='nr.dl.conservative-mcs'; H='nr.dl.harq-feedback'
S='nr.dl.scheduler-share'; P='nr.dl.pdcch-pressure'; R='nr.dl.rlc-retransmission'
RR='nr.dl.rlc-reassembly'; D='nr.dl.pdcp-discard'; DR='nr.dl.pdcp-reordering'


class ExpandedCalculationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.packs,cls.routes,cls.catalog=load_pilot_contracts(ROOT/'knowledge/packs/nr-dl-throughput',
              EX/'evidence-bindings/nr-dl-throughput-v023-catalog.yaml',EX/'capabilities/telecom-v0.9.yaml')
        cls.definition,cls.overlay,cls.request=(read_yaml(FIX/(n+'.json')) for n in ('definition','overlay','request'))
        cls.scenarios={n:read_yaml(FIX/(n+'.json')) for n in (
            'aggressive-mcs','conservative-mcs','harq-feedback','scheduler-share','pdcch-pressure','bearer-impairment','incomplete')}

    def calculate(self,scenario='aggressive-mcs',snapshot=None,definition=None,overlay=None,request=None):
        return calculate_evidence(self.definition if definition is None else definition,
            self.scenarios[scenario] if snapshot is None else snapshot,
            self.overlay if overlay is None else overlay,self.request if request is None else request,
            self.packs,self.routes,self.catalog)

    def trace(self,report,uid,eid):
        return next(t for t in report['traces'] if (t['unit_id'],t['evidence_id'])==(uid,eid))

    def state(self,report,uid,eid):
        return self.trace(report,uid,eid)['state']

    def measure(self,report,uid,eid,name):
        n=self.trace(report,uid,eid)['measurements'][name]
        return Fraction(n['numerator'],n['denominator'])

    def change(self,scenario,source,field,value,phase='current',index=0,snapshot=None):
        snap=deepcopy(self.scenarios[scenario]) if snapshot is None else snapshot
        env=next(s for s in snap['sources'] if s['source']['id'].endswith('.'+source))
        records=[r for r in env['records'] if r['phase']==phase]
        records[index]['values'][field]['value']=value
        return snap

    def test_old_definition_targets_and_four_scenarios_unchanged(self):
        old=EX/'evidence-calculation'
        previous=read_yaml(old/'definition.json')
        new={(t['unit_id'],t['evidence_id']):t for t in self.definition['targets']}
        self.assertEqual(len(new),49)
        self.assertEqual(len(CALCULATORS),27)
        self.assertEqual(len({u for u,_ in TARGETS}),12)
        for t in previous['targets']:
            self.assertEqual(new[t['unit_id'],t['evidence_id']],t)
        self.assertEqual({k:self.definition['criteria']['values'][k] for k in previous['criteria']['values']},previous['criteria']['values'])
        overlay,request=(read_yaml(old/(n+'.json')) for n in ('overlay','request'))
        expected=read_yaml(old/'expected-summary.json')
        for scenario in expected:
            r=calculate_evidence(previous,read_yaml(old/(scenario+'.json')),overlay,request,self.packs,self.routes,self.catalog)
            self.assertEqual({t['unit_id']+'/'+t['evidence_id']:t['state'] for t in r['traces']},expected[scenario]['predicate_states'])

    def test_seven_scenarios_and_typed_replay(self):
        expected=read_yaml(FIX/'expected-summary.json')
        supports={'aggressive-mcs':[A],'conservative-mcs':[C],'harq-feedback':[H],
                  'scheduler-share':[S],'pdcch-pressure':[P],
                  'bearer-impairment':[D,DR,RR,R],'incomplete':[]}
        for scenario,fully in supports.items():
            with self.subTest(scenario=scenario):
                report=self.calculate(scenario)
                self.assertEqual(report,self.calculate(scenario))
                self.assertEqual(len(report['traces']),49)
                self.assertEqual(len({t['calculator']['id'] for t in report['traces']}),27)
                states={t['unit_id']+'/'+t['evidence_id']:t['state'] for t in report['traces']}
                self.assertEqual(states,expected[scenario]['predicate_states'])
                self.assertEqual(sorted(a['unit_id'] for a in report['replay']['assessments'] if a['all_required_supported']),sorted(fully))
                self.assertEqual({s:sum(v==s for v in states.values()) for s in ('supported','refuted','unknown')},expected[scenario]['result_counts'])
                validate_data(report['evidence_results'],'evidence-results')
                self.assertEqual(report['replay'],replay_results(self.overlay,self.request,report['evidence_results'],self.packs,self.routes))
                for t,e in zip(report['traces'],report['evidence_results']['results']):
                    self.assertEqual(t['route_digest'],_digest(self.routes[t['unit_id']][t['evidence_id']]))
                    self.assertEqual(t['request_digest'],e['request_digest'])
                self.assertFalse(report['collection_authorized']);self.assertFalse(report['execution_authorized'])
        self.assertEqual(expected['incomplete']['result_counts']['unknown'],7)

    def test_first_transmission_bler_and_retx_exact_arithmetic(self):
        r=self.calculate()
        self.assertEqual(self.measure(r,A,'e2','current'),Fraction(1,4))
        self.assertEqual(self.measure(r,A,'e2','baseline'),Fraction(1,20))
        self.assertEqual(self.measure(r,A,'e2','change'),Fraction(1,5))
        self.assertEqual(self.measure(r,A,'e3','current'),Fraction(1,3))
        self.assertEqual(self.measure(r,A,'e3','baseline'),Fraction(3,65))
        self.assertEqual(self.measure(r,A,'e1','current'),18)
        self.assertEqual(self.measure(self.calculate('conservative-mcs'),C,'e1','current'),10)

    def test_bler_unknown_capture_not_failure_and_retx_denominator_conflict(self):
        snap=self.change('aggressive-mcs','harq','initial_decode_unknown',1)
        r=self.calculate(snapshot=snap)
        self.assertEqual(self.state(r,A,'e2'),'unknown')
        self.assertEqual(self.state(r,C,'e3'),'unknown')
        self.assertEqual(self.state(r,A,'e1'),'unknown')
        self.assertEqual(self.state(r,A,'e3'),'supported')
        snap=self.change('aggressive-mcs','harq','tx_prb_symbols',5000)
        r=self.calculate(snapshot=snap)
        self.assertEqual(self.state(r,A,'e3'),'unknown')
        self.assertEqual(self.state(r,A,'e2'),'supported')
        snap=self.change('aggressive-mcs','harq','initial_decode_failures',101)
        self.assertEqual(self.state(self.calculate(snapshot=snap),A,'e2'),'unknown')

    def test_mcs_rejects_unmatched_table_stratum_reserved_index_or_counts(self):
        for source,field,v in [
            ('sched','mcs_table','synthetic-other-table'),
            ('rf','link_stratum','synthetic-other-stratum'),
            ('conf','mcs_allowed_indices',list(range(16))),
            ('harq','initial_tx_count',99),
        ]:
            with self.subTest(source=source,field=field):
                snap=self.change('aggressive-mcs',source,field,v)
                self.assertEqual(self.state(self.calculate(snapshot=snap),A,'e1'),'unknown')
        # Alter matched CSI distribution, keep all assignment and HARQ counts.
        hist=[0]*16;hist[3]=12
        snap=self.change('aggressive-mcs','rf','cqi_histogram',hist)
        r=self.calculate(snapshot=snap)
        self.assertEqual(self.state(r,A,'e1'),'unknown')
        self.assertEqual(self.state(r,A,'e2'),'supported')

    def test_harq_feedback_not_an_initial_decode_failure(self):
        r=self.calculate('harq-feedback')
        self.assertEqual(self.state(r,H,'e1'),'supported')
        self.assertEqual(self.measure(r,H,'e1','current'),Fraction(35,100))
        self.assertEqual(self.measure(r,H,'e3','current'),Fraction(15,80))
        self.assertEqual(self.state(r,A,'e2'),'refuted')
        self.assertEqual(self.state(r,C,'e3'),'supported')
        for source,field,v in [('harq','feedback_observation_unknown',1),
                               ('ctrl','expected_feedback_count',101),
                               ('ctrl','observed_feedback_tx_count',50)]:
            snap=self.change('harq-feedback',source,field,v)
            self.assertEqual(self.state(self.calculate(snapshot=snap),H,'e1'),'unknown')
        snap=self.change('harq-feedback','rf','ul_feedback_unknown',1)
        r=self.calculate(snapshot=snap)
        self.assertEqual(self.state(r,H,'e3'),'unknown')
        self.assertEqual(self.state(r,H,'e1'),'supported')

    def test_scheduler_share_normalized_peer_and_qualification(self):
        r=self.calculate('scheduler-share')
        self.assertEqual(self.measure(r,S,'e1','current'),Fraction(1,9))
        self.assertEqual(self.measure(r,S,'e1','baseline'),1)
        self.assertEqual(self.measure(r,S,'e1','relative_change'),Fraction(8,9))
        for code,field,v in [('qos','peer_qos_matched',False),
                             ('rf','peer_quality_matched',False),
                             ('demand','other_peer_backlogged_seconds',0),
                             ('sched','other_peer_prb_symbols',9000)]:
            snap=self.change('scheduler-share',code,field,v)
            r=self.calculate(snapshot=snap)
            self.assertEqual(self.state(r,S,'e1'),'unknown')
            self.assertEqual(self.state(r,S,'e2'),'supported')

    def test_control_pressure_headroom_and_grant_wait_censoring(self):
        r=self.calculate('pdcch-pressure')
        self.assertEqual(self.measure(r,P,'e1','current'),Fraction(95,100))
        self.assertEqual(self.measure(r,P,'e2','change'),20)
        self.assertEqual(self.state(r,S,'e3'),'refuted')
        self.assertEqual(self.state(r,P,'e3'),'supported')
        snap=self.change('pdcch-pressure','demand','eligible_grant_wait_count',7)
        r=self.calculate(snapshot=snap)
        self.assertEqual(self.state(r,P,'e2'),'unknown')
        self.assertEqual(self.state(r,P,'e1'),'supported')
        snap=self.change('pdcch-pressure','ctrl','eligible_control_elements',0)
        self.assertEqual(self.state(self.calculate(snapshot=snap),P,'e1'),'unknown')
        snap=deepcopy(self.scenarios['pdcch-pressure'])
        for i in range(3):
            snap=self.change('pdcch-pressure','demand','backlogged_bearer_seconds',0,index=i,snapshot=snap)
        self.assertEqual(self.state(self.calculate(snapshot=snap),P,'e3'),'unknown')

    def test_rlc_transmitter_and_receiver_separate(self):
        r=self.calculate('bearer-impairment')
        self.assertEqual(self.measure(r,R,'e1','current'),Fraction(35,100))
        self.assertEqual(self.measure(r,RR,'e1','current'),Fraction(1,5))
        snap=self.change('bearer-impairment','rlc','rx_timer_unknown',1)
        r=self.calculate(snapshot=snap)
        self.assertEqual(self.state(r,RR,'e1'),'unknown')
        self.assertEqual(self.state(r,RR,'e2'),'supported')
        self.assertEqual(self.state(r,R,'e1'),'supported')
        snap=self.change('bearer-impairment','rlc','sequence_observation_complete',False)
        self.assertEqual(self.state(self.calculate(snapshot=snap),RR,'e2'),'unknown')
        snap=deepcopy(self.scenarios['bearer-impairment'])
        for phase in ('current','baseline'):
            for i in range(3):
                snap=self.change('bearer-impairment','rlc','rlc_mode','synthetic-rlc-um',phase,i,snap)
                snap=self.change('bearer-impairment','conf','rlc_mode','synthetic-rlc-um',phase,i,snap)
        r=self.calculate(snapshot=snap)
        self.assertEqual(self.state(r,R,'e2'),'refuted')
        self.assertEqual(self.state(r,R,'e1'),'unknown')
        snap=self.change('bearer-impairment','rlc','initial_delivery_qualified',False)
        self.assertEqual(self.state(self.calculate(snapshot=snap),R,'e1'),'unknown')
        snap=self.change('bearer-impairment','rlc','retx_segment_bytes',300000)
        self.assertEqual(self.state(self.calculate(snapshot=snap),R,'e1'),'supported')

    def test_pdcp_timer_and_paired_arrival_lineage(self):
        r=self.calculate('bearer-impairment')
        self.assertEqual(self.measure(r,D,'e1','current'),Fraction(15,100))
        self.assertEqual(self.measure(r,D,'e2','current'),Fraction(7,10))
        self.assertEqual(self.measure(r,DR,'e1','change'),25)
        self.assertEqual(self.measure(r,DR,'e2','change'),18)
        for code,field,v,uid,eid in [
            ('pdcp','tx_outcome_unknown',1,D,'e1'),
            ('conf','pdcp_discard_timer_ms',0,D,'e2'),
            ('pdcp','reordering_wait_complete',False,DR,'e1'),
            ('pdcp','paired_sdu_count',5,DR,'e2'),
            ('flow','pair_lineage','synthetic-mismatched-pair',DR,'e2'),
            ('paths','distinct_effective_paths',False,DR,'e2')]:
            with self.subTest(code=code,field=field):
                snap=self.change('bearer-impairment',code,field,v)
                self.assertEqual(self.state(self.calculate(snapshot=snap),uid,eid),'unknown')
        snap=self.change('bearer-impairment','flow','pair_lineage','synthetic-matched-pair-baseline-0')
        snap=self.change('bearer-impairment','pdcp','pair_lineage','synthetic-matched-pair-baseline-0',snapshot=snap)
        r=self.calculate(snapshot=snap)
        self.assertEqual(self.state(r,DR,'e2'),'unknown')
        self.assertEqual(self.state(r,DR,'e1'),'supported')
        # Timer shrink alone must not imply actual age growth.
        snap=deepcopy(self.scenarios['aggressive-mcs'])
        for i in range(3):
            snap=self.change('aggressive-mcs','conf','pdcp_discard_timer_ms',20,index=i,snapshot=snap)
        self.assertEqual(self.state(self.calculate(snapshot=snap),D,'e2'),'unknown')

    def test_structural_schema_and_version_drift(self):
        for code,field,v in [('sched','initial_mcs_histogram',[0]*31),
            ('conf','mcs_allowed_indices',[1,1]),('sched','grant_wait_ms',[-1]),
            ('harq','initial_tx_count',True),('ctrl','eligible_control_elements',-1)]:
            snap=self.change('aggressive-mcs',code,field,v)
            with self.subTest(code=code,field=field),self.assertRaises(PackError):
                self.calculate(snapshot=snap)
        definition=deepcopy(self.definition)
        definition['targets'][-1]['calculator']['id']='synthetic.calculator.dl.throughput_drop'
        snap=deepcopy(self.scenarios['aggressive-mcs']);snap['definition_digest']=_digest(definition)
        with self.assertRaises(PackError):self.calculate(snapshot=snap,definition=definition)

    def test_generation_reproducible(self):
        outputs=runpy.run_path(str(ROOT/'scripts/build_dl_calculation_v029.py'))['build']()
        for name,data in outputs.items():
            self.assertEqual(read_yaml(FIX/name),data)

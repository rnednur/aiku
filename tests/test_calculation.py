"""Offline derived assertions, exact pins, unknown versus qualified refutation."""
from copy import deepcopy
from fractions import Fraction
from pathlib import Path
import runpy
import unittest

from aiku.calculation import calculate_evidence, load_pilot_contracts, VERSION, TARGETS
from aiku.core import PackError, read_yaml, validate_data
from aiku.integration import _digest, compile_plan, replay_results

ROOT=Path(__file__).resolve().parents[1]
EX=ROOT/'examples'
FIX=EX/'evidence-calculation'
PRB='nr.dl.prb-congestion'
WEAK='nr.dl.weak-coverage'
SLOT='nr.dl.dl-slot-scarcity'


class CalculationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.packs,cls.routes,cls.catalog=load_pilot_contracts(
            ROOT/'knowledge/packs/nr-dl-throughput',
            EX/'evidence-bindings/nr-dl-throughput-v023-catalog.yaml',
            EX/'capabilities/telecom-v0.9.yaml')
        cls.definition,cls.overlay,cls.request=(read_yaml(FIX/(name+'.json')) for name in ('definition','overlay','request'))
        cls.snapshot=read_yaml(FIX/'congestion.json')

    def calculate(self,snapshot=None,definition=None,overlay=None,request=None):
        return calculate_evidence(self.definition if definition is None else definition,
            self.snapshot if snapshot is None else snapshot,
            self.overlay if overlay is None else overlay,
            self.request if request is None else request,self.packs,self.routes,self.catalog)

    def state(self,result,uid,eid):
        return self.trace(result,uid,eid)['state']

    def trace(self,result,uid,eid):
        return next(t for t in result['traces'] if (t['unit_id'],t['evidence_id'])==(uid,eid))

    def sources(self,source,phase='current',snap=None):
        snapshot=deepcopy(self.snapshot) if snap is None else snap
        envelope=next(s for s in snapshot['sources'] if s['source']['id'].endswith('.'+source))
        records=[r for r in envelope['records'] if r['phase']==phase]
        return snapshot,envelope,records

    def set_value(self,source,field,value,phase='current',index=0,snap=None):
        snap,_,records=self.sources(source,phase,snap)
        records[index]['values'][field]['value']=value
        return snap

    def measurement(self,result,uid,eid,field):
        d=self.trace(result,uid,eid)['measurements'][field]
        return Fraction(d['numerator'],d['denominator'])

    def test_four_scenarios_distinguish_competing_and_unknown_evidence(self):
        expected=read_yaml(FIX/'expected-summary.json')
        for scenario,fully in [('congestion',[PRB]),('coverage',[WEAK]),('slot-scarcity',[SLOT,PRB]),('incomplete',[])]:
            with self.subTest(scenario=scenario):
                snapshot=read_yaml(FIX/(scenario+'.json'))
                report=self.calculate(snapshot)
                self.assertEqual(report,self.calculate(snapshot))
                self.assertEqual(len(report['traces']),12)
                self.assertEqual(len({row['calculator']['id'] for row in report['traces']}),7)
                self.assertEqual({(t['unit_id'],t['evidence_id']) for t in report['traces']},set(TARGETS))
                actual={'predicate_states':{t['unit_id']+'/'+t['evidence_id']:t['state'] for t in report['traces']},
                          'fully_supported':sorted(a['unit_id'] for a in report['replay']['assessments'] if a['all_required_supported']),
                          'result_counts':{s:sum(t['state']==s for t in report['traces']) for s in ('supported','refuted','unknown')}}
                self.assertEqual(actual,expected[scenario])
                self.assertEqual(actual['fully_supported'],sorted(fully))
                self.assertFalse(report['collection_authorized'])
                self.assertFalse(report['execution_authorized'])
                self.assertFalse(report['replay']['execution_authorized'])
                validate_data(report['evidence_results'],'evidence-results')
                self.assertEqual(report['replay'],replay_results(self.overlay,self.request,report['evidence_results'],self.packs,self.routes))
                for trace,result in zip(report['traces'],report['evidence_results']['results']):
                    self.assertEqual(trace['request_digest'],result['request_digest'])
                    self.assertEqual(trace['route_digest'],_digest(self.routes[trace['unit_id']][trace['evidence_id']]))
                    self.assertEqual(trace['state'],result['state'])
                    if result['state']!='unknown':
                        route=self.routes[trace['unit_id']][trace['evidence_id']]
                        self.assertEqual([r['source'] for r in result['source_evidence']],route['source_contracts'])
                        self.assertTrue(trace['measurements'])
        self.assertEqual(expected['incomplete']['result_counts']['unknown'],3)

    def test_pooled_goodput_and_exact_rational_math(self):
        report=self.calculate()
        self.assertEqual(self.measurement(report,PRB,'symptom','current_goodput'),40)
        self.assertEqual(self.measurement(report,PRB,'symptom','baseline_goodput'),80)
        self.assertEqual(self.measurement(report,PRB,'symptom','relative_drop'),Fraction(1,2))
        # Unequal active-time denominators: ratio of sums, not mean of ratios.
        snap=self.set_value('rate','eligible_active_seconds',100)
        snap=self.set_value('rate','unique_payload_bytes',100000000,snap=snap)
        self.assertEqual(self.measurement(self.calculate(snap),PRB,'symptom','current_goodput'),Fraction(248,7))
        self.assertEqual(self.measurement(report,PRB,'e1','saturated_backlogged_bin_fraction'),1)
        self.assertEqual(self.measurement(self.calculate(read_yaml(FIX/'coverage.json')),WEAK,'e1','median_drop'),10)
        self.assertEqual(self.measurement(self.calculate(read_yaml(FIX/'slot-scarcity.json')),SLOT,'e1','relative_drop'),Fraction(1,3))

    def test_saturation_is_sustained_distribution_not_pooled_average_or_one_peak(self):
        snap=self.set_value('sched','allocated_prb_symbols',4000,index=1)
        snap=self.set_value('sched','allocated_prb_symbols',4000,index=2,snap=snap)
        report=self.calculate(snap)
        self.assertEqual(self.state(report,PRB,'e1'),'refuted')
        self.assertEqual(self.measurement(report,PRB,'e1','saturated_backlogged_bin_fraction'),Fraction(1,3))
        snap=self.set_value('sched','available_prb_symbols',1000000,index=2,snap=snap)
        snap=self.set_value('sched','allocated_prb_symbols',400000,index=2,snap=snap)
        snap=self.set_value('sched','allocated_prb_symbols',9500,index=1,snap=snap)
        # Two qualified saturated bins, even though pooled utilization < 90%.
        self.assertEqual(self.state(self.calculate(snap),PRB,'e1'),'supported')

    def test_zero_denominator_missing_bin_and_missing_field_do_not_refute(self):
        for snap in (self.set_value('rate','eligible_active_seconds',0),
                     self.set_value('sched','available_prb_symbols',0),
                     self.set_value('rf','cqi_histogram',[0]*16)):
            report=self.calculate(snap)
            self.assertTrue(any(t['state']=='unknown' for t in report['traces']))
        snap,env,rows=self.sources('rate')
        env['records'].remove(rows[0])
        report=self.calculate(snap)
        self.assertEqual(self.state(report,PRB,'symptom'),'unknown')
        self.assertEqual(self.state(report,PRB,'e1'),'supported')
        snap,_,rows=self.sources('rf')
        rows[0]['values'].pop('cqi_histogram')
        report=self.calculate(snap)
        self.assertEqual(self.state(report,PRB,'e3'),'unknown')
        self.assertEqual(self.state(report,WEAK,'e1'),'refuted')

    def test_partial_and_future_sources_unknown_and_no_cross_rule_contamination(self):
        snap,env,_=self.sources('rf')
        env['observed_at']='2026-12-22T12:06:00Z'
        report=self.calculate(snap)
        self.assertEqual(self.state(report,WEAK,'e1'),'unknown')
        self.assertEqual(self.state(report,PRB,'e1'),'supported')
        snap,_,rows=self.sources('sched')
        rows[0]['quality']='partial'
        report=self.calculate(snap)
        self.assertEqual(self.state(report,PRB,'e1'),'unknown')
        self.assertEqual(self.state(report,PRB,'e2'),'supported')
        self.assertEqual(self.state(report,SLOT,'e1'),'unknown')

    def test_stale_observation_cannot_support_or_refute(self):
        request=deepcopy(self.request)
        request['as_of']='2026-12-22T13:10:00Z'
        snapshot=deepcopy(self.snapshot)
        snapshot['plan_digest']=compile_plan(self.overlay,request,self.packs,self.routes)['plan_digest']
        report=self.calculate(snapshot,request=request)
        self.assertTrue(all(t['state']=='unknown' for t in report['traces']))
        self.assertTrue(all('stale' in t['reason'] for t in report['traces']))

    def test_context_and_measurement_definition_drift(self):
        snap=self.set_value('rate','time_definition','synthetic-other-eligible-time',phase='baseline')
        report=self.calculate(snap)
        self.assertEqual(self.state(report,PRB,'symptom'),'unknown')
        self.assertEqual(self.state(report,PRB,'e1'),'supported')
        snap=self.set_value('rf','cqi_table','synthetic-new-table',phase='baseline')
        report=self.calculate(snap)
        self.assertEqual(self.state(report,PRB,'e3'),'unknown')
        self.assertEqual(self.state(report,WEAK,'e1'),'refuted')
        snap=self.set_value('spatial','matched_location_band_device',False)
        report=self.calculate(snap)
        self.assertEqual(self.state(report,WEAK,'e1'),'unknown')
        self.assertEqual(self.state(report,PRB,'e3'),'supported')
        snap=self.set_value('ctx','baseline_approved',False,phase='baseline')
        report=self.calculate(snap)
        self.assertEqual(self.state(report,PRB,'symptom'),'unknown')
        self.assertEqual(self.state(report,PRB,'e1'),'supported')

    def test_demand_branch_missing_and_zero_backlog(self):
        snap=deepcopy(self.snapshot)
        for i in range(3):
            snap=self.set_value('demand','backlogged_bearer_seconds',0,index=i,snap=snap)
        report=self.calculate(snap)
        self.assertEqual(self.state(report,PRB,'e2'),'refuted')
        self.assertEqual(self.state(report,PRB,'e1'),'unknown')
        snap=self.set_value('demand','controlled_transfer_absent',False,snap=snap)
        self.assertEqual(self.state(self.calculate(snap),PRB,'e2'),'unknown')

    def test_inconsistent_numerator_not_clamped(self):
        snap=self.set_value('sched','allocated_prb_symbols',11000)
        self.assertEqual(self.state(self.calculate(snap),PRB,'e1'),'unknown')
        snap=self.set_value('demand','backlogged_bearer_seconds',400)
        self.assertEqual(self.state(self.calculate(snap),PRB,'e2'),'unknown')

    def test_malformed_inputs_rejected_not_coerced(self):
        cases=[]
        snap,_,rows=self.sources('rate')
        rows[0]['values']['unique_payload_bytes']['unit']='bits'
        cases.append(snap)
        cases.append(self.set_value('rate','unique_payload_bytes',True))
        cases.append(self.set_value('rate','unique_payload_bytes',-1))
        cases.append(self.set_value('rf','cqi_histogram',[1]*15))
        snap,env,rows=self.sources('rate')
        env['records'].append(deepcopy(rows[0]))
        cases.append(snap)
        snap,_,rows=self.sources('rate')
        rows[0]['end']='2026-12-22T11:51:00Z'
        cases.append(snap)
        snap,env,_=self.sources('rate')
        snap['sources'].append(deepcopy(env))
        cases.append(snap)
        snap,env,_=self.sources('rate')
        env['scope']['anchor_token']='synthetic-other-cell'
        cases.append(snap)
        snap,env,_=self.sources('rate')
        env['contract_digest']='0'*64
        cases.append(snap)
        snap,env,_=self.sources('rate')
        env['trace_token']=next(s['trace_token'] for s in snap['sources'] if s is not env)
        cases.append(snap)
        snap=deepcopy(self.snapshot);snap['mode']='live';cases.append(snap)
        snap=deepcopy(self.snapshot);snap['plan_digest']='0'*64;cases.append(snap)
        snap=deepcopy(self.snapshot);snap['definition_digest']='0'*64;cases.append(snap)
        for i,case in enumerate(cases):
            with self.subTest(index=i),self.assertRaises(PackError):
                self.calculate(case)

    def test_recipe_drift_or_calculator_swap_rejected(self):
        for mutate in (
            lambda d:d['targets'][0].update(predicate_digest='0'*64),
            lambda d:d['targets'][0].update(route_digest='0'*64),
            lambda d:d['targets'][0].update(capability_digest='0'*64),
            lambda d:d['sources'][0].update(contract_digest='0'*64),
            lambda d:d['targets'][0].update(calculator={'id':'synthetic.calculator.dl.rsrp_drop','version':VERSION}),
            lambda d:d['targets'].pop(),
        ):
            definition=deepcopy(self.definition);mutate(definition)
            snap=deepcopy(self.snapshot);snap['definition_digest']=_digest(definition)
            with self.assertRaises(PackError):self.calculate(snap,definition)
        definition=deepcopy(self.definition);definition['criteria']['values']['throughput_drop_fraction']=0.60
        definition['criteria']['version']='0.2.0'
        with self.assertRaises(PackError):self.calculate(definition=definition)
        snap=deepcopy(self.snapshot);snap['definition_digest']=_digest(definition)
        self.assertEqual(self.state(self.calculate(snap,definition),PRB,'symptom'),'refuted')

    def test_typed_field_mapping_not_swappable(self):
        overlay=deepcopy(self.overlay)
        overlay['source_mappings'][0]['native_fields'][0]['unit']='arbitrary-unit'
        definition=deepcopy(self.definition);definition['overlay_digest']=_digest(overlay)
        snapshot=deepcopy(self.snapshot);snapshot['definition_digest']=_digest(definition)
        snapshot['plan_digest']=compile_plan(overlay,self.request,self.packs,self.routes)['plan_digest']
        with self.assertRaises(PackError):self.calculate(snapshot,definition,overlay)

    def test_subset_request_exact_sources_and_independent_replay(self):
        req=deepcopy(self.request)
        req['requests']=[r for r in req['requests'] if r['unit_id']==PRB and r['evidence_id']=='symptom']
        plan=compile_plan(self.overlay,req,self.packs,self.routes)
        snap=deepcopy(self.snapshot)
        snap['plan_digest']=plan['plan_digest']
        snap['sources']=[s for s in snap['sources'] if s['source']['id'].endswith(('.ctx','.rate'))]
        res=self.calculate(snap,request=req)
        self.assertEqual(len(res['traces']),1)
        self.assertFalse(res['replay']['assessments'][0]['all_required_supported'])
        self.assertEqual([e['state'] for e in res['replay']['assessments'][0]['evidence']],['true','unknown','unknown','unknown'])

    def test_generation_reproducible(self):
        outputs=runpy.run_path(str(ROOT/'scripts/build_dl_calculation_v028.py'))['build']()
        for name,data in outputs.items():
            self.assertEqual(data,read_yaml(FIX/name))

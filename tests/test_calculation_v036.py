"""Receiver, control, path and temporal UL qualified evidence regression."""
from copy import deepcopy
from fractions import Fraction
import json
from pathlib import Path
import unittest
from aiku.calculation import calculate_evidence,load_pilot_contracts
from aiku.calculation_v036 import TARGETS,CALCULATORS,FIELDS,BY_UNIT,SPECS
from aiku.calculation_v035 import TARGETS as OLD_TARGETS
from aiku.core import validate_data
from aiku.integration import replay_results

ROOT=Path(__file__).resolve().parents[1]; EX=ROOT/'examples'
FIX=EX/'evidence-calculation-v036'; OLD=EX/'evidence-calculation-v035'
def read(folder,name):return json.loads((folder/(name+'.json')).read_text())

class ReceiverTemporalULTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.packs,cls.routes,cls.catalog=load_pilot_contracts(ROOT/'knowledge/packs/nr-ul-throughput',
            EX/'evidence-bindings/nr-ul-throughput-v023-catalog.yaml',EX/'capabilities/telecom-v0.9.yaml')
        cls.definition,cls.overlay,cls.request=(read(FIX,n) for n in ('definition','overlay','request'))
        cls.expected=read(FIX,'expected-summary')
        cls.snapshots={n:read(FIX,n) for n in cls.expected}
        cls.reports={}
    def run_case(self,scenario,snapshot=None):
        return calculate_evidence(self.definition,self.snapshots[scenario] if snapshot is None else snapshot,
                                  self.overlay,self.request,self.packs,self.routes,self.catalog)
    def report(self,scenario):
        if scenario not in self.reports:self.reports[scenario]=self.run_case(scenario)
        return self.reports[scenario]
    def trace(self,r,slug,eid):
        return next(t for t in r['traces'] if (t['unit_id'],t['evidence_id'])==('nr.ul.'+slug,eid))
    def state(self,r,slug,eid):return self.trace(r,slug,eid)['state']
    def edit(self,snp,code,field,val,all_bins=False,phase='current'):
        rows=next(s['records'] for s in snp['sources'] if s['source']['id'].endswith('.'+code))
        rows=[r for r in rows if r['phase']==phase]
        for r in rows if all_bins else rows[:1]:
            if val is None:r['values'].pop(field)
            else:r['values'][field]['value']=val
    def check(self,scenario,edits,eid,state='unknown'):
        snp=deepcopy(self.snapshots[scenario])
        for edit in edits:self.edit(snp,*edit)
        self.assertEqual(self.state(self.run_case(scenario,snp),scenario,eid),state)
    def measure(self,scenario,eid,key):
        m=self.trace(self.report(scenario),scenario,eid)['measurements']['qualified_population_comparison'][0][key]
        return Fraction(m['numerator'],m['denominator'])
    def test_exact_routes_and_prior_pins(self):
        unit=next(iter(self.packs.values())).units
        req={(u,e['id']) for u,v in unit.items() for e in v['evidence'] if e['required']}
        complete={u for u,e in TARGETS}
        self.assertEqual((len(unit),len(req),len(complete),len(TARGETS),len(CALCULATORS),len(FIELDS)),(48,203,36,157,81,19))
        self.assertEqual(set(TARGETS),{(u,e) for u,e in req if u in complete})
        self.assertEqual({k:TARGETS[k] for k in OLD_TARGETS},OLD_TARGETS)
        old=read(OLD,'definition');new={(t['unit_id'],t['evidence_id']):t for t in self.definition['targets']}
        for t in old['targets']:self.assertEqual(t,new[t['unit_id'],t['evidence_id']])
        self.assertEqual(old['criteria']['values'],{k:self.definition['criteria']['values'][k] for k in old['criteria']['values']})
        r=calculate_evidence(old,read(OLD,'ul-ca-inactive'),read(OLD,'overlay'),read(OLD,'request'),self.packs,self.routes,self.catalog)
        self.assertEqual({t['unit_id']+'/'+t['evidence_id']:t['state'] for t in r['traces']},read(OLD,'expected-summary')['ul-ca-inactive']['predicate_states'])
    def test_scenarios(self):
        for scenario,expected in self.expected.items():
            with self.subTest(scenario=scenario):
                r=self.report(scenario)
                self.assertEqual(len(r['traces']),157)
                self.assertEqual({t['unit_id']+'/'+t['evidence_id']:t['state'] for t in r['traces']},expected['predicate_states'])
                complete=[a['unit_id'] for a in r['replay']['assessments'] if a['all_required_supported']]
                self.assertEqual(complete,[] if scenario in ('normal','incomplete') else ['nr.ul.'+scenario])
                self.assertEqual(r['replay'],replay_results(self.overlay,self.request,r['evidence_results'],self.packs,self.routes))
                validate_data(r['evidence_results'],'evidence-results')
                self.assertFalse(r['collection_authorized']);self.assertFalse(r['execution_authorized'])
        self.assertGreater(self.expected['incomplete']['result_counts']['unknown'],0)
    def test_branch_numeric_corroboration(self):
        self.assertEqual(self.measure('receiver-branch','e1','affected_adverse_share'),Fraction(4,5))
        self.check('receiver-branch',[('rf','branch_asymmetry_difference_db',[1]*10)],'e1')
        self.check('receiver-branch',[('rf','combining_loss_align_a_gain_db',[6]*10,True)],'e2','refuted')
    def test_sul_actual_link_and_power(self):
        self.assertEqual(self.measure('supplementary-uplink','e2','matched_quality_improvement'),6)
        self.check('supplementary-uplink',[('cap','sul_expected_unused_a_eligible',9)],'e1')
        self.check('supplementary-uplink',[('power','sul_link_comparison_b_margin_db',[-3]*10,True)],'e2','refuted')
    def test_leg_accounting_and_compensation(self):
        self.check('secondary-leg-loss',[('paths','secondary_leg_secondary_bytes',1)],'e2')
        self.check('secondary-leg-loss',[(c,'secondary_leg_total_bytes',1500000000,True) for c in ('rate','paths')]+
                   [(c,'secondary_leg_surviving_bytes',1500000000,True) for c in ('rate','paths')],'e2','refuted')
    def test_control_temporal_unresolved_partitions(self):
        for slug in ('configured-grant-gap','pdcch-pressure','drx-monitoring','measurement-gap','mobility-interruption','harq-process-stall'):
            with self.subTest(slug=slug):
                op=BY_UNIT[slug][0]; outcome=SPECS[op][1]
                self.check(slug,[(outcome,op+'_a_unresolved',1)],'e1')
    def test_fallback_and_monitoring_lineage(self):
        self.check('configured-grant-gap',[('sched','cg_demand_alignment_complete',False)],'e2')
        self.check('drx-monitoring',[('demand','burst_resume_monitoring_lineage','synthetic-other')],'e2')
        self.check('measurement-gap',[('ctrl','meas_gap_cost_context','synthetic-other')],'e2')
    def test_mobility_payload_exposure(self):
        self.assertEqual(self.measure('mobility-interruption','e2','relative_payload_rate_drop'),Fraction(1,2))
        self.check('mobility-interruption',[('mob','interruption_cost_interval_ms',999)],'e2')
        self.check('mobility-interruption',[('rate','interruption_cost_b_bytes',0)],'e2')
    def test_harq_occupied_not_absent_trace(self):
        self.assertEqual(self.measure('harq-process-stall','e2','adverse_excess'),Fraction(7,10))
        self.check('harq-process-stall',[('harq','new_data_process_block_a_eligible',None)],'e2')
        self.check('harq-process-stall',[('sched','new_data_process_block_a_adverse',1,True),
                                        ('sched','new_data_process_block_a_other',9,True)],'e2','refuted')

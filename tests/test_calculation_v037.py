"""Complete UL evidence routes; independent bearer/policy/path/measurement checks."""
from copy import deepcopy
from fractions import Fraction
import json
from pathlib import Path
import unittest
from aiku.calculation import calculate_evidence,load_pilot_contracts
from aiku.calculation_v037 import TARGETS,CALCULATORS,FIELDS,BY_UNIT
from aiku.calculation_v036 import TARGETS as OLD_TARGETS
from aiku.core import validate_data
from aiku.integration import replay_results
ROOT=Path(__file__).resolve().parents[1]; EX=ROOT/'examples'
FIX=EX/'evidence-calculation-v037'; OLD=EX/'evidence-calculation-v036'
def read(folder,name):return json.loads((folder/(name+'.json')).read_text())

class CompleteULTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.packs,cls.routes,cls.catalog=load_pilot_contracts(ROOT/'knowledge/packs/nr-ul-throughput',
            EX/'evidence-bindings/nr-ul-throughput-v023-catalog.yaml',EX/'capabilities/telecom-v0.9.yaml')
        cls.definition,cls.overlay,cls.request=(read(FIX,n) for n in ('definition','overlay','request'))
        cls.expected=read(FIX,'expected-summary');cls.snapshots={n:read(FIX,n) for n in cls.expected};cls.reports={}
    def run_case(self,s,snapshot=None):
        return calculate_evidence(self.definition,self.snapshots[s] if snapshot is None else snapshot,self.overlay,self.request,self.packs,self.routes,self.catalog)
    def report(self,s):
        if s not in self.reports:self.reports[s]=self.run_case(s)
        return self.reports[s]
    def trace(self,r,s,e):return next(t for t in r['traces'] if (t['unit_id'],t['evidence_id'])==('nr.ul.'+s,e))
    def check(self,s,edits,e,state='unknown'):
        snap=deepcopy(self.snapshots[s])
        for code,field,val,*rest in edits:
            all_bins=rest[0] if rest else False
            rows=[r for src in snap['sources'] if src['source']['id'].endswith('.'+code) for r in src['records'] if r['phase']=='current']
            for row in rows if all_bins else rows[:1]:
                if val is None:row['values'].pop(field)
                else:row['values'][field]['value']=val
        self.assertEqual(self.trace(self.run_case(s,snap),s,e)['state'],state)
    def measure(self,s,e,key):
        v=self.trace(self.report(s),s,e)['measurements']['qualified_comparison'][0][key];return Fraction(v['numerator'],v['denominator'])
    def test_full_exact_route_coverage_and_old_pins(self):
        units=next(iter(self.packs.values())).units;required={(u,e['id']) for u,v in units.items() for e in v['evidence'] if e['required']}
        self.assertEqual((len(units),len(required),len(TARGETS),len(CALCULATORS),len(FIELDS)),(48,203,203,105,26))
        self.assertEqual(set(TARGETS),required)
        self.assertEqual({k:TARGETS[k] for k in OLD_TARGETS},OLD_TARGETS)
        old=read(OLD,'definition');new={(t['unit_id'],t['evidence_id']):t for t in self.definition['targets']}
        for t in old['targets']:self.assertEqual(t,new[t['unit_id'],t['evidence_id']])
        self.assertEqual(old['criteria']['values'],{k:self.definition['criteria']['values'][k] for k in old['criteria']['values']})
        r=calculate_evidence(old,read(OLD,'harq-process-stall'),read(OLD,'overlay'),read(OLD,'request'),self.packs,self.routes,self.catalog)
        self.assertEqual({t['unit_id']+'/'+t['evidence_id']:t['state'] for t in r['traces']},read(OLD,'expected-summary')['harq-process-stall']['predicate_states'])
    def test_scenarios_exact_replay(self):
        for s,expected in self.expected.items():
            with self.subTest(scenario=s):
                r=self.report(s);self.assertEqual(len(r['traces']),203)
                self.assertEqual({t['unit_id']+'/'+t['evidence_id']:t['state'] for t in r['traces']},expected['predicate_states'])
                complete=[a['unit_id'] for a in r['replay']['assessments'] if a['all_required_supported']]
                self.assertEqual(complete,[] if s in ('normal','incomplete') else ['nr.ul.'+s])
                self.assertEqual(r['replay'],replay_results(self.overlay,self.request,r['evidence_results'],self.packs,self.routes))
                validate_data(r['evidence_results'],'evidence-results')
                self.assertFalse(r['collection_authorized']);self.assertFalse(r['execution_authorized'])
        self.assertGreater(self.expected['incomplete']['result_counts']['unknown'],0)
    def test_lch_policy_identity_and_allocation(self):
        self.assertEqual(self.measure('logical-channel-priority','e1','other_channel_grant_share'),Fraction(9,10))
        self.check('logical-channel-priority',[('sched','lch_backlog_disparity_unknown',1)],'e1')
        self.check('logical-channel-priority',[('qos','lch_policy_match_id','synthetic-other-rule')],'e2')
    def test_rlc_retransmission_and_payload_efficiency(self):
        self.assertEqual(self.measure('rlc-retransmission','e2','distinct_payload_efficiency_drop'),Fraction(1,2))
        self.check('rlc-retransmission',[('rlc','rlc_am_retx_high_unknown',1)],'e1')
        self.check('rlc-retransmission',[('sched','rlc_new_payload_loss_rlc_total',123)],'e2')
    def test_receiving_gap_delay_needs_independent_followup(self):
        for slug,op,code in [('rlc-reassembly','rlc_reassembly_delay','rlc'),('pdcp-reordering','pdcp_delivery_wait','pdcp')]:
            self.assertEqual(self.measure(slug,'e2','delay_excess'),50)
            self.check(slug,[('rate',op+'_a_n',9)],'e2')
            self.check(slug,[(c,op+'_a_delay',[10]*10,True) for c in ('rate',code)],'e2','refuted')
    def test_pdcp_discard_age_configuration(self):
        self.check('pdcp-discard',[('conf','pdcp_queue_age_high_limit',0)],'e2')
        self.check('pdcp-discard',[('pdcp','pdcp_age_discard_unknown',1)],'e1')
    def test_transport_delivery_and_loss_partition(self):
        self.assertEqual(self.measure('transport-loss','e1','radio_delivery_share'),1)
        self.check('transport-loss',[('flow','post_radio_loss_bad',49)],'e2')
        self.check('transport-loss',[('rate','radio_delivery_normal_bytes',123)],'e1')
    def test_downstream_queue_conservation_and_scoped_delivery(self):
        self.assertEqual(self.measure('downstream-bottleneck','e1','queue_growth'),750000000)
        self.check('downstream-bottleneck',[('transport','post_radio_queue_buffer_end',0)],'e1')
        self.check('downstream-bottleneck',[('app','downstream_rate_disparity_bytes',1)],'e2')
    def test_policy_class_identity_and_actual_enforcement(self):
        self.check('qos-ambr',[('qos','ambr_enforcement_class','synthetic-gbr')],'e1')
        self.check('qos-mfbr',[('demand','mfbr_plateau_id','synthetic-other-flow')],'e2')
        self.check('qos-ambr',[('qos','ambr_plateau_cap',30000000)],'e1')
        self.check('qos-mfbr',[('flow','mfbr_enforcement_limited',0,True)],'e1','refuted')
    def test_application_comparison_is_independent(self):
        self.check('application-limited',[('app','offered_load_low_bytes',1)],'e1')
        self.check('application-limited',[('rf','controlled_transfer_normal_matched',False)],'e2')
    def test_measurement_lineage_and_definitions(self):
        self.assertEqual(self.measure('measurement-artifact','e2','independent_rate_drop'),0)
        self.check('measurement-artifact',[('rate','recomputed_rate_normal_method','synthetic-other')],'e2')
        self.check('measurement-artifact',[(c,'recomputed_rate_normal_reported_lineage','synthetic-v037-recomputed_rate_normal-current-0') for c in ('rate','measurement')],'e2')
    def test_cohort_reweighting_and_partition(self):
        self.assertEqual(self.measure('cohort-mix','e2','composition_only_rate_drop'),Fraction(1,2))
        self.check('cohort-mix',[('cap','cohort_mix_changed_exposure',[225,75])],'e1')
        self.check('cohort-mix',[('rate','within_cohort_stable_payload',[1,2])],'e2')

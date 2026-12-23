"""Advanced UL radio calculations, exact pins, ambiguity and negative paths."""
from copy import deepcopy
from fractions import Fraction
from pathlib import Path
import unittest

from aiku.calculation import calculate_evidence,load_pilot_contracts
from aiku.calculation_v034 import TARGETS,CALCULATORS,FIELDS
from aiku.calculation_v033 import TARGETS as OLD_TARGETS
from aiku.core import PackError,read_yaml,validate_data
from aiku.integration import _digest,replay_results

ROOT=Path(__file__).resolve().parents[1];EX=ROOT/'examples';FIX=EX/'evidence-calculation-v034';OLD=EX/'evidence-calculation-v033'
class AdvancedULCalculationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.packs,cls.routes,cls.catalog=load_pilot_contracts(ROOT/'knowledge/packs/nr-ul-throughput',
            EX/'evidence-bindings/nr-ul-throughput-v023-catalog.yaml',EX/'capabilities/telecom-v0.9.yaml')
        cls.definition,cls.overlay,cls.request=(read_yaml(FIX/(n+'.json')) for n in ('definition','overlay','request'))
        cls.expected=read_yaml(FIX/'expected-summary.json')
        cls.snapshots={n:read_yaml(FIX/(n+'.json')) for n in cls.expected}
        cls.reports={}
    def run_case(self,scenario,snap=None,definition=None):
        return calculate_evidence(self.definition if definition is None else definition,
               self.snapshots[scenario] if snap is None else snap,self.overlay,self.request,self.packs,self.routes,self.catalog)
    def report(self,scenario):
        if scenario not in self.reports:self.reports[scenario]=self.run_case(scenario)
        return self.reports[scenario]
    def trace(self,r,slug,eid):
        return next(t for t in r['traces'] if (t['unit_id'],t['evidence_id'])==('nr.ul.'+slug,eid))
    def state(self,r,slug,eid):return self.trace(r,slug,eid)['state']
    def value(self,d):return Fraction(d['numerator'],d['denominator'])
    def metric(self,r,slug,eid,k):return self.value(self.trace(r,slug,eid)['measurements'][k])
    def modify(self,snap,code,field,val,phase='current',all_bins=False):
        source=next(s for s in snap['sources'] if s['source']['id'].endswith('.'+code))
        rows=[r for r in source['records'] if r['phase']==phase]
        for row in rows if all_bins else rows[:1]:
            if val is None:row['values'].pop(field)
            else:row['values'][field]['value']=val
        return snap
    def test_exact_79_target_coverage_and_preserved_old_pins(self):
        pack=next(iter(self.packs.values()))
        required={(u,e['id']) for u,v in pack.units.items() for e in v['evidence'] if e['required']}
        chosen={u for u,e in TARGETS}
        self.assertEqual((len(pack.units),len(required)),(48,203))
        self.assertEqual(set(TARGETS),{(u,e) for u,e in required if u in chosen})
        self.assertEqual((len(TARGETS),len(CALCULATORS),len(FIELDS),len(chosen)),(79,43,15,17))
        for key,op in OLD_TARGETS.items():self.assertEqual(TARGETS[key],op)
        old,overlay,req=(read_yaml(OLD/(n+'.json')) for n in ('definition','overlay','request'))
        new={(t['unit_id'],t['evidence_id']):t for t in self.definition['targets']}
        for t in old['targets']:self.assertEqual(t,new[t['unit_id'],t['evidence_id']])
        self.assertEqual(old['criteria']['values'],{k:self.definition['criteria']['values'][k] for k in old['criteria']['values']})
        r=calculate_evidence(old,read_yaml(OLD/'power-limited.json'),overlay,req,self.packs,self.routes,self.catalog)
        self.assertEqual({t['unit_id']+'/'+t['evidence_id']:t['state'] for t in r['traces']},
                         read_yaml(OLD/'expected-summary.json')['power-limited']['predicate_states'])
    def test_scenarios_and_replay(self):
        for scenario,expected in self.expected.items():
            with self.subTest(scenario=scenario):
                r=self.report(scenario)
                self.assertEqual(len(r['traces']),79)
                self.assertEqual({t['unit_id']+'/'+t['evidence_id']:t['state'] for t in r['traces']},expected['predicate_states'])
                self.assertEqual(sorted(a['unit_id'] for a in r['replay']['assessments'] if a['all_required_supported']),
                                 [] if scenario in ('normal','incomplete') else ['nr.ul.'+scenario])
                self.assertEqual(r['snapshot_digest'],_digest(self.snapshots[scenario]))
                self.assertEqual(r['replay'],replay_results(self.overlay,self.request,r['evidence_results'],self.packs,self.routes))
                validate_data(r['evidence_results'],'evidence-results')
                self.assertFalse(r['collection_authorized']);self.assertFalse(r['execution_authorized'])
        self.assertEqual(self.expected['incomplete']['result_counts']['unknown'],26)
    def test_pathloss_reference_planes_and_spatial_matching(self):
        r=self.report('high-pathloss')
        self.assertEqual(self.metric(r,'high-pathloss','e1','change'),10)
        self.assertEqual(self.value(self.trace(r,'high-pathloss','e2')['measurements']['spatial_desired_power_drop_per_bin'][0]),10)
        snap=deepcopy(self.snapshots['high-pathloss'])
        self.modify(snap,'spatial','linkbudget_matched',False)
        self.modify(snap,'interf','spatial_loss_interference_dbm',[-94]*6)
        r=self.run_case('high-pathloss',snap)
        self.assertEqual(self.state(r,'high-pathloss','e1'),'unknown')
        self.assertEqual(self.state(r,'high-pathloss','e2'),'unknown')
    def test_power_residual_and_correlation_require_independent_context(self):
        r=self.report('power-control-bias')
        self.assertEqual(self.metric(r,'power-control-bias','e2','r_squared'),1)
        self.assertEqual(self.trace(r,'power-control-bias','e2')['measurements']['correlation_sign'],1)
        snap=deepcopy(self.snapshots['power-control-bias'])
        self.modify(snap,'conf','residual_expectation_approved',False)
        self.modify(snap,'interf','alignment_interference_dbm',[-90]*6)
        r=self.run_case('power-control-bias',snap)
        for e in ('e1','e2'):self.assertEqual(self.state(r,'power-control-bias',e),'unknown')
        snap=deepcopy(self.snapshots['power-control-bias'])
        self.modify(snap,'power','alignment_actual_dbm',[9]*6,all_bins=True)
        self.assertEqual(self.state(self.run_case('power-control-bias',snap),'power-control-bias','e2'),'unknown')
    def test_effective_power_reduction_requires_applicable_regime(self):
        r=self.report('power-backoff')
        self.assertEqual(self.value(self.trace(r,'power-backoff','e1')['measurements']['material_effective_reduction_share'][0]),1)
        snap=deepcopy(self.snapshots['power-backoff'])
        self.modify(snap,'power','max_authorized',False)
        self.modify(snap,'power','backoff_other_limits_excluded',False)
        r=self.run_case('power-backoff',snap)
        for e in ('e1','e2'):self.assertEqual(self.state(r,'power-backoff',e),'unknown')
        snap=deepcopy(self.snapshots['power-backoff'])
        self.modify(snap,'conf','backoff_regime_applicable',False,all_bins=True)
        self.assertEqual(self.state(self.run_case('power-backoff',snap),'power-backoff','e2'),'refuted')
    def test_concurrent_transmissions_effective_leg_matching(self):
        r=self.report('power-sharing')
        self.assertEqual(self.value(self.trace(r,'power-sharing','e1')['measurements']['actual_concurrent_share'][0]),Fraction(1,2))
        self.assertEqual(self.value(self.trace(r,'power-sharing','e2')['measurements']['actual_overlap_leg_comparisons'][0]['paired_power_drop']),4)
        snap=deepcopy(self.snapshots['power-sharing'])
        self.modify(snap,'sched','concurrent_overlap',49)
        self.modify(snap,'paths','leg_effective_matched',False)
        r=self.run_case('power-sharing',snap)
        for e in ('e1','e2'):self.assertEqual(self.state(r,'power-sharing',e),'unknown')
    def test_mcs_table_and_first_attempt_format_qualification(self):
        r=self.report('aggressive-mcs')
        self.assertEqual(self.value(self.trace(r,'aggressive-mcs','e2')['measurements']['format_first_tx_bler_excess'][0]),Fraction(4,19))
        snap=deepcopy(self.snapshots['aggressive-mcs'])
        self.modify(snap,'sched','mcs_high_table','synthetic-different-table')
        self.modify(snap,'harq','format_high_unresolved',1)
        r=self.run_case('aggressive-mcs',snap)
        for e in ('e1','e2'):self.assertEqual(self.state(r,'aggressive-mcs',e),'unknown')
        snap=deepcopy(self.snapshots['aggressive-mcs'])
        self.modify(snap,'sched','mcs_high_tbs_bits',[9000]*6,all_bins=True)
        self.assertEqual(self.state(self.run_case('aggressive-mcs',snap),'aggressive-mcs','e1'),'refuted')
    def test_conservative_format_requires_capability_and_retx_context(self):
        r=self.report('conservative-mcs')
        self.assertEqual(self.value(self.trace(r,'conservative-mcs','e2')['measurements']['useful_payload_per_resource_drop'][0]),Fraction(1,2))
        snap=deepcopy(self.snapshots['conservative-mcs'])
        self.modify(snap,'cap','mcs_low_supported',False)
        self.modify(snap,'harq','payload_resource_retx',2000)
        self.modify(snap,'harq','payload_resource_new',7000)
        self.modify(snap,'harq','first_unresolved',1)
        r=self.run_case('conservative-mcs',snap)
        for e in ('e1','e2','e4'):self.assertEqual(self.state(r,'conservative-mcs',e),'unknown')
    def test_actual_slot_scarcity_resource_and_rf_matched(self):
        r=self.report('ul-slot-scarcity')
        self.assertEqual(self.value(self.trace(r,'ul-slot-scarcity','e1')['measurements']['usable_ul_symbol_deficit'][0]),Fraction(1,2))
        m=self.trace(r,'ul-slot-scarcity','e2')['measurements']['matched_scarcity_bins'][0]
        self.assertEqual(self.value(m['payload_per_symbol_relative_change']),0)
        snap=deepcopy(self.snapshots['ul-slot-scarcity'])
        self.modify(snap,'sched','slot_candidate_symbols',999)
        self.modify(snap,'rf','scarcity_sinr_db',[1]*6)
        r=self.run_case('ul-slot-scarcity',snap)
        for e in ('e1','e2'):self.assertEqual(self.state(r,'ul-slot-scarcity',e),'unknown')
    def test_crosslink_requires_actual_tf_overlap_and_calibrated_clock(self):
        r=self.report('crosslink')
        self.assertEqual(self.value(self.trace(r,'crosslink','e1')['measurements']['qualified_plausible_overlap_share'][0]),Fraction(2,5))
        self.assertEqual(self.value(self.trace(r,'crosslink','e2')['measurements']['overlap_interference_excess'][0]),20)
        snap=deepcopy(self.snapshots['crosslink'])
        self.modify(snap,'sync','crosslink_clock_uncertainty_us',3)
        self.modify(snap,'sched','pattern_overlap_count',7)
        r=self.run_case('crosslink',snap)
        for e in ('e1','e2'):self.assertEqual(self.state(r,'crosslink',e),'unknown')
        snap=deepcopy(self.snapshots['crosslink'])
        self.modify(snap,'topo','crosslink_coupling_plausible',False,all_bins=True)
        self.assertEqual(self.state(self.run_case('crosslink',snap),'crosslink','e1'),'refuted')
    def test_stale_phr_requires_actual_relevant_change_or_inapplicability(self):
        r=self.report('power-headroom-stale')
        self.assertEqual(self.value(self.trace(r,'power-headroom-stale','e1')['measurements']['known_superseded_or_inapplicable_phr_share'][0]),1)
        snap=deepcopy(self.snapshots['power-headroom-stale'])
        self.modify(snap,'sched','stale_phr_change_observed',False,all_bins=True)
        self.modify(snap,'power','phr_pair_new_age_ms',[41]*6)
        r=self.run_case('power-headroom-stale',snap)
        self.assertEqual(self.state(r,'power-headroom-stale','e1'),'refuted')
        self.assertEqual(self.state(r,'power-headroom-stale','e2'),'unknown')
    def test_duplicate_lineage_type_and_scope(self):
        snap=deepcopy(self.snapshots['high-pathloss'])
        self.modify(snap,'power','linkbudget_lineage','synthetic-v034-linkbudget-current-1')
        self.modify(snap,'rf','spatial_loss_complete',False)
        r=self.run_case('high-pathloss',snap)
        for e in ('e1','e2'):self.assertEqual(self.state(r,'high-pathloss',e),'unknown')
        snap=deepcopy(self.snapshots['high-pathloss']);snap['sources'][0]['scope']['direction']='DL'
        with self.assertRaises(PackError):self.run_case('high-pathloss',snap)
        snap=deepcopy(self.snapshots['aggressive-mcs']);self.modify(snap,'sched','mcs_high_actual_index',[True]*6)
        with self.assertRaises(PackError):self.run_case('aggressive-mcs',snap)

if __name__=='__main__':unittest.main()

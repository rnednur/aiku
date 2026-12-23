"""Full DL coverage, boundary reconciliation and negative-path tests."""
from copy import deepcopy
from fractions import Fraction
from pathlib import Path
import runpy
import unittest

from aiku.calculation import calculate_evidence,load_pilot_contracts
from aiku.calculation_v032 import TARGETS,CALCULATORS,FIELDS
from aiku.core import PackError,read_yaml,validate_data
from aiku.integration import _digest,replay_results

ROOT=Path(__file__).resolve().parents[1];EX=ROOT/'examples';FIX=EX/'evidence-calculation-v032'
L='nr.dl.transport-loss';F='nr.dl.transport-flow-control';A='nr.dl.qos-ambr';M='nr.dl.qos-mfbr'
U='nr.dl.upstream-bottleneck';APP='nr.dl.application-limited';ART='nr.dl.measurement-artifact';C='nr.dl.cohort-mix'


class CompleteDLCalculationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.packs,cls.routes,cls.catalog=load_pilot_contracts(ROOT/'knowledge/packs/nr-dl-throughput',
            EX/'evidence-bindings/nr-dl-throughput-v023-catalog.yaml',EX/'capabilities/telecom-v0.9.yaml')
        cls.definition,cls.overlay,cls.request=(read_yaml(FIX/(n+'.json')) for n in ('definition','overlay','request'))
        cls.expected=read_yaml(FIX/'expected-summary.json')
        cls.scenarios={n:read_yaml(FIX/(n+'.json')) for n in cls.expected}

    def calculate(self,scenario='transport-loss',snapshot=None,definition=None):
        return calculate_evidence(self.definition if definition is None else definition,
            self.scenarios[scenario] if snapshot is None else snapshot,self.overlay,self.request,
            self.packs,self.routes,self.catalog)

    def trace(self,report,uid,eid):
        return next(t for t in report['traces'] if (t['unit_id'],t['evidence_id'])==(uid,eid))

    def state(self,report,uid,eid):return self.trace(report,uid,eid)['state']
    def metric(self,datum):return Fraction(datum['numerator'],datum['denominator'])
    def measure(self,report,uid,eid,name):return self.metric(self.trace(report,uid,eid)['measurements'][name])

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

    def test_full_exact_required_predicate_coverage_and_historical_pins(self):
        pack=next(iter(self.packs.values()))
        required={(uid,e['id']) for uid,u in pack.units.items() for e in u['evidence'] if e['required']}
        self.assertEqual(set(TARGETS),required)
        self.assertEqual(len(TARGETS),140);self.assertEqual(len(CALCULATORS),74)
        self.assertEqual(len({u for u,e in TARGETS}),34);self.assertEqual(len(FIELDS),23)
        targets={(t['unit_id'],t['evidence_id']):t for t in self.definition['targets']}
        for dirname,scenario in [('evidence-calculation','congestion'),('evidence-calculation-v029','aggressive-mcs'),
                                 ('evidence-calculation-v030','low-rank'),('evidence-calculation-v031','interference')]:
            old=EX/dirname;definition=read_yaml(old/'definition.json')
            for t in definition['targets']:self.assertEqual(t,targets[t['unit_id'],t['evidence_id']])
            self.assertEqual(definition['criteria']['values'],
                {k:self.definition['criteria']['values'][k] for k in definition['criteria']['values']})
            overlay,req=(read_yaml(old/(n+'.json')) for n in ('overlay','request'))
            expected=read_yaml(old/'expected-summary.json')[scenario]['predicate_states']
            r=calculate_evidence(definition,read_yaml(old/(scenario+'.json')),overlay,req,self.packs,self.routes,self.catalog)
            self.assertEqual({t['unit_id']+'/'+t['evidence_id']:t['state'] for t in r['traces']},expected)

    def test_scenarios_and_typed_replay(self):
        expected={'transport-loss':[L],'transport-flow-control':[F],'qos-ambr':[A],'qos-mfbr':[M],
                  'upstream-bottleneck':[U],'application-limited':[APP],'measurement-artifact':[],
                  'cohort-mix':[C],'incomplete':[]}
        for scenario,units in expected.items():
            with self.subTest(scenario=scenario):
                r=self.calculate(scenario)
                self.assertEqual(len(r['traces']),140)
                self.assertEqual(len({t['calculator']['id'] for t in r['traces']}),74)
                self.assertEqual({t['unit_id']+'/'+t['evidence_id']:t['state'] for t in r['traces']},self.expected[scenario]['predicate_states'])
                self.assertEqual(sorted(a['unit_id'] for a in r['replay']['assessments'] if a['all_required_supported']),units)
                self.assertEqual(r['snapshot_digest'],_digest(self.scenarios[scenario]))
                self.assertEqual(r['replay'],replay_results(self.overlay,self.request,r['evidence_results'],self.packs,self.routes))
                validate_data(r['evidence_results'],'evidence-results')
                self.assertFalse(r['collection_authorized']);self.assertFalse(r['execution_authorized'])
        self.assertEqual(self.expected['incomplete']['result_counts']['unknown'],9)

    def test_nru_and_transport_distinct_qualified_packet_losses(self):
        r=self.calculate()
        self.assertEqual(self.measure(r,L,'e1','current'),Fraction(1,5))
        self.assertEqual(self.measure(r,L,'e1','baseline'),Fraction(1,100))
        self.assertEqual(self.measure(r,L,'e2','current'),Fraction(3,20))
        self.assertEqual(self.measure(r,L,'e2','baseline'),Fraction(1,100))
        self.unknown('transport-loss','flow','nru_unresolved',1,L,'e1')
        self.unknown('transport-loss','flow','nru_received',81,L,'e1')
        self.unknown('transport-loss','paths','nru_effective_path',False,L,'e1')
        self.unknown('transport-loss','paths','nru_complete',False,L,'e1')
        self.unknown('transport-loss','transport','transport_unresolved',1,L,'e2')
        self.unknown('transport-loss','flow','transport_loss_confirmed',29,L,'e2')
        self.unknown('transport-loss','paths','transport_loss_context','synthetic-unrelated-path',L,'e2')
        snap=self.change('transport-loss','flow','nru_confirmed_lost',1,all_bins=True)
        snap=self.change('transport-loss','flow','nru_received',99,all_bins=True,snapshot=snap)
        report=self.calculate('transport-loss',snap)
        self.assertEqual(self.state(report,L,'e1'),'refuted')
        self.assertEqual(self.state(report,L,'e2'),'supported')

    def test_feedback_rate_and_actual_underfeed_not_inferred(self):
        r=self.calculate('transport-flow-control')
        self.assertEqual(self.metric(self.trace(r,F,'e1')['measurements']['per_bin_rate_deficit'][0]),Fraction(1,2))
        self.assertEqual(self.metric(self.trace(r,F,'e2')['measurements']['per_bin_underfed_with_headroom_fraction'][0]),Fraction(7,9))
        self.unknown('transport-flow-control','flow','feedback_rate_field_valid',False,F,'e1')
        self.unknown('transport-flow-control','demand','feedback_expected_bps',0,F,'e1')
        self.unknown('transport-flow-control','flow','feedback_eligible_samples',0,F,'e1')
        self.unknown('transport-flow-control','sched','underfeed_eligible_backlogged_seconds',200,F,'e2')
        self.unknown('transport-flow-control','sched','underfed_with_headroom_seconds',230,F,'e2')
        self.unknown('transport-flow-control','sched','underfeed_complete',False,F,'e2')
        snap=self.change('transport-flow-control','sched','underfed_with_headroom_seconds',0,all_bins=True)
        self.assertEqual(self.state(self.calculate('transport-flow-control',snap),F,'e2'),'refuted')

    def test_ambr_and_mfbr_require_scope_active_authorized_enforcement(self):
        r=self.calculate('qos-ambr')
        self.assertEqual(self.measure(r,A,'e1','policy_rate'),40000000)
        self.assertEqual(self.metric(self.trace(r,A,'e1')['measurements']['engaged_fraction_per_bin'][0]),Fraction(4,5))
        self.assertEqual(self.state(r,M,'e1'),'refuted')
        r=self.calculate('qos-mfbr')
        self.assertEqual(self.state(r,M,'e1'),'supported')
        self.assertEqual(self.state(r,A,'e1'),'refuted')
        self.unknown('qos-ambr','qos','policy_authorized',False,A,'e1',all_bins=True)
        self.unknown('qos-ambr','qos','policy_flow_class','synthetic-gbr',A,'e1',all_bins=True)
        self.unknown('qos-ambr','rate','policy_admitted_bytes',1499999999,A,'e1')
        self.unknown('qos-mfbr','flow','policy_observed_seconds',0,M,'e1')
        self.unknown('qos-mfbr','flow','policy_limited_seconds',301,M,'e1')
        self.unknown('qos-ambr','paths','policy_flow_class','synthetic-gbr',A,'e2')
        snap=self.change('qos-ambr','flow','policy_limited_seconds',0,all_bins=True)
        self.assertEqual(self.state(self.calculate('qos-ambr',snap),A,'e1'),'refuted')
        snap=self.change('qos-mfbr','paths','policy_scope_member',False,all_bins=True)
        self.assertEqual(self.state(self.calculate('qos-mfbr',snap),M,'e2'),'refuted')
        # UE AMBR and session AMBR are both permissible only with actual
        # qualified matching non-GBR scope identity.
        snap=self.change('qos-ambr','qos','policy_rule_kind','synthetic-ue-ambr',all_bins=True)
        self.assertEqual(self.state(self.calculate('qos-ambr',snap),A,'e1'),'supported')

    def test_upstream_ingress_and_independent_nonradio_impairment(self):
        r=self.calculate('upstream-bottleneck')
        self.assertEqual(self.metric(self.trace(r,U,'e1')['measurements']['per_bin_arrival_deficit'][0]),Fraction(1,2))
        self.assertEqual(self.metric(self.trace(r,U,'e2')['measurements']['delay']['change']),40)
        self.assertEqual(self.metric(self.trace(r,U,'e2')['measurements']['loss']['change']),0)
        self.unknown('upstream-bottleneck','app','upstream_controlled_authorized',False,U,'e1')
        self.unknown('upstream-bottleneck','demand','upstream_offered_bytes',1,U,'e1')
        self.unknown('upstream-bottleneck','flow','upstream_arrived_bytes',4000000000,U,'e1')
        self.unknown('upstream-bottleneck','paths','upstream_nonradio_path',False,U,'e2')
        self.unknown('upstream-bottleneck','transport','upstream_delay_ms',[5,6],U,'e2')
        self.unknown('upstream-bottleneck','transport','upstream_unresolved_packets',1,U,'e2')

    def test_application_ordinary_and_controlled_distinct_exposures(self):
        r=self.calculate('application-limited')
        self.assertEqual(self.measure(r,APP,'e1','relative_change'),Fraction(1,2))
        self.assertEqual(self.measure(r,APP,'e2','current_goodput'),80)
        self.assertEqual(self.measure(r,APP,'e3','qualified_headroom_bin_fraction'),1)
        self.assertEqual(self.state(r,A,'e3'),'unknown') # generic PRB headroom needs ordinary backlog
        self.unknown('application-limited','app','ordinary_offered_bytes',1,APP,'e1')
        self.unknown('application-limited','app','transfer_authorized_recorded',False,APP,'e2')
        self.unknown('application-limited','rf','transfer_rf_matched',False,APP,'e2')
        self.unknown('application-limited','rate','transfer_delivered_bytes',1,APP,'e2')
        self.unknown('application-limited','demand','transfer_backlogged_seconds',0,APP,'e3',all_bins=True)
        self.unknown('application-limited','sched','transfer_allocated_prb_symbols',10001,APP,'e3')
        snap=self.change('application-limited','ctx','ordinary_lineage','synthetic-v032-transfer-current-0')
        r=self.calculate('application-limited',snap)
        self.assertEqual(self.state(r,APP,'e2'),'unknown')
        self.assertEqual(self.state(r,APP,'e3'),'unknown')

    def test_artifact_does_not_force_real_degradation_symptom(self):
        r=self.calculate('measurement-artifact')
        self.assertEqual(self.state(r,ART,'symptom'),'unknown')
        self.assertEqual(self.state(r,ART,'e1'),'supported')
        self.assertEqual(self.state(r,ART,'e2'),'supported')
        self.assertEqual(self.trace(r,ART,'e1')['measurements']['changed_metadata_fields'],['reported_time_definition'])
        self.assertEqual(self.measure(r,ART,'e2','apparent_relative_drop'),Fraction(1,2))
        self.assertEqual(self.measure(r,ART,'e2','independent_relative_drop'),0)
        self.assertEqual(self.measure(r,ART,'e2','independent_current'),80)
        self.unknown('measurement-artifact','measurement','reported_kpi_complete',False,ART,'e1')
        self.unknown('measurement-artifact','measurement','independent_method_distinct',False,ART,'e2')
        self.unknown('measurement-artifact','rate','independent_time_definition','synthetic-changed',ART,'e2')
        self.unknown('measurement-artifact','rate','independent_samples',0,ART,'e2')
        snap=self.change('measurement-artifact','rate','independent_bytes',1500000000,all_bins=True)
        self.assertEqual(self.state(self.calculate('measurement-artifact',snap),ART,'e2'),'refuted')

    def test_cohort_reweighting_exact_and_reconciled(self):
        r=self.calculate('cohort-mix')
        self.assertEqual(self.measure(r,C,'e1','total_variation'),Fraction(3,5))
        self.assertEqual(self.measure(r,C,'e2','mix_only_counterfactual'),36)
        self.assertEqual(self.measure(r,C,'e2','actual_current'),36)
        self.assertEqual(self.measure(r,C,'e2','actual_drop'),Fraction(4,7))
        self.assertEqual(self.measure(r,C,'e2','within_rate_residual'),0)
        self.assertEqual([self.metric(v) for v in self.trace(r,C,'e2')['measurements']['current_rates']],[20,100])
        self.unknown('cohort-mix','cap','cohort_definition_matched',False,C,'e1')
        self.unknown('cohort-mix','rf','cohort_radio_matched',False,C,'e2')
        self.unknown('cohort-mix','demand','cohort_active_seconds',[200,100],C,'e1')
        self.unknown('cohort-mix','rate','cohort_samples',[1,29],C,'e2')
        self.unknown('cohort-mix','rate','cohort_bytes',[600000001,750000000],C,'e2')
        self.unknown('cohort-mix','rate','cohort_seconds',[300,0],C,'e2')
        self.assertEqual(self.state(self.calculate('transport-loss'),C,'e2'),'refuted')

    def test_types_versions_and_duplicate_lineage(self):
        wrong=deepcopy(self.definition);wrong['version']='0.4.0'
        with self.assertRaises(PackError):self.calculate(definition=wrong)
        for scenario,code,field,value in [('transport-loss','flow','nru_sent',-1),
            ('cohort-mix','rate','cohort_seconds',[True,60]),('cohort-mix','rate','cohort_samples',[15.2,14.8])]:
            with self.subTest(field=field),self.assertRaises(PackError):
                self.calculate(scenario,self.change(scenario,code,field,value))
        snap=None
        for code in ('flow','paths'):
            snap=self.change('transport-loss',code,'nru_lineage','synthetic-v032-nru-current-0',
                             phase='baseline',snapshot=snap)
        self.assertEqual(self.state(self.calculate('transport-loss',snap),L,'e1'),'unknown')

    def test_reproducibility(self):
        generated=runpy.run_path(str(ROOT/'scripts/build_dl_calculation_v032.py'))['build']()
        self.assertEqual(set(generated),{p.name for p in FIX.glob('*.json')})
        for n,data in generated.items():self.assertEqual(data,read_yaml(FIX/n))

if __name__=='__main__':unittest.main()

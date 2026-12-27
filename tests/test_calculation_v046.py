"""RF PCI, beam and recovery route calculations and fail-closed comparisons."""
from copy import deepcopy
from fractions import Fraction
import json
from pathlib import Path
import unittest
from aiku.calculation import calculate_evidence,load_pilot_contracts
from aiku.calculation_v046 import TARGETS,CALCULATORS,FIELDS,SLUGS,NEW_SLUGS
from aiku.core import PackError,validate_data
from aiku.integration import replay_results,compile_plan,_key,_digest
import runpy
ROOT=Path(__file__).resolve().parents[1];EX=ROOT/'examples';FIX=EX/'evidence-calculation-v046'
def read(folder,name):return json.loads((folder/(name+'.json')).read_text())
class BeamRFTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.packs,cls.routes,cls.catalog=load_pilot_contracts(ROOT/'knowledge/packs/nr-rf-coverage',EX/'evidence-bindings/nr-rf-coverage-v023-catalog.yaml',EX/'capabilities/telecom-v0.9.yaml')
        cls.definition=read(FIX,'definition');cls.overlay=read(FIX,'overlay');cls.requests={d:read(FIX,'request-'+d.lower()) for d in ('DL','UL')}
        cls.expected=read(FIX,'expected-summary');cls.manifest=read(FIX,'scenario-manifest');cls.reports={};cls.snapshots={}
        generator=runpy.run_path(str(ROOT/'scripts/build_rf_calculation_v046.py'))
        plans={d:compile_plan(cls.overlay,req,cls.packs,cls.routes) for d,req in cls.requests.items()}
        for name,row in cls.manifest.items():
            cls.snapshots[name]=read(FIX,name) if row['stored'] else generator['make_snapshot'](name,plans[row['direction']],cls.definition,row['direction'])
            if _digest(cls.snapshots[name])!=row['digest']:raise AssertionError('Scenario digest mismatch: '+name)
    def run_case(self,s,snapshot=None,request=None):
        return calculate_evidence(self.definition,self.snapshots[s] if snapshot is None else snapshot,self.overlay,
            self.requests[self.expected[s]['direction']] if request is None else request,self.packs,self.routes,self.catalog)
    def report(self,s):
        if s not in self.reports:self.reports[s]=self.run_case(s)
        return self.reports[s]
    def trace(self,r,s,e):return next(t for t in r['traces'] if (t['unit_id'],t['evidence_id'])==('nr.rf.'+s,e))
    def check(self,s,edits,e,state='unknown'):
        snap=deepcopy(self.snapshots[s])
        for code,field,val,*rest in edits:
            every=rest[0] if rest else False;phase=rest[1] if len(rest)>1 else 'current'
            rows=[r for src in snap['sources'] if src['source']['id'].endswith('.'+code) for r in src['records'] if r['phase']==phase]
            for row in rows if every else rows[:1]:
                if val is None:row['values'].pop(field)
                else:row['values'][field]['value']=val
        # Replay only the selected exact route, keeping required sources and full definition pins.
        req=deepcopy(self.requests[self.expected[s]['direction']]);req['requests']=[x for x in req['requests'] if x['unit_id']=='nr.rf.'+s and x['evidence_id']==e]
        plan=compile_plan(self.overlay,req,self.packs,self.routes);needed={_key(x) for x in plan['requests'][0]['route']['source_contracts']}
        snap['sources']=[x for x in snap['sources'] if _key(x['source']) in needed];snap['plan_digest']=plan['plan_digest']
        self.assertEqual(self.trace(self.run_case(s,snap,req),s,e)['state'],state)
    def measure(self,s,e,key):
        v=self.trace(self.report(s),s,e)['measurements']['per_bin'][0][key];return Fraction(v['numerator'],v['denominator'])
    def test_exact_registry_and_prior_pins(self):
        from aiku.calculation_v045 import TARGETS as OLD,CALCULATORS as OLD_CALC
        from aiku.calculation_v032 import TARGETS as DL,CALCULATORS as DLC
        from aiku.calculation_v037 import TARGETS as UL,CALCULATORS as ULC
        from aiku.calculation_v042 import TARGETS as CAP,CALCULATORS as CAPC
        units=next(iter(self.packs.values())).units
        required={(u,e['id']) for u,v in units.items() for e in v['evidence'] if e['required']}
        self.assertEqual((len(units),len(required),len(TARGETS),len(CALCULATORS)),(62,248,216,163))
        self.assertEqual(set(TARGETS),{(u,e) for u,e in required if u.removeprefix('nr.rf.') in SLUGS})
        self.assertEqual({k:TARGETS[k] for k in OLD},OLD)
        self.assertEqual({k:CALCULATORS[k] for k in OLD_CALC},OLD_CALC)
        old=read(EX/'evidence-calculation-v045','definition');new={(t['unit_id'],t['evidence_id']):t for t in self.definition['targets']}
        for t in old['targets']:self.assertEqual(t,new[t['unit_id'],t['evidence_id']])
        self.assertEqual({k:self.definition['criteria']['values'][k] for k in old['criteria']['values']},old['criteria']['values'])
        self.assertEqual((len(DL)+len(UL)+len(CAP)+len(TARGETS),len(DLC)+len(ULC)+len(CAPC)+len(CALCULATORS)),(751,489))
    def test_all_scenario_replays_and_direction(self):
        self.assertEqual(set(self.expected),set(NEW_SLUGS)|{'azimuth-mismatch','cochannel-interference','crosslink-interference','normal','normal-ul','incomplete','missing-csi'})
        for s,v in self.expected.items():
            with self.subTest(s=s):
                r=self.report(s);self.assertEqual(len(r['traces']),216)
                self.assertEqual({t['unit_id']+'/'+t['evidence_id']:t['state'] for t in r['traces']},v['predicate_states'])
                self.assertEqual([a['unit_id'] for a in r['replay']['assessments'] if a['all_required_supported']],['nr.rf.'+s] if s in SLUGS else [])
                if v['direction']=='DL':
                    for h in ('uplink-coverage','ul-interference','crosslink-interference','synchronization-mismatch','srs-beam-quality'):
                        for e in ('e1','e2','e3'):self.assertEqual(self.trace(r,h,e)['state'],'unknown')
                else:
                    for h in ('tx-path-loss','reference-power-shift','data-beam-mismatch','csi-aging'):
                        for e in ('e1','e2','e3'):self.assertEqual(self.trace(r,h,e)['state'],'unknown')
                self.assertEqual(r['replay'],replay_results(self.overlay,self.requests[v['direction']],r['evidence_results'],self.packs,self.routes))
                validate_data(r['evidence_results'],'evidence-results')
                self.assertFalse(r['collection_authorized']);self.assertFalse(r['execution_authorized'])
        self.assertGreater(self.expected['incomplete']['result_counts']['unknown'],0)

    def test_physical_identity_and_partition(self):
        self.measure('pci-alias','e2','mean_minimum_reassigned_fraction')
        self.assertEqual(self.measure('pci-alias','e2','mean_minimum_reassigned_fraction'),Fraction(2,5))
        self.check('pci-collision',[('topo','pci_collision_observation_cell_b','synthetic-v046-pci-collision-cell_a')],'e1')
        self.check('pci-collision', [('topo','pci_collision_'+p+'_frequency_b',[3510000]*10,True) for p in ('observation','corroboration')],'e1','refuted')
        self.check('pci-confusion',[('measurement','pci_confusion_corroboration_intended_target',[0]*10),('mob','pci_confusion_corroboration_intended_target',[0]*10),('mob','pci_confusion_discriminator_intended_target',[0]*10)],'e2')
        self.check('pci-alias',[('topo','pci_alias_corroboration_raw_a',[10]*10),('spatial','pci_alias_corroboration_raw_a',[10]*10)],'e2')
        self.check('pci-alias',[('rf','pci_alias_discriminator_quality_count',[10]*10)],'e3')
    def test_actual_independent_data_and_alternate_measurements(self):
        self.check('data-beam-mismatch',[('rf','data_beam_mismatch_observation_data_quality',None)],'e1')
        self.check('data-beam-mismatch',[(c,'data_beam_mismatch_observation_data_quality',[12]*10,True) for c in ('beam','rf')],'e1','refuted')
        self.assertEqual(self.measure('beam-coverage-hole','e1','bounded_zero_viable_extent'),70)
        self.check('beam-coverage-hole',[('rf','beam_coverage_hole_observation_assessed',[1]*10)],'e1')
        self.check('beam-coverage-hole',[(c,'beam_coverage_hole_corroboration_alternate_assessed',[0]*10) for c in ('rf','beam')],'e2')
        self.check('beam-coverage-hole', [('spatial','beam_coverage_hole_'+p+'_distance',[0]*10) for p in ('observation','corroboration','discriminator')],'e1')
    def test_beam_choice_and_persistence(self):
        self.assertEqual(self.measure('beam-selection','e1','mean_candidate_quality_advantage'),Fraction(47,5))
        self.check('beam-selection',[('beam','beam_selection_observation_candidate_beam','synthetic-v046-beam-selection-serving_beam')],'e1')
        self.check('beam-selection',[('beam','beam_selection_corroboration_candidate_available_ms',[5]*10)],'e2')
        self.check('beam-selection',[('rate','beam_selection_discriminator_serving_rate',[50]*10,True)],'e3','refuted')
    def test_switching_and_blockage(self):
        self.assertEqual(self.measure('beam-switch-instability','e1','mean_switch_rate_increase'),Fraction(12,5))
        self.check('beam-switch-instability',[('spatial','beam_switch_instability_discriminator_confounder',[1]*10,True)],'e3','refuted')
        self.check('beam-switch-instability',[(c,'beam_switch_instability_corroboration_'+k,[250 if k.endswith('start') else 260]*10,True) for c,k in [('ctrl','control_gap_start'),('ctrl','control_gap_end'),('rate','data_gap_start'),('rate','data_gap_end')]],'e2','refuted')
        self.assertEqual(self.measure('sudden-blockage','e1','largest_adjacent_drop'),15)
        self.check('sudden-blockage',[('rf','sudden_blockage_observation_path_power',None)],'e1')
        self.check('sudden-blockage',[(c,'sudden_blockage_observation_path_power',[-100]*16,True) for c in ('beam','rf')],'e1','refuted')
    def test_recovery_event_and_candidate_completeness(self):
        self.assertEqual(self.measure('beam-failure','e2','mean_service_gap_overlap'),Fraction(4,5))
        self.check('beam-failure',[('beam','beam_failure_observation_monitored',[0]*10)],'e1')
        self.check('recovery-no-candidate',[('beam','recovery_no_candidate_observation_assessed',[1]*10)],'e1')
        self.assertEqual(self.measure('recovery-attempt-failure','e2','mean_resolved_attempt_failure_share'),Fraction(4,5))
        self.check('recovery-attempt-failure',[('ctrl','recovery_attempt_failure_corroboration_pending',[1]*8+[0]*2)],'e2')
        self.check('recovery-attempt-failure',[('ctrl','recovery_attempt_failure_discriminator_deadline_ms',[200]*10)],'e3')
    def test_direct_csi_and_srs_only(self):
        self.assertEqual(self.measure('csi-aging','e1','mean_evidence_age_increase'),40)
        self.check('csi-aging',[('rf','csi_aging_observation_measure_observed',None)],'e1')
        self.check('csi-aging',[(c,'csi_aging_'+p+'_report_observed',[100]*10) for c in ('rf','sched') for p in ('observation','corroboration')],'e1')
        for e in ('e1','e2','e3'):self.assertEqual(self.trace(self.report('missing-csi'),'csi-aging',e)['state'],'unknown')
        self.assertEqual(self.measure('srs-beam-quality','e1','mean_verified_sounding_deficit'),Fraction(8,15))
        self.check('srs-beam-quality',[('sound','srs_beam_quality_observation_verified_missing',[0]*10)],'e1')
        self.check('srs-beam-quality',[('power','srs_beam_quality_discriminator_tx_power',[24]*10)],'e3')

if __name__=='__main__':unittest.main()

import copy
from pathlib import Path
import unittest
from aiku.core import PackError, load_observation, load_pack
from aiku.data_capabilities import load_capabilities, validate_capability_bindings, describe_dependencies
from aiku.evidence_bindings import evidence_plan, load_bindings

ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT / 'examples/capabilities/telecom-v0.5.yaml'
NEW = ROOT / 'examples/capabilities/telecom-v0.6.yaml'
EX = ROOT / 'examples/evidence-bindings'
BASE = {'baseline_token','baseline_start','baseline_end'}
CASES = [
    ('silent-service-degradation', 'silent-degradation', 10, BASE),
    ('alarm-flapping', 'alarm-flapping', 8, {'episode_scope_token'}),
    ('change-regression', 'change-regression', 12, BASE|{'change_token','comparison_cohort_token'}),
    ('service-risk-forecast', 'service-forecast', 9, BASE|{'forecast_token','forecast_origin','target_start','target_end'}),
    ('chronic-cohort-degradation', 'cohort-degradation', 9, BASE),
    ('priority-uncertainty-gap', 'priority-uncertainty', 11, BASE|{'policy_token'}),
]
COMMON = {'metric_token','cell_token','cohort_token','window_start','window_end','direction'}

class TemporalCapabilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.old = load_capabilities(OLD)
        cls.new = load_capabilities(NEW)
        cls.pack = load_pack(ROOT / 'knowledge/packs/temporal-intelligence')

    def obs(self, slug):
        return load_observation(EX / f'temporal-{slug}-incomplete.yaml')

    def binding(self, name):
        return EX / f'temporal-{name}-catalog.yaml'

    def plan(self, slug, name, obs=None, catalog=NEW):
        return evidence_plan(self.pack, obs or self.obs(slug), 'time.int.'+slug,
                             binding_path=self.binding(name), capability_path=catalog)

    def test_catalog_preserves_prior_contracts(self):
        self.assertEqual(self.old['version'], '0.5.0')
        self.assertEqual(self.new['version'], '0.6.0')
        for key, count in [('capabilities',88),('sources',52)]:
            self.assertEqual(len(self.new[key]), count)
            old={c['id']: c for c in self.old[key]}
            new={c['id']: c for c in self.new[key]}
            self.assertEqual(old, {k:new[k] for k in old})
        self.assertEqual(sum(c['kind']=='primitive' for c in self.new['capabilities']),52)
        self.assertEqual(sum(c['kind']=='composite' for c in self.new['capabilities']),36)

    def test_shared_and_distinct_dependencies(self):
        def deps(name):
            return {c['id'] for c in describe_dependencies(self.new,'synthetic.corroborate_temporal_'+name)
                    if c['kind']=='primitive'}
        silent,flap,change,forecast,cohort,priority=[deps(n) for n in ('silent','flapping','change','forecast_risk','cohort','priority')]
        self.assertTrue({'synthetic.temporal_series','synthetic.temporal_quality','synthetic.cell_pm'} <= silent & flap & change & forecast & cohort & priority)
        self.assertIn('synthetic.temporal_episodes',flap-silent-change-forecast-cohort-priority)
        self.assertIn('synthetic.temporal_intervention_context',change-silent-flap-forecast-cohort-priority)
        self.assertIn('synthetic.temporal_forecast',forecast-silent-flap-change-cohort-priority)
        self.assertIn('synthetic.temporal_business_context',priority-silent-flap-change-forecast-cohort)
        self.assertIn('synthetic.temporal_cohort_burden',silent & change & forecast & cohort & priority)
        self.assertIn('synthetic.fault_episodes',silent & flap & change & cohort & priority)

    def test_six_inert_plans_with_unknown_evidence(self):
        for slug,name,n,extra in CASES:
            with self.subTest(slug=slug):
                r=self.plan(slug,name)
                self.assertTrue(r['catalog_references_validated'])
                self.assertEqual([e['state'] for e in r['evidence']],['true','true','unknown','unknown'])
                for e in r['evidence'][2:]:
                    deps=e['capability_dependencies']
                    self.assertEqual(len(deps),n)
                    self.assertEqual(len({d['id'] for d in deps}),n)
                    self.assertEqual(deps[-1]['kind'],'composite')
                    self.assertEqual({s['id'] for s in deps[-1]['scope']}, COMMON|extra)
                self.assertFalse(r['collection_authorized'])
                self.assertFalse(r['execution_authorized'])

    def test_explicit_reference_interval_and_forecast_origin_types(self):
        time_fields={'baseline_start','baseline_end','window_start','window_end','forecast_origin','target_start','target_end'}
        for slug,name,_,extra in CASES:
            r=self.plan(slug,name)
            fields={s['id']:s['type'] for s in r['evidence'][2]['capability_dependencies'][-1]['scope']}
            self.assertEqual({k for k,v in fields.items() if v=='timestamp'},time_fields & (COMMON|extra))
            self.assertTrue(all(fields[k]=='opaque_token' for k in fields if k.endswith('_token')))

    def test_required_scope_and_source_refs_are_enforced(self):
        for slug,name,_,extra in CASES:
            overlay=load_bindings(self.binding(name),self.pack)
            for field in COMMON|extra:
                bad=copy.deepcopy(overlay)
                bad['bindings'][0]['scope_fields'].remove(field)
                with self.subTest(slug=slug,field=field),self.assertRaises(PackError):
                    validate_capability_bindings(bad,self.new)
            bad=copy.deepcopy(overlay)
            bad['bindings'][0]['source_refs'].remove('synthetic.temporal_collection_metadata')
            with self.assertRaises(PackError):
                validate_capability_bindings(bad,self.new)
            fields=set(overlay['bindings'][0]['scope_fields'])
            self.assertTrue(fields.isdisjoint({'subscriber_id','device_id','session_token','customer_id','account_id','contract_id','address'}))

    def test_pin_and_primitive_rejected(self):
        for slug,name,_,_ in CASES:
            for catalog in (OLD,None):
                with self.subTest(slug=slug,catalog=catalog),self.assertRaises(PackError):
                    self.plan(slug,name,catalog=catalog)
            overlay=load_bindings(self.binding(name),self.pack)
            overlay['bindings'][0]['capability_id']='synthetic.temporal_quality'
            with self.assertRaises(PackError):
                validate_capability_bindings(overlay,self.new)

    def test_refuted_and_stale_remain_distinct(self):
        for slug,name,_,_ in CASES:
            obs=self.obs(slug)
            metric='temporal_'+slug.replace('-','_')+'_corroboration'
            obs['metrics'][metric]={**obs['metrics']['temporal_anomaly_observed'],'value':0}
            r=self.plan(slug,name,obs)
            self.assertEqual(r['evidence'][2]['state'],'false')
            self.assertIsNone(r['evidence'][2]['recipe_binding'])
            obs['metrics'][metric]['observed_at']='2026-12-19T00:00:00Z'
            r=self.plan(slug,name,obs)
            self.assertEqual(r['evidence'][2]['state'],'unknown')
            self.assertIsNotNone(r['evidence'][2]['recipe_binding'])
            self.assertFalse(r['collection_authorized'])

if __name__=='__main__':
    unittest.main()

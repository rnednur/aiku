import copy
from pathlib import Path
import unittest

from aiku.core import PackError, load_observation, load_pack
from aiku.data_capabilities import load_capabilities, validate_capability_bindings, describe_dependencies
from aiku.evidence_bindings import evidence_plan, load_bindings

ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT / 'examples/capabilities/telecom-v0.3.yaml'
NEW = ROOT / 'examples/capabilities/telecom-v0.4.yaml'
EX = ROOT / 'examples/evidence-bindings'
CASES = [
    ('qualification-calibration-gap', 'fwa-qualification-catalog.yaml', 'synthetic.corroborate_fwa_qualification', 15),
    ('home-wifi-bottleneck', 'fwa-home-wifi-catalog.yaml', 'synthetic.corroborate_fwa_home_wifi', 12),
    ('busy-hour-capacity', 'fwa-busy-hour-catalog.yaml', 'synthetic.corroborate_fwa_busy_hour', 15),
]
COMMON_SCOPE = {'premise_token','gateway_token','session_token','cell_token','path_token',
                'local_link_token','window_start','window_end','direction'}

class FWACapabilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.old = load_capabilities(OLD)
        cls.new = load_capabilities(NEW)
        cls.pack = load_pack(ROOT / 'knowledge/packs/fwa-experience')

    def obs(self, slug):
        return load_observation(EX / ('fwa-' + slug + '-incomplete.yaml'))

    def plan(self, slug, binding, obs=None, catalog=NEW):
        return evidence_plan(self.pack, obs or self.obs(slug), 'fwa.exp.' + slug,
                             binding_path=EX / binding, capability_path=catalog)

    def test_catalog_preserves_all_prior_contracts(self):
        self.assertEqual(self.old['version'], '0.3.0')
        self.assertEqual(self.new['version'], '0.4.0')
        for key, count in [('capabilities', 52), ('sources', 36)]:
            self.assertEqual(len(self.new[key]), count)
            old = {c['id']: c for c in self.old[key]}
            new = {c['id']: c for c in self.new[key]}
            self.assertEqual(old, {k: new[k] for k in old})
        self.assertEqual(sum(c['kind'] == 'primitive' for c in self.new['capabilities']), 36)
        self.assertEqual(sum(c['kind'] == 'composite' for c in self.new['capabilities']), 16)

    def test_shared_and_distinct_dependencies(self):
        def deps(cap):
            return {c['id'] for c in describe_dependencies(self.new, cap) if c['kind'] == 'primitive'}
        q, wifi, busy = [deps(c[2]) for c in CASES]
        self.assertEqual(q & wifi & busy,
                         {'synthetic.fwa_service_binding','synthetic.fwa_service_experience',
                          'synthetic.radio_quality','synthetic.demand','synthetic.delivery_outcomes',
                          'synthetic.gateway_health','synthetic.home_link_quality',
                          'synthetic.session_path_binding','synthetic.transport_quality'})
        self.assertIn('synthetic.qualification_forecast', q - wifi - busy)
        self.assertIn('synthetic.premises_geometry', q - wifi - busy)
        self.assertIn('synthetic.bearer_inventory', wifi - q - busy)
        self.assertIn('synthetic.qos_profile', busy - q - wifi)
        self.assertIn('synthetic.scheduler_events', q & busy)
        self.assertTrue({'synthetic.session_path_binding','synthetic.transport_quality',
                         'synthetic.delivery_outcomes','synthetic.demand'} <=
                        busy & deps('synthetic.corroborate_transport_boundary'))

    def test_three_plans_inert_with_unknown_evidence(self):
        for slug, binding, _, n in CASES:
            with self.subTest(slug=slug):
                r = self.plan(slug, binding)
                self.assertTrue(r['catalog_references_validated'])
                self.assertEqual([e['state'] for e in r['evidence']], ['true','true','unknown','unknown'])
                for e in r['evidence'][2:]:
                    deps = e['capability_dependencies']
                    self.assertEqual(len(deps), n)
                    self.assertEqual(deps[-1]['kind'], 'composite')
                    self.assertEqual(len({d['id'] for d in deps}), n)
                    expected=COMMON_SCOPE|({'candidate_cell_token'} if slug.startswith('qualification') else set())
                    self.assertEqual({s['id'] for s in deps[-1]['scope']},expected)
                self.assertFalse(r['collection_authorized'])
                self.assertFalse(r['execution_authorized'])

    def test_explicit_candidate_vs_actual_and_premise_gateway_relationship(self):
        for slug, binding, _, _ in CASES:
            overlay = load_bindings(EX / binding, self.pack)
            fields = COMMON_SCOPE | ({'candidate_cell_token'} if slug.startswith('qualification') else set())
            for field in fields:
                broken=copy.deepcopy(overlay)
                broken['bindings'][0]['scope_fields'].remove(field)
                with self.subTest(slug=slug,field=field), self.assertRaises(PackError):
                    validate_capability_bindings(broken,self.new)
            broken=copy.deepcopy(overlay)
            broken['bindings'][0]['source_refs'].remove('synthetic.fwa_service_inventory')
            with self.assertRaises(PackError):
                validate_capability_bindings(broken,self.new)
        overlay=load_bindings(EX / 'fwa-qualification-catalog.yaml',self.pack)
        broken=copy.deepcopy(overlay)
        broken['bindings'][0]['scope_fields'].remove('candidate_cell_token')
        self.assertIn('cell_token',broken['bindings'][0]['scope_fields'])
        with self.assertRaises(PackError):
            validate_capability_bindings(broken,self.new)

    def test_catalog_pin_and_primitive_rejected(self):
        for slug,binding,_,_ in CASES:
            for catalog in (OLD,None):
                with self.subTest(slug=slug,catalog=catalog), self.assertRaises(PackError):
                    self.plan(slug,binding,catalog=catalog)
            overlay=load_bindings(EX/binding,self.pack)
            overlay['bindings'][0]['capability_id']='synthetic.fwa_service_binding'
            with self.assertRaises(PackError):
                validate_capability_bindings(overlay,self.new)

    def test_refuted_and_stale_flags_remain_distinct(self):
        for slug,binding,_,_ in CASES:
            obs=self.obs(slug)
            metric='fwa_'+slug.replace('-','_')+'_corroboration'
            obs['metrics'][metric]={**obs['metrics']['fwa_anomaly_observed'],'value':0}
            r=self.plan(slug,binding,obs)
            self.assertEqual(r['evidence'][2]['state'],'false')
            self.assertIsNone(r['evidence'][2]['recipe_binding'])
            obs['metrics'][metric]['observed_at']='2026-12-19T00:00:00Z'
            r=self.plan(slug,binding,obs)
            self.assertEqual(r['evidence'][2]['state'],'unknown')
            self.assertIsNotNone(r['evidence'][2]['recipe_binding'])
            self.assertFalse(r['collection_authorized'])

if __name__ == '__main__':
    unittest.main()

import copy
from pathlib import Path
import unittest

from aiku.core import PackError, load_observation, load_pack
from aiku.data_capabilities import load_capabilities, validate_capability_bindings, describe_dependencies
from aiku.evidence_bindings import evidence_plan, load_bindings

ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT / 'examples/capabilities/telecom-v0.2.yaml'
NEW = ROOT / 'examples/capabilities/telecom-v0.3.yaml'
EX = ROOT / 'examples/evidence-bindings'
CASES = [
    ('transport-boundary-loss', 'transport-boundary-catalog.yaml', 'synthetic.corroborate_transport_boundary', 10),
    ('upf-forwarding-gap', 'upf-forwarding-catalog.yaml', 'synthetic.corroborate_upf_forwarding', 11),
]

class TransportCoreCapabilitiesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.old = load_capabilities(OLD)
        cls.new = load_capabilities(NEW)
        cls.pack = load_pack(ROOT / 'knowledge/packs/transport-core')

    def obs(self, slug):
        return load_observation(EX / (slug + '-incomplete.yaml'))

    def plan(self, slug, binding, obs=None, catalog=NEW):
        return evidence_plan(self.pack, obs or self.obs(slug), 'net.path.' + slug,
                             binding_path=EX / binding, capability_path=catalog)

    def test_extension_preserves_all_previous_contracts(self):
        self.assertEqual(self.old['version'], '0.2.0')
        self.assertEqual(self.new['version'], '0.3.0')
        for key, count in [('capabilities', 40), ('sources', 30)]:
            self.assertEqual(len(self.new[key]), count)
            old = {c['id']: c for c in self.old[key]}
            new = {c['id']: c for c in self.new[key]}
            self.assertEqual(old, {k: new[k] for k in old})
        self.assertEqual(sum(c['kind'] == 'primitive' for c in self.new['capabilities']), 30)
        self.assertEqual(sum(c['kind'] == 'composite' for c in self.new['capabilities']), 10)

    def test_shared_path_and_previous_qos_primitives(self):
        def deps(cap):
            return {c['id'] for c in describe_dependencies(self.new, cap) if c['kind'] == 'primitive'}
        a, b = [deps(c[2]) for c in CASES]
        self.assertEqual(a & b, {'synthetic.session_path_binding','synthetic.path_interface_inventory',
                                'synthetic.transport_quality','synthetic.delivery_outcomes',
                                'synthetic.packet_delay_observations','synthetic.bearer_inventory','synthetic.demand'})
        self.assertIn('synthetic.interface_traffic_events', a - b)
        self.assertIn('synthetic.core_user_plane_events', b - a)
        self.assertEqual(a & b & deps('synthetic.corroborate_qos_pdb'),
                         {'synthetic.packet_delay_observations','synthetic.bearer_inventory','synthetic.demand','synthetic.delivery_outcomes'})

    def test_both_plans_inert_with_distinct_unknown_evidence(self):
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
                    self.assertEqual({s['id'] for s in deps[-1]['scope']},
                                     {'session_token','path_token','window_start','window_end','direction'})
                self.assertFalse(r['collection_authorized'])
                self.assertFalse(r['execution_authorized'])

    def test_required_session_path_scope_and_sources(self):
        for slug, binding, _, _ in CASES:
            overlay = load_bindings(EX / binding, self.pack)
            for field in ['session_token','path_token','direction','window_start','window_end']:
                broken = copy.deepcopy(overlay)
                broken['bindings'][0]['scope_fields'].remove(field)
                with self.subTest(slug=slug, field=field), self.assertRaises(PackError):
                    validate_capability_bindings(broken,self.new)
            broken = copy.deepcopy(overlay)
            broken['bindings'][0]['source_refs'].remove('synthetic.session_path_inventory')
            with self.assertRaises(PackError):
                validate_capability_bindings(broken,self.new)

    def test_catalog_pin_and_wrong_capability_rejected(self):
        for slug, binding, _, _ in CASES:
            for catalog in (OLD,None):
                with self.subTest(slug=slug,catalog=catalog), self.assertRaises(PackError):
                    self.plan(slug,binding,catalog=catalog)
            overlay = load_bindings(EX / binding,self.pack)
            overlay['bindings'][0]['capability_id']='synthetic.session_path_binding'
            with self.assertRaises(PackError):
                validate_capability_bindings(overlay,self.new)

    def test_refuted_v_stale_flags_and_nr_applicability(self):
        for slug, binding, _, _ in CASES:
            obs = self.obs(slug)
            metric='path_'+slug.replace('-','_')+'_corroboration'
            obs['metrics'][metric]={**obs['metrics']['path_anomaly_observed'],'value':0}
            r=self.plan(slug,binding,obs)
            self.assertEqual(r['evidence'][2]['state'],'false')
            self.assertIsNone(r['evidence'][2]['recipe_binding'])
            obs['metrics'][metric]['observed_at']='2026-12-19T00:00:00Z'
            r=self.plan(slug,binding,obs)
            self.assertEqual(r['evidence'][2]['state'],'unknown')
            self.assertIsNotNone(r['evidence'][2]['recipe_binding'])
            self.assertFalse(r['collection_authorized'])
        obs=self.obs('upf-forwarding-gap')
        obs['context']['technology']='LTE'
        r=self.plan('upf-forwarding-gap','upf-forwarding-catalog.yaml',obs)
        self.assertFalse(r['applicable'])
        self.assertFalse(r['collection_authorized'])

if __name__ == '__main__':
    unittest.main()

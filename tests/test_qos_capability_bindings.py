import copy
from pathlib import Path
import unittest

from aiku.core import PackError, load_observation, load_pack
from aiku.data_capabilities import load_capabilities, validate_capability_bindings, describe_dependencies
from aiku.evidence_bindings import evidence_plan, load_bindings

ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT / 'examples/capabilities/telecom.yaml'
NEW = ROOT / 'examples/capabilities/telecom-v0.2.yaml'
EX = ROOT / 'examples/evidence-bindings'
UNIT = 'qos.lat.pdb-exceedance'

class QoSCapabilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.old = load_capabilities(OLD)
        cls.new = load_capabilities(NEW)
        cls.pack = load_pack(ROOT / 'knowledge/packs/qos-latency')
        cls.binding = load_bindings(EX / 'qos-latency-catalog.yaml', cls.pack)
        cls.obs = load_observation(EX / 'qos-incomplete-observation.yaml')

    def plan(self, obs=None, catalog=NEW):
        return evidence_plan(self.pack, obs or self.obs, UNIT,
                             binding_path=EX / 'qos-latency-catalog.yaml', capability_path=catalog)

    def test_version_extension_preserves_all_existing_contracts(self):
        self.assertEqual(self.old['version'], '0.1.0')
        self.assertEqual(self.new['version'], '0.2.0')
        for key, count in [('capabilities', 32), ('sources', 26)]:
            self.assertEqual(len(self.new[key]), count)
            old = {c['id']: c for c in self.old[key]}
            new = {c['id']: c for c in self.new[key]}
            self.assertEqual(old, {k: new[k] for k in old})
        self.assertEqual(sum(c['kind'] == 'primitive' for c in self.new['capabilities']), 26)
        self.assertEqual(sum(c['kind'] == 'composite' for c in self.new['capabilities']), 6)

    def test_reuses_shared_primitive_capabilities(self):
        def deps(id):
            return {c['id'] for c in describe_dependencies(self.new, id) if c['kind'] == 'primitive'}
        qos = deps('synthetic.corroborate_qos_pdb')
        self.assertEqual(len(qos), 6)
        self.assertEqual(qos & deps('synthetic.correlate_leg_service'),
                         {'synthetic.bearer_inventory','synthetic.demand','synthetic.delivery_outcomes','synthetic.scheduler_events'})
        self.assertEqual(qos & deps('synthetic.correlate_voice_direction'),
                         {'synthetic.bearer_inventory','synthetic.delivery_outcomes'})
        self.assertEqual(qos, deps('synthetic.discriminate_qos_pdb'))

    def test_pinned_plan_is_inert_and_keeps_unknown(self):
        result = self.plan()
        self.assertTrue(result['catalog_references_validated'])
        self.assertEqual([e['state'] for e in result['evidence']], ['true','true','unknown','unknown'])
        for e in result['evidence'][2:]:
            self.assertEqual(len(e['capability_dependencies']), 7)
            self.assertEqual(e['capability_dependencies'][-1]['kind'], 'composite')
        self.assertFalse(result['collection_authorized'])
        self.assertFalse(result['execution_authorized'])

    def test_mismatched_catalog_or_missing_catalog_rejected(self):
        for path in (OLD, None):
            with self.subTest(path=path), self.assertRaises(PackError):
                self.plan(catalog=path)

    def test_scope_source_and_contract_version_checks(self):
        for key in ('source_refs','scope_fields'):
            broken = copy.deepcopy(self.binding)
            broken['bindings'][0][key].pop()
            with self.subTest(key=key), self.assertRaises(PackError):
                validate_capability_bindings(broken, self.new)
        broken = copy.deepcopy(self.binding)
        broken['bindings'][0]['capability_version'] = '0.2.0'
        with self.assertRaises(PackError):
            validate_capability_bindings(broken, self.new)

    def test_refuted_and_stale_flags_stay_distinct(self):
        obs = copy.deepcopy(self.obs)
        metric = 'qos_pdb_exceedance_corroboration'
        obs['metrics'][metric] = {**obs['metrics']['qos_anomaly_observed'], 'value': 0}
        result = self.plan(obs)
        self.assertEqual(result['evidence'][2]['state'], 'false')
        self.assertIsNone(result['evidence'][2]['recipe_binding'])
        obs['metrics'][metric]['observed_at'] = '2026-12-19T00:00:00Z'
        result = self.plan(obs)
        self.assertEqual(result['evidence'][2]['state'], 'unknown')
        self.assertIsNotNone(result['evidence'][2]['recipe_binding'])
        self.assertFalse(result['collection_authorized'])

if __name__ == '__main__':
    unittest.main()

import copy
from pathlib import Path
import unittest

from aiku.core import assess, load_observation, load_pack, search

PACKS = Path(__file__).resolve().parents[1] / 'knowledge/packs'
ROOT = PACKS / 'nr-capacity'

class CapacityResearchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pack = load_pack(ROOT)
        cls.obs = load_observation(ROOT / 'example-observation.yaml')
        cls.others = [load_pack(PACKS / p) for p in ('nr-dl-throughput', 'nr-ul-throughput', 'nr-rf-coverage', 'nr-mobility')]

    def test_inventory_and_scope(self):
        self.assertEqual(len(self.pack.units), 48)
        self.assertEqual(len(self.pack.manifest['metric_registry']), 148)
        self.assertEqual(len(self.pack.manifest['sources']), 15)
        self.assertEqual(self.pack.manifest['schema_version'], '0.3')
        self.assertEqual(self.pack.manifest['version'], '0.7.0')
        self.assertEqual(len(set(self.pack.units).union(*(set(p.units) for p in self.others))), 252)
        for uid, u in self.pack.units.items():
            with self.subTest(unit=uid):
                self.assertTrue(uid.startswith('nr.cap.'))
                self.assertEqual(u['status'], 'draft')
                self.assertEqual(len(u['evidence']), 4)
                self.assertTrue(all(e['required'] for e in u['evidence']))
                self.assertEqual(len(set(u['competing_hypotheses'])), 3)
                self.assertTrue(u['provenance'])
                self.assertEqual(u['parameters'], [])
                self.assertTrue(all(i['predicted_effects'] == [] for i in u['interventions']))

    def test_synthetic_stage_fixtures(self):
        fixtures = [('dl-demand-saturation', ROOT / 'example-observation.yaml')]
        fixtures += [(p.stem, p) for p in sorted((ROOT / 'fixtures').glob('*.yaml'))]
        self.assertEqual(len(fixtures), 10)
        for slug, path in fixtures:
            with self.subTest(fixture=slug):
                obs = load_observation(path)
                uid = 'nr.cap.' + slug
                self.assertEqual(search(self.pack, obs)[0]['unit_id'], uid)
                result = assess(self.pack, obs, uid)
                self.assertTrue(all(e['state'] == 'true' for e in result['evidence']))
                self.assertIn('Unit is not reviewed', result['interventions'][0]['block_reasons'])
                self.assertFalse(result['execution_authorized'])

    def test_all_units_required_discriminator(self):
        for uid, unit in self.pack.units.items():
            with self.subTest(unit=uid):
                obs = copy.deepcopy(self.obs)
                sample = obs['metrics']['capacity_anomaly_observed']
                obs['metrics'] = {k: v for k, v in obs['metrics'].items() if k.startswith('research_')}
                for e in unit['evidence']:
                    obs['metrics'][e['condition']['metric']] = dict(sample)
                self.assertEqual(search(self.pack, obs)[0]['unit_id'], uid)
                result = assess(self.pack, obs, uid)
                self.assertTrue(all(e['state'] == 'true' for e in result['evidence']))
                fp = {p['metric'] for p in unit['fingerprint']}
                extra = {e['condition']['metric'] for e in unit['evidence']} - fp
                self.assertEqual(len(extra), 1)
                metric = extra.pop()
                del obs['metrics'][metric]
                result = assess(self.pack, obs, uid)
                self.assertEqual(next(e['state'] for e in result['evidence'] if e['metric'] == metric), 'unknown')
                self.assertEqual(result['interventions'][0]['status'], 'blocked')
                self.assertFalse(result['execution_authorized'])

    def test_no_generic_or_cross_pack_match(self):
        obs = copy.deepcopy(self.obs)
        obs['metrics'] = {'capacity_anomaly_observed': obs['metrics']['capacity_anomaly_observed']}
        self.assertEqual(search(self.pack, obs), [])
        for p in self.others:
            self.assertEqual(search(p, self.obs), [])
        for name in ('nr-dl-throughput', 'nr-ul-throughput', 'nr-rf-coverage', 'nr-mobility'):
            self.assertEqual(search(self.pack, load_observation(PACKS / name / 'example-observation.yaml')), [])

    def test_control_and_access_pressure_are_distinct(self):
        prep = load_observation(ROOT / 'fixtures/control-capacity.yaml')
        access = load_observation(ROOT / 'fixtures/rach-contention.yaml')
        self.assertEqual([c['unit_id'] for c in search(self.pack, prep)], ['nr.cap.control-capacity'])
        self.assertEqual([c['unit_id'] for c in search(self.pack, access)], ['nr.cap.rach-contention'])
        prep['metrics'].update(access['metrics'])
        self.assertEqual({c['unit_id'] for c in search(self.pack, prep)}, {'nr.cap.control-capacity','nr.cap.rach-contention'})

    def test_capacity_conclusion_requires_discriminator(self):
        obs = copy.deepcopy(self.obs)
        del obs['metrics']['capacity_dl_demand_saturation_discriminator']
        obs['metrics']['capacity_dl_demand_saturation_corroboration']['value'] = 0
        result = assess(self.pack, obs, 'nr.cap.dl-demand-saturation')
        self.assertEqual([e['state'] for e in result['evidence']], ['true','true','false','unknown'])
        self.assertFalse(result['execution_authorized'])

    def test_stale_wrong_technology_and_guardrails(self):
        obs = copy.deepcopy(self.obs)
        obs['metrics']['capacity_dl_demand_saturation_discriminator']['observed_at'] = '2026-12-19T00:00:00Z'
        obs['metrics']['research_scope_approved']['value'] = 0
        obs['metrics']['research_critical_operation']['value'] = 1
        result = assess(self.pack, obs, 'nr.cap.dl-demand-saturation')
        self.assertEqual(result['evidence'][-1]['state'], 'unknown')
        reasons = result['interventions'][0]['block_reasons']
        self.assertTrue(any('scope-approved' in r for r in reasons))
        self.assertTrue(any('critical-operation' in r for r in reasons))
        self.assertFalse(result['execution_authorized'])
        obs['context']['technology'] = 'LTE'
        self.assertEqual(search(self.pack, obs), [])

if __name__ == '__main__':
    unittest.main()

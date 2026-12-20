import copy
from pathlib import Path
import unittest

from aiku.core import assess, load_observation, load_pack, search


PACKS = Path(__file__).resolve().parents[1] / 'knowledge/packs'
ROOT = PACKS / 'nr-ul-throughput'


class UplinkResearchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pack = load_pack(ROOT)
        cls.dl = load_pack(PACKS / 'nr-dl-throughput')
        cls.obs = load_observation(ROOT / 'example-observation.yaml')

    def test_inventory_and_direction(self):
        self.assertEqual(len(self.pack.units), 48)
        self.assertEqual(len(self.dl.units), 34)
        self.assertEqual(len(self.pack.manifest['metric_registry']), 108)
        self.assertEqual(len(self.pack.manifest['sources']), 12)
        self.assertEqual(self.pack.manifest['schema_version'], '0.3')
        self.assertEqual(self.pack.manifest['version'], '0.4.0')
        self.assertFalse(set(self.pack.units) & set(self.dl.units))
        self.assertEqual(self.pack.manifest['generic_symptom_metric'], 'ul_throughput_below_baseline')
        for unit_id, unit in self.pack.units.items():
            with self.subTest(unit=unit_id):
                self.assertTrue(unit_id.startswith('nr.ul.'))
                self.assertEqual(unit['status'], 'draft')
                self.assertGreaterEqual(len(unit['competing_hypotheses']), 2)
                self.assertGreaterEqual(len(unit['evidence']), 3)
                self.assertTrue(unit['provenance'])
                self.assertTrue(all(i['predicted_effects'] == [] for i in unit['interventions']))
                self.assertTrue(all(p['metric'].startswith('ul_') for p in unit['fingerprint']))

    def test_six_fixture_rankings_and_blocking(self):
        fixtures = [('power-limited', ROOT / 'example-observation.yaml')]
        fixtures += [(p.stem, p) for p in sorted((ROOT / 'fixtures').glob('*.yaml'))]
        self.assertEqual(len(fixtures), 6)
        for slug, path in fixtures:
            with self.subTest(fixture=slug):
                obs = load_observation(path)
                uid = 'nr.ul.' + slug
                self.assertEqual(search(self.pack, obs)[0]['unit_id'], uid)
                result = assess(self.pack, obs, uid)
                self.assertTrue(all(e['state'] == 'true' for e in result['evidence']))
                self.assertEqual(result['interventions'][0]['status'], 'blocked')
                self.assertIn('Unit is not reviewed', result['interventions'][0]['block_reasons'])
                self.assertFalse(result['execution_authorized'])

    def test_each_unit_synthetic_evidence_and_abstention(self):
        # Conformance test: constructed flags are not independent ground truth.
        for uid, unit in self.pack.units.items():
            with self.subTest(unit=uid):
                obs = copy.deepcopy(self.obs)
                sample = obs['metrics']['ul_throughput_below_baseline']
                obs['metrics'] = {k: v for k, v in obs['metrics'].items() if k.startswith('research_')}
                for e in unit['evidence']:
                    obs['metrics'][e['condition']['metric']] = dict(sample)
                self.assertEqual(search(self.pack, obs)[0]['unit_id'], uid)
                result = assess(self.pack, obs, uid)
                self.assertTrue(all(e['state'] == 'true' for e in result['evidence']))
                self.assertFalse(result['execution_authorized'])
                self.assertEqual(result['interventions'][0]['status'], 'blocked')
                key = unit['fingerprint'][1]['metric']
                del obs['metrics'][key]
                result = assess(self.pack, obs, uid)
                self.assertEqual(next(e for e in result['evidence'] if e['metric'] == key)['state'], 'unknown')
                self.assertFalse(result['execution_authorized'])

    def test_generic_symptom_and_dl_only_observation_abstain(self):
        obs = copy.deepcopy(self.obs)
        obs['metrics'] = {'ul_throughput_below_baseline': obs['metrics']['ul_throughput_below_baseline']}
        self.assertEqual(search(self.pack, obs), [])
        self.assertEqual(search(self.pack, load_observation(PACKS / 'nr-dl-throughput/example-observation.yaml')), [])
        self.assertEqual(search(self.dl, self.obs), [])

    def test_stale_power_flag_is_unknown_even_with_other_flags(self):
        obs = copy.deepcopy(self.obs)
        obs['metrics']['ul_phr_limited']['observed_at'] = '2026-12-19T12:00:00Z'
        result = assess(self.pack, obs, 'nr.ul.power-limited')
        evidence = next(e for e in result['evidence'] if e['metric'] == 'ul_phr_limited')
        self.assertEqual(evidence['state'], 'unknown')
        self.assertEqual(result['interventions'][0]['status'], 'blocked')

    def test_explicit_refutation_distinct_from_unknown(self):
        obs = copy.deepcopy(self.obs)
        obs['metrics']['ul_phr_limited']['value'] = 0
        evidence = next(e for e in assess(self.pack, obs, 'nr.ul.power-limited')['evidence'] if e['metric'] == 'ul_phr_limited')
        self.assertEqual(evidence['state'], 'false')
        del obs['metrics']['ul_phr_limited']
        evidence = next(e for e in assess(self.pack, obs, 'nr.ul.power-limited')['evidence'] if e['metric'] == 'ul_phr_limited')
        self.assertEqual(evidence['state'], 'unknown')

    def test_incompatible_technology_and_prohibited_scope(self):
        obs = copy.deepcopy(self.obs)
        obs['context']['technology'] = 'LTE'
        self.assertEqual(search(self.pack, obs), [])
        obs = copy.deepcopy(self.obs)
        obs['metrics']['research_critical_operation']['value'] = 1
        result = assess(self.pack, obs, 'nr.ul.power-limited')
        self.assertTrue(any('critical-operation' in reason for reason in result['interventions'][0]['block_reasons']))
        self.assertFalse(result['execution_authorized'])


if __name__ == '__main__':
    unittest.main()

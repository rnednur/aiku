import copy
from pathlib import Path
import unittest

from aiku.core import assess, load_observation, load_pack, search

PACKS = Path(__file__).resolve().parents[1] / 'knowledge/packs'
ROOT = PACKS / 'nr-rf-coverage'


class RFResearchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pack = load_pack(ROOT)
        cls.dl = load_pack(PACKS / 'nr-dl-throughput')
        cls.ul = load_pack(PACKS / 'nr-ul-throughput')
        cls.obs = load_observation(ROOT / 'example-observation.yaml')

    def test_inventory_and_source_context(self):
        self.assertEqual(len(self.pack.units), 62)
        self.assertEqual(len(self.pack.manifest['metric_registry']), 190)
        self.assertEqual(len(self.pack.manifest['sources']), 15)
        self.assertEqual(self.pack.manifest['schema_version'], '0.3')
        self.assertEqual(self.pack.manifest['version'], '0.5.0')
        self.assertEqual(len(set(self.pack.units) | set(self.dl.units) | set(self.ul.units)), 144)
        for uid, unit in self.pack.units.items():
            with self.subTest(unit=uid):
                self.assertTrue(uid.startswith('nr.rf.'))
                self.assertEqual(unit['status'], 'draft')
                self.assertGreaterEqual(len(unit['competing_hypotheses']), 2)
                self.assertEqual(len(unit['evidence']), 4)
                self.assertTrue(all(e['required'] for e in unit['evidence']))
                fp = {p['metric'] for p in unit['fingerprint']}
                self.assertEqual(len(fp), 3)
                self.assertEqual(len({e['condition']['metric'] for e in unit['evidence']} - fp), 1)
                self.assertTrue(unit['provenance'])
                self.assertTrue(all(i['predicted_effects'] == [] for i in unit['interventions']))

    def test_fixture_rankings_and_blocking(self):
        fixtures = [('overshoot', ROOT / 'example-observation.yaml')]
        fixtures += [(p.stem, p) for p in sorted((ROOT / 'fixtures').glob('*.yaml'))]
        self.assertEqual(len(fixtures), 7)
        for slug, path in fixtures:
            with self.subTest(fixture=slug):
                obs = load_observation(path)
                uid = 'nr.rf.' + slug
                self.assertEqual(search(self.pack, obs)[0]['unit_id'], uid)
                result = assess(self.pack, obs, uid)
                self.assertTrue(all(e['state'] == 'true' for e in result['evidence']))
                self.assertIn('Unit is not reviewed', result['interventions'][0]['block_reasons'])
                self.assertFalse(result['execution_authorized'])

    def test_all_units_and_independent_required_discriminator(self):
        # Case flags are constructed, not measured or expert-labelled ground truth.
        for uid, unit in self.pack.units.items():
            with self.subTest(unit=uid):
                obs = copy.deepcopy(self.obs)
                sample = obs['metrics']['rf_anomaly_observed']
                obs['metrics'] = {k: v for k, v in obs['metrics'].items() if k.startswith('research_')}
                for e in unit['evidence']:
                    obs['metrics'][e['condition']['metric']] = dict(sample)
                self.assertEqual(search(self.pack, obs)[0]['unit_id'], uid)
                result = assess(self.pack, obs, uid)
                self.assertTrue(all(e['state'] == 'true' for e in result['evidence']))
                self.assertEqual(result['interventions'][0]['status'], 'blocked')
                fp = {p['metric'] for p in unit['fingerprint']}
                discriminator = next(e['condition']['metric'] for e in unit['evidence'] if e['condition']['metric'] not in fp)
                del obs['metrics'][discriminator]
                result = assess(self.pack, obs, uid)
                self.assertEqual(next(e['state'] for e in result['evidence'] if e['metric'] == discriminator), 'unknown')
                self.assertTrue(any('unknown' in reason for reason in result['interventions'][0]['block_reasons']))
                self.assertFalse(result['execution_authorized'])
                self.assertEqual(search(self.pack, obs)[0]['unit_id'], uid)

    def test_symptom_only_and_other_packs_abstain(self):
        obs = copy.deepcopy(self.obs)
        obs['metrics'] = {'rf_anomaly_observed': obs['metrics']['rf_anomaly_observed']}
        self.assertEqual(search(self.pack, obs), [])
        for name, pack in [('nr-dl-throughput', self.dl), ('nr-ul-throughput', self.ul)]:
            self.assertEqual(search(self.pack, load_observation(PACKS / name / 'example-observation.yaml')), [])
            self.assertEqual(search(pack, self.obs), [])

    def test_competing_candidates_coexist_and_are_not_probabilities(self):
        # A location can have both sparse sampling and evidence of a service gap.
        obs = load_observation(ROOT / 'fixtures/dead-zone.yaml')
        other = load_observation(ROOT / 'fixtures/sampling-gap.yaml')
        obs['metrics'].update(other['metrics'])
        candidates = search(self.pack, obs)
        self.assertEqual({c['unit_id'] for c in candidates}, {'nr.rf.dead-zone', 'nr.rf.sampling-gap'})
        self.assertEqual(candidates[0]['score'], candidates[1]['score'])
        for c in candidates:
            self.assertFalse(assess(self.pack, obs, c['unit_id'])['execution_authorized'])

    def test_pci_equality_without_overlap_evidence_is_insufficient(self):
        obs = load_observation(ROOT / 'fixtures/pci-collision.yaml')
        del obs['metrics']['rf_pci_collision_corroboration']
        del obs['metrics']['rf_pci_collision_discriminator']
        result = assess(self.pack, obs, 'nr.rf.pci-collision')
        self.assertEqual([e['state'] for e in result['evidence']], ['true', 'true', 'unknown', 'unknown'])
        self.assertEqual(result['interventions'][0]['status'], 'blocked')

    def test_explicit_refutation_stale_and_technology_context(self):
        obs = copy.deepcopy(self.obs)
        obs['metrics']['rf_overshoot_discriminator']['value'] = 0
        result = assess(self.pack, obs, 'nr.rf.overshoot')
        self.assertEqual(result['evidence'][-1]['state'], 'false')
        obs['metrics']['rf_overshoot_discriminator']['observed_at'] = '2026-12-19T12:00:00Z'
        result = assess(self.pack, obs, 'nr.rf.overshoot')
        self.assertEqual(result['evidence'][-1]['state'], 'unknown')
        obs['context']['technology'] = 'LTE'
        self.assertEqual(search(self.pack, obs), [])

    def test_unapproved_investigation_remains_blocked(self):
        obs = copy.deepcopy(self.obs)
        obs['metrics']['research_scope_approved']['value'] = 0
        obs['metrics']['research_critical_operation']['value'] = 1
        result = assess(self.pack, obs, 'nr.rf.overshoot')
        self.assertFalse(result['execution_authorized'])
        reasons = result['interventions'][0]['block_reasons']
        self.assertTrue(any('scope-approved' in reason for reason in reasons))
        self.assertTrue(any('critical-operation' in reason for reason in reasons))


if __name__ == '__main__':
    unittest.main()

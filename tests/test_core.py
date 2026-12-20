import copy
import shutil
import tempfile
import unittest
from pathlib import Path

from aiku.core import PackError, assess, load_pack, load_observation, search

ROOT = Path(__file__).resolve().parents[1] / 'examples'


class AikuTests(unittest.TestCase):
    def setUp(self):
        self.pack = load_pack(ROOT / 'packs/demo-ran')
        self.obs = load_observation(ROOT / 'observation.yaml')

    def test_competing_candidates(self):
        result = search(self.pack, self.obs)
        self.assertEqual([x['unit_id'] for x in result], ['ran.interference.001', 'ran.congestion.001'])
        self.assertEqual(result[0]['score'], 1)
        self.assertLess(result[1]['score'], 1)

    def test_review_only(self):
        result = assess(self.pack, self.obs, 'ran.interference.001')
        self.assertEqual(result['interventions'][0]['status'], 'eligible_for_synthetic_review')
        self.assertFalse(result['execution_authorized'])
        self.assertEqual(assess(self.pack, self.obs, 'ran.congestion.001')['interventions'][0]['status'], 'blocked')

    def test_contraindication_unknown_blocks(self):
        del self.obs['metrics']['critical_event']
        result = assess(self.pack, self.obs, 'ran.interference.001')
        self.assertEqual(result['interventions'][0]['status'], 'blocked')
        self.assertTrue(any('unknown' in b for b in result['interventions'][0]['block_reasons']))

    def test_contraindication_true_blocks(self):
        self.obs['metrics']['critical_event']['value'] = 1
        self.assertEqual(assess(self.pack, self.obs, 'ran.interference.001')['interventions'][0]['status'], 'blocked')

    def test_incompatible_release(self):
        self.obs['context']['software'] = '2.0.0'
        self.assertEqual(search(self.pack, self.obs), [])
        self.assertFalse(assess(self.pack, self.obs, 'ran.interference.001')['applicable'])

    def test_unknown_technology(self):
        del self.obs['context']['technology']
        self.assertEqual(search(self.pack, self.obs), [])

    def test_stale_future_and_wrong_unit(self):
        for field, value in [('observed_at', '2026-12-20T10:00:00Z'), ('observed_at', '2026-12-20T14:00:00Z'), ('unit', 'ratio')]:
            with self.subTest(field=field, value=value):
                obs = copy.deepcopy(self.obs)
                obs['metrics']['interference_delta'][field] = value
                result = assess(self.pack, obs, 'ran.interference.001')
                self.assertEqual(result['interventions'][0]['status'], 'blocked')
                self.assertEqual(result['evidence'][0]['state'], 'unknown')

    def test_missing_required_evidence(self):
        del self.obs['metrics']['interference_delta']
        result = assess(self.pack, self.obs, 'ran.interference.001')
        self.assertEqual(result['interventions'][0]['status'], 'blocked')
        self.assertLess(result['coverage'], 1)

    def test_production_mode_rejected(self):
        self.obs['mode'] = 'live'
        with self.assertRaises(PackError):
            search(self.pack, self.obs)

    def test_pack_paths_and_duplicates(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / 'pack'
            shutil.copytree(ROOT / 'packs/demo-ran', root)
            manifest = root / 'pack.yaml'
            original = manifest.read_text()
            for bad in [original.replace('units/congestion.yaml', '../outside.yaml'), original + '\npack_id: duplicate\n']:
                with self.subTest(bad=bad):
                    manifest.write_text(bad)
                    with self.assertRaises(PackError):
                        load_pack(root)

    def test_unknown_hypothesis_ref(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / 'pack'
            shutil.copytree(ROOT / 'packs/demo-ran', root)
            file = root / 'units/interference.yaml'
            file.write_text(file.read_text().replace('ran.congestion.001', 'ran.unknown.001'))
            with self.assertRaises(PackError):
                load_pack(root)

    def test_invalid_observation(self):
        self.obs['metrics']['dl_sinr']['value'] = float('nan')
        with self.assertRaises(PackError):
            search(self.pack, self.obs)

if __name__ == '__main__':
    unittest.main()

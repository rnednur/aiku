import copy
from pathlib import Path
import unittest

from aiku.core import assess, load_observation, load_pack, search

PACKS = Path(__file__).resolve().parents[1] / 'knowledge/packs'
ROOT = PACKS / 'fwa-experience'
PREFIX = 'fwa.exp.'

class FWAExperienceResearchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pack = load_pack(ROOT)
        cls.obs = load_observation(ROOT / 'example-observation.yaml')
        cls.others = [load_pack(PACKS / name) for name in ('nr-dl-throughput','nr-ul-throughput','nr-rf-coverage','nr-mobility','nr-capacity','nr-reliability','nr-harq-reliability','nr-multiconnectivity','ims-voice','qos-latency','transport-core')]

    def test_inventory_and_scope(self):
        self.assertEqual(len(self.pack.units), 72)
        self.assertEqual(len(self.pack.manifest['metric_registry']), 220)
        self.assertEqual(len(self.pack.manifest['sources']), 49)
        self.assertEqual(self.pack.manifest['schema_version'], '0.3')
        self.assertEqual(self.pack.manifest['version'], '0.14.0')
        self.assertEqual(len(self.others), 11)
        self.assertEqual(sum(len(p.units) for p in self.others), 598)
        self.assertEqual(len(set(self.pack.units).union(*(set(p.units) for p in self.others))), 670)
        for uid, u in self.pack.units.items():
            with self.subTest(unit=uid):
                self.assertTrue(uid.startswith(PREFIX))
                self.assertEqual(u['status'], 'draft')
                self.assertEqual(len(u['evidence']), 4)
                self.assertTrue(all(e['required'] for e in u['evidence']))
                self.assertEqual(len(set(u['competing_hypotheses'])), 3)
                self.assertNotIn(uid, u['competing_hypotheses'])
                self.assertTrue(all(a in self.pack.units for a in u['competing_hypotheses']))
                self.assertTrue(u['provenance'])
                self.assertEqual(u['parameters'], [])
                self.assertTrue(all(not i['predicted_effects'] and not i['parameters'] for i in u['interventions']))
                self.assertEqual(u['research_notes']['hypothesis_status'], 'engineering_hypothesis_unvalidated')

    def test_synthetic_hypothesis_fixtures(self):
        fixtures = [('home-wifi-bottleneck', ROOT / 'example-observation.yaml')]
        fixtures += [(p.stem, p) for p in sorted((ROOT / 'fixtures').glob('*.yaml'))]
        self.assertEqual(len(fixtures), 43)
        for slug, path in fixtures:
            with self.subTest(fixture=slug):
                obs = load_observation(path)
                uid = PREFIX + slug
                self.assertEqual(search(self.pack, obs)[0]['unit_id'], uid)
                result = assess(self.pack, obs, uid)
                self.assertTrue(all(e['state'] == 'true' for e in result['evidence']))
                self.assertIn('Unit is not reviewed', result['interventions'][0]['block_reasons'])
                self.assertFalse(result['execution_authorized'])

    def test_every_unit_missing_and_refuted_discriminator(self):
        for uid, unit in self.pack.units.items():
            with self.subTest(unit=uid):
                obs = copy.deepcopy(self.obs)
                obs['context']['technology'] = unit['compatibility'][0]['technology']
                sample = obs['metrics']['fwa_anomaly_observed']
                obs['metrics'] = {k: v for k, v in obs['metrics'].items() if k.startswith('research_')}
                for e in unit['evidence']:
                    obs['metrics'][e['condition']['metric']] = dict(sample)
                self.assertEqual(search(self.pack, obs)[0]['unit_id'], uid)
                result = assess(self.pack, obs, uid)
                self.assertTrue(all(e['state'] == 'true' for e in result['evidence']))
                self.assertFalse(result['execution_authorized'])
                fingerprint = {p['metric'] for p in unit['fingerprint']}
                extra = {e['condition']['metric'] for e in unit['evidence']} - fingerprint
                self.assertEqual(len(extra), 1)
                metric = extra.pop()
                del obs['metrics'][metric]
                result = assess(self.pack, obs, uid)
                self.assertEqual(next(e['state'] for e in result['evidence'] if e['metric'] == metric), 'unknown')
                self.assertEqual(result['interventions'][0]['status'], 'blocked')
                obs['metrics'][metric] = {**sample, 'value': 0}
                result = assess(self.pack, obs, uid)
                self.assertEqual(next(e['state'] for e in result['evidence'] if e['metric'] == metric), 'false')
                self.assertEqual(result['interventions'][0]['status'], 'blocked')

    def test_no_generic_or_cross_pack_match(self):
        obs = copy.deepcopy(self.obs)
        obs['metrics'] = {'fwa_anomaly_observed': obs['metrics']['fwa_anomaly_observed']}
        self.assertEqual(search(self.pack, obs), [])
        for p in self.others:
            self.assertEqual(search(p, self.obs), [])
        for path in PACKS.glob('*/example-observation.yaml'):
            if path.parent != ROOT:
                self.assertEqual(search(self.pack, load_observation(path)), [])

    def test_qualification_and_building_evidence_distinct(self):
        for slug in ('qualification-calibration-gap','address-location-uncertain','building-geometry-gap','building-entry-loss','material-assumption-gap','qualification-capacity-gap','candidate-serving-mismatch'):
            obs=load_observation(ROOT/'fixtures'/f'{slug}.yaml')
            self.assertEqual([c['unit_id'] for c in search(self.pack,obs)],[PREFIX+slug])

    def test_cellular_and_local_bottleneck_distinct(self):
        for slug in ('busy-hour-capacity','dl-resource-starvation','service-profile-cap','wifi-coverage-gap','wifi-contention','mesh-backhaul-gap','local-wan-queue','transport-service-gap'):
            obs=load_observation(ROOT/'fixtures'/f'{slug}.yaml')
            self.assertEqual([c['unit_id'] for c in search(self.pack,obs)],[PREFIX+slug])

    def test_lte_nr_specific_and_shared_compatibility(self):
        for slug,technology in [('beam-instability','NR'),('fr2-blockage-gap','NR'),('shared-gateway-tenant-gap','NR')]:
            obs=load_observation(ROOT/'fixtures'/f'{slug}.yaml')
            self.assertEqual(obs['context']['technology'],technology)
            self.assertEqual([c['unit_id'] for c in search(self.pack,obs)],[PREFIX+slug])
            obs['context']['technology']='NR' if technology=='LTE' else 'LTE'
            self.assertEqual(search(self.pack,obs),[])
            self.assertFalse(assess(self.pack,obs,PREFIX+slug)['applicable'])
        obs=copy.deepcopy(self.obs); obs['context']['technology']='LTE'
        self.assertEqual([c['unit_id'] for c in search(self.pack,obs)],[PREFIX+'home-wifi-bottleneck'])

    def test_stale_wrong_technology_and_guardrails(self):
        obs = copy.deepcopy(self.obs)
        obs['metrics']['fwa_home_wifi_bottleneck_discriminator']['observed_at'] = '2026-12-19T00:00:00Z'
        obs['metrics']['research_trace_authorized']['value'] = 0
        obs['metrics']['research_scope_approved']['value'] = 0
        obs['metrics']['research_critical_operation']['value'] = 1
        result = assess(self.pack, obs, PREFIX+'home-wifi-bottleneck')
        self.assertEqual(result['evidence'][-1]['state'], 'unknown')
        reasons = result['interventions'][0]['block_reasons']
        for gate in ('authorized','scope-approved','critical-operation'):
            self.assertTrue(any(gate in r for r in reasons), gate)
        self.assertFalse(result['execution_authorized'])
        obs['context']['technology'] = 'UMTS'
        self.assertEqual(search(self.pack, obs), [])

    def test_gateway_service_and_fingerprint_distinct(self):
        for slug in ('cpe-reboot-gap','cpe-power-gap','gateway-telemetry-gap','access-registration-gap','session-resource-gap','test-endpoint-mismatch','multi-boundary-impairment','chronic-service-degradation','intermittent-outage','silent-service-degradation','geographic-service-cluster','cohort-denominator-gap','unobserved-service-window','experience-risk-signal'):
            obs=load_observation(ROOT/'fixtures'/f'{slug}.yaml')
            self.assertEqual([c['unit_id'] for c in search(self.pack,obs)],[PREFIX+slug])
            self.assertFalse(assess(self.pack,obs,PREFIX+slug)['execution_authorized'])

if __name__ == '__main__':
    unittest.main()

import copy
from pathlib import Path
import unittest

from aiku.core import assess, load_observation, load_pack, search

PACKS = Path(__file__).resolve().parents[1] / 'knowledge/packs'
ROOT = PACKS / 'transport-core'
PREFIX = 'net.path.'

class TransportCoreResearchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pack = load_pack(ROOT)
        cls.obs = load_observation(ROOT / 'example-observation.yaml')
        cls.others = [load_pack(PACKS / name) for name in ('nr-dl-throughput','nr-ul-throughput','nr-rf-coverage','nr-mobility','nr-capacity','nr-reliability','nr-harq-reliability','nr-multiconnectivity','ims-voice','qos-latency')]

    def test_inventory_and_scope(self):
        self.assertEqual(len(self.pack.units), 66)
        self.assertEqual(len(self.pack.manifest['metric_registry']), 202)
        self.assertEqual(len(self.pack.manifest['sources']), 39)
        self.assertEqual(self.pack.manifest['schema_version'], '0.3')
        self.assertEqual(self.pack.manifest['version'], '0.13.0')
        self.assertEqual(len(self.others), 10)
        self.assertEqual(sum(len(p.units) for p in self.others), 532)
        self.assertEqual(len(set(self.pack.units).union(*(set(p.units) for p in self.others))), 598)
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
        fixtures = [('transport-boundary-loss', ROOT / 'example-observation.yaml')]
        fixtures += [(p.stem, p) for p in sorted((ROOT / 'fixtures').glob('*.yaml'))]
        self.assertEqual(len(fixtures), 32)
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
                sample = obs['metrics']['path_anomaly_observed']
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
        obs['metrics'] = {'path_anomaly_observed': obs['metrics']['path_anomaly_observed']}
        self.assertEqual(search(self.pack, obs), [])
        for p in self.others:
            self.assertEqual(search(p, self.obs), [])
        for path in PACKS.glob('*/example-observation.yaml'):
            if path.parent != ROOT:
                self.assertEqual(search(self.pack, load_observation(path)), [])

    def test_fronthaul_timing_capacity_and_midhaul_distinct(self):
        for slug in ('fronthaul-window','fronthaul-sequence-gap','fronthaul-capacity','f1-delivery-gap','f1-flow-control','ptp-phase-gap'):
            obs=load_observation(ROOT/'fixtures'/f'{slug}.yaml')
            self.assertEqual([c['unit_id'] for c in search(self.pack,obs)],[PREFIX+slug])

    def test_path_loss_queue_policy_and_probe_distinct(self):
        for slug in ('transport-queue-drop','transport-queue-delay','transport-policer','path-mtu-mismatch','probe-scope-mismatch','ecmp-member-skew'):
            obs=load_observation(ROOT/'fixtures'/f'{slug}.yaml')
            self.assertEqual([c['unit_id'] for c in search(self.pack,obs)],[PREFIX+slug])

    def test_lte_nr_specific_and_shared_compatibility(self):
        for slug,technology in [('s1u-s5s8-segment-gap','LTE'),('fronthaul-window','NR'),('n3-n9-segment-gap','NR'),('upf-forwarding-gap','NR'),('slice-selection-gap','NR')]:
            obs=load_observation(ROOT/'fixtures'/f'{slug}.yaml')
            self.assertEqual(obs['context']['technology'],technology)
            self.assertEqual([c['unit_id'] for c in search(self.pack,obs)],[PREFIX+slug])
            obs['context']['technology']='NR' if technology=='LTE' else 'LTE'
            self.assertEqual(search(self.pack,obs),[])
            self.assertFalse(assess(self.pack,obs,PREFIX+slug)['applicable'])
        obs=copy.deepcopy(self.obs); obs['context']['technology']='LTE'
        self.assertEqual([c['unit_id'] for c in search(self.pack,obs)],[PREFIX+'transport-boundary-loss'])

    def test_stale_wrong_technology_and_guardrails(self):
        obs = copy.deepcopy(self.obs)
        obs['metrics']['path_transport_boundary_loss_discriminator']['observed_at'] = '2026-12-19T00:00:00Z'
        obs['metrics']['research_trace_authorized']['value'] = 0
        obs['metrics']['research_scope_approved']['value'] = 0
        obs['metrics']['research_critical_operation']['value'] = 1
        result = assess(self.pack, obs, PREFIX+'transport-boundary-loss')
        self.assertEqual(result['evidence'][-1]['state'], 'unknown')
        reasons = result['interventions'][0]['block_reasons']
        for gate in ('authorized','scope-approved','critical-operation'):
            self.assertTrue(any(gate in r for r in reasons), gate)
        self.assertFalse(result['execution_authorized'])
        obs['context']['technology'] = 'UMTS'
        self.assertEqual(search(self.pack, obs), [])

    def test_tunnel_core_slice_and_cross_domain_distinct(self):
        for slug in ('gtpu-context-mismatch','gtpu-path-switch-gap','upf-forwarding-gap','pfcp-session-gap','core-control-timeout','slice-selection-gap','slice-shared-pressure','ran-service-limitation','multi-domain-overlap','outcome-denominator','dns-timeout','dns-negative-response','application-gateway-gap','amf-smf-stage-gap','upf-scoped-delay'):
            obs=load_observation(ROOT/'fixtures'/f'{slug}.yaml')
            self.assertEqual([c['unit_id'] for c in search(self.pack,obs)],[PREFIX+slug])
            self.assertFalse(assess(self.pack,obs,PREFIX+slug)['execution_authorized'])

if __name__ == '__main__':
    unittest.main()

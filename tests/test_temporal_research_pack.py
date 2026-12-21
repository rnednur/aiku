import copy
from pathlib import Path
import unittest

from aiku.core import assess, load_observation, load_pack, search

PACKS = Path(__file__).resolve().parents[1] / 'knowledge/packs'
ROOT = PACKS / 'temporal-intelligence'
PREFIX = 'time.int.'

class TemporalResearchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pack = load_pack(ROOT)
        cls.obs = load_observation(ROOT / 'example-observation.yaml')
        cls.others = [load_pack(PACKS / name) for name in ('nr-dl-throughput','nr-ul-throughput','nr-rf-coverage','nr-mobility','nr-capacity','nr-reliability','nr-harq-reliability','nr-multiconnectivity','ims-voice','qos-latency','transport-core','fwa-experience','geospatial-intelligence')]

    def test_inventory_and_scope(self):
        self.assertEqual(len(self.pack.units), 80)
        self.assertEqual(len(self.pack.manifest['metric_registry']), 244)
        self.assertEqual(len(self.pack.manifest['sources']), 31)
        self.assertEqual(self.pack.manifest['schema_version'], '0.3')
        self.assertEqual(self.pack.manifest['version'], '0.16.0')
        self.assertEqual(len(self.others), 13)
        self.assertEqual(sum(len(p.units) for p in self.others), 750)
        self.assertEqual(len(set(self.pack.units).union(*(set(p.units) for p in self.others))), 830)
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
        fixtures = [('silent-service-degradation', ROOT / 'example-observation.yaml')]
        fixtures += [(p.stem, p) for p in sorted((ROOT / 'fixtures').glob('*.yaml'))]
        self.assertEqual(len(fixtures), 80)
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
                sample = obs['metrics']['temporal_anomaly_observed']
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
        obs['metrics'] = {'temporal_anomaly_observed': obs['metrics']['temporal_anomaly_observed']}
        self.assertEqual(search(self.pack, obs), [])
        for p in self.others:
            self.assertEqual(search(p, self.obs), [])
        for path in PACKS.glob('*/example-observation.yaml'):
            if path.parent != ROOT:
                self.assertEqual(search(self.pack, load_observation(path)), [])

    def test_time_integrity_and_seasonality_distinct(self):
        for slug in ('event-time-gap','clock-jump-gap','late-window-gap','counter-reset-gap','timezone-calendar-gap','diurnal-demand-shift','weekday-weekend-shift','event-demand-surge'):
            obs=load_observation(ROOT/'fixtures'/f'{slug}.yaml')
            self.assertEqual([c['unit_id'] for c in search(self.pack,obs)],[PREFIX+slug])

    def test_chronic_flapping_and_recovery_distinct(self):
        for slug in ('gradual-degradation','persistent-service-step','baseline-contamination','alarm-flapping','duplicate-alarm-events','false-flap-reporting','partial-recovery','recovery-lag-gap','outage-duration-gap'):
            obs=load_observation(ROOT/'fixtures'/f'{slug}.yaml')
            self.assertEqual([c['unit_id'] for c in search(self.pack,obs)],[PREFIX+slug])

    def test_lte_nr_shared_compatibility(self):
        for slug in ('silent-service-degradation','alarm-flapping','change-regression','service-risk-forecast','chronic-cohort-degradation','priority-uncertainty-gap'):
            path=ROOT/'example-observation.yaml' if slug=='silent-service-degradation' else ROOT/'fixtures'/f'{slug}.yaml'
            obs=load_observation(path)
            for technology in ('LTE','NR'):
                obs['context']['technology']=technology
                self.assertEqual([c['unit_id'] for c in search(self.pack,obs)],[PREFIX+slug])
                self.assertTrue(assess(self.pack,obs,PREFIX+slug)['applicable'])
            obs['context']['technology']='UMTS'
            self.assertEqual(search(self.pack,obs),[])
            self.assertFalse(assess(self.pack,obs,PREFIX+slug)['applicable'])

    def test_stale_wrong_technology_and_guardrails(self):
        obs = copy.deepcopy(self.obs)
        obs['metrics']['temporal_silent_service_degradation_discriminator']['observed_at'] = '2026-12-19T00:00:00Z'
        obs['metrics']['research_trace_authorized']['value'] = 0
        obs['metrics']['research_scope_approved']['value'] = 0
        obs['metrics']['research_critical_operation']['value'] = 1
        result = assess(self.pack, obs, PREFIX+'silent-service-degradation')
        self.assertEqual(result['evidence'][-1]['state'], 'unknown')
        reasons = result['interventions'][0]['block_reasons']
        for gate in ('authorized','scope-approved','critical-operation'):
            self.assertTrue(any(gate in r for r in reasons), gate)
        self.assertFalse(result['execution_authorized'])
        obs['context']['technology'] = 'UMTS'
        self.assertEqual(search(self.pack, obs), [])

    def test_change_forecast_and_business_uncertainty_distinct(self):
        for slug in ('change-regression','control-contamination','regression-to-mean','spillover-regression','forecast-calibration-gap','forecast-leakage','warning-outcome-censoring','early-warning-false-positive','early-warning-false-negative','chronic-cohort-degradation','selective-cohort-loss','priority-uncertainty-gap','risk-signal-v-outcome','commercial-context-confounding','decision-feedback-gap'):
            obs=load_observation(ROOT/'fixtures'/f'{slug}.yaml')
            self.assertEqual([c['unit_id'] for c in search(self.pack,obs)],[PREFIX+slug])
            self.assertFalse(assess(self.pack,obs,PREFIX+slug)['execution_authorized'])

if __name__ == '__main__':
    unittest.main()

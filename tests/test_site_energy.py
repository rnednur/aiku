import copy
import unittest
from decimal import Decimal
from pathlib import Path

from aiku.core import PackError, load_pack, load_observation, read_yaml, search, assess
from aiku.data_capabilities import load_capabilities, validate_capability_bindings
from aiku.evidence_bindings import load_bindings, evidence_plan
from aiku.energy_accounting import calculate_energy_accounting

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / 'knowledge/packs/site-energy-investment'
EX = ROOT / 'examples'
CAT = EX / 'capabilities/telecom-v0.7.yaml'
PREFIX = 'site.en.'


class SiteEnergyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pack = load_pack(PACK)
        cls.cat = load_capabilities(CAT)
        cls.old = load_capabilities(EX / 'capabilities/telecom-v0.6.yaml')
        cls.overlays = sorted(p for p in (EX / 'evidence-bindings').glob('site-energy-*-catalog.yaml')
                              if p.with_name(p.name.replace('-catalog.yaml', '-unresolved.yaml')).is_file())
        cls.example = read_yaml(EX / 'energy-accounting/qualified-site.json')

    def test_pack_inventory_and_fixture_retrieval(self):
        self.assertEqual(len(self.pack.units), 48)
        self.assertEqual(len(self.pack.manifest['metric_registry']), 148)
        self.assertEqual(len(self.pack.manifest['sources']), 11)
        fixtures = {p.stem: p for p in (PACK / 'fixtures').glob('*.yaml')}
        fixtures['energy-per-gb'] = PACK / 'example-observation.yaml'
        self.assertEqual({PREFIX + x for x in fixtures}, set(self.pack.units))
        for slug, path in fixtures.items():
            with self.subTest(slug=slug):
                unit = self.pack.units[PREFIX + slug]
                self.assertEqual(unit['status'], 'draft')
                self.assertEqual(unit['parameters'], [])
                self.assertTrue(all(not i['parameters'] and not i['predicted_effects'] for i in unit['interventions']))
                self.assertEqual(len(set(unit['competing_hypotheses'])), 3)
                obs = load_observation(path)
                self.assertEqual([r['unit_id'] for r in search(self.pack, obs)], [PREFIX + slug])
                r = assess(self.pack, obs, PREFIX + slug)
                self.assertEqual([e['state'] for e in r['evidence']], ['true']*4)
                self.assertFalse(r['execution_authorized'])
                self.assertIn('Unit is not reviewed', r['interventions'][0]['block_reasons'])
                metric = unit['evidence'][-1]['condition']['metric']
                obs['metrics'].pop(metric)
                self.assertEqual(assess(self.pack, obs, unit['id'])['evidence'][-1]['state'], 'unknown')
                obs['metrics'][metric] = {**obs['metrics']['site_energy_anomaly_observed'], 'value': 0}
                self.assertEqual(assess(self.pack, obs, unit['id'])['evidence'][-1]['state'], 'false')

    def test_catalog_preserves_previous_exact_contracts(self):
        self.assertEqual(len(self.cat['sources']), 64)
        self.assertEqual(len(self.cat['capabilities']), 112)
        self.assertEqual(sum(c['kind']=='primitive' for c in self.cat['capabilities']), 64)
        for key in ('sources', 'capabilities'):
            previous = {c['id']: c for c in self.old[key]}
            current = {c['id']: c for c in self.cat[key]}
            self.assertEqual(previous, {k: current[k] for k in previous})

    def test_every_bound_unit_has_four_unknown_routes(self):
        self.assertEqual(len(self.overlays), 12)
        for path in self.overlays:
            slug = path.name.removeprefix('site-energy-').removesuffix('-catalog.yaml')
            uid = PREFIX + slug
            obs = load_observation(path.with_name(path.name.replace('-catalog.yaml', '-unresolved.yaml')))
            with self.subTest(slug=slug):
                self.assertEqual(search(self.pack, obs), [])
                overlay = load_bindings(path, self.pack)
                self.assertEqual({b['evidence_id'] for b in overlay['bindings']}, {'symptom','e1','e2','e3'})
                r = evidence_plan(self.pack, obs, uid, binding_path=path, capability_path=CAT)
                self.assertEqual([e['state'] for e in r['evidence']], ['unknown']*4)
                self.assertEqual([e['disposition'] for e in r['evidence']], ['bound_unknown']*4)
                self.assertFalse(r['collection_authorized'])
                self.assertFalse(r['execution_authorized'])
                self.assertTrue(all(e['capability_dependencies'][-1]['kind']=='composite' for e in r['evidence']))
                with self.assertRaises(PackError):
                    evidence_plan(self.pack, obs, uid, binding_path=path, capability_path=EX/'capabilities/telecom-v0.6.yaml')
                bad = copy.deepcopy(overlay)
                bad['bindings'][0]['scope_fields'].remove('boundary_token')
                with self.assertRaises(PackError):
                    validate_capability_bindings(bad, self.cat)
                bad = copy.deepcopy(overlay)
                bad['bindings'][0]['source_refs'].pop()
                with self.assertRaises(PackError):
                    validate_capability_bindings(bad, self.cat)

    def test_distinct_population_and_cluster_dependencies(self):
        def deps(slug):
            return {x['id'] for x in next(c for c in self.cat['capabilities'] if c['id']=='synthetic.site_energy_assert_'+slug)['depends_on']}
        gb, users, cluster, investment = (deps(s) for s in ('energy_per_gb','energy_per_active_user','cluster_energy_comparison','investment_priority_gap'))
        self.assertIn('synthetic.site_energy_delivery', gb-users)
        self.assertIn('synthetic.site_energy_population', users-gb)
        self.assertIn('synthetic.site_energy_relationships', cluster-gb)
        self.assertIn('synthetic.site_energy_scenario', investment-cluster)
        self.assertIn('synthetic.site_energy_service', gb & users & cluster & investment)

    def test_explicit_refutation_or_incompatibility_never_requests_favorable_evidence(self):
        path = EX/'evidence-bindings/site-energy-energy-per-gb-catalog.yaml'
        obs = load_observation(PACK/'example-observation.yaml')
        key = self.pack.units[PREFIX+'energy-per-gb']['evidence'][2]['condition']['metric']
        obs['metrics'][key]['value'] = 0
        r = evidence_plan(self.pack, obs, PREFIX+'energy-per-gb',binding_path=path,capability_path=CAT)
        self.assertEqual(r['evidence'][2]['state'],'false')
        self.assertIsNone(r['evidence'][2]['recipe_binding'])
        obs['context']['technology']='UMTS'
        r=evidence_plan(self.pack,obs,PREFIX+'energy-per-gb',binding_path=path,capability_path=CAT)
        self.assertTrue(all(e['recipe_binding'] is None for e in r['evidence']))
        self.assertFalse(r['execution_authorized'])

    def test_accounting_measured_units_arithmetic(self):
        r=calculate_energy_accounting(self.example)
        self.assertEqual(Decimal(r['energy_per_gb']['value']),Decimal('0.2'))
        self.assertEqual(Decimal(r['energy_per_active_user']['value']),Decimal('0.4'))
        self.assertAlmostEqual(float(r['data_energy_efficiency']['value']),11111.111111111111)
        self.assertFalse(r['evidence_assertions_derived'])
        self.assertFalse(r['collection_authorized'])
        self.assertFalse(r['execution_authorized'])

    def test_accounting_missing_mismatched_and_unqualified_remain_unknown(self):
        for mutation in ('missing','zero','different-window','wrong-boundary','wrong-service','nonunique','incomplete'):
            d=copy.deepcopy(self.example)
            if mutation=='missing':d.pop('delivery')
            elif mutation=='zero':d['delivery']['bytes']=0
            elif mutation=='different-window':d['delivery']['window_end']='2026-12-21T01:00:00Z'
            elif mutation=='wrong-boundary':d['delivery']['boundary_token']='synthetic.different-boundary'
            elif mutation=='wrong-service':d['delivery']['service_scope_token']='synthetic.different-service'
            elif mutation=='nonunique':d['delivery']['unique_delivered']=False
            else:d['delivery']['complete']=False
            with self.subTest(mutation=mutation):
                r=calculate_energy_accounting(d)
                self.assertEqual(r['energy_per_gb']['state'],'unknown')
                self.assertEqual(r['energy_per_active_user']['state'],'computed')
        d=copy.deepcopy(self.example);d['population']['window_distinct']=False
        self.assertIsNone(calculate_energy_accounting(d)['energy_per_active_user']['value'])
        d['energy']['nonoverlapping_boundary']=False
        self.assertIsNone(calculate_energy_accounting(d)['energy_per_gb']['value'])

    def test_accounting_rejects_invalid_inputs(self):
        for key,value in [('kwh',-1),('kwh',float('inf')),('complete','yes')]:
            d=copy.deepcopy(self.example);d['energy'][key]=value
            with self.assertRaises(PackError):
                calculate_energy_accounting(d)
        d=copy.deepcopy(self.example);d['window_end']=d['window_start']
        with self.assertRaises(PackError):calculate_energy_accounting(d)
        d=copy.deepcopy(self.example);d['mode']='live'
        with self.assertRaises(PackError):calculate_energy_accounting(d)


if __name__ == '__main__':
    unittest.main()

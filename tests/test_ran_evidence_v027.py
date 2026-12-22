"""Temporal and investigation predicates with immutable prior routes."""
from copy import deepcopy
from pathlib import Path
import runpy
import unittest

from aiku.core import PackError, load_pack, read_yaml, validate_data
from aiku.coverage import logical_coverage
from aiku.data_capabilities import load_capabilities, validate_capability_bindings
from aiku.discovery import discover
from aiku.evidence_bindings import load_bindings
from aiku.integration import _digest

ROOT=Path(__file__).resolve().parents[1]
EX=ROOT/'examples'
PRESERVED={
    'temporal-intelligence':[f'temporal-{slug}-catalog.yaml' for slug in (
        'alarm-flapping','change-regression','cohort-degradation','priority-uncertainty',
        'service-forecast','silent-degradation')],
    'investigation-intelligence':[f'investigation-{slug}-catalog.yaml' for slug in (
        'budget-exhaustion','contradictory-evidence','duplicate-investigation',
        'feedback-trace-gap','priority-uncertainty','protected-scope','review-escalation',
        'route-access-gap','silent-trigger-gap','stop-premature')],
}
PACKS=tuple(PRESERVED)


class RanEvidenceV027Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog=load_capabilities(EX/'capabilities/telecom-v0.13.yaml')
        cls.base=read_yaml(EX/'capabilities/telecom-v0.12.yaml')
        cls.profiles=read_yaml(EX/'source-profiles/ran-v0.27.yaml')
        cls.prior_profiles=read_yaml(EX/'source-profiles/ran-v0.26.yaml')
        cls.sources={s['id']:s for s in cls.catalog['sources']}
        cls.capabilities={c['id']:c for c in cls.catalog['capabilities']}
        cls.packs={}
        cls.units={}
        cls.routes={}
        cls.old_routes={}
        cls.old_catalogs={}
        for name in PACKS:
            pack=load_pack(ROOT/'knowledge/packs'/name)
            cls.packs[pack.manifest['pack_id'],pack.manifest['version']]=pack
            cls.units.update(pack.units)
            for filename in [*PRESERVED[name],f'{name}-v027-catalog.yaml']:
                overlay=load_bindings(EX/'evidence-bindings'/filename,pack)
                pin=overlay['capability_catalog']
                if filename in PRESERVED[name]:
                    if pin['version'] not in cls.old_catalogs:
                        historical='telecom.yaml' if pin['version']=='0.1.0' else f'telecom-v{pin["version"].rsplit(".",1)[0]}.yaml'
                        cls.old_catalogs[pin['version']]=load_capabilities(EX/'capabilities'/historical)
                    catalog=cls.old_catalogs[pin['version']]
                else:
                    catalog=cls.catalog
                validate_capability_bindings(overlay,catalog)
                for row in overlay['bindings']:
                    cap=next(c for c in catalog['capabilities'] if c['id']==row['capability_id'])
                    route={k:row[k] for k in ('recipe_id','recipe_version','capability_id','capability_version')}
                    route.update(catalog_id=catalog['catalog_id'],catalog_version=catalog['version'],
                                 binding_id=overlay['binding_id'],binding_version=overlay['version'],
                                 output_metric=row['metric'],unit=row['unit'],scope_fields=cap['scope'],
                                 source_contracts=cap['sources'])
                    uid,eid=row['unit_id'],row['evidence_id']
                    if eid in cls.routes.get(uid,{}):
                        raise AssertionError('Duplicate historical or new route')
                    cls.routes.setdefault(uid,{})[eid]=route
                    if filename in PRESERVED[name]:
                        cls.old_routes[uid,eid]=route

    def test_prior_catalog_and_profiles_preserved(self):
        for key in ('sources','capabilities'):
            self.assertEqual(self.catalog[key][:len(self.base[key])],self.base[key])
        self.assertEqual(len(self.catalog['sources']),156)
        self.assertEqual(len(self.catalog['capabilities']),2060)
        previous=self.prior_profiles['profiles']
        self.assertEqual(self.profiles['profiles'][:len(previous)],previous)
        validate_data(self.profiles,'source-profile-library')
        self.assertEqual(len(self.profiles['profiles']),82)
        self.assertEqual(self.profiles['scope'],self.prior_profiles['scope'])
        for p in self.profiles['profiles']:
            self.assertEqual(_digest(self.sources[p['source']['id']]),p['source_contract_digest'])
            self.assertEqual(p['grain_roles'],[s['id'] for s in self.profiles['scope']])
            self.assertTrue(all(not f['nullable_allowed'] for f in p['fields']))

    def test_coverage_independent_predicates_and_reuse(self):
        counts=logical_coverage(self.packs,self.units,self.routes)['totals']
        self.assertEqual(counts['units'],116)
        self.assertEqual(counts['required_predicates'],464)
        self.assertEqual(counts['pinned_required_predicates'],464)
        self.assertEqual(counts['fully_bound_units'],116)
        used=set();recipes=set();composites=set()
        for uid,unit in self.units.items():
            self.assertEqual(set(self.routes[uid]),{e['id'] for e in unit['evidence'] if e['required']})
            for e in unit['evidence']:
                r=self.routes[uid][e['id']]
                if (uid,e['id']) in self.old_routes:
                    self.assertEqual(r,self.old_routes[uid,e['id']])
                    continue
                recipes.add(r['recipe_id'])
                composites.add(r['capability_id'])
                cap=self.capabilities[r['capability_id']]
                out=next(o for o in cap['outputs'] if o['id']==e['condition']['metric'])
                self.assertTrue(out['semantics'].endswith(e['description']))
                self.assertIn('otherwise omitted',out['semantics'])
                sources={s['id'] for s in cap['sources']}
                self.assertGreaterEqual(len(sources),2)
                self.assertIn('synthetic.ran_comparison.ctx',sources)
                self.assertEqual(sources,{s['id'] for d in cap['depends_on'] for s in self.capabilities[d['id']]['sources']})
                self.assertEqual(cap['scope'],self.profiles['scope'])
                used.update(sources)
        self.assertEqual(len(recipes),2)
        self.assertEqual(len(self.old_routes),52)
        self.assertEqual(len(composites),207)
        self.assertEqual(len(used),44)
        new_profiles={p['source']['id'] for p in self.profiles['profiles'][len(self.prior_profiles['profiles']):]}
        self.assertEqual(len(new_profiles),12)
        self.assertTrue(new_profiles<=used)

    def test_historical_pins_preserved_and_duplicate_rejected(self):
        partial={'time.int.alarm-flapping','time.int.change-regression',
                 'time.int.chronic-cohort-degradation','time.int.priority-uncertainty-gap',
                 'time.int.service-risk-forecast','time.int.silent-service-degradation'}
        full={'invest.int.'+name.removeprefix('investigation-').removesuffix('-catalog.yaml')
              for name in PRESERVED['investigation-intelligence']}
        expected={(uid,eid) for uid in partial for eid in ('e2','e3')}
        expected|={(uid,eid) for uid in full for eid in ('symptom','e1','e2','e3')}
        self.assertEqual(set(self.old_routes),expected)
        for uid,eid in expected:
            self.assertEqual(self.routes[uid][eid]['catalog_version'],
                             '0.6.0' if uid in partial else '0.8.0')
        for uid in partial:
            self.assertEqual(self.routes[uid]['symptom']['catalog_version'],'0.13.0')
            self.assertEqual(self.routes[uid]['e1']['catalog_version'],'0.13.0')
        compiler=runpy.run_path(str(ROOT/'scripts/build_ran_evidence_v023.py'))
        pack=next(p for p in self.packs.values() if p.manifest['pack_id']=='public.investigation.intelligence')
        with self.assertRaises(PackError):
            compiler['_preserved_predicates'](pack,PRESERVED['investigation-intelligence']*2,self.base)

    def test_specific_stage_sources_not_generic_proxies(self):
        expect={
            ('time.int.aggregation-window-gap','e1'):{'ctx','temporal','measurement'},
            ('time.int.forecast-leakage','e2'):{'ctx','forecast','comparison','trace'},
            ('time.int.silent-service-degradation','e1'):{'ctx','service','alarms','temporal'},
            ('time.int.priority-uncertainty-gap','e1'):{'ctx','policy','business','comparison'},
            ('invest.int.compound-hypothesis','e1'):{'ctx','hypothesis','evidence'},
            ('invest.int.feedback-promotion-gap','e2'):{'ctx','feedback','trace','evidence','policy'},
            ('invest.int.wait-for-evidence','e2'):{'ctx','evidence','temporal','policy'},
            ('invest.int.trigger-threshold-drift','e1'):{'ctx','trigger','forecast','feedback'},
        }
        for (uid,eid), codes in expect.items():
            with self.subTest(uid=uid,eid=eid):
                actual={s['id'].rsplit('.',1)[-1] for s in self.routes[uid][eid]['source_contracts']}
                self.assertEqual(actual,codes)

    def test_generation_reproducible(self):
        generator=runpy.run_path(str(ROOT/'scripts/build_ran_evidence_v027.py'))
        for path,data in generator['build']().items():
            self.assertEqual(path.read_text(),generator['compiler']['_dump'](data))

    def test_each_domain_metadata_only_and_exact_grain(self):
        context={'vendor':'synthetic-fixture','product':'synthetic-fixture','software':'1.0.0','technology':'NR'}
        contracts={(s['id'],s['version']):s for s in self.catalog['sources']}
        for uid in ('time.int.aggregation-window-gap','time.int.forecast-leakage','invest.int.compound-hypothesis','invest.int.feedback-promotion-gap'):
            with self.subTest(unit=uid):
                route=self.routes[uid]['e1']
                names={s['id'] for s in route['source_contracts']}
                profiles=[p for p in self.profiles['profiles'] if p['source']['id'] in names]
                inventory={'schema_version':'0.1','mode':'synthetic','inventory_id':'synthetic.ran.v027.pilot',
                           'version':'0.1.0','captured_at':'2026-12-21T12:04:00Z','context':context,'tables':[],'joins':[]}
                for p in profiles:
                    code=p['source']['id'].rsplit('.',1)[-1]
                    cols=[{**{k:f[k] for k in ('type','unit','aggregation','description')},
                           'name':f['role'],'nullable':False,'semantic_role':f['role']} for f in p['fields']]
                    inventory['tables'].append({'id':'synthetic.table.ran_'+code,'version':'1.0.0',
                        'name':'Invented normalized '+code,'description':'Fabricated schema metadata only.',
                        'context':context,'observed_at':'2026-12-21T12:03:00Z','state':'active',
                        'time_basis':'closed_interval','grain_columns':p['grain_roles'],
                        'unique_grain_declared':True,'columns':cols})
                for i,left in enumerate(inventory['tables']):
                    for right in inventory['tables'][i+1:]:
                        inventory['joins'].append({'id':'synthetic.join.ran_'+str(len(inventory['joins'])),'version':'1.0.0',
                            'left':{'id':left['id'],'version':left['version']},'right':{'id':right['id'],'version':right['version']},
                            'cardinality':'one_to_one','basis':'declared_relationship','description':'Invented declaration.',
                            'key_pairs':[{'left_column':k,'right_column':k} for k in left['grain_columns']]})
                request={'schema_version':'0.1','mode':'synthetic','request_id':'synthetic.ran.v027.discovery',
                         'inventory_digest':_digest(inventory),'as_of':'2026-12-21T12:05:00Z','max_metadata_age_seconds':3600,
                         'context':context,'profiles':profiles,'targets':[{'unit_id':uid,'unit_revision':self.units[uid]['revision'],
                                                                          'evidence_id':'e1','route':route}]}
                report=discover(inventory,request,self.packs,self.units,self.routes,contracts)
                self.assertEqual(report['targets'][0]['state'],'ready_for_review')
                # Drop one key from all declared edges: a partially aligned
                # cohort/interval must never qualify even if all fields exist.
                broken=deepcopy(inventory)
                for join in broken['joins']:
                    join['key_pairs'].pop()
                request['inventory_digest']=_digest(broken)
                report=discover(broken,request,self.packs,self.units,self.routes,contracts)
                self.assertEqual(report['targets'][0]['state'],'cross_source_join_unresolved')

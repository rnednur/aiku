"""Multiconnectivity, QoS and path predicates with immutable prior routes."""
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
    'nr-multiconnectivity':['nr-multiconnectivity-catalog.yaml'],
    'qos-latency':['qos-latency-catalog.yaml'],
    'transport-core':['transport-boundary-catalog.yaml','upf-forwarding-catalog.yaml'],
}
PACKS=tuple(PRESERVED)


class RanEvidenceV025Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog=load_capabilities(EX/'capabilities/telecom-v0.11.yaml')
        cls.base=read_yaml(EX/'capabilities/telecom-v0.10.yaml')
        cls.profiles=read_yaml(EX/'source-profiles/ran-v0.25.yaml')
        cls.prior_profiles=read_yaml(EX/'source-profiles/ran-v0.24.yaml')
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
            for filename in [*PRESERVED[name],f'{name}-v025-catalog.yaml']:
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
        self.assertEqual(len(self.catalog['sources']),133)
        self.assertEqual(len(self.catalog['capabilities']),1343)
        previous=self.prior_profiles['profiles']
        self.assertEqual(self.profiles['profiles'][:len(previous)],previous)
        validate_data(self.profiles,'source-profile-library')
        self.assertEqual(len(self.profiles['profiles']),59)
        self.assertEqual(self.profiles['scope'],self.prior_profiles['scope'])
        for p in self.profiles['profiles']:
            self.assertEqual(_digest(self.sources[p['source']['id']]),p['source_contract_digest'])
            self.assertEqual(p['grain_roles'],[s['id'] for s in self.profiles['scope']])
            self.assertTrue(all(not f['nullable_allowed'] for f in p['fields']))

    def test_coverage_independent_predicates_and_reuse(self):
        counts=logical_coverage(self.packs,self.units,self.routes)['totals']
        self.assertEqual(counts['units'],174)
        self.assertEqual(counts['required_predicates'],696)
        self.assertEqual(counts['pinned_required_predicates'],696)
        self.assertEqual(counts['fully_bound_units'],174)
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
        self.assertEqual(len(recipes),3)
        self.assertEqual(len(self.old_routes),8)
        self.assertEqual(len(composites),425)
        self.assertEqual(len(used),55)
        self.assertEqual(used,{p['source']['id'] for p in self.profiles['profiles']}-
                         {'synthetic.ran_comparison.'+c for c in ('harq','paging','hfb','sound')})

    def test_historical_pins_preserved_and_duplicate_rejected(self):
        expected={
            'nr.mc.scg-active-no-data':'0.1.0',
            'qos.lat.pdb-exceedance':'0.2.0',
            'net.path.transport-boundary-loss':'0.3.0',
            'net.path.upf-forwarding-gap':'0.3.0',
        }
        self.assertEqual(set(self.old_routes),{(uid,eid) for uid in expected for eid in ('e2','e3')})
        for uid,version in expected.items():
            self.assertEqual(self.routes[uid]['e2']['catalog_version'],version)
            self.assertEqual(self.routes[uid]['e3']['catalog_version'],version)
            self.assertEqual(self.routes[uid]['symptom']['catalog_version'],'0.11.0')
            self.assertEqual(self.routes[uid]['e1']['catalog_version'],'0.11.0')
        compiler=runpy.run_path(str(ROOT/'scripts/build_ran_evidence_v023.py'))
        pack=next(p for p in self.packs.values() if p.manifest['pack_id']=='public.nr.multiconnectivity')
        with self.assertRaises(PackError):
            compiler['_preserved_predicates'](pack,PRESERVED['nr-multiconnectivity']*2,self.base)

    def test_specific_stage_sources_not_generic_proxies(self):
        expect={
            ('nr.mc.scg-active-no-data','e1'):{'ctx','mclink','demand','flow'},
            ('nr.mc.scell-activation-gap','e1'):{'ctx','mclink'},
            ('qos.lat.pdb-exceedance','e1'):{'ctx','qclass','pkt'},
            ('qos.lat.qfi-scope','e1'):{'ctx','qclass','paths','measurement'},
            ('net.path.transport-boundary-loss','e1'):{'ctx','pkt','paths'},
            ('net.path.upf-forwarding-gap','e1'):{'ctx','upf','flow','pkt'},
            ('net.path.gtpu-context-mismatch','e1'):{'ctx','tunnel','paths','flow'},
        }
        for (uid,eid), codes in expect.items():
            with self.subTest(uid=uid,eid=eid):
                actual={s['id'].rsplit('.',1)[-1] for s in self.routes[uid][eid]['source_contracts']}
                self.assertEqual(actual,codes)

    def test_generation_reproducible(self):
        generator=runpy.run_path(str(ROOT/'scripts/build_ran_evidence_v025.py'))
        for path,data in generator['build']().items():
            self.assertEqual(path.read_text(),generator['compiler']['_dump'](data))

    def test_each_domain_metadata_only_and_exact_grain(self):
        context={'vendor':'synthetic-fixture','product':'synthetic-fixture','software':'1.0.0','technology':'NR'}
        contracts={(s['id'],s['version']):s for s in self.catalog['sources']}
        for uid in ('nr.mc.scg-active-no-data','qos.lat.pdb-exceedance','net.path.upf-forwarding-gap'):
            with self.subTest(unit=uid):
                route=self.routes[uid]['e1']
                names={s['id'] for s in route['source_contracts']}
                profiles=[p for p in self.profiles['profiles'] if p['source']['id'] in names]
                inventory={'schema_version':'0.1','mode':'synthetic','inventory_id':'synthetic.ran.v025.pilot',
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
                request={'schema_version':'0.1','mode':'synthetic','request_id':'synthetic.ran.v025.discovery',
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

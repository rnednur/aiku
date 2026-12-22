"""Exact draft RAN coverage, metadata compatibility and generation checks."""
from copy import deepcopy
from pathlib import Path
import runpy
import unittest

from aiku.core import load_pack, read_yaml, validate_data
from aiku.coverage import logical_coverage, pinned_bindings
from aiku.data_capabilities import load_capabilities
from aiku.discovery import discover
from aiku.evidence_bindings import load_bindings
from aiku.integration import _digest

ROOT=Path(__file__).resolve().parents[1]
EX=ROOT/'examples'
PACKS=('nr-dl-throughput','nr-ul-throughput','nr-rf-coverage')


class RanEvidenceExpansionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog=load_capabilities(EX/'capabilities/telecom-v0.9.yaml')
        cls.base=read_yaml(EX/'capabilities/telecom-v0.8.yaml')
        cls.profiles=read_yaml(EX/'source-profiles/ran-v0.23.yaml')
        cls.sources={s['id']:s for s in cls.catalog['sources']}
        cls.capabilities={c['id']:c for c in cls.catalog['capabilities']}
        cls.packs={}
        cls.units={}
        cls.overlays={}
        cls.routes={}
        for name in PACKS:
            pack=load_pack(ROOT/'knowledge/packs'/name)
            cls.packs[pack.manifest['pack_id'],pack.manifest['version']]=pack
            cls.units.update(pack.units)
            overlay=load_bindings(EX/'evidence-bindings'/f'{name}-v023-catalog.yaml',pack)
            cls.overlays[name]=overlay
            for row in overlay['bindings']:
                cap=cls.capabilities[row['capability_id']]
                route={k:row[k] for k in ('recipe_id','recipe_version','capability_id','capability_version')}
                route.update(catalog_id=cls.catalog['catalog_id'],catalog_version=cls.catalog['version'],
                             binding_id=overlay['binding_id'],binding_version=overlay['version'],
                             output_metric=row['metric'],unit=row['unit'],scope_fields=cap['scope'],
                             source_contracts=cap['sources'])
                cls.routes.setdefault(row['unit_id'],{})[row['evidence_id']]=route

    def test_reproducible_and_prior_contracts_preserved(self):
        generator=runpy.run_path(str(ROOT/'scripts/build_ran_evidence_v023.py'))
        for path,data in generator['build']().items():
            self.assertEqual(path.read_text(),generator['_dump'](data))
        for key in ('sources','capabilities'):
            self.assertEqual(self.catalog[key][:len(self.base[key])],self.base[key])
        self.assertEqual(len(self.catalog['sources']),105)
        self.assertEqual(len(self.catalog['capabilities']),402)

    def test_every_required_predicate_is_independent_and_pinned(self):
        self.assertEqual(len(self.units),144)
        counts=logical_coverage(self.packs,self.units,self.routes)['totals']
        self.assertEqual(counts['required_predicates'],591)
        self.assertEqual(counts['pinned_required_predicates'],591)
        self.assertEqual(counts['fully_bound_units'],144)
        recipes=set()
        for uid,unit in self.units.items():
            self.assertEqual(set(self.routes[uid]),{e['id'] for e in unit['evidence'] if e['required']})
            for e in unit['evidence']:
                route=self.routes[uid][e['id']]
                recipes.add(route['recipe_id'])
                cap=self.capabilities[route['capability_id']]
                output=next(o for o in cap['outputs'] if o['id']==e['condition']['metric'])
                self.assertTrue(output['semantics'].endswith(e['description']))
                self.assertIn('otherwise omitted',output['semantics'])
                refs={s['id'] for s in cap['sources']}
                self.assertIn('synthetic.ran_comparison.ctx',refs)
                self.assertGreaterEqual(len(refs),2)
                self.assertEqual(cap['scope'],self.profiles['scope'])
                self.assertEqual(refs,{s['id'] for d in cap['depends_on'] for s in self.capabilities[d['id']]['sources']})
        self.assertEqual(len(recipes),3)

    def test_source_profiles_exact_and_reusable(self):
        validate_data(self.profiles,'source-profile-library')
        profiles={p['source']['id']:p for p in self.profiles['profiles']}
        self.assertEqual(len(profiles),31)
        keys=[s['id'] for s in self.profiles['scope']]
        used=set()
        for p in profiles.values():
            self.assertEqual(_digest(self.sources[p['source']['id']]),p['source_contract_digest'])
            self.assertEqual(p['grain_roles'],keys)
            self.assertEqual(p['scope_bindings'],[{'scope_field':k,'role':k} for k in keys])
            self.assertTrue(all(not f['nullable_allowed'] for f in p['fields']))
            self.assertTrue(any(f['type']=='record' for f in p['fields']))
        for rs in self.routes.values():
            for route in rs.values():
                used.update(s['id'] for s in route['source_contracts'])
        self.assertEqual(used,set(profiles))

    def test_normalized_metadata_discovery_requires_exact_join(self):
        uid,eid='nr.dl.weak-coverage','e1'
        route=self.routes[uid][eid]
        names={s['id'] for s in route['source_contracts']}
        self.assertEqual(names,{'synthetic.ran_comparison.'+k for k in ('ctx','rf','spatial')})
        profiles=[p for p in self.profiles['profiles'] if p['source']['id'] in names]
        context={'vendor':'synthetic-fixture','product':'synthetic-fixture','software':'1.0.0','technology':'NR'}
        inventory={'schema_version':'0.1','mode':'synthetic','inventory_id':'synthetic.ran.normalized.pilot',
                   'version':'0.1.0','captured_at':'2026-12-21T12:04:00Z','context':context,'tables':[],'joins':[]}
        for p in profiles:
            code=p['source']['id'].rsplit('.',1)[-1]
            cols=[{**{k:f[k] for k in ('type','unit','aggregation','description')},
                   'name':f['role'],'nullable':False,'semantic_role':f['role']} for f in p['fields']]
            inventory['tables'].append({'id':'synthetic.table.ran_'+code,'version':'1.0.0','name':'Invented normalized '+code,
                'description':'Fabricated schema metadata only.','context':context,'observed_at':'2026-12-21T12:03:00Z',
                'state':'active','time_basis':'closed_interval','grain_columns':p['grain_roles'],'unique_grain_declared':True,'columns':cols})
        for i,left in enumerate(inventory['tables']):
            for right in inventory['tables'][i+1:]:
                inventory['joins'].append({'id':'synthetic.join.ran_'+str(len(inventory['joins'])),'version':'1.0.0',
                    'left':{'id':left['id'],'version':left['version']},'right':{'id':right['id'],'version':right['version']},
                    'cardinality':'one_to_one','basis':'declared_relationship','description':'Invented declaration.',
                    'key_pairs':[{'left_column':k,'right_column':k} for k in left['grain_columns']]})
        request={'schema_version':'0.1','mode':'synthetic','request_id':'synthetic.ran.discovery.pilot',
                 'inventory_digest':_digest(inventory),'as_of':'2026-12-21T12:05:00Z','max_metadata_age_seconds':3600,
                 'context':context,'profiles':profiles,'targets':[{'unit_id':uid,'unit_revision':self.units[uid]['revision'],
                                                                 'evidence_id':eid,'route':route}]}
        contracts={(s['id'],s['version']):s for s in self.catalog['sources']}
        report=discover(inventory,request,self.packs,self.units,self.routes,contracts)
        self.assertTrue(all(s['state']=='unique_candidate' for s in report['sources']))
        self.assertEqual(report['targets'][0]['state'],'ready_for_review')
        broken=deepcopy(inventory)
        broken['joins']=[]
        request['inventory_digest']=_digest(broken)
        report=discover(broken,request,self.packs,self.units,self.routes,contracts)
        self.assertEqual(report['targets'][0]['state'],'cross_source_join_unresolved')

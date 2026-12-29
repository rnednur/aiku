"""Shared test harness; each release retains its independent exact registry."""
from copy import deepcopy
from fractions import Fraction
import json
from pathlib import Path
from aiku.calculation import calculate_evidence
from aiku.integration import compile_plan,_key,_digest,replay_results
from aiku.core import validate_data
from scripts.build_qos_calculation import registry,output_folder,load,make_snapshot

class QosContract:
    release=None
    @classmethod
    def setUpClass(cls):
        cls.R=registry(cls.release);cls.folder=output_folder(cls.release)
        cls.packs,cls.routes,cls.catalog=load()
        read=lambda n:json.loads((cls.folder/(n+'.json')).read_text())
        cls.expected=read('expected-summary');cls.manifest=read('scenario-manifest')
        cls.definitions={t:read('definition'+('-lte' if t=='LTE' else '')) for t in ('NR','LTE')}
        cls.overlays={t:read('overlay'+('-lte' if t=='LTE' else '')) for t in ('NR','LTE')}
        cls.requests={(t,d):read('request-'+d.lower()+('-lte' if t=='LTE' else '')) for t in ('NR','LTE') for d in ('DL','UL')}
        cls.reports={};cls.snapshots={}
        plans={(t,d):compile_plan(cls.overlays[t],req,cls.packs,cls.routes) for (t,d),req in cls.requests.items()}
        for name,row in cls.manifest.items():
            t,d=row['technology'],row['direction']
            s=read(name) if row['stored'] else make_snapshot(cls.release,name,plans[t,d],cls.definitions[t],d)
            if _digest(s)!=row['digest']:raise AssertionError('snapshot digest drift: '+name)
            cls.snapshots[name]=s
    def run_case(self,name,snapshot=None,request=None):
        t,d=self.manifest[name]['technology'],self.manifest[name]['direction']
        return calculate_evidence(self.definitions[t],self.snapshots[name] if snapshot is None else snapshot,self.overlays[t],
            self.requests[t,d] if request is None else request,self.packs,self.routes,self.catalog)
    def report(self,name):
        if name not in self.reports:self.reports[name]=self.run_case(name)
        return self.reports[name]
    def trace(self,r,s,e):return next(t for t in r['traces'] if (t['unit_id'],t['evidence_id'])==('qos.lat.'+s,e))
    def measure(self,s,e,k):
        v=self.trace(self.report(s),s,e)['measurements']['per_bin'][0][k]
        return Fraction(v['numerator'],v['denominator'])
    def check(self,s,e,edits,state='unknown'):
        t,d=self.manifest[s]['technology'],self.manifest[s]['direction'];snap=deepcopy(self.snapshots[s]);req=deepcopy(self.requests[t,d])
        req['requests']=[x for x in req['requests'] if x['unit_id']=='qos.lat.'+s and x['evidence_id']==e]
        plan=compile_plan(self.overlays[t],req,self.packs,self.routes);needed={_key(x) for x in plan['requests'][0]['route']['source_contracts']}
        snap['sources']=[x for x in snap['sources'] if _key(x['source']) in needed];snap['plan_digest']=plan['plan_digest']
        for code,field,value,*rest in edits:
            rows=[r for src in snap['sources'] if src['source']['id'].endswith('.'+code) for r in src['records'] if r['phase']=='current']
            for row in rows if rest and rest[0] else rows[:1]:
                if value is None:row['values'].pop(field)
                else:row['values'][field]['value']=value
        self.assertEqual(self.trace(self.run_case(s,snap,req),s,e)['state'],state)
    def test_routes_and_pins(self):
        f=self.R.family;targets=f['target_map'];required={(u,e['id']) for u,v in next(iter(self.packs.values())).units.items() for e in v['evidence'] if e['required']}
        self.assertEqual(len(required),216)
        self.assertEqual(len(targets),min(40*(self.release-66),214))
        self.assertEqual(len(self.R.calculators),1+3*len(self.R.slugs)-(2 if self.release==72 else 0))
        self.assertEqual(set(targets),{k for k in required if k[0].removeprefix('qos.lat.') in self.R.slugs and k not in {('qos.lat.pdb-exceedance','e2'),('qos.lat.pdb-exceedance','e3')}})
        new={(x['unit_id'],x['evidence_id']):x for d in self.definitions.values() for x in d['targets']}
        self.assertEqual(set(new),set(targets))
        if self.release>67:
            for t in ('NR','LTE'):
                old=json.loads((output_folder(self.release-1)/('definition'+('-lte' if t=='LTE' else '')+'.json')).read_text())
                for x in old['targets']:self.assertEqual(x,new[x['unit_id'],x['evidence_id']])
                self.assertEqual(old['criteria']['values'],self.definitions[t]['criteria']['values'])
    def test_all_replays(self):
        for name,row in self.expected.items():
            with self.subTest(scenario=name):
                t,d=self.manifest[name]['technology'],self.manifest[name]['direction'];r=self.report(name);self.assertEqual(len(r['traces']),len(self.definitions[t]['targets']))
                self.assertEqual({t['unit_id']+'/'+t['evidence_id']:t['state'] for t in r['traces']},row['predicate_states'])
                self.assertEqual(sorted(a['unit_id'] for a in r['replay']['assessments'] if a['all_required_supported']),row['fully_supported'])
                self.assertEqual(r['replay'],replay_results(self.overlays[t],self.requests[t,d],r['evidence_results'],self.packs,self.routes))
                validate_data(r['evidence_results'],'evidence-results')
                self.assertFalse(r['collection_authorized']);self.assertFalse(r['execution_authorized'])
        self.assertEqual(self.trace(self.report('missing-observation'),'class-label-mix','e1')['state'],'unknown')

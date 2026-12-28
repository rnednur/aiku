"""Shared test harness; each release retains its independent exact registry."""
from copy import deepcopy
from fractions import Fraction
import json
from pathlib import Path
from aiku.calculation import calculate_evidence
from aiku.integration import compile_plan,_key,_digest,replay_results
from aiku.core import validate_data
from scripts.build_reliability_calculation import registry,output_folder,load,make_snapshot

class ReliabilityContract:
    release=None
    @classmethod
    def setUpClass(cls):
        cls.R=registry(cls.release);cls.folder=output_folder(cls.release)
        cls.packs,cls.routes,cls.catalog=load()
        read=lambda n:json.loads((cls.folder/(n+'.json')).read_text())
        cls.definition=read('definition');cls.overlay=read('overlay');cls.expected=read('expected-summary');cls.manifest=read('scenario-manifest')
        cls.requests={d:read('request-'+d.lower()) for d in ('DL','UL')};cls.reports={};cls.snapshots={}
        plans={d:compile_plan(cls.overlay,req,cls.packs,cls.routes) for d,req in cls.requests.items()}
        for name,row in cls.manifest.items():
            s=read(name) if row['stored'] else make_snapshot(cls.release,name,plans[row['direction']],cls.definition,row['direction'])
            if _digest(s)!=row['digest']:raise AssertionError('snapshot digest drift: '+name)
            cls.snapshots[name]=s
    def run_case(self,name,snapshot=None,request=None):
        return calculate_evidence(self.definition,self.snapshots[name] if snapshot is None else snapshot,self.overlay,
            self.requests[self.expected[name]['direction']] if request is None else request,self.packs,self.routes,self.catalog)
    def report(self,name):
        if name not in self.reports:self.reports[name]=self.run_case(name)
        return self.reports[name]
    def trace(self,r,s,e):return next(t for t in r['traces'] if (t['unit_id'],t['evidence_id'])==('nr.rel.'+s,e))
    def measure(self,s,e,k):
        v=self.trace(self.report(s),s,e)['measurements']['per_bin'][0][k]
        return Fraction(v['numerator'],v['denominator'])
    def check(self,s,e,edits,state='unknown'):
        snap=deepcopy(self.snapshots[s]);req=deepcopy(self.requests[self.expected[s]['direction']])
        req['requests']=[x for x in req['requests'] if x['unit_id']=='nr.rel.'+s and x['evidence_id']==e]
        plan=compile_plan(self.overlay,req,self.packs,self.routes);needed={_key(x) for x in plan['requests'][0]['route']['source_contracts']}
        snap['sources']=[x for x in snap['sources'] if _key(x['source']) in needed];snap['plan_digest']=plan['plan_digest']
        for code,field,value,*rest in edits:
            rows=[r for src in snap['sources'] if src['source']['id'].endswith('.'+code) for r in src['records'] if r['phase']=='current']
            for row in rows if rest and rest[0] else rows[:1]:
                if value is None:row['values'].pop(field)
                else:row['values'][field]['value']=value
        self.assertEqual(self.trace(self.run_case(s,snap,req),s,e)['state'],state)
    def test_routes_and_pins(self):
        f=self.R.family;targets=f['target_map'];required={(u,e['id']) for u,v in next(iter(self.packs.values())).units.items() for e in v['evidence'] if e['required']}
        self.assertEqual(len(required),248)
        self.assertEqual(len(targets),min(40*(self.release-53),248))
        self.assertEqual(len(self.R.calculators),1+3*len(self.R.slugs))
        self.assertEqual(set(targets),{k for k in required if k[0].removeprefix('nr.rel.') in self.R.slugs})
        if self.release>54:
            old=json.loads((output_folder(self.release-1)/'definition.json').read_text())
            new={(x['unit_id'],x['evidence_id']):x for x in self.definition['targets']}
            for x in old['targets']:self.assertEqual(x,new[x['unit_id'],x['evidence_id']])
            self.assertEqual(old['criteria']['values'],self.definition['criteria']['values'])
    def test_all_replays(self):
        for name,row in self.expected.items():
            with self.subTest(scenario=name):
                r=self.report(name);self.assertEqual(len(r['traces']),min(40*(self.release-53),248))
                self.assertEqual({t['unit_id']+'/'+t['evidence_id']:t['state'] for t in r['traces']},row['predicate_states'])
                self.assertEqual(sorted(a['unit_id'] for a in r['replay']['assessments'] if a['all_required_supported']),row['fully_supported'])
                self.assertEqual(r['replay'],replay_results(self.overlay,self.requests[row['direction']],r['evidence_results'],self.packs,self.routes))
                validate_data(r['evidence_results'],'evidence-results')
                self.assertFalse(r['collection_authorized']);self.assertFalse(r['execution_authorized'])
        self.assertEqual(self.trace(self.report('missing-observation'),'cell-barred','e1')['state'],'unknown')

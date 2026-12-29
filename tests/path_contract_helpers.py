"""Replay and exact contract tests for each independently pinned path release."""
from copy import deepcopy
import json
from aiku.calculation import calculate_evidence
from aiku.integration import compile_plan,_digest,replay_results
from aiku.core import validate_data
from scripts.build_path_calculation import registry,output_folder,load,make_snapshot

class PathContract:
    release=None
    @classmethod
    def setUpClass(cls):
        cls.R=registry(cls.release);cls.folder=output_folder(cls.release)
        cls.packs,cls.routes,cls.catalog=load()
        read=lambda n:json.loads((cls.folder/(n+'.json')).read_text())
        cls.manifest=read('scenario-manifest');cls.expected=read('expected-summary')
        tech={row['technology'] for row in cls.manifest.values()}
        cls.definitions={t:read('definition'+('-lte' if t=='LTE' else '')) for t in tech}
        cls.overlays={t:read('overlay'+('-lte' if t=='LTE' else '')) for t in tech}
        cls.requests={(t,d):read('request-'+d.lower()+('-lte' if t=='LTE' else '')) for t in tech for d in ('DL','UL')}
        cls.snapshots={}
        for name,row in cls.manifest.items():
            t,d=row['technology'],row['direction'];req=cls.requests[t,d]
            s=read(name) if row['stored'] else make_snapshot(cls.release,name,compile_plan(cls.overlays[t],req,cls.packs,cls.routes),cls.definitions[t],d)
            if _digest(s)!=row['digest']:raise AssertionError('snapshot digest drift '+name)
            cls.snapshots[name]=s
    def run_case(self,name,snap=None,req=None):
        row=self.manifest[name];t,d=row['technology'],row['direction']
        return calculate_evidence(self.definitions[t],self.snapshots[name] if snap is None else snap,self.overlays[t],
                   self.requests[t,d] if req is None else req,self.packs,self.routes,self.catalog)
    def test_all_replays(self):
        for name,row in self.expected.items():
            with self.subTest(case=name):
                report=self.run_case(name);t,d=self.manifest[name]['technology'],self.manifest[name]['direction']
                self.assertEqual(len(report['traces']),len(self.definitions[t]['targets']))
                states={x['unit_id']+'/'+x['evidence_id']:x['state'] for x in report['traces']}
                self.assertEqual(states,row['predicate_states'])
                self.assertEqual(sorted(a['unit_id'] for a in report['replay']['assessments'] if a['all_required_supported']),row['fully_supported'])
                if name.startswith('positive'):self.assertTrue(all(x=='supported' for x in states.values()))
                if name.startswith('normal'):self.assertTrue(all(v=='refuted' for k,v in states.items() if k.endswith(('/symptom','/e1','/e2'))))
                if name.startswith('incomplete'):self.assertTrue(all(v=='unknown' for k,v in states.items() if k.endswith('/symptom')))
                self.assertFalse(report['collection_authorized']);self.assertFalse(report['execution_authorized'])
                validate_data(report['evidence_results'],'evidence-results')
    def test_exact_routes_and_pins(self):
        req={(u,e['id']) for u,v in next(iter(self.packs.values())).units.items() for e in v['evidence'] if e['required']}
        self.assertEqual(len(req),264)
        targets={(x['unit_id'],x['evidence_id']):x for d in self.definitions.values() for x in d['targets']}
        expected={k for k in req if k[0].removeprefix('net.path.') in self.R.slugs and k not in {(u,e) for u in ('net.path.transport-boundary-loss','net.path.upf-forwarding-gap') for e in ('e2','e3')}}
        self.assertEqual(set(targets),expected);self.assertEqual(set(targets),set(self.R.family['target_map']))
        if self.release>79:
            for suffix in ('','-lte'):
                p=output_folder(self.release-1)/('definition'+suffix+'.json')
                if p.exists():
                    old=json.loads(p.read_text())
                    for x in old['targets']:self.assertEqual(x,targets[x['unit_id'],x['evidence_id']])
        coverage=json.loads((self.folder/'coverage-summary.json').read_text())
        self.assertEqual(coverage['implemented_routes'],1927+4*len(self.R.slugs))
    def test_missing_and_duplicate_identity(self):
        s=deepcopy(self.snapshots['positive'])
        slug=next(x for x in self.R.slugs if ('net.path.'+x,'symptom') in self.R.family['target_map'])
        op=slug.replace('-','_')+'_observation';source=self.R.groups[op][0]
        row=next(r for a in s['sources'] if a['source']['id'].endswith('.'+source) for r in a['records'] if r['phase']=='current')
        row['values'][op+'_sample_id']['value']=[1]*10
        op2=slug.replace('-','_')+'_corroboration';source2=self.R.groups[op2][0]
        row2=next(r for a in s['sources'] if a['source']['id'].endswith('.'+source2) for r in a['records'] if r['phase']=='current')
        row2['values'].pop(op2+'_complete')
        r=self.run_case('positive',s);states={t['evidence_id']:t['state'] for t in r['traces'] if t['unit_id']=='net.path.'+slug}
        self.assertEqual(states['e1'],'unknown');self.assertEqual(states['e2'],'unknown')

    def test_observation_independent_intersection_and_exclusions(self):
        """Do not treat unqualified ledgers as refutation or a shared alarm as corroboration."""
        s=deepcopy(self.snapshots['positive'])
        slugs=[slug for slug in self.R.slugs if ('net.path.'+slug,'symptom') in self.R.family['target_map'] and slug not in ('transport-boundary-loss','upf-forwarding-gap')][:3]
        # A known incomplete ledger, an impossible cross-source intersection,
        # and an explicit confounder are three different evidence conditions.
        a,b,c=slugs
        changes=[(a,'observation','unresolved',1),(b,'corroboration','matched_mechanism',10)]
        op=c.replace('-','_')+'_discriminator'
        exclusion=next(k for code in self.R.groups[op] for k in self.R.keys[op][code] if k not in ('id','sample_id','anchor','cohort_context','procedure_context','resource_context','qualified') and not k.endswith('_scope_verified'))
        changes.append((c,'discriminator',exclusion,1))
        for slug,stage,key,value in changes:
            field=slug.replace('-','_')+'_'+stage+'_'+key
            for source in s['sources']:
                for row in source['records']:
                    if row['phase']=='current' and field in row['values']:row['values'][field]['value']=[value]*10
        report=self.run_case('positive',s)
        states={(t['unit_id'],t['evidence_id']):t['state'] for t in report['traces']}
        self.assertEqual(states['net.path.'+a,'e1'],'unknown')
        self.assertEqual(states['net.path.'+b,'e2'],'unknown')
        self.assertEqual(states['net.path.'+c,'e3'],'refuted')

class HistoricalPathContract:
    def test_historical_exact_paths(self):
        from scripts.build_path_session import load as load_session,snapshot
        from aiku.core import PackError
        f=output_folder(self.release)
        read=lambda n:json.loads((f/(n+'.json')).read_text())
        for kind,first in (('boundary',80),('upf',83)):
            if self.release<first:continue
            d,o=read('definition-'+kind),read('overlay-'+kind)
            requests={direction:read('request-'+direction.lower()+'-'+kind) for direction in ('DL','UL')}
            expected=read('expected-'+kind+'-summary');packs,routes,catalog=load_session(kind)
            if self.release>first:
                prev=json.loads((output_folder(self.release-1)/('definition-'+kind+'.json')).read_text())
                self.assertEqual(d,prev)
            for name,row in expected.items():
                with self.subTest(kind=kind,scenario=name):
                    req=requests[row['direction']]
                    s=read('positive-'+kind) if name=='positive' else snapshot(kind,d,compile_plan(o,req,packs,routes),name,row['direction'])
                    self.assertEqual(_digest(s),row['digest'])
                    report=calculate_evidence(d,s,o,req,packs,routes,catalog)
                    self.assertEqual([t['state'] for t in report['traces']],row['states'])
                    self.assertFalse(any(a['all_required_supported'] for a in report['replay']['assessments']))
                    self.assertFalse(report['collection_authorized']);self.assertFalse(report['execution_authorized'])
            req=requests['DL'];s=read('positive-'+kind)
            s['sources'][0]['scope']['path_token']='synthetic-other-path'
            with self.assertRaises(PackError):calculate_evidence(d,s,o,req,packs,routes,catalog)
            s=read('positive-'+kind);s['sources'][0]['records'][0]['values']['sample_ids']['value']=[1]*10
            r=calculate_evidence(d,s,o,req,packs,routes,catalog)
            self.assertEqual([t['state'] for t in r['traces']],['unknown','unknown'])

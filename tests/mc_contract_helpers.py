"""Replay and exact contract tests for each independently pinned mc release."""
from copy import deepcopy
import json
from aiku.calculation import calculate_evidence
from aiku.integration import compile_plan,_digest,replay_results
from aiku.core import validate_data
from scripts.build_mc_calculation import registry,output_folder,load,make_snapshot

class MCContract:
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
                if name.startswith('normal'):
                    for k,v in states.items():
                        if name=='normal-dl' and k.startswith(('nr.mc.ul-ca-eligibility/','nr.mc.ul-shared-power/')) and not k.endswith('/symptom'):
                            self.assertEqual(v,'unknown',k)
                        elif k.endswith(('/symptom','/e1','/e2')):self.assertEqual(v,'refuted',k)
                if name.startswith('incomplete'):self.assertTrue(all(v=='unknown' for v in states.values()))
                self.assertFalse(report['collection_authorized']);self.assertFalse(report['execution_authorized'])
                validate_data(report['evidence_results'],'evidence-results')
    def test_exact_routes_and_pins(self):
        req={(u,e['id']) for u,v in next(iter(self.packs.values())).units.items() for e in v['evidence'] if e['required']}
        self.assertEqual(len(req),216)
        targets={(x['unit_id'],x['evidence_id']):x for d in self.definitions.values() for x in d['targets']}
        expected={k for k in req if k[0].removeprefix('nr.mc.') in self.R.slugs and k not in {('nr.mc.scg-active-no-data',e) for e in ('e2','e3')}}
        self.assertEqual(set(targets),expected);self.assertEqual(set(targets),set(self.R.family['target_map']))
        if self.release>86:
            for suffix in ('','-lte'):
                p=output_folder(self.release-1)/('definition'+suffix+'.json')
                if p.exists():
                    old=json.loads(p.read_text())
                    for x in old['targets']:self.assertEqual(x,targets[x['unit_id'],x['evidence_id']])
        coverage=json.loads((self.folder/'coverage-summary.json').read_text())
        self.assertEqual(coverage['implemented_routes'],2191+4*len(self.R.slugs))
    def test_missing_and_duplicate_identity(self):
        s=deepcopy(self.snapshots['positive'])
        slug=next(x for x in self.R.slugs if ('nr.mc.'+x,'symptom') in self.R.family['target_map'])
        op=slug.replace('-','_')+'_observation';source=self.R.groups[op][0]
        row=next(r for a in s['sources'] if a['source']['id'].endswith('.'+source) for r in a['records'] if r['phase']=='current')
        row['values'][op+'_sample_id']['value']=[1]*10
        op2=slug.replace('-','_')+'_corroboration';source2=self.R.groups[op2][0]
        row2=next(r for a in s['sources'] if a['source']['id'].endswith('.'+source2) for r in a['records'] if r['phase']=='current')
        row2['values'].pop(op2+'_complete')
        r=self.run_case('positive',s);states={t['evidence_id']:t['state'] for t in r['traces'] if t['unit_id']=='nr.mc.'+slug}
        self.assertEqual(states['e1'],'unknown');self.assertEqual(states['e2'],'unknown')

    def test_typed_measurements_gate_and_alternative(self):
        s=deepcopy(self.snapshots['positive'])
        def set_field(slug,stage,field,value):
            op=slug.replace('-','_')+'_'+stage+'_'+field
            if slug not in self.R.slugs:return
            found=0
            for source in s['sources']:
                for row in source['records']:
                    if row['phase']=='current' and op in row['values']:
                        row['values'][op]['value']=[value]*10;found+=1
            self.assertGreater(found,0)
        set_field('endc-eligibility','observation','combination_eligible',0)
        set_field('feature-set-limit','observation','headline_layers',0)
        set_field('measurement-addition-gap','discriminator','no_eligible_candidate',1)
        set_field('sn-addition-latency','observation','addition_ms',20)
        set_field('scg-active-no-data','observation','unique_scg_payload',2000)
        set_field('ca-utilization-mix','observation','reported_eligible',0)
        set_field('sa-nsa-cohort-mix','observation','a1_n',0)
        report=self.run_case('positive',s)
        states={(t['unit_id'],t['evidence_id']):t['state'] for t in report['traces']}
        for slug,e,want in [('endc-eligibility','e1','unknown'),('feature-set-limit','e1','unknown'),('measurement-addition-gap','e3','refuted'),('sn-addition-latency','e1','refuted'),('scg-active-no-data','e1','unknown'),('ca-utilization-mix','e1','unknown'),('sa-nsa-cohort-mix','e1','unknown')]:
            if slug in self.R.slugs:self.assertEqual(states['nr.mc.'+slug,e],want,slug)

class HistoricalSCGContract:
    def test_original_scg_session(self):
        from scripts.build_mc_session import load as load_session,snapshot
        from aiku.core import PackError
        f=output_folder(self.release);read=lambda n:json.loads((f/(n+'.json')).read_text())
        d,o=read('definition-scg'),read('overlay-scg');packs,routes,catalog=load_session()
        requests={direction:read('request-'+direction.lower()+'-scg') for direction in ('DL','UL')}
        if self.release>87:self.assertEqual(d,json.loads((output_folder(self.release-1)/'definition-scg.json').read_text()))
        for name,row in read('expected-scg-summary').items():
            with self.subTest(scenario=name):
                req=requests[row['direction']]
                s=read('positive-scg') if name=='positive' else snapshot(d,compile_plan(o,req,packs,routes),name,row['direction'])
                self.assertEqual(_digest(s),row['digest'])
                report=calculate_evidence(d,s,o,req,packs,routes,catalog)
                self.assertEqual([t['state'] for t in report['traces']],row['states'])
                self.assertFalse(any(a['all_required_supported'] for a in report['replay']['assessments']))
                self.assertFalse(report['collection_authorized']);self.assertFalse(report['execution_authorized'])
        req=requests['DL'];s=read('positive-scg');s['sources'][0]['scope']['cell_group_id']='synthetic-other-group'
        with self.assertRaises(PackError):calculate_evidence(d,s,o,req,packs,routes,catalog)
        s=read('positive-scg');s['sources'][0]['records'][0]['values']['sample_ids']['value']=[1]*10
        report=calculate_evidence(d,s,o,req,packs,routes,catalog)
        self.assertEqual([t['state'] for t in report['traces']],['unknown','unknown'])

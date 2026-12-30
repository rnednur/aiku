"""Replay and exact contract tests for each independently pinned SiteEnergy release."""
from copy import deepcopy
import json
from aiku.calculation import calculate_evidence
from aiku.integration import compile_plan,_digest,replay_results
from aiku.core import validate_data
from scripts.build_site_energy_calculation import registry,output_folder,load,make_snapshot

class SiteEnergyContract:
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
                off_direction=()
                if name.startswith(('positive','normal')):
                    for k,v in states.items():
                        if k.startswith(off_direction) and not k.endswith('/symptom'):self.assertEqual(v,'unknown',k)
                        elif name.startswith('positive'):self.assertEqual(v,'supported',k)
                        elif k.endswith(('/symptom','/e1','/e2')):self.assertEqual(v,'refuted',k)
                if name.startswith('incomplete'):self.assertTrue(all(v=='unknown' for v in states.values()))
                self.assertFalse(report['collection_authorized']);self.assertFalse(report['execution_authorized'])
                validate_data(report['evidence_results'],'evidence-results')
    def test_exact_routes_and_pins(self):
        req={(u,e['id']) for u,v in next(iter(self.packs.values())).units.items() for e in v['evidence'] if e['required']}
        self.assertEqual(len(req),192)
        targets={(x['unit_id'],x['evidence_id']):x for d in self.definitions.values() for x in d['targets']}
        from aiku.site_energy_calculation import HISTORICAL
        expected={k for k in req if k[0].removeprefix('site.en.') in self.R.slugs and k[0].removeprefix('site.en.') not in HISTORICAL}
        self.assertEqual(set(targets),expected);self.assertEqual(set(targets),set(self.R.family['target_map']))
        if self.release>116:
            for suffix in ('','-lte'):
                p=output_folder(self.release-1)/('definition'+suffix+'.json')
                if p.exists():
                    old=json.loads(p.read_text())
                    for x in old['targets']:self.assertEqual(x,targets[x['unit_id'],x['evidence_id']])
        coverage=json.loads((self.folder/'coverage-summary.json').read_text())
        self.assertEqual(coverage['implemented_routes'],3335+4*len(self.R.slugs))
    def test_missing_and_duplicate_identity(self):
        s=deepcopy(self.snapshots['positive'])
        slug=next(x for x in self.R.slugs if ('site.en.'+x,'symptom') in self.R.family['target_map'])
        op=slug.replace('-','_')+'_observation';source=self.R.groups[op][0]
        row=next(r for a in s['sources'] if a['source']['id'].endswith('.'+source) for r in a['records'] if r['phase']=='current')
        row['values'][op+'_sample_id']['value']=[1]*10
        op2=slug.replace('-','_')+'_corroboration';source2=self.R.groups[op2][0]
        row2=next(r for a in s['sources'] if a['source']['id'].endswith('.'+source2) for r in a['records'] if r['phase']=='current')
        row2['values'].pop(op2+'_complete')
        r=self.run_case('positive',s);states={t['evidence_id']:t['state'] for t in r['traces'] if t['unit_id']=='site.en.'+slug}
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
        for stage in ('observation','corroboration'):
            set_field('energy-unit-gap',stage,'duration_s',0)
            set_field('meter-overlap',stage,'child_sum',80)
            set_field('rectifier-loss',stage,'dc_output',120)
            set_field('hardware-efficiency-gap',stage,'measured_exposure',0)
            set_field('neighbor-energy-rebound',stage,'recipient_after',100)
            set_field('energy-model-residual',stage,'upper_kwh',80)
            set_field('benefit-double-count-gap',stage,'joint_saving',80)
        set_field('shared-site-allocation','discriminator','directly_measured_independent_load',1)
        set_field('capacity-upgrade-mismatch','discriminator','simultaneous_limit_or_future_need',1)
        report=self.run_case('positive',s)
        states={(t['unit_id'],t['evidence_id']):t['state'] for t in report['traces']}
        for slug,e,want in [('energy-unit-gap','e1','unknown'),('meter-overlap','e1','refuted'),
            ('rectifier-loss','e1','unknown'),('hardware-efficiency-gap','e1','unknown'),
            ('shared-site-allocation','e3','refuted'),('neighbor-energy-rebound','e1','refuted'),
            ('energy-model-residual','e1','unknown'),('benefit-double-count-gap','e1','refuted'),
            ('capacity-upgrade-mismatch','e3','refuted')]:
            if slug in self.R.slugs:self.assertEqual(states['site.en.'+slug,e],want,slug)
class HistoricalSiteEnergyContract:
    def test_original_directionless_site_contracts(self):
        from scripts.build_site_energy_session import load as load_session,snapshot
        from aiku.site_energy_session_calculation import CONTRACTS
        from aiku.core import PackError
        f=output_folder(self.release);read=lambda n:json.loads((f/(n+'.json')).read_text())
        for kind,(first,_,_,_) in CONTRACTS.items():
            if self.release<first:continue
            d,o,req=read('definition-'+kind),read('overlay-'+kind),read('request-'+kind)
            packs,routes,catalog=load_session(kind)
            self.assertTrue(all('direction' not in x['scope'] for x in req['requests']))
            if self.release>first:self.assertEqual(d,json.loads((output_folder(self.release-1)/('definition-'+kind+'.json')).read_text()))
            for name,row in read('expected-'+kind+'-summary').items():
                with self.subTest(kind=kind,scenario=name):
                    s=read('positive-'+kind) if name=='positive' else snapshot(kind,d,compile_plan(o,req,packs,routes),name)
                    self.assertEqual(_digest(s),row['digest'])
                    report=calculate_evidence(d,s,o,req,packs,routes,catalog)
                    self.assertEqual([t['state'] for t in report['traces']],row['states'])
                    self.assertEqual(any(a['all_required_supported'] for a in report['replay']['assessments']),name=='positive')
                    self.assertFalse(report['collection_authorized']);self.assertFalse(report['execution_authorized'])
            s=read('positive-'+kind);s['sources'][0]['scope']['boundary_token']='synthetic-other-boundary'
            with self.assertRaises(PackError):calculate_evidence(d,s,o,req,packs,routes,catalog)
            s=read('positive-'+kind);s['sources'][0]['records'][0]['values']['sample_ids']['value']=[1]*10
            report=calculate_evidence(d,s,o,req,packs,routes,catalog)
            self.assertEqual([t['state'] for t in report['traces']],['unknown']*4)
            bad=deepcopy(req);bad['requests'][0]['scope']['direction']='DL'
            with self.assertRaises(PackError):compile_plan(o,bad,packs,routes)

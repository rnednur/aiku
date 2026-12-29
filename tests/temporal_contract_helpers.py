"""Replay and exact contract tests for each independently pinned Temporal release."""
from copy import deepcopy
import json
from aiku.calculation import calculate_evidence
from aiku.integration import compile_plan,_digest,replay_results
from aiku.core import validate_data
from scripts.build_temporal_calculation import registry,output_folder,load,make_snapshot

class TemporalContract:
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
        self.assertEqual(len(req),320)
        targets={(x['unit_id'],x['evidence_id']):x for d in self.definitions.values() for x in d['targets']}
        expected={k for k in req if k[0].removeprefix('time.int.') in self.R.slugs and k not in {(u,e) for u in ('time.int.silent-service-degradation','time.int.chronic-cohort-degradation','time.int.alarm-flapping','time.int.change-regression','time.int.service-risk-forecast','time.int.priority-uncertainty-gap') for e in ('e2','e3')}}
        self.assertEqual(set(targets),expected);self.assertEqual(set(targets),set(self.R.family['target_map']))
        if self.release>108:
            for suffix in ('','-lte'):
                p=output_folder(self.release-1)/('definition'+suffix+'.json')
                if p.exists():
                    old=json.loads(p.read_text())
                    for x in old['targets']:self.assertEqual(x,targets[x['unit_id'],x['evidence_id']])
        coverage=json.loads((self.folder/'coverage-summary.json').read_text())
        self.assertEqual(coverage['implemented_routes'],3015+4*len(self.R.slugs))
    def test_missing_and_duplicate_identity(self):
        s=deepcopy(self.snapshots['positive'])
        slug=next(x for x in self.R.slugs if ('time.int.'+x,'symptom') in self.R.family['target_map'])
        op=slug.replace('-','_')+'_observation';source=self.R.groups[op][0]
        row=next(r for a in s['sources'] if a['source']['id'].endswith('.'+source) for r in a['records'] if r['phase']=='current')
        row['values'][op+'_sample_id']['value']=[1]*10
        op2=slug.replace('-','_')+'_corroboration';source2=self.R.groups[op2][0]
        row2=next(r for a in s['sources'] if a['source']['id'].endswith('.'+source2) for r in a['records'] if r['phase']=='current')
        row2['values'].pop(op2+'_complete')
        r=self.run_case('positive',s);states={t['evidence_id']:t['state'] for t in r['traces'] if t['unit_id']=='time.int.'+slug}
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
            set_field('ratio-aggregation-gap',stage,'first_eligible',0)
            set_field('missing-telemetry-gap',stage,'missing_rendered_as_zero',0)
            set_field('chronic-latency-degradation',stage,'actual_delay',20)
            set_field('forecast-leakage',stage,'feature_available_s',30)
            set_field('forecast-calibration-gap',stage,'matured_targets',0)
            set_field('early-warning-false-positive',stage,'unresolved_targets',1)
        set_field('counter-reset-gap','discriminator','actual_scope_swap_or_outage',1)
        set_field('change-improvement','discriminator','concurrent_change',1)
        set_field('rollback-validation-gap','observation','restored_config_verified',0)
        report=self.run_case('positive',s)
        states={(t['unit_id'],t['evidence_id']):t['state'] for t in report['traces']}
        for slug,e,want in [('ratio-aggregation-gap','e1','unknown'),('missing-telemetry-gap','e1','refuted'),
            ('chronic-latency-degradation','e1','refuted'),('counter-reset-gap','e3','refuted'),
            ('change-improvement','e3','refuted'),('rollback-validation-gap','e1','unknown'),
            ('forecast-leakage','e1','refuted'),('forecast-calibration-gap','e1','unknown'),
            ('early-warning-false-positive','e1','unknown')]:
            if slug in self.R.slugs:self.assertEqual(states['time.int.'+slug,e],want,slug)
class HistoricalTemporalContract:
    def test_original_temporal_boundary_contracts(self):
        from scripts.build_temporal_session import load as load_session,snapshot
        from aiku.core import PackError
        f=output_folder(self.release);read=lambda n:json.loads((f/(n+'.json')).read_text())
        for kind,first in (('silent',109),('cohort',109),('flapping',110),('change',113),('forecast',114),('priority',115)):
            if self.release<first:continue
            d,o=read('definition-'+kind),read('overlay-'+kind)
            packs,routes,catalog=load_session(kind)
            requests={direction:read('request-'+direction.lower()+'-'+kind) for direction in ('DL','UL')}
            if self.release>first:self.assertEqual(d,json.loads((output_folder(self.release-1)/('definition-'+kind+'.json')).read_text()))
            for name,row in read('expected-'+kind+'-summary').items():
                with self.subTest(kind=kind,scenario=name):
                    req=requests[row['direction']]
                    s=read('positive-'+kind) if name=='positive' else snapshot(kind,d,compile_plan(o,req,packs,routes),name,row['direction'])
                    self.assertEqual(_digest(s),row['digest'])
                    report=calculate_evidence(d,s,o,req,packs,routes,catalog)
                    self.assertEqual([t['state'] for t in report['traces']],row['states'])
                    self.assertFalse(any(a['all_required_supported'] for a in report['replay']['assessments']))
                    self.assertFalse(report['collection_authorized']);self.assertFalse(report['execution_authorized'])
            req=requests['DL'];s=read('positive-'+kind);s['sources'][0]['scope']['cell_token']='synthetic-other-cell'
            with self.assertRaises(PackError):calculate_evidence(d,s,o,req,packs,routes,catalog)
            s=read('positive-'+kind);s['sources'][0]['records'][0]['values']['sample_ids']['value']=[1]*10
            report=calculate_evidence(d,s,o,req,packs,routes,catalog)
            self.assertEqual([t['state'] for t in report['traces']],['unknown','unknown'])

"""Generate independent directional synthetic RF coverage fixture replays."""
from datetime import timedelta
from pathlib import Path
import argparse
import json
import runpy
from aiku.calculation import VERSION,PREFIX,load_pilot_contracts,calculate_evidence
from aiku.calculation_v046 import TARGETS,FIELDS,DEFS,GROUPS,G_FIELDS,CALC_PREFIX,SLUGS,NEW_SLUGS
from aiku.integration import _digest,_key,compile_plan
from aiku.core import _stamp,PackError
ROOT=Path(__file__).resolve().parents[1];EX=ROOT/'examples';OUT=EX/'evidence-calculation-v046'
CTX={'vendor':'synthetic-fixture','product':'synthetic-fixture','software':'1.0.0','technology':'NR'}
SCOPE={'anchor_token':'synthetic-cell-a','cohort_token':'synthetic-matched-rf-cohort','area_token':'synthetic-area-a',
       'frequency_scope_token':'synthetic-band-a','measurement_context_token':'synthetic-rf-context-a',
       'window_start':'2026-12-23T11:45:00Z','window_end':'2026-12-23T12:00:00Z',
       'baseline_token':'synthetic-approved-rf-reference-a',
       'baseline_start':'2026-12-22T11:45:00Z','baseline_end':'2026-12-22T12:00:00Z'}
PREVIOUS=runpy.run_path(str(ROOT/'scripts/build_rf_calculation_v045.py'))
CRITERIA={**PREVIOUS['CRITERIA'],'identity_shift_fraction':.2,'beam_margin_db':5,'beam_persist_ms':40,
          'motion_delta_mps':.5,'switch_rate_delta':.5,'csi_age_delta_ms':20}
FIELD_DEFS={c:{**PREVIOUS['FIELD_DEFS'].get(c,{}),**DEFS.get(c,{})} for c in FIELDS}
SEMANTICS=dict(PREVIOUS['SEMANTICS'])
for op,codes in GROUPS.items():
    SEMANTICS.update({op+'_context':'Exact independently qualified observation population and measurement criteria for '+op+'.',
     op+'_lineage':'Unique aligned per-bin independently reconciled observation identity for '+op+'.',
     op+'_complete':'Complete independently reconciled qualified actual observation of '+op+'.'})
SCENARIOS=(*NEW_SLUGS,'azimuth-mismatch','cochannel-interference','crosslink-interference','normal','normal-ul','incomplete','missing-csi')
UL_SCENARIOS=('srs-beam-quality','uplink-coverage','ul-interference','crosslink-interference','synchronization-mismatch','receiver-branch','normal-ul')
KEEP=('beam-selection','csi-aging','srs-beam-quality','normal','normal-ul')
VERSION_DEF='0.19.0'
def build():
    packs,routes,catalog=load_pilot_contracts(ROOT/'knowledge/packs/nr-rf-coverage',EX/'evidence-bindings/nr-rf-coverage-v023-catalog.yaml',EX/'capabilities/telecom-v0.9.yaml')
    pack=next(iter(packs.values()));sources={_key(s):s for s in catalog['sources']};caps={c['id']:c for c in catalog['capabilities']}
    required=sorted({_key(s) for uid,eid in TARGETS for s in routes[uid][eid]['source_contracts']})
    document={'id':'synthetic.calc.v046.normalization','version':VERSION_DEF,'title':'Invented normalized rf calculation fixture definition','access':'synthetic_fixture'}
    overlay={'schema_version':'0.1','mode':'synthetic','overlay_id':'synthetic.rf.calculation.overlay.v046','version':VERSION_DEF,
       'context':CTX,'documents':[document],'source_mappings':[],'evidence_mappings':[]}
    definition={'schema_version':'0.1','mode':'synthetic','definition_id':'synthetic.rf.calculation.definition.v046',
       'version':VERSION_DEF,'catalog':{'id':catalog['catalog_id'],'version':catalog['version']},
       'criteria':{'id':'synthetic.rf.illustrative.criteria.v046','version':VERSION_DEF,'values':CRITERIA},'sources':[],'targets':[]}
    for k in required:
        pin={'id':k[0],'version':k[1]};code=k[0].removeprefix(PREFIX)
        definition['sources'].append({'source':pin,'contract_digest':_digest(sources[k])})
        overlay['source_mappings'].append({'source':pin,'document':{'id':document['id'],'version':VERSION_DEF},
          'locator':'invented rf normalization fields, '+code,'native_fields':[
          {'id':'synthetic.calc.'+code+'.'+field,'kind':'record' if spec[1] in ('ms_samples','integer_vector','bounded_numeric_vector','binary_vector','rsrp','fraction_samples','direction_vector') else 'aggregate',
           'unit':spec[0],'semantics':FIELD_DEFS.get(code,{}).get(field,('', '',SEMANTICS.get(field)))[2]} for field,spec in FIELDS[code].items()],
          'normalization_notes':'Fabricated independently prequalified rf observations; not native vendor fields, queries or operator criteria.'})
    for (uid,eid),calc in TARGETS.items():
        unit=pack.units[uid];predicate=next(e for e in unit['evidence'] if e['id']==eid);route=routes[uid][eid]
        pin={'id':CALC_PREFIX+calc,'version':VERSION}
        definition['targets'].append({'unit_id':uid,'unit_revision':unit['revision'],'evidence_id':eid,'route_digest':_digest(route),'predicate_digest':_digest(predicate),
          'capability_digest':_digest(caps[route['capability_id']]),'calculator':pin})
        overlay['evidence_mappings'].append({'unit_id':uid,'unit_revision':unit['revision'],'evidence_id':eid,'route':route,'harness_recipe':pin})
    definition['overlay_digest']=_digest(overlay);outputs={'definition.json':definition,'overlay.json':overlay};requests={};plans={}
    for direction in ('DL','UL'):
        scope={**SCOPE,'direction':direction};request={'schema_version':'0.1','mode':'synthetic','observation_id':'synthetic-rf-calculation-v046-'+direction.lower(),
            'as_of':'2026-12-23T12:05:00Z','overlay':{'id':overlay['overlay_id'],'version':VERSION_DEF},'context':CTX,'requests':[]}
        for uid,eid in TARGETS:
            request['requests'].append({'request_id':'synthetic-'+uid+'-'+eid,'unit_id':uid,'unit_revision':pack.units[uid]['revision'],'evidence_id':eid,'scope':scope})
        requests[direction]=request;plans[direction]=compile_plan(overlay,request,packs,routes);outputs['request-'+direction.lower()+'.json']=request
    summary={};manifest={}
    for scenario in SCENARIOS:
        direction='UL' if scenario in UL_SCENARIOS else 'DL';snapshot=make_snapshot(scenario,plans[direction],definition,direction)
        report=calculate_evidence(definition,snapshot,overlay,requests[direction],packs,routes,catalog)
        manifest[scenario]={'digest':_digest(snapshot),'snapshot_id':snapshot['snapshot_id'],'direction':direction,'stored':scenario in KEEP}
        if scenario in KEEP:outputs[scenario+'.json']=snapshot
        summary[scenario]={'direction':direction,'predicate_states':{t['unit_id']+'/'+t['evidence_id']:t['state'] for t in report['traces']},
            'fully_supported':sorted(a['unit_id'] for a in report['replay']['assessments'] if a['all_required_supported']),
            'result_counts':{s:sum(t['state']==s for t in report['traces']) for s in ('supported','refuted','unknown')}}
    for scenario,row in summary.items():
        intended=['nr.rf.'+scenario] if scenario in SLUGS else []
        if row['fully_supported']!=intended:
            raise PackError('Isolated synthetic scenario did not reconcile: '+scenario)
    outputs['expected-summary.json']=summary;outputs['scenario-manifest.json']=manifest;return outputs
def make_snapshot(scenario,plan,definition,direction):
    scope={**SCOPE,'direction':direction};snapshot={'schema_version':'0.1','mode':'synthetic','snapshot_id':'synthetic-v046-'+scenario,
        'plan_digest':plan['plan_digest'],'definition_digest':_digest(definition),'context':CTX,'sources':[]}
    populated={(phase,i):records(scenario,phase,i) for phase in ('current','baseline') for i in range(3)}
    for source in definition['sources']:
        code=source['source']['id'].removeprefix(PREFIX)
        if scenario=='incomplete' and code in ('rf','survey','measurement','model','availability','service','asset','topo','interf','sync','sched'):continue
        entry={**source,'scope':scope,'observed_at':'2026-12-23T12:01:00Z','trace_token':'synthetic-v046-'+scenario+'-'+code+'-trace','records':[]}
        for phase,start in [('current',scope['window_start']),('baseline',scope['baseline_start'])]:
            for i in range(3):
                when=_stamp(start)+timedelta(seconds=300*i);end=when+timedelta(seconds=300)
                values=populated[phase,i][code];assert values.keys()==FIELDS[code].keys(),(code,values.keys()^FIELDS[code].keys())
                # Only the common anomaly gate and context consume baseline
                # records. Unused baseline values must not imply observation.
                if scenario=='missing-csi' and phase=='current':
                    values={k:v for k,v in values.items() if not(k.startswith('csi_aging_') and k.endswith('_measure_observed'))}
                if phase=='baseline':values={k:v for k,v in values.items() if code=='ctx' or k.startswith('anomaly_')}

                entry['records'].append({'phase':phase,'start':when.isoformat().replace('+00:00','Z'),'end':end.isoformat().replace('+00:00','Z'),
                    'quality':'qualified','values':{f:{'unit':FIELDS[code][f][0],'value':v} for f,v in values.items()}})
        snapshot['sources'].append(entry)
    return snapshot

def records(scenario,phase,i):
    ul=scenario in UL_SCENARIOS
    previous_case=scenario if scenario in PREVIOUS['SLUGS'] else 'normal-ul' if ul else 'normal'
    r=PREVIOUS['records'](previous_case,phase,i)
    for c in FIELDS:r.setdefault(c,{})
    if phase=='current' and scenario in (*NEW_SLUGS,'missing-csi'):
        for c in ('rf','service','measurement'):
            r[c]['anomaly_bad']=[1]*8+[0]*2
    token=lambda suffix:'synthetic-v046-'+suffix
    defaults=dict(qualified=1,matched=1,confounder=0,bad=0,ambiguity=0,observable_a=1,observable_b=1,
        pci_a=10,pci_b=11,frequency_a=3500000,frequency_b=3500000,applicable_a=1,applicable_b=1,
        intended_target=1,resolved_target=1,qualified_radio=1,match_count=1,lookup_count=2,insufficient_key=0,
        total=10,raw_a=5,raw_b=5,raw_unresolved=0,resolved_a=5,resolved_b=5,unresolved=0,quality_count=10,
        stable_key=1,unresolved_excluded=1,ssb_quality=12,ssb_floor=8,data_quality=12,data_floor=8,delivered_rate=50,rate_floor=30,
        different_context=0,active=1,allocation_reference=10,allocation_observed=10,undesired_reference=-100,undesired_observed=-100,
        configured=2,assessed=2,usable=2,alternate_assessed=1,alternate_usable=1,intended=1,opportunity=1,
        serving_quality=12,candidate_quality=11,serving_floor=8,serving_persist_ms=10,candidate_available_ms=100,impaired=0,
        serving_bad=0,candidate_good=1,serving_rate=50,candidate_rate=50,switch_count_reference=1,switch_count_observed=1,
        exposure_reference=1000,exposure_observed=1000,speed_reference=1,speed_observed=1,variation_reference=2,variation_observed=2,
        path_power=-85,obstruction=0,desired_reference=-85,desired_observed=-85,monitored=2,detected=0,triggered=0,applicable=1,
        link_quality=12,link_floor=8,recovery=0,attempts=0,completed=0,failed=0,pending=0,
        deadline_ms=50,candidate_usable=1,clock_uncertainty=1,measure_reference=10,report_reference=20,use_reference=30,
        measure_observed=10,report_observed=20,use_observed=30,error_reference=1,error_observed=1,expected=3,observed=3,
        verified_missing=0,degraded=0,srs_quality=12,srs_floor=8,pusch_quality=12,pusch_floor=8,tx_power=12,tx_limit=23,phr=8)
    changes={
        'pci-collision':dict(pci_b=10,bad=1,ambiguity=1),
        'pci-confusion':dict(pci_b=10,resolved_target=0,bad=1),
        'pci-alias':dict(match_count=2,insufficient_key=1,raw_a=9,raw_b=1,resolved_a=4,resolved_b=3,unresolved=3,quality_count=7),
        'data-beam-mismatch':dict(data_quality=3,delivered_rate=10,different_context=1),
        'beam-selection':dict(serving_quality=3,candidate_quality=15,serving_rate=10,serving_persist_ms=80,impaired=1,serving_bad=1),
        'beam-switch-instability':dict(switch_count_observed=4,transition_start=100,transition_end=200,control_gap_start=120,control_gap_end=180,data_gap_start=120,data_gap_end=180),
        'sudden-blockage':dict(obstruction=1,desired_observed=-101),
        'beam-failure':dict(detected=1,triggered=1,link_quality=3,failure_start=100,failure_end=200,control_gap_start=120,control_gap_end=180,data_gap_start=120,data_gap_end=180,service_gap_start=120,service_gap_end=180),
        'recovery-no-candidate':dict(usable=0,recovery=1),
        'recovery-attempt-failure':dict(attempts=1,failed=1,attempt_start=100,attempt_end=200),
        'csi-aging':dict(use_observed=80,error_observed=8),
        'srs-beam-quality':dict(observed=2,verified_missing=1,degraded=1,srs_quality=3)}
    for op,codes in GROUPS.items():
        if op in PREVIOUS['GROUPS']:continue
        slug=op.rsplit('_',1)[0].replace('_','-');on=phase=='current' and scenario==slug
        n=16 if slug=='sudden-blockage' else 10
        for c in codes:
            r[c].update({op+'_context':token(op+'-scope'),op+'_lineage':token(op+'-'+phase+'-'+str(i)),op+'_complete':True})
            for field in G_FIELDS[op][c]:
                name=field.removeprefix(op+'_');kind=FIELDS[c][field][1]
                if kind=='token':
                    value=token(slug+'-'+name)
                else:
                    if name in ('distance','sample_time'):value=list(range(0,10*n,10))
                    elif name=='eligible':value=[1 if kind=='binary_vector' else 2]*n
                    elif name.endswith(('_start','_end')):value=[0]*n
                    else:value=[defaults[name]]*n
                    if on:
                        affected=12 if n==16 else 8
                        if name in changes.get(slug,{}):value=[changes[slug][name]]*affected+value[affected:]
                        if slug=='beam-coverage-hole' and name in ('usable','alternate_usable'):
                            value=[value[0]]+[0]*8+[value[-1]]
                        if slug=='sudden-blockage' and name=='path_power':value=[-85,-85,-100,-100]+[-85]*12
                r[c][field]=value
    return r

def expand(scenario,path):
    read=lambda n:json.loads((OUT/(n+'.json')).read_text())
    definition=read('definition');overlay=read('overlay');manifest=read('scenario-manifest')[scenario]
    request=read('request-'+manifest['direction'].lower())
    packs,routes,_=load_pilot_contracts(ROOT/'knowledge/packs/nr-rf-coverage',EX/'evidence-bindings/nr-rf-coverage-v023-catalog.yaml',EX/'capabilities/telecom-v0.9.yaml')
    snap=make_snapshot(scenario,compile_plan(overlay,request,packs,routes),definition,manifest['direction'])
    if _digest(snap)!=manifest['digest']:raise PackError('Expanded scenario does not match committed digest: '+scenario)
    path.write_text(json.dumps(snap,separators=(',',':'),allow_nan=False)+'\n')

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--check',action='store_true');ap.add_argument('--expand',choices=SCENARIOS);ap.add_argument('--output',type=Path);args=ap.parse_args()
    if args.expand:
        if args.check or not args.output:ap.error('--expand requires --output and cannot use --check')
        expand(args.expand,args.output);return
    if args.output:ap.error('--output requires --expand')
    outputs=build()
    for name,data in outputs.items():
        path=OUT/name;rendered=(json.dumps(data,separators=(',',':'),allow_nan=False) if 'snapshot_id' in data else json.dumps(data,indent=2,allow_nan=False))+'\n'
        if args.check:
            if path.read_text()!=rendered:raise PackError('Stale synthetic rf fixture: '+name)
        else:path.write_text(rendered)
    print('Synthetic RF PCI/beam fixtures reproducible:',len(outputs),'; scenarios:',len(SCENARIOS))
if __name__=='__main__':main()

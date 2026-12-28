"""Generate independent directional synthetic RF coverage fixture replays."""
from datetime import timedelta
from pathlib import Path
import argparse
import json
import runpy
from aiku.calculation import VERSION,PREFIX,load_pilot_contracts,calculate_evidence
from aiku.calculation_v047 import TARGETS,FIELDS,DEFS,GROUPS,G_FIELDS,CALC_PREFIX,SLUGS,NEW_SLUGS
from aiku.integration import _digest,_key,compile_plan
from aiku.core import _stamp,PackError
ROOT=Path(__file__).resolve().parents[1];EX=ROOT/'examples';OUT=EX/'evidence-calculation-v047'
CTX={'vendor':'synthetic-fixture','product':'synthetic-fixture','software':'1.0.0','technology':'NR'}
SCOPE={'anchor_token':'synthetic-cell-a','cohort_token':'synthetic-matched-rf-cohort','area_token':'synthetic-area-a',
       'frequency_scope_token':'synthetic-band-a','measurement_context_token':'synthetic-rf-context-a',
       'window_start':'2026-12-23T11:45:00Z','window_end':'2026-12-23T12:00:00Z',
       'baseline_token':'synthetic-approved-rf-reference-a',
       'baseline_start':'2026-12-22T11:45:00Z','baseline_end':'2026-12-22T12:00:00Z'}
PREVIOUS=runpy.run_path(str(ROOT/'scripts/build_rf_calculation_v046.py'))
CRITERIA={**PREVIOUS['CRITERIA'],'classification_shift_fraction':.2,'composition_shift_fraction':.2,
          'within_stratum_tolerance':.05,'min_stratum_count':3,'location_displacement_m':10,
          'location_feature_fraction':.5,'location_agreement_m':3,'min_resolved_fraction':.7,
          'residual_margin_db':3,'model_time_tolerance_ms':10,'activity_tolerance_fraction':.1,'holdout_improvement_db':5}
FIELD_DEFS={c:{**PREVIOUS['FIELD_DEFS'].get(c,{}),**DEFS.get(c,{})} for c in FIELDS}
SEMANTICS=dict(PREVIOUS['SEMANTICS'])
for op,codes in GROUPS.items():
    SEMANTICS.update({op+'_context':'Exact independently qualified observation population and measurement criteria for '+op+'.',
     op+'_lineage':'Unique aligned per-bin independently reconciled observation identity for '+op+'.',
     op+'_complete':'Complete independently reconciled qualified actual observation of '+op+'.'})
SCENARIOS=(*NEW_SLUGS,'csi-aging','srs-beam-quality','normal','normal-ul','incomplete','missing-csi',
           'missing-model-beam','sparse-cohort','opposing-residual')
UL_SCENARIOS=PREVIOUS['UL_SCENARIOS']
KEEP=('cohort-selection','prediction-quality-residual','model-miscalibration')
VERSION_DEF='0.20.0'
def build():
    packs,routes,catalog=load_pilot_contracts(ROOT/'knowledge/packs/nr-rf-coverage',EX/'evidence-bindings/nr-rf-coverage-v023-catalog.yaml',EX/'capabilities/telecom-v0.9.yaml')
    pack=next(iter(packs.values()));sources={_key(s):s for s in catalog['sources']};caps={c['id']:c for c in catalog['capabilities']}
    required=sorted({_key(s) for uid,eid in TARGETS for s in routes[uid][eid]['source_contracts']})
    document={'id':'synthetic.calc.v047.normalization','version':VERSION_DEF,'title':'Invented normalized rf calculation fixture definition','access':'synthetic_fixture'}
    overlay={'schema_version':'0.1','mode':'synthetic','overlay_id':'synthetic.rf.calculation.overlay.v047','version':VERSION_DEF,
       'context':CTX,'documents':[document],'source_mappings':[],'evidence_mappings':[]}
    definition={'schema_version':'0.1','mode':'synthetic','definition_id':'synthetic.rf.calculation.definition.v047',
       'version':VERSION_DEF,'catalog':{'id':catalog['catalog_id'],'version':catalog['version']},
       'criteria':{'id':'synthetic.rf.illustrative.criteria.v047','version':VERSION_DEF,'values':CRITERIA},'sources':[],'targets':[]}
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
        scope={**SCOPE,'direction':direction};request={'schema_version':'0.1','mode':'synthetic','observation_id':'synthetic-rf-calculation-v047-'+direction.lower(),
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
    scope={**SCOPE,'direction':direction};snapshot={'schema_version':'0.1','mode':'synthetic','snapshot_id':'synthetic-v047-'+scenario,
        'plan_digest':plan['plan_digest'],'definition_digest':_digest(definition),'context':CTX,'sources':[]}
    populated={(phase,i):records(scenario,phase,i) for phase in ('current','baseline') for i in range(3)}
    for source in definition['sources']:
        code=source['source']['id'].removeprefix(PREFIX)
        if scenario=='incomplete' and code in ('rf','survey','measurement','model','availability','service','asset','topo','interf','sync','sched'):continue
        entry={**source,'scope':scope,'observed_at':'2026-12-23T12:01:00Z','trace_token':'synthetic-v047-'+scenario+'-'+code+'-trace','records':[]}
        for phase,start in [('current',scope['window_start']),('baseline',scope['baseline_start'])]:
            for i in range(3):
                when=_stamp(start)+timedelta(seconds=300*i);end=when+timedelta(seconds=300)
                values=populated[phase,i][code];assert values.keys()==FIELDS[code].keys(),(code,values.keys()^FIELDS[code].keys())
                # Only the common anomaly gate and context consume baseline
                # records. Unused baseline values must not imply observation.
                if scenario=='missing-csi' and phase=='current':
                    values={k:v for k,v in values.items() if not(k.startswith('csi_aging_') and k.endswith('_measure_observed'))}
                if scenario=='missing-model-beam' and phase=='current' and code=='beam':
                    values={k:v for k,v in values.items() if k!='prediction_quality_residual_discriminator_actual_beam'}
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
    if phase=='current' and scenario in (*NEW_SLUGS,'missing-csi','missing-model-beam','sparse-cohort','opposing-residual'):
        for c in ('rf','service','measurement'):r[c]['anomaly_bad']=[1]*8+[0]*2
    token=lambda suffix:'synthetic-v047-'+suffix
    defaults=dict(qualified=1,eligible=10,original_bad=2,corrected_bad=2,resolved=10,quality=12,quality_floor=8,
        delivered_rate=50,rate_floor=30,assessed=9,representative=8,required=8,classified_weak=0,
        uncertainty_encoded=1,uncertainty_verified=1,censoring_documented=1,separate=1,service_observed=8,no_service_observed=1,unobserved=1,
        count_a_reference=80,count_b_reference=20,total_reference=100,count_a_observed=80,count_b_observed=20,total_observed=100,
        bad_a_reference=8,bad_b_reference=14,bad_a_observed=8,bad_b_observed=14,
        reported_x=100,reported_y=100,verified_x=100,verified_y=100,uncertainty=2,feature_size=40,
        total=10,original_in=5,original_out=5,original_unresolved=0,corrected_in=5,corrected_out=5,corrected_unresolved=0,
        power_reference=-85,power_observed=-85,quality_reference=12,quality_observed=12,
        eligible_reference=10,eligible_observed=10,bad_reference=2,bad_observed=2,
        state_change=0,config_change=0,environment_change=0,same_semantics=1,
        measured=-85,predicted=-85,clock_uncertainty=1,inputs_match=1,measurement_offset_ms=20,model_offset_ms=20,
        activity_observed=.4,activity_reference=.4,wanted_reference=-85,wanted_observed=-85,undesired_reference=-100,undesired_observed=-100,
        model_height=20,verified_height=20,authorized=1,disjoint=1,holdout_measured=-85,prior_prediction=-85,revised_prediction=-85,holdout_uncertainty=2,
        network_power_reference=-90,network_power_observed=-90)
    changes={
        'measurement-scope':dict(original_bad=8,corrected_bad=2),
        'sampling-gap':dict(assessed=4,representative=3,classified_weak=1,uncertainty_encoded=0,service_observed=3,no_service_observed=1,unobserved=6),
        'cohort-selection':dict(count_a_observed=20,count_b_observed=80,bad_a_observed=2,bad_b_observed=56),
        'location-error':dict(verified_x=130,uncertainty=25,original_in=8,original_out=2,corrected_in=3,corrected_out=6,corrected_unresolved=1),
        'spatial-deterioration':dict(power_observed=-98,quality_observed=4,bad_observed=7,config_change=1),
        'prediction-power-residual':dict(measured=-95),
        'prediction-quality-residual':dict(measured=5),
        'model-miscalibration':dict(measured=-95,verified_height=30,holdout_measured=-97,prior_prediction=-85,revised_prediction=-96)}
    aliases={'missing-model-beam':'prediction-quality-residual','sparse-cohort':'cohort-selection','opposing-residual':'prediction-power-residual'}
    for op,codes in GROUPS.items():
        if op in PREVIOUS['GROUPS']:continue
        slug=op.rsplit('_',1)[0].replace('_','-')
        on=phase=='current' and aliases.get(scenario,scenario)==slug
        n=10
        for c in codes:
            r[c].update({op+'_context':token(op+'-scope'),op+'_lineage':token(op+'-'+phase+'-'+str(i)),op+'_complete':True})
            for field in G_FIELDS[op][c]:
                name=field.removeprefix(op+'_');kind=FIELDS[c][field][1]
                if kind=='token':
                    value=token(slug+'-'+name)
                    if slug=='measurement-scope' and name in ('signal_observed','unit_observed','aggregation_observed','direction_observed'):
                        if not(on and name=='signal_observed'):value=token(slug+'-'+name.replace('_observed','_reference'))
                    if name in ('model_beam','model_signal'):value=token(slug+'-'+name.replace('model_','actual_'))
                else:
                    value=[defaults[name]]*n
                    if slug=='prediction-quality-residual' and name in ('predicted','measured'):value=[12]*n
                    if on:
                        if name in changes.get(slug,{}):value=[changes[slug][name]]*8+value[8:]
                        if scenario=='sparse-cohort' and name in ('count_a_observed','count_b_observed','bad_a_observed','bad_b_observed'):
                            value=[{'count_a_observed':1,'count_b_observed':99,'bad_a_observed':0,'bad_b_observed':69}[name]]*n
                        if scenario=='opposing-residual' and name=='measured' and i==1:value=[-75]*8+[-85]*2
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
    print('Synthetic complete RF fixtures reproducible:',len(outputs),'; scenarios:',len(SCENARIOS))
if __name__=='__main__':main()

"""Generate independent directional synthetic capacity fixture replays."""
from datetime import timedelta
from pathlib import Path
import argparse
import json
import runpy
from aiku.calculation import VERSION,PREFIX,load_pilot_contracts,calculate_evidence
from aiku.calculation_v042 import TARGETS,FIELDS,DEFS,GROUPS,G_FIELDS,CALC_PREFIX,SLUGS,NEW_SLUGS
from aiku.integration import _digest,_key,compile_plan
from aiku.core import _stamp,PackError
ROOT=Path(__file__).resolve().parents[1];EX=ROOT/'examples';OUT=EX/'evidence-calculation-v042'
CTX={'vendor':'synthetic-fixture','product':'synthetic-fixture','software':'1.0.0','technology':'NR'}
SCOPE={'anchor_token':'synthetic-cell-a','cohort_token':'synthetic-matched-capacity-cohort','area_token':'synthetic-area-a',
       'frequency_scope_token':'synthetic-band-a','measurement_context_token':'synthetic-capacity-context-a',
       'window_start':'2026-12-23T11:45:00Z','window_end':'2026-12-23T12:00:00Z',
       'baseline_token':'synthetic-approved-capacity-reference-a',
       'baseline_start':'2026-12-22T11:45:00Z','baseline_end':'2026-12-22T12:00:00Z'}
PREVIOUS=runpy.run_path(str(ROOT/'scripts/build_capacity_calculation_v041.py'))
CRITERIA=PREVIOUS['CRITERIA']
FIELD_DEFS={c:{**PREVIOUS['FIELD_DEFS'].get(c,{}),**DEFS.get(c,{})} for c in FIELDS}
SEMANTICS=dict(PREVIOUS['SEMANTICS'])
for op,codes in GROUPS.items():
    SEMANTICS.update({op+'_context':'Exact independently qualified observation population and measurement criteria for '+op+'.',
     op+'_lineage':'Unique aligned per-bin independently reconciled observation identity for '+op+'.',
     op+'_complete':'Complete independently reconciled qualified actual observation of '+op+'.'})
SCENARIOS=(*NEW_SLUGS,'qos-contention','transport-feed','normal','normal-ul','incomplete')
VERSION_DEF='0.15.0'
def build():
    packs,routes,catalog=load_pilot_contracts(ROOT/'knowledge/packs/nr-capacity',EX/'evidence-bindings/nr-capacity-v024-catalog.yaml',EX/'capabilities/telecom-v0.10.yaml')
    pack=next(iter(packs.values()));sources={_key(s):s for s in catalog['sources']};caps={c['id']:c for c in catalog['capabilities']}
    required=sorted({_key(s) for uid,eid in TARGETS for s in routes[uid][eid]['source_contracts']})
    document={'id':'synthetic.calc.v042.normalization','version':VERSION_DEF,'title':'Invented normalized capacity calculation fixture definition','access':'synthetic_fixture'}
    overlay={'schema_version':'0.1','mode':'synthetic','overlay_id':'synthetic.capacity.calculation.overlay.v042','version':VERSION_DEF,
       'context':CTX,'documents':[document],'source_mappings':[],'evidence_mappings':[]}
    definition={'schema_version':'0.1','mode':'synthetic','definition_id':'synthetic.capacity.calculation.definition.v042',
       'version':VERSION_DEF,'catalog':{'id':catalog['catalog_id'],'version':catalog['version']},
       'criteria':{'id':'synthetic.capacity.illustrative.criteria.v042','version':VERSION_DEF,'values':CRITERIA},'sources':[],'targets':[]}
    for k in required:
        pin={'id':k[0],'version':k[1]};code=k[0].removeprefix(PREFIX)
        definition['sources'].append({'source':pin,'contract_digest':_digest(sources[k])})
        overlay['source_mappings'].append({'source':pin,'document':{'id':document['id'],'version':VERSION_DEF},
          'locator':'invented capacity normalization fields, '+code,'native_fields':[
          {'id':'synthetic.calc.'+code+'.'+field,'kind':'record' if spec[1] in ('ms_samples','integer_vector','bounded_numeric_vector','binary_vector') else 'aggregate',
           'unit':spec[0],'semantics':FIELD_DEFS.get(code,{}).get(field,('', '',SEMANTICS.get(field)))[2]} for field,spec in FIELDS[code].items()],
          'normalization_notes':'Fabricated independently prequalified capacity observations; not native vendor fields, queries or operator criteria.'})
    for (uid,eid),calc in TARGETS.items():
        unit=pack.units[uid];predicate=next(e for e in unit['evidence'] if e['id']==eid);route=routes[uid][eid]
        pin={'id':CALC_PREFIX+calc,'version':VERSION}
        definition['targets'].append({'unit_id':uid,'unit_revision':unit['revision'],'evidence_id':eid,'route_digest':_digest(route),'predicate_digest':_digest(predicate),
          'capability_digest':_digest(caps[route['capability_id']]),'calculator':pin})
        overlay['evidence_mappings'].append({'unit_id':uid,'unit_revision':unit['revision'],'evidence_id':eid,'route':route,'harness_recipe':pin})
    definition['overlay_digest']=_digest(overlay);outputs={'definition.json':definition,'overlay.json':overlay};requests={};plans={}
    for direction in ('DL','UL'):
        scope={**SCOPE,'direction':direction};request={'schema_version':'0.1','mode':'synthetic','observation_id':'synthetic-capacity-calculation-v042-'+direction.lower(),
            'as_of':'2026-12-23T12:05:00Z','overlay':{'id':overlay['overlay_id'],'version':VERSION_DEF},'context':CTX,'requests':[]}
        for uid,eid in TARGETS:
            request['requests'].append({'request_id':'synthetic-'+uid+'-'+eid,'unit_id':uid,'unit_revision':pack.units[uid]['revision'],'evidence_id':eid,'scope':scope})
        requests[direction]=request;plans[direction]=compile_plan(overlay,request,packs,routes);outputs['request-'+direction.lower()+'.json']=request
    summary={}
    for scenario in SCENARIOS:
        direction='UL' if scenario in ('transport-feed','efficiency-residual','direction-mismatch','denominator-change','normal-ul') else 'DL';snapshot=make_snapshot(scenario,plans[direction],definition,direction)
        report=calculate_evidence(definition,snapshot,overlay,requests[direction],packs,routes,catalog)
        outputs[scenario+'.json']=snapshot
        summary[scenario]={'direction':direction,'predicate_states':{t['unit_id']+'/'+t['evidence_id']:t['state'] for t in report['traces']},
            'fully_supported':sorted(a['unit_id'] for a in report['replay']['assessments'] if a['all_required_supported']),
            'result_counts':{s:sum(t['state']==s for t in report['traces']) for s in ('supported','refuted','unknown')}}
    outputs['expected-summary.json']=summary;return outputs
def make_snapshot(scenario,plan,definition,direction):
    scope={**SCOPE,'direction':direction};snapshot={'schema_version':'0.1','mode':'synthetic','snapshot_id':'synthetic-v042-'+scenario,
        'plan_digest':plan['plan_digest'],'definition_digest':_digest(definition),'context':CTX,'sources':[]}
    populated={(phase,i):records(scenario,phase,i) for phase in ('current','baseline') for i in range(3)}
    for source in definition['sources']:
        code=source['source']['id'].removeprefix(PREFIX)
        if scenario=='incomplete' and code in ('budget','demand','sched','rate','measurement','model','availability','service'):continue
        entry={**source,'scope':scope,'observed_at':'2026-12-23T12:01:00Z','trace_token':'synthetic-v042-'+scenario+'-'+code+'-trace','records':[]}
        for phase,start in [('current',scope['window_start']),('baseline',scope['baseline_start'])]:
            for i in range(3):
                when=_stamp(start)+timedelta(seconds=300*i);end=when+timedelta(seconds=300)
                values=populated[phase,i][code];assert values.keys()==FIELDS[code].keys(),(code,values.keys()^FIELDS[code].keys())
                entry['records'].append({'phase':phase,'start':when.isoformat().replace('+00:00','Z'),'end':end.isoformat().replace('+00:00','Z'),
                    'quality':'qualified','values':{f:{'unit':FIELDS[code][f][0],'value':v} for f,v in values.items()}})
        snapshot['sources'].append(entry)
    return snapshot

def records(scenario,phase,i):
    active=lambda s:phase=='current' and scenario==s
    impaired=phase=='current' and scenario in NEW_SLUGS
    primary_dl=scenario not in ('transport-feed','efficiency-residual','direction-mismatch','denominator-change','normal-ul')
    r=PREVIOUS['records'](scenario if scenario in PREVIOUS['SLUGS'] else 'normal',phase,i)
    if impaired:r['service'].update(resource_efficiency_anomaly_bad=8,resource_efficiency_anomaly_other=2)
    for c in FIELDS:r.setdefault(c,{})
    token=lambda v:'synthetic-v042-'+v
    for op,codes in GROUPS.items():
        for c in codes:r[c].update({op+'_context':token(op+'-scope'),op+'_lineage':token(op+'-'+phase+'-'+str(i)),op+'_complete':True})
    def put(op,c,**v):
        assert {op+'_'+k for k in v}==set(G_FIELDS[op][c]),(op,c,v)
        r[c].update({op+'_'+k:x for k,x in v.items()})
    def part(op,c,bad=0,total=10,**extra):put(op,c,total=total,bad=bad,other=total-bad,unresolved=0,**extra)
    def res(available=1000,allocated=500):return dict(available=available,allocated=allocated)
    def demand(offered=10000,backlogged=150):return dict(offered=offered,eligible=300,backlogged=backlogged)
    on=active('cohort-mix');a=[800,200] if on else [200,800];d=[a[0]*2,a[1]*8];v=dict(id=token('ordered-device-rf-strata'),exposure=a);p=dict(**v,delivered=d)
    for kind in ('observation','corroboration','discriminator'):
        op='cohort_mix_'+kind;put(op,'budget',**res(1200,1000));put(op,'rate',**p)
        for c in ('cap','rf'):
            if c in GROUPS[op]:put(op,c,**v)
        if 'measurement' in GROUPS[op]:part(op,'measurement',**p)
    on=active('direction-mismatch');v=dict(id=token('paired-direction-set'),primary_dl=primary_dl,available=[1000,1000],allocated=[950,400] if on else [500,500]);d=dict(id=v['id'],primary_dl=primary_dl,offered=[10000,10000],eligible=[300,300],backlogged=[270,15] if on else [150,150])
    op='direction_mismatch_observation';put(op,'budget',**v);put(op,'demand',**d)
    op='direction_mismatch_corroboration';put(op,'conf',**v);put(op,'demand',**d);put(op,'service',**v,delivered=[4000,10000] if on else [9000,9000])
    op='direction_mismatch_discriminator';put(op,'budget',**v);put(op,'conf',**v,transferable=400 if on else 300);part(op,'interf');part(op,'sync')
    on=active('efficiency-residual');name=token('approved-efficiency-artifact');z=dict(**res(1200,1000),delivered=4500 if on else 9000)
    v=dict(**z,reference_id=name,reference_efficiency=72)
    op='efficiency_residual_observation';put(op,'budget',**v);put(op,'rate',**z);put(op,'model',id=name,expected=72)
    op='efficiency_residual_corroboration';put(op,'budget',**v);p=dict(id=token('matched-efficiency-strata'),exposure=[500,500])
    put(op,'cap',**p);put(op,'hproc',**res(1200,1000),first=[450,450],repeat=[50,50],unresolved_resource=0)
    put(op,'sched',**p,delivered=[2250,2250] if on else [4500,4500],first=[450,450],repeat=[50,50],rank=[2,4],mcs=[10,20],table=token('applicable-mcs-table'),reference=[80,80],reference_id=name)
    op='efficiency_residual_discriminator';part(op,'measurement');part(op,'model',id=name,expected=72)
    on=active('spillover');name=token('matched-directed-target');v=dict(id=name,**demand(16000 if on else 10000,270 if on else 150),native=10000,migrated=6000 if on else 0)
    op='spillover_observation';put(op,'budget',**res(1000,950 if on else 500));put(op,'demand',**v)
    part(op,'availability',8 if on else 0,id=token('matched-source-neighbor'),configured=1000,available=400 if on else 1000,unavailable=600 if on else 0,unresolved_grid=0)
    op='spillover_corroboration';put(op,'demand',**v);put(op,'flow',id=name,migrated=v['migrated'],released=v['migrated'],total=10);part(op,'mob',8 if on else 0,id=name)
    op='spillover_discriminator';put(op,'budget',**res(1000,950 if on else 500));part(op,'demand',**v);part(op,'measurement')
    on=active('denominator-change');v=dict(id=token('matched-reporting-boundary'),reported_allocated=500,reported_available=625 if on else 1000,reported=.8 if on else .5)
    for op in ('denominator_change_observation','denominator_change_corroboration'):
        put(op,'budget',**res());put(op,'measurement',**v)
        if op.endswith('observation'):put(op,'demand',**demand())
    op='denominator_change_discriminator';put(op,'availability',**res());put(op,'conf',**res())
    on=active('aggregation-alias');a=[100,300,600];v=[100,285,115] if on else [50,150,300];fine=dict(id=token('disjoint-fine-resource-set'),available=a,allocated=v,total_available=sum(a),total_allocated=sum(v))
    for kind in ('observation','corroboration','discriminator'):
        op='aggregation_alias_'+kind;put(op,'budget',**fine)
        if kind=='discriminator':
            part(op,'measurement',**fine);part(op,'demand',**demand())
        else:put(op,'measurement',**fine,reported=.5)
    on=active('headroom-residual');v=dict(id=token('matched-service-margin'),**res(),eligible_spare=250 if on else 500,margin=2500 if on else 5000)
    op='headroom_residual_observation';put(op,'budget',**v);put(op,'model',id=token('approved-margin-artifact'),predicted_margin=5000)
    op='headroom_residual_corroboration';put(op,'budget',**v);put(op,'demand',**demand(10000,270));put(op,'rate',**res(),delivered=5000,marginal_efficiency=80)
    op='headroom_residual_discriminator';part(op,'demand',**demand(10000,270));part(op,'measurement');part(op,'model',id=token('approved-margin-artifact'),predicted_margin=5000)
    on=active('capacity-regression');v=dict(**res(500 if on else 1000,450 if on else 500),margin=2000 if on else 5000,control_available=1000,control_allocated=500,control_margin=5000)
    c=dict(id=token('documented-effective-change'),verified=True,post_change=phase=='current',mechanism='synthetic-resource-exposure')
    for op in ('capacity_regression_observation','capacity_regression_corroboration'):
        put(op,'budget',**v);put(op,'conf',**c)
        if op.endswith('corroboration'):
            put(op,'demand',**demand(10000,270 if on else 150),control_offered=10000,control_eligible=300,control_backlogged=150)
            put(op,'rate',**res(v['available'],v['allocated']),delivered=4500 if on else 5000,control_allocated=500,control_delivered=5000)
    for c in GROUPS['capacity_regression_discriminator']:part('capacity_regression_discriminator',c)
    return r

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--check',action='store_true');args=ap.parse_args()
    outputs=build()
    for name,data in outputs.items():
        path=OUT/name;rendered=(json.dumps(data,separators=(',',':'),allow_nan=False) if 'snapshot_id' in data else json.dumps(data,indent=2,allow_nan=False))+'\n'
        if args.check:
            if path.read_text()!=rendered:raise PackError('Stale synthetic capacity fixture: '+name)
        else:path.write_text(rendered)
    print('Synthetic complete-capacity fixtures reproducible:',len(outputs))
if __name__=='__main__':main()

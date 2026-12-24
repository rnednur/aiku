"""Generate independent directional synthetic capacity fixture replays."""
from datetime import timedelta
from pathlib import Path
import argparse
import json
import runpy
from aiku.calculation import VERSION,PREFIX,load_pilot_contracts,calculate_evidence
from aiku.calculation_v041 import TARGETS,FIELDS,DEFS,GROUPS,G_FIELDS,CALC_PREFIX,SLUGS,NEW_SLUGS
from aiku.integration import _digest,_key,compile_plan
from aiku.core import _stamp,PackError
ROOT=Path(__file__).resolve().parents[1];EX=ROOT/'examples';OUT=EX/'evidence-calculation-v041'
CTX={'vendor':'synthetic-fixture','product':'synthetic-fixture','software':'1.0.0','technology':'NR'}
SCOPE={'anchor_token':'synthetic-cell-a','cohort_token':'synthetic-matched-capacity-cohort','area_token':'synthetic-area-a',
       'frequency_scope_token':'synthetic-band-a','measurement_context_token':'synthetic-capacity-context-a',
       'window_start':'2026-12-23T11:45:00Z','window_end':'2026-12-23T12:00:00Z',
       'baseline_token':'synthetic-approved-capacity-reference-a',
       'baseline_start':'2026-12-22T11:45:00Z','baseline_end':'2026-12-22T12:00:00Z'}
PREVIOUS=runpy.run_path(str(ROOT/'scripts/build_capacity_calculation_v040.py'))
CRITERIA=PREVIOUS['CRITERIA']
FIELD_DEFS={c:{**PREVIOUS['FIELD_DEFS'].get(c,{}),**DEFS.get(c,{})} for c in FIELDS}
SEMANTICS=dict(PREVIOUS['SEMANTICS'])
for op,codes in GROUPS.items():
    SEMANTICS.update({op+'_context':'Exact independently qualified observation population and measurement criteria for '+op+'.',
     op+'_lineage':'Unique aligned per-bin independently reconciled observation identity for '+op+'.',
     op+'_complete':'Complete independently reconciled qualified actual observation of '+op+'.'})
SCENARIOS=(*NEW_SLUGS,'rank-mix','retransmission-tax','normal','normal-ul','incomplete')
VERSION_DEF='0.14.0'
def build():
    packs,routes,catalog=load_pilot_contracts(ROOT/'knowledge/packs/nr-capacity',EX/'evidence-bindings/nr-capacity-v024-catalog.yaml',EX/'capabilities/telecom-v0.10.yaml')
    pack=next(iter(packs.values()));sources={_key(s):s for s in catalog['sources']};caps={c['id']:c for c in catalog['capabilities']}
    required=sorted({_key(s) for uid,eid in TARGETS for s in routes[uid][eid]['source_contracts']})
    document={'id':'synthetic.calc.v041.normalization','version':VERSION_DEF,'title':'Invented normalized capacity calculation fixture definition','access':'synthetic_fixture'}
    overlay={'schema_version':'0.1','mode':'synthetic','overlay_id':'synthetic.capacity.calculation.overlay.v041','version':VERSION_DEF,
       'context':CTX,'documents':[document],'source_mappings':[],'evidence_mappings':[]}
    definition={'schema_version':'0.1','mode':'synthetic','definition_id':'synthetic.capacity.calculation.definition.v041',
       'version':VERSION_DEF,'catalog':{'id':catalog['catalog_id'],'version':catalog['version']},
       'criteria':{'id':'synthetic.capacity.illustrative.criteria.v041','version':VERSION_DEF,'values':CRITERIA},'sources':[],'targets':[]}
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
        scope={**SCOPE,'direction':direction};request={'schema_version':'0.1','mode':'synthetic','observation_id':'synthetic-capacity-calculation-v041-'+direction.lower(),
            'as_of':'2026-12-23T12:05:00Z','overlay':{'id':overlay['overlay_id'],'version':VERSION_DEF},'context':CTX,'requests':[]}
        for uid,eid in TARGETS:
            request['requests'].append({'request_id':'synthetic-'+uid+'-'+eid,'unit_id':uid,'unit_revision':pack.units[uid]['revision'],'evidence_id':eid,'scope':scope})
        requests[direction]=request;plans[direction]=compile_plan(overlay,request,packs,routes);outputs['request-'+direction.lower()+'.json']=request
    summary={}
    for scenario in SCENARIOS:
        direction='UL' if scenario in ('retransmission-tax','gbr-shortfall','ambr-mix','transport-feed','carrier-unavailability','normal-ul') else 'DL';snapshot=make_snapshot(scenario,plans[direction],definition,direction)
        report=calculate_evidence(definition,snapshot,overlay,requests[direction],packs,routes,catalog)
        outputs[scenario+'.json']=snapshot
        summary[scenario]={'direction':direction,'predicate_states':{t['unit_id']+'/'+t['evidence_id']:t['state'] for t in report['traces']},
            'fully_supported':sorted(a['unit_id'] for a in report['replay']['assessments'] if a['all_required_supported']),
            'result_counts':{s:sum(t['state']==s for t in report['traces']) for s in ('supported','refuted','unknown')}}
    outputs['expected-summary.json']=summary;return outputs
def make_snapshot(scenario,plan,definition,direction):
    scope={**SCOPE,'direction':direction};snapshot={'schema_version':'0.1','mode':'synthetic','snapshot_id':'synthetic-v041-'+scenario,
        'plan_digest':plan['plan_digest'],'definition_digest':_digest(definition),'context':CTX,'sources':[]}
    populated={(phase,i):records(scenario,phase,i) for phase in ('current','baseline') for i in range(3)}
    for source in definition['sources']:
        code=source['source']['id'].removeprefix(PREFIX)
        if scenario=='incomplete' and code in ('budget','demand','sched','rate','flow','qos','availability','paths','service'):continue
        entry={**source,'scope':scope,'observed_at':'2026-12-23T12:01:00Z','trace_token':'synthetic-v041-'+scenario+'-'+code+'-trace','records':[]}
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
    r=PREVIOUS['records'](scenario if scenario in PREVIOUS['SLUGS'] else 'normal',phase,i)
    # Reuse the established resource/service discrepancy symptom for the new scopes.
    if impaired:
        r['service'].update(resource_efficiency_anomaly_bad=8,resource_efficiency_anomaly_other=2)
    for c in FIELDS:r.setdefault(c,{})
    token=lambda v:'synthetic-v041-'+v
    for op,codes in GROUPS.items():
        for c in codes:r[c].update({op+'_context':token(op+'-scope'),op+'_lineage':token(op+'-'+phase+'-'+str(i)),op+'_complete':True})
    def put(op,c,**v):
        assert {op+'_'+k for k in v}==set(G_FIELDS[op][c]),(op,c,v)
        r[c].update({op+'_'+k:x for k,x in v.items()})
    def part(op,c,bad=0,total=10,**extra):put(op,c,total=total,bad=bad,other=total-bad,unresolved=0,**extra)
    def policy(name):return dict(id=token(name),objective=[800]*10,seconds=[100]*10)
    def delivery(name,delivered):return dict(id=token(name),delivered=[delivered]*10,seconds=[100]*10)
    def work(name,offered):return dict(id=token(name),offered=[offered]*10)
    def demand(offered=10000,backlogged=270):return dict(offered=offered,eligible=300,backlogged=backlogged)
    def boundary(name,arrival=10000,egress=10000,opening=0,discard=0):
        return dict(id=token(name),opening=opening,arrival=arrival,egress=egress,discard=discard,closing=opening+arrival-egress-discard,unresolved_bytes=0)
    def stage(name,total=10,retained=1,transitioned=9):
        return dict(id=token(name),total=total,retained=retained,transitioned=transitioned,other=total-retained-transitioned,unresolved=0)
    def res(high=False,available=1000):return dict(available=available,allocated=available*95//100 if high else available//2)
    on=active('gbr-shortfall');name='gbr-cohort';p=policy(name);v=delivery(name,4000 if on else 10000);w=work(name,12000)
    op='gbr_shortfall_observation';put(op,'qos',**p);put(op,'rate',**v);put(op,'demand',**w)
    op='gbr_shortfall_corroboration';put(op,'budget',**res(on));put(op,'qos',**p);put(op,'flow',**(w|v))
    op='gbr_shortfall_discriminator';put(op,'demand',**w);part(op,'qos',**p);part(op,'flow',id=token(name))
    on=active('qos-contention');name='shared-classes';p=dict(id=token(name),objective=[8000,8000],priority=[2,1]);d=dict(id=token(name),offered=[12000,12000],eligible=[300,300],backlogged=[270,270]);v=dict(id=token(name),delivered=[3000,8000] if on else [8000,8000])
    op='qos_contention_observation';put(op,'budget',**res(on));put(op,'qos',**p);put(op,'service',**(d|v))
    op='qos_contention_corroboration';put(op,'qos',**p);put(op,'demand',**d,opening=[1000,1000],closing=[12000-x for x in v['delivered']],discard=[0,0]);put(op,'rate',**v,allocated=[200,800] if on else [500,500])
    on=active('ambr-mix');name='aggregate-policy-scopes';p=policy(name);v=delivery(name,10000 if on else 5000)
    op='ambr_mix_observation';put(op,'qos',**p);put(op,'rate',**v);put(op,'demand',**work(name,15000),backlogged=[90]*10);part(op,'sched',**res())
    op='ambr_mix_corroboration';part(op,'qos',**p);put(op,'rate',**v,observed_cap=p['objective'])
    on=active('application-demand');op='application_demand_observation';v=dict(available=1000,allocated=200 if on else 500)
    for c in ('availability','sched'):put(op,c,**v)
    put(op,'rate',delivered=2000 if on else 10000,seconds=300)
    op='application_demand_corroboration';v=2000 if on else 10000;d=demand(v,15 if on else 150);put(op,'demand',**d);put(op,'flow',**boundary('application-feed',v,v),eligible=d['eligible'],backlogged=d['backlogged'])
    on=active('dl-buffer-starvation');op='dl_buffer_starvation_observation';put(op,'demand',**demand(backlogged=270 if on else 150),total=10)
    for c in ('flow','sched'):part(op,c,8 if on else 1)
    op='dl_buffer_starvation_corroboration';put(op,'demand',**demand(backlogged=270 if on else 150))
    v=2000 if on else 10000;put(op,'flow',**boundary('pre-radio-boundary',10000,v),target_opening=0,target_delivered=v,target_discard=0,target_closing=0,target_unresolved=0)
    on=active('transport-feed');op='transport_feed_observation';put(op,'budget',**res());put(op,'demand',**demand(backlogged=270 if on else 150));v=dict(delivered=3000 if on else 10000,seconds=300);part(op,'flow',8 if on else 0,**v);put(op,'rate',**v)
    op='transport_feed_corroboration';put(op,'demand',**demand(backlogged=270 if on else 150));v=boundary('qualified-nonradio-boundary',10000,3000 if on else 10000);put(op,'flow',**v);part(op,'transport',8 if on else 0,**v)
    on=active('carrier-unavailability');a=dict(id=token('configured-carrier-set'),configured=1000,available=500 if on else 1000,unavailable=500 if on else 0,unresolved_grid=0)
    z=dict(id=token('surviving-carrier-set'),available=a['available'],allocated=475 if on else 500)
    for op in ('carrier_unavailability_observation','carrier_unavailability_corroboration'):
        put(op,'availability',**a);put(op,'budget',**z)
    put('carrier_unavailability_corroboration','mob',**stage('affected-original-carrier',retained=2 if on else 9,transitioned=8 if on else 1))
    on=active('band-eligibility');op='band_eligibility_observation';put(op,'budget',**res());put(op,'demand',**demand(backlogged=270 if on else 150),total=10);put(op,'paths',**stage('alternate-layer-cohort',retained=8 if on else 1,transitioned=2 if on else 9))
    op='band_eligibility_corroboration'
    for c in GROUPS[op]:
        e=([0]*4+[1]*6 if c=='cap' else [1]*4+[0]*4+[1]*2 if c=='rf' else [1]*10) if on else [1]*10
        put(op,c,id=token('alternate-layer-cohort'),eligible=e)
    op='band_eligibility_discriminator';put(op,'availability',**res());put(op,'demand',**demand(backlogged=270 if on else 150))
    on=active('smallcell-offload');op='smallcell_offload_observation';put(op,'budget',**res(),source_available=1000,source_allocated=950 if on else 500);put(op,'demand',**demand(backlogged=270 if on else 150),total=10);part(op,'topo',8)
    op='smallcell_offload_corroboration';name='eligible-smallcell-cohort';put(op,'cap',id=token(name),total=10);put(op,'mob',**stage(name,retained=8 if on else 1,transitioned=2 if on else 9));part(op,'service',8 if on else 0,id=token(name))
    for op,codes in GROUPS.items():
        if op.endswith('_discriminator') and op not in ('gbr_shortfall_discriminator','band_eligibility_discriminator'):
            for c in codes:part(op,c)
    return r

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--check',action='store_true');args=ap.parse_args()
    outputs=build()
    for name,data in outputs.items():
        path=OUT/name;rendered=(json.dumps(data,separators=(',',':'),allow_nan=False) if 'snapshot_id' in data else json.dumps(data,indent=2,allow_nan=False))+'\n'
        if args.check:
            if path.read_text()!=rendered:raise PackError('Stale synthetic capacity fixture: '+name)
        else:path.write_text(rendered)
    print('Synthetic service/accessibility capacity fixtures reproducible:',len(outputs))
if __name__=='__main__':main()

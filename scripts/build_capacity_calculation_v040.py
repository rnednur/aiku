"""Generate independent directional synthetic capacity fixture replays."""
from datetime import timedelta
from pathlib import Path
import argparse
import json
import runpy
from aiku.calculation import VERSION,PREFIX,load_pilot_contracts,calculate_evidence
from aiku.calculation_v040 import TARGETS,FIELDS,DEFS,GROUPS,G_FIELDS,CALC_PREFIX,SLUGS,NEW_SLUGS
from aiku.integration import _digest,_key,compile_plan
from aiku.core import _stamp,PackError
ROOT=Path(__file__).resolve().parents[1];EX=ROOT/'examples';OUT=EX/'evidence-calculation-v040'
CTX={'vendor':'synthetic-fixture','product':'synthetic-fixture','software':'1.0.0','technology':'NR'}
SCOPE={'anchor_token':'synthetic-cell-a','cohort_token':'synthetic-matched-capacity-cohort','area_token':'synthetic-area-a',
       'frequency_scope_token':'synthetic-band-a','measurement_context_token':'synthetic-capacity-context-a',
       'window_start':'2026-12-23T11:45:00Z','window_end':'2026-12-23T12:00:00Z',
       'baseline_token':'synthetic-approved-capacity-reference-a',
       'baseline_start':'2026-12-22T11:45:00Z','baseline_end':'2026-12-22T12:00:00Z'}
PREVIOUS=runpy.run_path(str(ROOT/'scripts/build_capacity_calculation_v039.py'))
CRITERIA=PREVIOUS['CRITERIA']
FIELD_DEFS={c:{**PREVIOUS['FIELD_DEFS'].get(c,{}),**DEFS.get(c,{})} for c in FIELDS}
SEMANTICS=dict(PREVIOUS['SEMANTICS'])
for op,codes in GROUPS.items():
    SEMANTICS.update({op+'_context':'Exact independently qualified observation population and measurement criteria for '+op+'.',
     op+'_lineage':'Unique aligned per-bin independently reconciled observation identity for '+op+'.',
     op+'_complete':'Complete independently reconciled qualified actual observation of '+op+'.'})
SCENARIOS=(*NEW_SLUGS,'control-capacity','rach-contention','normal','normal-ul','incomplete')
VERSION_DEF='0.13.0'
def build():
    packs,routes,catalog=load_pilot_contracts(ROOT/'knowledge/packs/nr-capacity',EX/'evidence-bindings/nr-capacity-v024-catalog.yaml',EX/'capabilities/telecom-v0.10.yaml')
    pack=next(iter(packs.values()));sources={_key(s):s for s in catalog['sources']};caps={c['id']:c for c in catalog['capabilities']}
    required=sorted({_key(s) for uid,eid in TARGETS for s in routes[uid][eid]['source_contracts']})
    document={'id':'synthetic.calc.v040.normalization','version':VERSION_DEF,'title':'Invented normalized capacity calculation fixture definition','access':'synthetic_fixture'}
    overlay={'schema_version':'0.1','mode':'synthetic','overlay_id':'synthetic.capacity.calculation.overlay.v040','version':VERSION_DEF,
       'context':CTX,'documents':[document],'source_mappings':[],'evidence_mappings':[]}
    definition={'schema_version':'0.1','mode':'synthetic','definition_id':'synthetic.capacity.calculation.definition.v040',
       'version':VERSION_DEF,'catalog':{'id':catalog['catalog_id'],'version':catalog['version']},
       'criteria':{'id':'synthetic.capacity.illustrative.criteria.v040','version':VERSION_DEF,'values':CRITERIA},'sources':[],'targets':[]}
    for k in required:
        pin={'id':k[0],'version':k[1]};code=k[0].removeprefix(PREFIX)
        definition['sources'].append({'source':pin,'contract_digest':_digest(sources[k])})
        overlay['source_mappings'].append({'source':pin,'document':{'id':document['id'],'version':VERSION_DEF},
          'locator':'invented capacity normalization fields, '+code,'native_fields':[
          {'id':'synthetic.calc.'+code+'.'+field,'kind':'record' if spec[1] in ('ms_samples','integer_vector','bounded_numeric_vector') else 'aggregate',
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
        scope={**SCOPE,'direction':direction};request={'schema_version':'0.1','mode':'synthetic','observation_id':'synthetic-capacity-calculation-v040-'+direction.lower(),
            'as_of':'2026-12-23T12:05:00Z','overlay':{'id':overlay['overlay_id'],'version':VERSION_DEF},'context':CTX,'requests':[]}
        for uid,eid in TARGETS:
            request['requests'].append({'request_id':'synthetic-'+uid+'-'+eid,'unit_id':uid,'unit_revision':pack.units[uid]['revision'],'evidence_id':eid,'scope':scope})
        requests[direction]=request;plans[direction]=compile_plan(overlay,request,packs,routes);outputs['request-'+direction.lower()+'.json']=request
    summary={}
    for scenario in SCENARIOS:
        direction='UL' if scenario in ('rach-contention','retransmission-tax','rlc-repeat-tax','usable-symbol-loss','normal-ul') else 'DL';snapshot=make_snapshot(scenario,plans[direction],definition,direction)
        report=calculate_evidence(definition,snapshot,overlay,requests[direction],packs,routes,catalog)
        outputs[scenario+'.json']=snapshot
        summary[scenario]={'direction':direction,'predicate_states':{t['unit_id']+'/'+t['evidence_id']:t['state'] for t in report['traces']},
            'fully_supported':sorted(a['unit_id'] for a in report['replay']['assessments'] if a['all_required_supported']),
            'result_counts':{s:sum(t['state']==s for t in report['traces']) for s in ('supported','refuted','unknown')}}
    outputs['expected-summary.json']=summary;return outputs
def make_snapshot(scenario,plan,definition,direction):
    scope={**SCOPE,'direction':direction};snapshot={'schema_version':'0.1','mode':'synthetic','snapshot_id':'synthetic-v040-'+scenario,
        'plan_digest':plan['plan_digest'],'definition_digest':_digest(definition),'context':CTX,'sources':[]}
    for source in definition['sources']:
        code=source['source']['id'].removeprefix(PREFIX)
        if scenario=='incomplete' and code in ('budget','demand','sched','rate','hproc','rlc','paths','service'):continue
        entry={**source,'scope':scope,'observed_at':'2026-12-23T12:01:00Z','trace_token':'synthetic-v040-'+scenario+'-'+code+'-trace','records':[]}
        for phase,start in [('current',scope['window_start']),('baseline',scope['baseline_start'])]:
            for i in range(3):
                when=_stamp(start)+timedelta(seconds=300*i);end=when+timedelta(seconds=300)
                values=records(scenario,phase,i)[code];assert values.keys()==FIELDS[code].keys(),(code,values.keys()^FIELDS[code].keys())
                entry['records'].append({'phase':phase,'start':when.isoformat().replace('+00:00','Z'),'end':end.isoformat().replace('+00:00','Z'),
                    'quality':'qualified','values':{f:{'unit':FIELDS[code][f][0],'value':v} for f,v in values.items()}})
        snapshot['sources'].append(entry)
    return snapshot

def records(scenario,phase,i):
    active=lambda s:phase=='current' and scenario==s
    impaired=phase=='current' and scenario in NEW_SLUGS
    r=PREVIOUS['records'](scenario if scenario in PREVIOUS['SLUGS'] else 'normal',phase,i)
    for c in FIELDS:r.setdefault(c,{})
    token=lambda v:'synthetic-v040-'+v
    for op,codes in GROUPS.items():
        for c in codes:r[c].update({op+'_context':token(op+'-scope'),op+'_lineage':token(op+'-'+phase+'-'+str(i)),op+'_complete':True})
    def put(op,c,**v):
        assert {op+'_'+k for k in v}==set(G_FIELDS[op][c]),(op,c,v)
        r[c].update({op+'_'+k:x for k,x in v.items()})
    def part(op,c,bad=0,total=10,**extra):put(op,c,total=total,bad=bad,other=total-bad,unresolved=0,**extra)
    def repeat(allocated=1000,repeated=100):return dict(allocated=allocated,first=allocated-repeated,repeat=repeated,unresolved_resource=0)
    def rlc(on):return dict(original=10000,repeated=8000 if on else 1000,total=18000 if on else 11000,unresolved=0)
    def cohort(id,a,d):return dict(id=token(id),allocated=a,delivered=d)
    def demand(id):return dict(id=token(id),offered=[10000,10000],eligible=[300,300],backlogged=[270,270])
    def grid(on,overhead=True):
        x=500 if on else 100;return dict(nominal=1000,**({'overhead':x,'traffic':1000-x} if overhead else {'unusable':x,'usable':1000-x}),unresolved_grid=0)
    def opp(on):return dict(eligible=10,inactive=7 if on else 0,unscheduled=2 if on else 1,scheduled_no_payload=0,useful=1 if on else 9,unresolved=0)
    op='resource_efficiency_anomaly';put(op,'budget',available=1000,allocated=700,total=10);part(op,'service',8 if impaired else 1,allocated=700,delivered=6000 if impaired else 10000)
    on=active('retransmission-tax');op='retransmission_tax_observation'
    put(op,'budget',available=1000,allocated=950);put(op,'rate',allocated=950,delivered=5000 if on else 10000)
    op='retransmission_tax_corroboration';v=repeat(950,500 if on else 100);put(op,'budget',**v);part(op,'hproc',7 if on else 1,**v);part(op,'rf',6 if on else 1)
    on=active('rlc-repeat-tax');op='rlc_repeat_tax_observation';put(op,'rate',delivered=10000);put(op,'rlc',**rlc(on))
    op='rlc_repeat_tax_corroboration';put(op,'budget',**repeat());put(op,'rlc',**rlc(on),allocated=1000,repeat_resource=400 if on else 50)
    for slug,n,index in [('rank_mix',8,3),('mcs_mix',32,20)]:
        on=active(slug.replace('_','-'));op=slug+'_observation';j=(1 if slug=='rank_mix' else 8) if on else index
        h=[0]*n;d=[0]*n;h[j]=1000;d[j]=6000 if on else 10000
        put(op,'rate',allocated=1000,delivered=sum(d));put(op,'sched',hist=h,delivered=d,id=token(slug+'-bins'))
    on=active('rank-mix');op='rank_mix_corroboration';v=cohort('rank-strata',[500,500],[3000,3000] if on else [5000,5000])
    part(op,'demand',**demand('rank-strata'));put(op,'rate',**v);part(op,'rf',id=token('rank-strata'));put(op,'sched',**v,layer_weight=[1000,1000] if on else [2000,2000])
    on=active('mcs-mix');op='mcs_mix_corroboration';v=cohort('mcs-strata',[500,500],[3000,3000] if on else [5000,5000])
    part(op,'hproc',**v);part(op,'rf',id=token('mcs-strata'));put(op,'sched',**v,mcs_weight=[4000,4000] if on else [10000,10000],rank_weight=[1000,1000],table=token('applicable-mcs-table'))
    on=active('overhead-expansion');op='overhead_expansion_observation';put(op,'budget',**grid(on));put(op,'rate',delivered=5000 if on else 10000)
    op='overhead_expansion_corroboration';put(op,'budget',**grid(on));put(op,'ctrl',control=200 if on else 40,reference=200 if on else 40,reserved=100 if on else 20)
    put(op,'hproc',**repeat(400,40));op='overhead_expansion_discriminator';put(op,'budget',**grid(on),id=token('nominal-grid'));part(op,'measurement',**grid(on),id=token('nominal-grid'))
    on=active('usable-symbol-loss');op='usable_symbol_loss_observation';put(op,'budget',**grid(on,False));put(op,'rate',delivered=5000 if on else 10000,seconds=300)
    op='usable_symbol_loss_corroboration'
    for c in GROUPS[op]:put(op,c,**grid(on,False),id=token('actual-directional-grid'))
    on=active('edge-load-cost');v=cohort('weak-other',[800,200] if on else [500,500],[3000,7000] if on else [5000,5000])
    op='edge_load_cost_observation';put(op,'budget',available=1000,allocated=1000);put(op,'rate',**v);part(op,'rf',5,**v)
    op='edge_load_cost_corroboration';put(op,'budget',**v);part(op,'cap',id=token('weak-other'));put(op,'demand',**demand('weak-other'))
    on=active('allocation-disparity');v=cohort('allocation-cohorts',[200,800] if on else [500,500],[2000,8000] if on else [5000,5000])
    op='allocation_disparity_observation';put(op,'demand',**demand('allocation-cohorts'));put(op,'sched',**v);put(op,'service',**v)
    op='allocation_disparity_corroboration';put(op,'demand',**demand('allocation-cohorts'),opening=[0,0],closing=[10000-x for x in v['delivered']],discard=[0,0])
    put(op,'sched',**v,a_samples=[v['allocated'][0]//10]*10,b_samples=[v['allocated'][1]//10]*10)
    on=active('carrier-aggregation-unused');op='carrier_aggregation_unused_observation';put(op,'budget',available=1000,allocated=500)
    put(op,'cap',id=token('ca-eligible'),total=10);put(op,'demand',id=token('ca-eligible'),eligible=300,backlogged=270)
    put(op,'paths',id=token('ca-eligible'),**opp(on),primary=9500 if on else 5000,secondary=500 if on else 5000)
    op='carrier_aggregation_unused_corroboration';put(op,'demand',id=token('ca-eligible'),total=10)
    for c in ('paths','sched'):put(op,c,id=token('ca-eligible'),**opp(on))
    for op,codes in GROUPS.items():
        if op.endswith('_discriminator') and op!='overhead_expansion_discriminator':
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
    print('Synthetic resource-efficiency capacity fixtures reproducible:',len(outputs))
if __name__=='__main__':main()

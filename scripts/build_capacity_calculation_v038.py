"""Generate independent directional synthetic capacity fixture replays."""
from datetime import timedelta
from pathlib import Path
import argparse
import json
from aiku.calculation import VERSION,PREFIX,load_pilot_contracts,calculate_evidence
from aiku.calculation_v038 import TARGETS,FIELDS,DEFS,GROUPS,G_FIELDS,CALC_PREFIX,SLUGS
from aiku.integration import _digest,_key,compile_plan
from aiku.core import _stamp,PackError
ROOT=Path(__file__).resolve().parents[1];EX=ROOT/'examples';OUT=EX/'evidence-calculation-v038'
CTX={'vendor':'synthetic-fixture','product':'synthetic-fixture','software':'1.0.0','technology':'NR'}
SCOPE={'anchor_token':'synthetic-cell-a','cohort_token':'synthetic-matched-capacity-cohort','area_token':'synthetic-area-a',
       'frequency_scope_token':'synthetic-band-a','measurement_context_token':'synthetic-capacity-context-a',
       'window_start':'2026-12-23T11:45:00Z','window_end':'2026-12-23T12:00:00Z',
       'baseline_token':'synthetic-approved-capacity-reference-a',
       'baseline_start':'2026-12-22T11:45:00Z','baseline_end':'2026-12-22T12:00:00Z'}
CRITERIA={'bin_seconds':300,'min_events':6,'sustained_bin_fraction':.66,'deficit_increase':.2,'high_utilization':.9,
 'backlog_floor':.7,'wait_ms':20,'growth_floor':.25,'stability':.1,'confounder_max':.1,'adverse_floor':.6,
 'moderate_utilization':.7,'burst_floor':.1,'target_headroom':.3,'transferable_floor':.5}
SEMANTICS={'comparison_eligible':'Exact independently approved comparable observation window and context, including actual eligible scope.',
 'baseline_approved':'Independently approved normal comparable baseline window.'}
for op,codes in GROUPS.items():
    SEMANTICS.update({op+'_context':'Exact independently qualified observation population and measurement criteria for '+op+'.',
     op+'_lineage':'Unique aligned per-bin independently reconciled observation identity for '+op+'.',
     op+'_complete':'Complete independently reconciled qualified actual observation of '+op+'.'})
SCENARIOS=(*SLUGS,'normal','normal-ul','incomplete')
VERSION_DEF='0.11.0'
def build():
    packs,routes,catalog=load_pilot_contracts(ROOT/'knowledge/packs/nr-capacity',EX/'evidence-bindings/nr-capacity-v024-catalog.yaml',EX/'capabilities/telecom-v0.10.yaml')
    pack=next(iter(packs.values()));sources={_key(s):s for s in catalog['sources']};caps={c['id']:c for c in catalog['capabilities']}
    required=sorted({_key(s) for uid,eid in TARGETS for s in routes[uid][eid]['source_contracts']})
    document={'id':'synthetic.calc.v038.normalization','version':VERSION_DEF,'title':'Invented normalized capacity calculation fixture definition','access':'synthetic_fixture'}
    overlay={'schema_version':'0.1','mode':'synthetic','overlay_id':'synthetic.capacity.calculation.overlay.v038','version':VERSION_DEF,
       'context':CTX,'documents':[document],'source_mappings':[],'evidence_mappings':[]}
    definition={'schema_version':'0.1','mode':'synthetic','definition_id':'synthetic.capacity.calculation.definition.v038',
       'version':VERSION_DEF,'catalog':{'id':catalog['catalog_id'],'version':catalog['version']},
       'criteria':{'id':'synthetic.capacity.illustrative.criteria.v038','version':VERSION_DEF,'values':CRITERIA},'sources':[],'targets':[]}
    for k in required:
        pin={'id':k[0],'version':k[1]};code=k[0].removeprefix(PREFIX)
        definition['sources'].append({'source':pin,'contract_digest':_digest(sources[k])})
        overlay['source_mappings'].append({'source':pin,'document':{'id':document['id'],'version':VERSION_DEF},
          'locator':'invented capacity normalization fields, '+code,'native_fields':[
          {'id':'synthetic.calc.'+code+'.'+field,'kind':'record' if spec[1] in ('ms_samples','integer_vector','bounded_numeric_vector') else 'aggregate',
           'unit':spec[0],'semantics':DEFS.get(code,{}).get(field,('', '',SEMANTICS.get(field)))[2]} for field,spec in FIELDS[code].items()],
          'normalization_notes':'Fabricated independently prequalified capacity observations; not native vendor fields, queries or operator criteria.'})
    for (uid,eid),calc in TARGETS.items():
        unit=pack.units[uid];predicate=next(e for e in unit['evidence'] if e['id']==eid);route=routes[uid][eid]
        pin={'id':CALC_PREFIX+calc,'version':VERSION}
        definition['targets'].append({'unit_id':uid,'unit_revision':unit['revision'],'evidence_id':eid,'route_digest':_digest(route),'predicate_digest':_digest(predicate),
          'capability_digest':_digest(caps[route['capability_id']]),'calculator':pin})
        overlay['evidence_mappings'].append({'unit_id':uid,'unit_revision':unit['revision'],'evidence_id':eid,'route':route,'harness_recipe':pin})
    definition['overlay_digest']=_digest(overlay);outputs={'definition.json':definition,'overlay.json':overlay};requests={};plans={}
    for direction in ('DL','UL'):
        scope={**SCOPE,'direction':direction};request={'schema_version':'0.1','mode':'synthetic','observation_id':'synthetic-capacity-calculation-v038-'+direction.lower(),
            'as_of':'2026-12-23T12:05:00Z','overlay':{'id':overlay['overlay_id'],'version':VERSION_DEF},'context':CTX,'requests':[]}
        for uid,eid in TARGETS:
            request['requests'].append({'request_id':'synthetic-'+uid+'-'+eid,'unit_id':uid,'unit_revision':pack.units[uid]['revision'],'evidence_id':eid,'scope':scope})
        requests[direction]=request;plans[direction]=compile_plan(overlay,request,packs,routes);outputs['request-'+direction.lower()+'.json']=request
    summary={}
    for scenario in SCENARIOS:
        direction='UL' if scenario in ('ul-demand-saturation','normal-ul') else 'DL';snapshot=make_snapshot(scenario,plans[direction],definition,direction)
        report=calculate_evidence(definition,snapshot,overlay,requests[direction],packs,routes,catalog)
        outputs[scenario+'.json']=snapshot
        summary[scenario]={'direction':direction,'predicate_states':{t['unit_id']+'/'+t['evidence_id']:t['state'] for t in report['traces']},
            'fully_supported':sorted(a['unit_id'] for a in report['replay']['assessments'] if a['all_required_supported']),
            'result_counts':{s:sum(t['state']==s for t in report['traces']) for s in ('supported','refuted','unknown')}}
    outputs['expected-summary.json']=summary;return outputs
def make_snapshot(scenario,plan,definition,direction):
    scope={**SCOPE,'direction':direction};snapshot={'schema_version':'0.1','mode':'synthetic','snapshot_id':'synthetic-v038-'+scenario,
        'plan_digest':plan['plan_digest'],'definition_digest':_digest(definition),'context':CTX,'sources':[]}
    for source in definition['sources']:
        code=source['source']['id'].removeprefix(PREFIX)
        if scenario=='incomplete' and code in ('budget','demand','cap','rf','service'):continue
        entry={**source,'scope':scope,'observed_at':'2026-12-23T12:01:00Z','trace_token':'synthetic-v038-'+scenario+'-'+code+'-trace','records':[]}
        for phase,start in [('current',scope['window_start']),('baseline',scope['baseline_start'])]:
            for i in range(3):
                when=_stamp(start)+timedelta(seconds=300*i);end=when+timedelta(seconds=300)
                values=records(scenario,phase,i)[code];assert values.keys()==FIELDS[code].keys(),(code,values.keys()^FIELDS[code].keys())
                entry['records'].append({'phase':phase,'start':when.isoformat().replace('+00:00','Z'),'end':end.isoformat().replace('+00:00','Z'),
                    'quality':'qualified','values':{f:{'unit':FIELDS[code][f][0],'value':v} for f,v in values.items()}})
        snapshot['sources'].append(entry)
    return snapshot

def records(scenario,phase,i):
    cur=phase=='current';active=lambda s:cur and scenario==s
    impaired=cur and scenario in SLUGS
    r={c:{} for c in FIELDS};r['ctx'].update(comparison_eligible=True,baseline_approved=True)
    token=lambda v:'synthetic-v038-'+v
    for op,codes in GROUPS.items():
        for c in codes:r[c].update({op+'_context':token(op+'-scope'),op+'_lineage':token(op+'-'+phase+'-'+str(i)),op+'_complete':True})
    def put(op,c,**v):
        assert {op+'_'+k for k in v}==set(G_FIELDS[op][c]),(op,c,v)
        r[c].update({op+'_'+k:x for k,x in v.items()})
    def part(op,c,bad=0,**extra):put(op,c,total=10,bad=bad,other=10-bad,unresolved=0,**extra)
    def res(op,c='budget',high=False,**extra):put(op,c,available=1000,allocated=950 if high else 500,**extra)
    def service(op,c='service',bad=False):put(op,c,opening=0,offered=2000 if bad else 1000,delivered=1000,closing=1000 if bad else 0,discard=0,seconds=300)
    res('anomaly',high=active('dl-demand-saturation') or active('ul-demand-saturation'));service('anomaly',bad=impaired)
    for slug in ('dl','ul'):
        on=active(slug+'-demand-saturation');op=slug+'_demand_saturation_observation'
        res(op,high=on);put(op,'demand',eligible=300,backlogged=270 if on else 30)
        if slug=='dl':service(op,bad=on)
        else:put(op,'ctrl',wait=[60 if on else 10]*10)
        op=slug+'_demand_saturation_corroboration';res(op,high=on)
        put(op,'demand',offered=2000 if on else 1000,seconds=300,age=[60 if on else 10]*10)
        put(op,'rate',delivered=1000,seconds=300)
    op='dl_demand_saturation_discriminator';res(op,high=active('dl-demand-saturation'))
    put(op,'hproc',retx=20,allocated=950 if active('dl-demand-saturation') else 500)
    for c in ('ctrl','flow'):part(op,c)
    op='ul_demand_saturation_discriminator';put(op,'conf',intended=1000,usable=1000)
    for c in ('ctrl','power','rf'):part(op,c)
    for name in ('busy-hour-pressure','offpeak-pressure'):
        on=active(name);op=name.replace('-','_')+'_observation'
        if name.startswith('busy'):put(op,'demand',days=10,exposed=10)
        else:put(op,'demand',outside=10,total=10)
        part(op,'service',8 if on else 1)
    op='busy_hour_pressure_corroboration';put(op,'budget',available=[1000]*10,allocated=[950 if active('busy-hour-pressure') else 500]*10)
    put(op,'demand',required=[1200 if active('busy-hour-pressure') else 500]*10,days=10)
    op='offpeak_pressure_corroboration';res(op)
    put(op,'demand',offered=1800 if active('offpeak-pressure') else 1000,seconds=300)
    for c in GROUPS['busy_hour_pressure_discriminator']:part('busy_hour_pressure_discriminator',c)
    op='offpeak_pressure_discriminator';part(op,'availability');part(op,'measurement');put(op,'sync',uncertainty=1,limit=5)
    on=active('connected-density');op='connected_density_observation';put(op,'rrc',connected=180 if on else 100)
    for c in ('ctrl','service'):put(op,c,wait=[60 if on else 10]*10)
    op='connected_density_corroboration';put(op,'budget',context_limit=200,occupied=190 if on else 100)
    part(op,'ctrl',7 if on else 1);put(op,'demand',active=150 if on else 60)
    put(op,'rrc',connected=180 if on else 100,active=150 if on else 60,occupied=190 if on else 100)
    op='connected_density_discriminator';put(op,'measurement',id=token('connected-sample'))
    put(op,'rrc',id=token('connected-sample'),connected=180 if on else 100,active=150 if on else 60,inactive=30 if on else 40,unknown=0)
    on=active('burst-queue');op='burst_queue_observation';res(op);put(op,'demand',age=[10]*8+[60]*2 if on else [10]*10)
    op='burst_queue_corroboration'
    # Two brief actual high-demand queue-growth subwindows; subsequent service drains both.
    arrivals=[200,200,0,0]+[100]*6 if on else [100]*10
    delivered=[100,100,100,100]+[100]*6 if on else [100]*10
    opening=[0,100,200,100]+[0]*6 if on else [0]*10
    closing=[100,200,100,0]+[0]*6 if on else [0]*10
    put(op,'demand',arrivals=arrivals,opening=opening,closing=closing);put(op,'rate',delivered=delivered)
    put(op,'sched',available=[100]*10,allocated=[95,95]+[40]*8 if on else [50]*10,duration=30)
    op='burst_queue_discriminator';part(op,'ctrl');put(op,'demand',active=10,total=10);put(op,'measurement',duration=30,limit=50)
    for slug in ('sector-imbalance','band-imbalance','site-imbalance','latent-capacity'):
        name=slug.replace('-','_');on=active(slug);pair=token(name+'-distinct-pair-a-b')
        op=name+'_observation';put(op,'budget',id=pair,a_available=1000,a_used=950 if on else 500,b_available=1000,b_used=250 if on else 750)
        put(op,'demand',id=pair,eligible=300,backlogged=270 if on else 30)
        for c in GROUPS[op]:
            if c not in ('demand','budget'):put(op,c,id=pair)
        op=name+'_corroboration'
        for c in GROUPS[op]:
            if c=='demand':put(op,c,id=pair,total=10,joint=8 if on else 2,unresolved=0)
            else:put(op,c,id=pair,total=10,eligible=9 if on else 2,unresolved=0)
        op=name+'_discriminator'
        for c in GROUPS[op]:part(op,c,id=pair)
    on=active('demand-shift');op='demand_shift_observation';pair=token('shift-ordered-pair')
    put(op,'budget',id=pair,available=[1000,1000]);put(op,'demand',id=pair,offered=[250,750] if on else [750,250])
    op='demand_shift_corroboration'
    for c in GROUPS[op]:part(op,c,8 if on else 1,id=pair)
    op='demand_shift_discriminator'
    for c in GROUPS[op]:part(op,c)
    on=active('growth-pressure');op='growth_pressure_observation';put(op,'demand',offered=1800 if on else 1000,seconds=300,eligible=300,backlogged=270 if on else 30)
    op='growth_pressure_corroboration';res(op)
    put(op,'demand',offered=1800 if on else 1000,seconds=300);put(op,'rate',delivered=1000,seconds=300)
    op='growth_pressure_discriminator'
    for c in GROUPS[op]:part(op,c)
    return r
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--check',action='store_true');args=ap.parse_args()
    outputs=build()
    for name,data in outputs.items():
        path=OUT/name;rendered=json.dumps(data,indent=None if 'snapshot_id' in data else 2,allow_nan=False)+'\n'
        if args.check:
            if path.read_text()!=rendered:raise PackError('Stale synthetic capacity fixture: '+name)
        else:path.write_text(rendered)
    print('Synthetic capacity fixtures reproducible:',len(outputs))
if __name__=='__main__':main()

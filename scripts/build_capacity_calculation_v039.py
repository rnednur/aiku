"""Generate independent directional synthetic capacity fixture replays."""
from datetime import timedelta
from pathlib import Path
import argparse
import json
import runpy
from aiku.calculation import VERSION,PREFIX,load_pilot_contracts,calculate_evidence
from aiku.calculation_v039 import TARGETS,FIELDS,DEFS,GROUPS,G_FIELDS,CALC_PREFIX,SLUGS,NEW_SLUGS
from aiku.integration import _digest,_key,compile_plan
from aiku.core import _stamp,PackError
ROOT=Path(__file__).resolve().parents[1];EX=ROOT/'examples';OUT=EX/'evidence-calculation-v039'
CTX={'vendor':'synthetic-fixture','product':'synthetic-fixture','software':'1.0.0','technology':'NR'}
SCOPE={'anchor_token':'synthetic-cell-a','cohort_token':'synthetic-matched-capacity-cohort','area_token':'synthetic-area-a',
       'frequency_scope_token':'synthetic-band-a','measurement_context_token':'synthetic-capacity-context-a',
       'window_start':'2026-12-23T11:45:00Z','window_end':'2026-12-23T12:00:00Z',
       'baseline_token':'synthetic-approved-capacity-reference-a',
       'baseline_start':'2026-12-22T11:45:00Z','baseline_end':'2026-12-22T12:00:00Z'}
PREVIOUS=runpy.run_path(str(ROOT/'scripts/build_capacity_calculation_v038.py'))
CRITERIA=PREVIOUS['CRITERIA']
FIELD_DEFS={c:{**PREVIOUS.get('DEFS',{}).get(c,{}),**DEFS.get(c,{})} for c in FIELDS}
SEMANTICS=dict(PREVIOUS['SEMANTICS'])
for op,codes in GROUPS.items():
    SEMANTICS.update({op+'_context':'Exact independently qualified observation population and measurement criteria for '+op+'.',
     op+'_lineage':'Unique aligned per-bin independently reconciled observation identity for '+op+'.',
     op+'_complete':'Complete independently reconciled qualified actual observation of '+op+'.'})
SCENARIOS=(*NEW_SLUGS,'dl-demand-saturation','ul-demand-saturation','normal','normal-ul','incomplete')
VERSION_DEF='0.12.0'
def build():
    packs,routes,catalog=load_pilot_contracts(ROOT/'knowledge/packs/nr-capacity',EX/'evidence-bindings/nr-capacity-v024-catalog.yaml',EX/'capabilities/telecom-v0.10.yaml')
    pack=next(iter(packs.values()));sources={_key(s):s for s in catalog['sources']};caps={c['id']:c for c in catalog['capabilities']}
    required=sorted({_key(s) for uid,eid in TARGETS for s in routes[uid][eid]['source_contracts']})
    document={'id':'synthetic.calc.v039.normalization','version':VERSION_DEF,'title':'Invented normalized capacity calculation fixture definition','access':'synthetic_fixture'}
    overlay={'schema_version':'0.1','mode':'synthetic','overlay_id':'synthetic.capacity.calculation.overlay.v039','version':VERSION_DEF,
       'context':CTX,'documents':[document],'source_mappings':[],'evidence_mappings':[]}
    definition={'schema_version':'0.1','mode':'synthetic','definition_id':'synthetic.capacity.calculation.definition.v039',
       'version':VERSION_DEF,'catalog':{'id':catalog['catalog_id'],'version':catalog['version']},
       'criteria':{'id':'synthetic.capacity.illustrative.criteria.v039','version':VERSION_DEF,'values':CRITERIA},'sources':[],'targets':[]}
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
        scope={**SCOPE,'direction':direction};request={'schema_version':'0.1','mode':'synthetic','observation_id':'synthetic-capacity-calculation-v039-'+direction.lower(),
            'as_of':'2026-12-23T12:05:00Z','overlay':{'id':overlay['overlay_id'],'version':VERSION_DEF},'context':CTX,'requests':[]}
        for uid,eid in TARGETS:
            request['requests'].append({'request_id':'synthetic-'+uid+'-'+eid,'unit_id':uid,'unit_revision':pack.units[uid]['revision'],'evidence_id':eid,'scope':scope})
        requests[direction]=request;plans[direction]=compile_plan(overlay,request,packs,routes);outputs['request-'+direction.lower()+'.json']=request
    summary={}
    for scenario in SCENARIOS:
        direction='UL' if scenario in ('ul-demand-saturation','ul-grant-wait','rach-contention','rach-opportunity-pressure','rach-response-pressure','normal-ul') else 'DL';snapshot=make_snapshot(scenario,plans[direction],definition,direction)
        report=calculate_evidence(definition,snapshot,overlay,requests[direction],packs,routes,catalog)
        outputs[scenario+'.json']=snapshot
        summary[scenario]={'direction':direction,'predicate_states':{t['unit_id']+'/'+t['evidence_id']:t['state'] for t in report['traces']},
            'fully_supported':sorted(a['unit_id'] for a in report['replay']['assessments'] if a['all_required_supported']),
            'result_counts':{s:sum(t['state']==s for t in report['traces']) for s in ('supported','refuted','unknown')}}
    outputs['expected-summary.json']=summary;return outputs
def make_snapshot(scenario,plan,definition,direction):
    scope={**SCOPE,'direction':direction};snapshot={'schema_version':'0.1','mode':'synthetic','snapshot_id':'synthetic-v039-'+scenario,
        'plan_digest':plan['plan_digest'],'definition_digest':_digest(definition),'context':CTX,'sources':[]}
    for source in definition['sources']:
        code=source['source']['id'].removeprefix(PREFIX)
        if scenario=='incomplete' and code in ('budget','demand','ctrl','rach','admission','proc','service'):continue
        entry={**source,'scope':scope,'observed_at':'2026-12-23T12:01:00Z','trace_token':'synthetic-v039-'+scenario+'-'+code+'-trace','records':[]}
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
    impaired=cur and scenario in NEW_SLUGS
    r=PREVIOUS['records'](scenario if scenario in PREVIOUS['SLUGS'] else 'normal',phase,i)
    for c in FIELDS:r.setdefault(c,{})
    token=lambda v:'synthetic-v039-'+v
    for op,codes in GROUPS.items():
        for c in codes:r[c].update({op+'_context':token(op+'-scope'),op+'_lineage':token(op+'-'+phase+'-'+str(i)),op+'_complete':True})
    def put(op,c,**v):
        assert {op+'_'+k for k in v}==set(G_FIELDS[op][c]),(op,c,v)
        r[c].update({op+'_'+k:x for k,x in v.items()})
    def part(op,c,bad=0,total=10,**extra):put(op,c,total=total,bad=bad,other=total-bad,unresolved=0,**extra)
    def res(op,c='budget',high=False,**extra):put(op,c,available=1000,allocated=950 if high else 500,**extra)
    def cc(op,c,on=False,**extra):put(op,c,available=40,used=38 if on else 20,**extra)
    def limit(op,on=False):put(op,'budget',limit=100,used=95 if on else 50)
    def stage(op,n=10,undetected=0,response_fail=0,contention_fail=0,other_fail=0,**extra):
        put(op,'rach',total=n,undetected=undetected,response_fail=response_fail,contention_fail=contention_fail,other_fail=other_fail,
            completed=n-undetected-response_fail-contention_fail-other_fail,unresolved=0,**extra)
    res('control_access_anomaly',total=10);part('control_access_anomaly','service',8 if impaired else 1)
    on=active('control-capacity');op='control_capacity_observation';res(op);part(op,'ctrl',8 if on else 1);put(op,'demand',eligible=300,backlogged=270 if on else 30)
    op='control_capacity_corroboration';cc(op,'budget',on);part(op,'ctrl',8 if on else 1,available=40,used=38 if on else 20)
    for c in GROUPS['control_capacity_discriminator']:part('control_capacity_discriminator',c)
    on=active('aggregation-level-pressure')
    for op in ('aggregation_level_pressure_observation','aggregation_level_pressure_corroboration'):
        v=dict(available=40,used=40 if on else 20,dci=10 if on else 20,occasions=10)
        put(op,'budget',**v)
        if op.endswith('observation'):put(op,'ctrl',**v);put(op,'sched',dci=v['dci'],useful=v['dci'])
        else:put(op,'ctrl',**v,hist=[0,0,10,0,0] if on else [20,0,0,0,0])
    op='aggregation_level_pressure_discriminator'
    put(op,'budget',available=40,used=40 if on else 20,dci=10 if on else 20,occasions=10)
    put(op,'conf',occasions=10);part(op,'ctrl',adaptation=0);part(op,'rlm')
    on=active('searchspace-constraint');op='searchspace_constraint_observation';cc(op,'budget');part(op,'ctrl',8 if on else 0)
    op='searchspace_constraint_corroboration';cc(op,'budget')
    put(op,'conf',id=token('actual-candidate-config'),requests=10)
    put(op,'ctrl',id=token('actual-candidate-config'),free=[20]*10,candidates=[0]*8+[2]*2 if on else [2]*10,blocked=[1]*8+[0]*2 if on else [0]*10)
    for c in GROUPS['searchspace_constraint_discriminator']:part('searchspace_constraint_discriminator',c)
    on=active('rach-contention');n=20 if on else 10
    op='rach_contention_observation';put(op,'budget',opportunities=10);put(op,'demand',total=n)
    stage(op,n=n,contention_fail=14 if on else 1)
    stage('rach_contention_corroboration',n=n,contention_fail=14 if on else 1)
    for c in GROUPS['rach_contention_discriminator']:part('rach_contention_discriminator',c)
    on=active('rach-opportunity-pressure');op='rach_opportunity_pressure_observation'
    put(op,'budget',opportunities=5 if on else 10);part(op,'rach',8 if on else 1)
    op='rach_opportunity_pressure_corroboration';put(op,'budget',configured=10,usable=5 if on else 10,busy=5 if on else 2)
    put(op,'conf',id=token('actual-rach-config'),configured=10);part(op,'rach',8 if on else 1,id=token('actual-rach-config'))
    for c in GROUPS['rach_opportunity_pressure_discriminator']:part('rach_opportunity_pressure_discriminator',c)
    on=active('rach-response-pressure');stage('rach_response_pressure_observation',response_fail=7 if on else 0,wait=[60 if on else 10]*10)
    op='rach_response_pressure_corroboration';limit(op,on);part(op,'ctrl',7 if on else 0);part(op,'rach',7 if on else 0)
    op='rach_response_pressure_discriminator';part(op,'conf');stage(op,response_fail=7 if on else 0)
    on=active('admission-pressure');op='admission_pressure_observation';limit(op,on);part(op,'admission',8 if on else 1)
    op='admission_pressure_corroboration';limit(op,on);part(op,'admission',8 if on else 1);part(op,'proc',8 if on else 1)
    for c in GROUPS['admission_pressure_discriminator']:part('admission_pressure_discriminator',c)
    on=active('context-pressure');op='context_pressure_observation';res(op);part(op,'access',8 if on else 1);part(op,'admission',8 if on else 1)
    op='context_pressure_corroboration';limit(op,on);part(op,'admission',8 if on else 1);part(op,'proc',8 if on else 1)
    for c in GROUPS['context_pressure_discriminator']:part('context_pressure_discriminator',c)
    on=active('control-link-impairment');op='control_link_impairment_observation';put(op,'ctrl',total=10);part(op,'sched',8 if on else 1)
    op='control_link_impairment_corroboration';part(op,'ctrl',8 if on else 1);part(op,'rf',8 if on else 1,weak=9 if on else 2)
    op='control_link_impairment_discriminator'
    for c in ('ctrl','drx','measurement'):part(op,c)
    put(op,'sync',uncertainty=1,limit=5)
    on=active('ul-grant-wait');op='ul_grant_wait_observation'
    put(op,'demand',eligible=300,backlogged=270 if on else 30,total=10);put(op,'sched',total=10,wait=[60 if on else 10]*10)
    op='ul_grant_wait_corroboration';put(op,'ctrl',total=10,pre=[50 if on else 5]*10)
    put(op,'sched',total=10,pre=[50 if on else 5]*10,post=[10 if on else 5]*10,end=[60 if on else 10]*10)
    for c in GROUPS['ul_grant_wait_discriminator']:part('ul_grant_wait_discriminator',c)
    return r
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--check',action='store_true');args=ap.parse_args()
    outputs=build()
    for name,data in outputs.items():
        path=OUT/name;rendered=json.dumps(data,indent=None if 'snapshot_id' in data else 2,allow_nan=False)+'\n'
        if args.check:
            if path.read_text()!=rendered:raise PackError('Stale synthetic capacity fixture: '+name)
        else:path.write_text(rendered)
    print('Synthetic control/access capacity fixtures reproducible:',len(outputs))
if __name__=='__main__':main()

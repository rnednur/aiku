"""Build advanced NR UL radio calculation fixtures, retaining exact v0.33 targets."""
from datetime import timedelta
from pathlib import Path
import argparse
import json
import runpy

from aiku.calculation import VERSION, PREFIX, load_pilot_contracts, calculate_evidence
from aiku.calculation_v036 import TARGETS,FIELDS,DEFS,GROUPS,CALC_PREFIX,SPECS,BY_UNIT

from aiku.integration import _digest,_key,compile_plan
from aiku.core import _stamp,PackError

ROOT=Path(__file__).resolve().parents[1];EX=ROOT/'examples';OUT=EX/'evidence-calculation-v036'
CTX={'vendor':'synthetic-fixture','product':'synthetic-fixture','software':'1.0.0','technology':'NR'}
SCOPE={'anchor_token':'synthetic-cell-a','cohort_token':'synthetic-ul-matched-cohort-a',
       'area_token':'synthetic-area-a','frequency_scope_token':'synthetic-ul-band-a',
       'measurement_context_token':'synthetic-ul-payload-context-a','direction':'UL',
       'window_start':'2026-12-22T11:45:00Z','window_end':'2026-12-22T12:00:00Z',
       'baseline_token':'synthetic-approved-ul-reference-a',
       'baseline_start':'2026-12-21T11:45:00Z','baseline_end':'2026-12-21T12:00:00Z'}
PREVIOUS=runpy.run_path(str(ROOT/'scripts/build_ul_calculation_v035.py'))
CRITERIA={**PREVIOUS['CRITERIA'],
 'temporal_adverse_share_floor':.3,'temporal_adverse_excess_floor':.2,
 'temporal_payload_drop_floor':.3,'secondary_prior_share_floor':.2,
 'secondary_uncompensated_floor':.5,'branch_disparity_db':4,'temporal_link_difference_db':3,
}
FIELD_DEFS={k:{**PREVIOUS['FIELD_DEFS'].get(k,{}),**DEFS.get(k,{})} for k in FIELDS}
SEMANTICS=dict(PREVIOUS['SEMANTICS'])
for group,codes in GROUPS.items():
    SEMANTICS.update({group+'_context':'Exact independently qualified UL observation population and measurement/comparator semantics for '+group+'.',
                      group+'_lineage':'Unique aligned per-bin independently reconciled observation identity for '+group+'.',
                      group+'_complete':'Complete independent matched qualified UL observation for '+group+'; actual identity and outcome completeness resolved upstream.'})
SCENARIOS=(*BY_UNIT,'normal','incomplete')
def build():
    packs,routes,catalog=load_pilot_contracts(ROOT/'knowledge/packs/nr-ul-throughput',
                    EX/'evidence-bindings/nr-ul-throughput-v023-catalog.yaml',EX/'capabilities/telecom-v0.9.yaml')
    pack=next(iter(packs.values()))
    sources={_key(s):s for s in catalog['sources']};caps={c['id']:c for c in catalog['capabilities']}
    required=sorted({_key(s) for uid,eid in TARGETS for s in routes[uid][eid]['source_contracts']})
    document={'id':'synthetic.calc.v036.normalization','version':'0.9.0',
              'title':'Invented normalized UL calculation fixture definition','access':'synthetic_fixture'}
    overlay={'schema_version':'0.1','mode':'synthetic','overlay_id':'synthetic.ul.calculation.overlay.v036',
             'version':'0.9.0','context':CTX,'documents':[document],'source_mappings':[],'evidence_mappings':[]}
    request={'schema_version':'0.1','mode':'synthetic','observation_id':'synthetic-ul-calculation-demo-v036',
             'as_of':'2026-12-22T12:05:00Z','overlay':{'id':overlay['overlay_id'],'version':'0.9.0'},'context':CTX,'requests':[]}
    definition={'schema_version':'0.1','mode':'synthetic','definition_id':'synthetic.ul.calculation.definition.v036',
                'version':'0.9.0','catalog':{'id':catalog['catalog_id'],'version':catalog['version']},
                'criteria':{'id':'synthetic.ul.illustrative.criteria.v036','version':'0.9.0','values':CRITERIA},
                'sources':[],'targets':[]}
    for k in required:
        pin={'id':k[0],'version':k[1]};code=k[0].removeprefix(PREFIX)
        definition['sources'].append({'source':pin,'contract_digest':_digest(sources[k])})
        overlay['source_mappings'].append({'source':pin,'document':{'id':document['id'],'version':'0.9.0'},
            'locator':'invented UL normalization fields, '+code,'native_fields':[
             {'id':'synthetic.calc.'+code+'.'+field,'kind':'record' if spec[1] in ('rsrp','ms_samples','integer_vector','bounded_numeric_vector','fraction_samples','binary_vector') else 'aggregate',
              'unit':spec[0],'semantics':FIELD_DEFS.get(code,{}).get(field,('', '',SEMANTICS.get(field)))[2]} for field,spec in FIELDS[code].items()],
            'normalization_notes':'Fabricated prequalified UL records, not native vendor counters, physical queries or operator policy.'})
    for (uid,eid),calc in TARGETS.items():
        unit=pack.units[uid];predicate=next(e for e in unit['evidence'] if e['id']==eid);route=routes[uid][eid]
        pin={'id':CALC_PREFIX+calc,'version':VERSION}
        definition['targets'].append({'unit_id':uid,'unit_revision':unit['revision'],'evidence_id':eid,
                          'route_digest':_digest(route),'predicate_digest':_digest(predicate),
                          'capability_digest':_digest(caps[route['capability_id']]),'calculator':pin})
        overlay['evidence_mappings'].append({'unit_id':uid,'unit_revision':unit['revision'],'evidence_id':eid,
            'route':route,'harness_recipe':pin})
        request['requests'].append({'request_id':'synthetic-'+uid+'-'+eid,'unit_id':uid,'unit_revision':unit['revision'],'evidence_id':eid,'scope':SCOPE})
    definition['overlay_digest']=_digest(overlay)
    plan=compile_plan(overlay,request,packs,routes)
    outputs={'definition.json':definition,'overlay.json':overlay,'request.json':request};summary={}
    for scenario in SCENARIOS:
        snapshot=make_snapshot(scenario,plan,definition)
        report=calculate_evidence(definition,snapshot,overlay,request,packs,routes,catalog)
        outputs[scenario+'.json']=snapshot
        summary[scenario]={'predicate_states':{t['unit_id']+'/'+t['evidence_id']:t['state'] for t in report['traces']},
                           'fully_supported':sorted(a['unit_id'] for a in report['replay']['assessments'] if a['all_required_supported']),
                           'result_counts':{s:sum(t['state']==s for t in report['traces']) for s in ('supported','refuted','unknown')}}
    outputs['expected-summary.json']=summary
    return outputs

def make_snapshot(scenario,plan,definition):
    snapshot={'schema_version':'0.1','mode':'synthetic','snapshot_id':'synthetic-v036-'+scenario,
              'plan_digest':plan['plan_digest'],'definition_digest':_digest(definition),'context':CTX,'sources':[]}
    for source in definition['sources']:
        code=source['source']['id'].removeprefix(PREFIX)
        if scenario=='incomplete' and code in ('asset','mob','ctrl','harq','paths'):continue
        entry={**source,'scope':SCOPE,'observed_at':'2026-12-22T12:01:00Z','trace_token':'synthetic-v036-'+scenario+'-'+code+'-trace','records':[]}
        for phase,start in [('current',SCOPE['window_start']),('baseline',SCOPE['baseline_start'])]:
            for i in range(3):
                when=_stamp(start)+timedelta(seconds=300*i);end=when+timedelta(seconds=300)
                values=records(scenario,phase,i)[code]
                assert values.keys()==FIELDS[code].keys(),(code,values.keys()^FIELDS[code].keys())
                entry['records'].append({'phase':phase,'start':when.isoformat().replace('+00:00','Z'),
                    'end':end.isoformat().replace('+00:00','Z'),'quality':'qualified',
                    'values':{f:{'unit':FIELDS[code][f][0],'value':v} for f,v in values.items()}})
        snapshot['sources'].append(entry)
    return snapshot

def records(scenario,phase,i):
    cur=phase=='current'
    r=PREVIOUS['records']('normal',phase,i)
    token=lambda x:'synthetic-v036-'+x
    for code in FIELDS:r.setdefault(code,{})
    for group,codes in GROUPS.items():
        for code in codes:r[code].update({group+'_context':token(group+'-ul-scope'),group+'_lineage':token(group+'-'+phase+'-'+str(i)),group+'_complete':True})
    impaired=cur and scenario not in ('normal','incomplete')
    if impaired:r['rate']['unique_payload_bytes']=750000000
    for op,(codes,outcome,population,adverse,mode) in SPECS.items():
        active=impaired and op in BY_UNIT.get(scenario,())
        n=10
        for s in ('a',) if mode=='share' else ('a','b'):
            prefix=op+'_'+s+'_'
            for code in codes:r[code][prefix+'eligible']=n
            bad=8 if active and s=='a' else 1
            if mode=='payload':bad=n
            r[outcome].update({prefix+'adverse':bad,prefix+'other':n-bad,prefix+'unresolved':0})
            if mode=='payload':r[outcome][prefix+'bytes']=250000 if active and s=='a' else 500000
        if mode=='payload':
            for code in codes:r[code][op+'_interval_ms']=1000
        if op=='branch_asymmetry':
            r['rf'][op+'_difference_db']=[6]*(8 if active else 1)+[1]*(2 if active else 9)
        if op=='combining_loss_align':
            r['rf'][op+'_a_gain_db']=[1 if active else 6]*n
            r['rf'][op+'_b_gain_db']=[6]*n
        if op=='sul_link_comparison':
            r['rf'][op+'_a_sinr_db']=[4 if active else 10]*n
            r['rf'][op+'_b_sinr_db']=[10]*n
            r['power'][op+'_a_margin_db']=[1 if active else 6]*n
            r['power'][op+'_b_margin_db']=[6]*n
    lost=cur and scenario=='secondary-leg-loss'
    for code in ('paths','rate'):
        r[code].update(secondary_leg_identity=token('secondary-path'),secondary_leg_seconds=300,
            secondary_leg_total_bytes=750000000 if lost else 1500000000,
            secondary_leg_secondary_bytes=0 if lost else 750000000,
            secondary_leg_surviving_bytes=750000000,secondary_leg_unresolved_bytes=0)
    return r

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--check',action='store_true');args=ap.parse_args()
    outputs=build()
    for name,data in outputs.items():
        path=OUT/name;rendered=json.dumps(data,indent=None if 'snapshot_id' in data else 2,allow_nan=False)+'\n'
        if args.check:
            if path.read_text()!=rendered:raise PackError('Stale synthetic UL fixture: '+name)
        else:path.write_text(rendered)
    print('Synthetic UL receiver/control/temporal fixtures reproducible:',len(outputs))
if __name__=='__main__':main()

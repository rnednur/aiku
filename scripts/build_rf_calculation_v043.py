"""Generate independent directional synthetic RF coverage fixture replays."""
from datetime import timedelta
from pathlib import Path
import argparse
import json
from aiku.calculation import VERSION,PREFIX,load_pilot_contracts,calculate_evidence
from aiku.calculation_v043 import TARGETS,FIELDS,DEFS,GROUPS,G_FIELDS,CALC_PREFIX,SLUGS
from aiku.integration import _digest,_key,compile_plan
from aiku.core import _stamp,PackError
ROOT=Path(__file__).resolve().parents[1];EX=ROOT/'examples';OUT=EX/'evidence-calculation-v043'
CTX={'vendor':'synthetic-fixture','product':'synthetic-fixture','software':'1.0.0','technology':'NR'}
SCOPE={'anchor_token':'synthetic-cell-a','cohort_token':'synthetic-matched-rf-cohort','area_token':'synthetic-area-a',
       'frequency_scope_token':'synthetic-band-a','measurement_context_token':'synthetic-rf-context-a',
       'window_start':'2026-12-23T11:45:00Z','window_end':'2026-12-23T12:00:00Z',
       'baseline_token':'synthetic-approved-rf-reference-a',
       'baseline_start':'2026-12-22T11:45:00Z','baseline_end':'2026-12-22T12:00:00Z'}
CRITERIA={'bin_seconds':300,'min_events':6,'sustained_bin_fraction':.66,'deficit_increase':.2,
          'confounder_max':.1,'adverse_floor':.6,'decrement_db':8,'survey_tolerance_db':2,
          'geometry_delta_m':3,'max_sampling_gap_m':30,'min_gap_m':50,'ul_power_margin_db':2,'interference_rise_db':3}
FIELD_DEFS=DEFS
SEMANTICS={'comparison_eligible':'Independently qualified matched observation scope and comparison eligibility.',
           'baseline_approved':'Independently approved applicable matched baseline.'}
for op,codes in GROUPS.items():
    SEMANTICS.update({op+'_context':'Exact independently qualified observation population and measurement criteria for '+op+'.',
     op+'_lineage':'Unique aligned per-bin independently reconciled observation identity for '+op+'.',
     op+'_complete':'Complete independently reconciled qualified actual observation of '+op+'.'})
SCENARIOS=(*SLUGS,'normal','normal-ul','incomplete')
VERSION_DEF='0.16.0'
def build():
    packs,routes,catalog=load_pilot_contracts(ROOT/'knowledge/packs/nr-rf-coverage',EX/'evidence-bindings/nr-rf-coverage-v023-catalog.yaml',EX/'capabilities/telecom-v0.9.yaml')
    pack=next(iter(packs.values()));sources={_key(s):s for s in catalog['sources']};caps={c['id']:c for c in catalog['capabilities']}
    required=sorted({_key(s) for uid,eid in TARGETS for s in routes[uid][eid]['source_contracts']})
    document={'id':'synthetic.calc.v043.normalization','version':VERSION_DEF,'title':'Invented normalized rf calculation fixture definition','access':'synthetic_fixture'}
    overlay={'schema_version':'0.1','mode':'synthetic','overlay_id':'synthetic.rf.calculation.overlay.v043','version':VERSION_DEF,
       'context':CTX,'documents':[document],'source_mappings':[],'evidence_mappings':[]}
    definition={'schema_version':'0.1','mode':'synthetic','definition_id':'synthetic.rf.calculation.definition.v043',
       'version':VERSION_DEF,'catalog':{'id':catalog['catalog_id'],'version':catalog['version']},
       'criteria':{'id':'synthetic.rf.illustrative.criteria.v043','version':VERSION_DEF,'values':CRITERIA},'sources':[],'targets':[]}
    for k in required:
        pin={'id':k[0],'version':k[1]};code=k[0].removeprefix(PREFIX)
        definition['sources'].append({'source':pin,'contract_digest':_digest(sources[k])})
        overlay['source_mappings'].append({'source':pin,'document':{'id':document['id'],'version':VERSION_DEF},
          'locator':'invented rf normalization fields, '+code,'native_fields':[
          {'id':'synthetic.calc.'+code+'.'+field,'kind':'record' if spec[1] in ('ms_samples','integer_vector','bounded_numeric_vector','binary_vector','rsrp') else 'aggregate',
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
        scope={**SCOPE,'direction':direction};request={'schema_version':'0.1','mode':'synthetic','observation_id':'synthetic-rf-calculation-v043-'+direction.lower(),
            'as_of':'2026-12-23T12:05:00Z','overlay':{'id':overlay['overlay_id'],'version':VERSION_DEF},'context':CTX,'requests':[]}
        for uid,eid in TARGETS:
            request['requests'].append({'request_id':'synthetic-'+uid+'-'+eid,'unit_id':uid,'unit_revision':pack.units[uid]['revision'],'evidence_id':eid,'scope':scope})
        requests[direction]=request;plans[direction]=compile_plan(overlay,request,packs,routes);outputs['request-'+direction.lower()+'.json']=request
    summary={}
    for scenario in SCENARIOS:
        direction='UL' if scenario in ('uplink-coverage','normal-ul') else 'DL';snapshot=make_snapshot(scenario,plans[direction],definition,direction)
        report=calculate_evidence(definition,snapshot,overlay,requests[direction],packs,routes,catalog)
        outputs[scenario+'.json']=snapshot
        summary[scenario]={'direction':direction,'predicate_states':{t['unit_id']+'/'+t['evidence_id']:t['state'] for t in report['traces']},
            'fully_supported':sorted(a['unit_id'] for a in report['replay']['assessments'] if a['all_required_supported']),
            'result_counts':{s:sum(t['state']==s for t in report['traces']) for s in ('supported','refuted','unknown')}}
    outputs['expected-summary.json']=summary;return outputs
def make_snapshot(scenario,plan,definition,direction):
    scope={**SCOPE,'direction':direction};snapshot={'schema_version':'0.1','mode':'synthetic','snapshot_id':'synthetic-v043-'+scenario,
        'plan_digest':plan['plan_digest'],'definition_digest':_digest(definition),'context':CTX,'sources':[]}
    populated={(phase,i):records(scenario,phase,i) for phase in ('current','baseline') for i in range(3)}
    for source in definition['sources']:
        code=source['source']['id'].removeprefix(PREFIX)
        if scenario=='incomplete' and code in ('rf','survey','measurement','model','availability','service'):continue
        entry={**source,'scope':scope,'observed_at':'2026-12-23T12:01:00Z','trace_token':'synthetic-v043-'+scenario+'-'+code+'-trace','records':[]}
        for phase,start in [('current',scope['window_start']),('baseline',scope['baseline_start'])]:
            for i in range(3):
                when=_stamp(start)+timedelta(seconds=300*i);end=when+timedelta(seconds=300)
                values=populated[phase,i][code];assert values.keys()==FIELDS[code].keys(),(code,values.keys()^FIELDS[code].keys())
                entry['records'].append({'phase':phase,'start':when.isoformat().replace('+00:00','Z'),'end':end.isoformat().replace('+00:00','Z'),
                    'quality':'qualified','values':{f:{'unit':FIELDS[code][f][0],'value':v} for f,v in values.items()}})
        snapshot['sources'].append(entry)
    return snapshot

def records(scenario,phase,i):
    active=lambda slug:phase=='current' and scenario==slug
    r={c:{} for c in FIELDS};r['ctx']={'comparison_eligible':True,'baseline_approved':True}
    token=lambda suffix:'synthetic-v043-'+suffix
    for op,codes in GROUPS.items():
        slug=op.rsplit('_',1)[0].replace('_','-') if op!='anomaly' else 'anomaly'
        on=active(slug)
        n=16 if slug=='high-band-eligibility' else 10
        direction='UL' if scenario in ('uplink-coverage','normal-ul') else 'DL'
        for c in codes:
            r[c].update({op+'_context':token(op+'-scope'),op+'_lineage':token(op+'-'+phase+'-'+str(i)),op+'_complete':True})
            for field in G_FIELDS[op][c]:
                name=field.removeprefix(op+'_');kind=FIELDS[c][field][1]
                # Fully resolved synthetic independent source observations; no
                # fabricated floor value standing in for unobserved reference power.
                if kind=='token':value=token(slug+'-ordered-cohort' if name=='id' else slug+'-approved-artifact-version' if name=='artifact' else direction+'-reference-signal')
                else:
                    defaults={'bad':0,'qualified':1,'matched':1,'confounder':0,'eligible':2,'assessed':2,'viable':2,
                        'reference':-85,'observed':-86,'tx_power':10,'tx_limit':23,'reference_viable':1,'observed_viable':1,
                        'rf_failure':0,'nonrf_failure':0,'near_depth':2,'deep_depth':12,
                        'lower_height':2,'upper_height':12,'lower_visible':2,'upper_visible':2,
                        'expected':2,'operational':2,'contributing':2,'missing':0,'present':1}
                    value=list(range(0,n*10,10)) if name=='distance' else [defaults[name]]*n
                    if op=='anomaly' and name=='bad':
                        value=[1]*8+[0]*2 if phase=='current' and scenario in SLUGS and (scenario!='high-band-eligibility' or c=='measurement') else [0]*n
                    if on:
                        if name in ('bad','rf_failure'):value=[1]*8+[0]*(n-8)
                        if name=='observed':value=[-101]*8+[-86]*(n-8)
                        if name=='observed_viable':value=[0]*8+[1]*(n-8)
                        if name=='viable':value=[0]*8+[2]*(n-8)
                        if name=='upper_visible':value=[1]*8+[2]*(n-8)
                        if slug=='indoor-system-gap' and name=='contributing':value=[0]*8+[2]*(n-8)
                        if slug in ('coverage-gap','corridor-gap') and op in ('coverage_gap_observation','corridor_gap_observation','corridor_gap_corroboration') and name=='bad':value=[0]+[1]*8+[0]
                        if slug=='redundancy-gap' and name=='viable':value=[1]*8+[2]*(n-8)
                    if slug=='high-band-eligibility':
                        if name=='eligible':value=[0]*8+[1]*8 if on else [1]*n
                        if name=='qualified' and op in ('high_band_eligibility_observation','high_band_eligibility_corroboration'):value=[0]*8+[1]*8 if on else [1]*n
                        if name=='missing':value=[1]*8+[0]*8 if on else [0]*n
                        if name=='present':value=[0]*8+[1]*8 if on else [1]*n
                    if slug=='uplink-coverage' and op=='uplink_coverage_discriminator' and name=='tx_power':value=[22]*8+[10]*2 if on else [10]*n
                    if slug=='uplink-coverage' and op=='uplink_coverage_discriminator' and name in ('reference','observed'):value=[-100]*n
                r[c][field]=value
    return r

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--check',action='store_true');args=ap.parse_args()
    outputs=build()
    for name,data in outputs.items():
        path=OUT/name;rendered=(json.dumps(data,separators=(',',':'),allow_nan=False) if 'snapshot_id' in data else json.dumps(data,indent=2,allow_nan=False))+'\n'
        if args.check:
            if path.read_text()!=rendered:raise PackError('Stale synthetic rf fixture: '+name)
        else:path.write_text(rendered)
    print('Synthetic foundational RF fixtures reproducible:',len(outputs))
if __name__=='__main__':main()

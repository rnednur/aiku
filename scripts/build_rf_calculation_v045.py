"""Generate independent directional synthetic RF coverage fixture replays."""
from datetime import timedelta
from pathlib import Path
import argparse
import json
import runpy
from aiku.calculation import VERSION,PREFIX,load_pilot_contracts,calculate_evidence
from aiku.calculation_v045 import TARGETS,FIELDS,DEFS,GROUPS,G_FIELDS,CALC_PREFIX,SLUGS,NEW_SLUGS
from aiku.integration import _digest,_key,compile_plan
from aiku.core import _stamp,PackError
ROOT=Path(__file__).resolve().parents[1];EX=ROOT/'examples';OUT=EX/'evidence-calculation-v045'
CTX={'vendor':'synthetic-fixture','product':'synthetic-fixture','software':'1.0.0','technology':'NR'}
SCOPE={'anchor_token':'synthetic-cell-a','cohort_token':'synthetic-matched-rf-cohort','area_token':'synthetic-area-a',
       'frequency_scope_token':'synthetic-band-a','measurement_context_token':'synthetic-rf-context-a',
       'window_start':'2026-12-23T11:45:00Z','window_end':'2026-12-23T12:00:00Z',
       'baseline_token':'synthetic-approved-rf-reference-a',
       'baseline_start':'2026-12-22T11:45:00Z','baseline_end':'2026-12-22T12:00:00Z'}
PREVIOUS=runpy.run_path(str(ROOT/'scripts/build_rf_calculation_v044.py'))
CRITERIA={**PREVIOUS['CRITERIA'],'reference_spread_db':4,'adjacent_gap_khz':5000,
          'offchannel_gap_khz':10000,'max_clock_uncertainty_us':2,'phase_delta_us':5,
          'spectral_tolerance_khz':10,'max_episode_gap_s':25,'min_episodes':2}
FIELD_DEFS={c:{**PREVIOUS['FIELD_DEFS'].get(c,{}),**DEFS.get(c,{})} for c in FIELDS}
SEMANTICS=dict(PREVIOUS['SEMANTICS'])
for op,codes in GROUPS.items():
    SEMANTICS.update({op+'_context':'Exact independently qualified observation population and measurement criteria for '+op+'.',
     op+'_lineage':'Unique aligned per-bin independently reconciled observation identity for '+op+'.',
     op+'_complete':'Complete independently reconciled qualified actual observation of '+op+'.'})
SCENARIOS=(*NEW_SLUGS,'weak-indoor','uplink-coverage','azimuth-mismatch','reference-power-shift','normal','normal-ul','incomplete')
VERSION_DEF='0.18.0'
def build():
    packs,routes,catalog=load_pilot_contracts(ROOT/'knowledge/packs/nr-rf-coverage',EX/'evidence-bindings/nr-rf-coverage-v023-catalog.yaml',EX/'capabilities/telecom-v0.9.yaml')
    pack=next(iter(packs.values()));sources={_key(s):s for s in catalog['sources']};caps={c['id']:c for c in catalog['capabilities']}
    required=sorted({_key(s) for uid,eid in TARGETS for s in routes[uid][eid]['source_contracts']})
    document={'id':'synthetic.calc.v045.normalization','version':VERSION_DEF,'title':'Invented normalized rf calculation fixture definition','access':'synthetic_fixture'}
    overlay={'schema_version':'0.1','mode':'synthetic','overlay_id':'synthetic.rf.calculation.overlay.v045','version':VERSION_DEF,
       'context':CTX,'documents':[document],'source_mappings':[],'evidence_mappings':[]}
    definition={'schema_version':'0.1','mode':'synthetic','definition_id':'synthetic.rf.calculation.definition.v045',
       'version':VERSION_DEF,'catalog':{'id':catalog['catalog_id'],'version':catalog['version']},
       'criteria':{'id':'synthetic.rf.illustrative.criteria.v045','version':VERSION_DEF,'values':CRITERIA},'sources':[],'targets':[]}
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
        scope={**SCOPE,'direction':direction};request={'schema_version':'0.1','mode':'synthetic','observation_id':'synthetic-rf-calculation-v045-'+direction.lower(),
            'as_of':'2026-12-23T12:05:00Z','overlay':{'id':overlay['overlay_id'],'version':VERSION_DEF},'context':CTX,'requests':[]}
        for uid,eid in TARGETS:
            request['requests'].append({'request_id':'synthetic-'+uid+'-'+eid,'unit_id':uid,'unit_revision':pack.units[uid]['revision'],'evidence_id':eid,'scope':scope})
        requests[direction]=request;plans[direction]=compile_plan(overlay,request,packs,routes);outputs['request-'+direction.lower()+'.json']=request
    summary={}
    for scenario in SCENARIOS:
        direction='UL' if scenario in ('uplink-coverage','ul-interference','crosslink-interference','synchronization-mismatch','receiver-branch','normal-ul') else 'DL';snapshot=make_snapshot(scenario,plans[direction],definition,direction)
        report=calculate_evidence(definition,snapshot,overlay,requests[direction],packs,routes,catalog)
        outputs[scenario+'.json']=snapshot
        summary[scenario]={'direction':direction,'predicate_states':{t['unit_id']+'/'+t['evidence_id']:t['state'] for t in report['traces']},
            'fully_supported':sorted(a['unit_id'] for a in report['replay']['assessments'] if a['all_required_supported']),
            'result_counts':{s:sum(t['state']==s for t in report['traces']) for s in ('supported','refuted','unknown')}}
    for scenario,row in summary.items():
        intended=['nr.rf.'+scenario] if scenario in SLUGS else []
        if row['fully_supported']!=intended:
            raise PackError('Isolated synthetic scenario did not reconcile: '+scenario)
    outputs['expected-summary.json']=summary;return outputs
def make_snapshot(scenario,plan,definition,direction):
    scope={**SCOPE,'direction':direction};snapshot={'schema_version':'0.1','mode':'synthetic','snapshot_id':'synthetic-v045-'+scenario,
        'plan_digest':plan['plan_digest'],'definition_digest':_digest(definition),'context':CTX,'sources':[]}
    populated={(phase,i):records(scenario,phase,i) for phase in ('current','baseline') for i in range(3)}
    for source in definition['sources']:
        code=source['source']['id'].removeprefix(PREFIX)
        if scenario=='incomplete' and code in ('rf','survey','measurement','model','availability','service','asset','topo','interf','sync','sched'):continue
        entry={**source,'scope':scope,'observed_at':'2026-12-23T12:01:00Z','trace_token':'synthetic-v045-'+scenario+'-'+code+'-trace','records':[]}
        for phase,start in [('current',scope['window_start']),('baseline',scope['baseline_start'])]:
            for i in range(3):
                when=_stamp(start)+timedelta(seconds=300*i);end=when+timedelta(seconds=300)
                values=populated[phase,i][code];assert values.keys()==FIELDS[code].keys(),(code,values.keys()^FIELDS[code].keys())
                # Only the common anomaly gate and context consume baseline
                # records. Unused baseline values must not imply observation.
                if phase=='baseline':values={k:v for k,v in values.items() if code=='ctx' or k.startswith('anomaly_')}

                entry['records'].append({'phase':phase,'start':when.isoformat().replace('+00:00','Z'),'end':end.isoformat().replace('+00:00','Z'),
                    'quality':'qualified','values':{f:{'unit':FIELDS[code][f][0],'value':v} for f,v in values.items()}})
        snapshot['sources'].append(entry)
    return snapshot

def records(scenario,phase,i):
    ul=scenario in ('uplink-coverage','ul-interference','crosslink-interference','synchronization-mismatch','receiver-branch','normal-ul')
    previous_case=scenario if scenario in PREVIOUS['SLUGS'] else 'normal-ul' if ul else 'normal'
    r=PREVIOUS['records'](previous_case,phase,i)
    for c in FIELDS:r.setdefault(c,{})
    if phase=='current' and scenario in NEW_SLUGS:
        for c in ('rf','service','measurement'):
            r[c]['anomaly_bad']=[1]*8+[0]*2
    token=lambda suffix:'synthetic-v045-'+suffix
    for op,codes in GROUPS.items():
        if op in PREVIOUS['GROUPS']:continue
        slug=op.rsplit('_',1)[0].replace('_','-');on=phase=='current' and scenario==slug
        n=16 if slug in ('intermodulation','intermittent-interference') else 10
        for c in codes:
            r[c].update({op+'_context':token(op+'-scope'),op+'_lineage':token(op+'-'+phase+'-'+str(i)),op+'_complete':True})
            for field in G_FIELDS[op][c]:
                name=field.removeprefix(op+'_');kind=FIELDS[c][field][1]
                if kind=='token':
                    value=token(slug+'-'+name)
                    if name=='id':value=token(slug+'-ordered-cohort')
                    if name in ('observation_site','observation_interval','artifact'):value=token(slug+'-'+c+'-'+name)
                    if name=='calibration' and slug=='intermittent-interference':value=token(slug+'-'+c+'-calibration')
                else:
                    defaults={'qualified':1,'matched':1,'confounder':0,'coupling':0,'response':0,'corroborated':0,'ambiguity':0,
                       'victim_count':10,'source_count':2,'overlap_count':2,'grid_count':20,'nonoverlap_count':8,
                       'clock_uncertainty':1,'phase_offset':1,'phase_uncertainty':1,
                       'primary_power':-80,'competitor_a_power':-95,'competitor_b_power':-100,'clear_count':1,'crowded_count':1,
                       'victim_low':3490000,'victim_high':3500000,'source_low':3500200,'source_high':3510000,
                       'tx_limit':23,'actual_victim':2,'actual_source':2,'intended_victim':2,'intended_source':2,
                       'candidate_count':3,'assessed_count':3,'energy_events':4,'explained_events':4,
                       'f_a':3500000,'f_b':3510000,'coef_a':2,'coef_b':-1,'feature_khz':3490500,
                       'source_a_active':1,'source_b_active':0,'expected_delta':0}
                    pair_defaults={'desired':-85,'quality':12,'cochannel':-100,'adjacent':-100,'ul_energy':-100,
                        'overlap_energy':-100,'unexplained':-100,'feature_energy':-100,'offchannel':-100,'inband':-100,
                        'noise':-100,'tx':12,'phr':8,'allocation':10,'cochannel_load':.4,'gain':20,'activity':.1,
                        'branch_a':-90,'branch_b':-90,'branch_a_quality':12,'branch_b_quality':12,'undesired':-100,'burst_energy':-100}
                    if name=='sample_time':value=list(range(0,10*n,10))
                    elif name.endswith(('_reference','_observed')):value=[pair_defaults[name.rsplit('_',1)[0]]]*n
                    else:value=[defaults[name]]*n
                    if slug=='receiver-blocking' and name in ('source_low','source_high'):value=[3520000 if name=='source_low' else 3522000]*n
                    if slug=='intermodulation' and name=='source_b_active':value=[1]*8+[0]*8
                    if on:
                        changed={}
                        if slug=='cochannel-interference':changed={'cochannel_observed':-92,'quality_observed':4,'source_count':8,'overlap_count':8}
                        elif slug=='reference-pollution':changed={'competitor_a_power':-81,'competitor_b_power':-83,'crowded_count':3,'quality_observed':4,'source_count':8,'overlap_count':8,'ambiguity':1}
                        elif slug=='adjacent-interference':changed={'adjacent_observed':-90,'quality_observed':4,'coupling':1}
                        elif slug=='ul-interference':changed={'ul_energy_observed':-91,'quality_observed':3,'source_count':8,'overlap_count':8}
                        elif slug=='crosslink-interference':changed={'source_count':8,'overlap_count':8,'nonoverlap_count':2,'actual_source':1,'overlap_energy_observed':-92}
                        elif slug=='synchronization-mismatch':changed={'phase_offset':20,'source_count':8,'overlap_count':8,'actual_source':1,'overlap_energy_observed':-91}
                        elif slug=='external-interference':changed={'unexplained_observed':-90,'quality_observed':4,'energy_events':10,'explained_events':2,'feature_energy_observed':-90}
                        elif slug=='receiver-blocking':changed={'offchannel_observed':-80,'quality_observed':4,'response':1}
                        elif slug=='intermodulation':changed={'feature_khz':3490005,'feature_energy_observed':-90,'corroborated':1}
                        elif slug=='noise-floor-shift':changed={'noise_observed':-92,'quality_observed':4}
                        elif slug=='receiver-branch':changed={'branch_a_observed':-100,'branch_a_quality_observed':3}
                        elif slug=='intermittent-interference':
                            # Actual ordered bounded elevated intervals: 1..4, 9..12.
                            if name in ('burst_energy_observed','quality_observed'):
                                value=[(-90 if name=='burst_energy_observed' else 3) if j in (*range(1,5),*range(9,13)) else value[j] for j in range(n)]
                        if name in changed:
                            if slug=='intermodulation' and name=='feature_energy_observed':value=[changed[name]]*8+value[8:]
                            elif slug=='intermodulation':value=[changed[name]]*n
                            else:value=[changed[name]]*8+value[8:]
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
    print('Synthetic RF interference fixtures reproducible:',len(outputs))
if __name__=='__main__':main()

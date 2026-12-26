"""Generate independent directional synthetic RF coverage fixture replays."""
from datetime import timedelta
from pathlib import Path
import argparse
import json
import runpy
from aiku.calculation import VERSION,PREFIX,load_pilot_contracts,calculate_evidence
from aiku.calculation_v044 import TARGETS,FIELDS,DEFS,GROUPS,G_FIELDS,CALC_PREFIX,SLUGS,NEW_SLUGS
from aiku.integration import _digest,_key,compile_plan
from aiku.core import _stamp,PackError
ROOT=Path(__file__).resolve().parents[1];EX=ROOT/'examples';OUT=EX/'evidence-calculation-v044'
CTX={'vendor':'synthetic-fixture','product':'synthetic-fixture','software':'1.0.0','technology':'NR'}
SCOPE={'anchor_token':'synthetic-cell-a','cohort_token':'synthetic-matched-rf-cohort','area_token':'synthetic-area-a',
       'frequency_scope_token':'synthetic-band-a','measurement_context_token':'synthetic-rf-context-a',
       'window_start':'2026-12-23T11:45:00Z','window_end':'2026-12-23T12:00:00Z',
       'baseline_token':'synthetic-approved-rf-reference-a',
       'baseline_start':'2026-12-22T11:45:00Z','baseline_end':'2026-12-22T12:00:00Z'}
PREVIOUS=runpy.run_path(str(ROOT/'scripts/build_rf_calculation_v043.py'))
CRITERIA={**PREVIOUS['CRITERIA'],'footprint_delta_m':200,'dominance_margin_db':3,
          'angle_delta_deg':4,'angular_match_deg':5,'residual_improvement_db':5,
          'loss_delta_db':5,'quality_delta_db':5,'power_change_db':3,'better_margin_db':6,
          'service_stability_fraction':.1,'outage_fraction':.6,'resource_overlap_floor':.6}
FIELD_DEFS={c:{**PREVIOUS['FIELD_DEFS'].get(c,{}),**DEFS.get(c,{})} for c in FIELDS}
SEMANTICS=dict(PREVIOUS['SEMANTICS'])
for op,codes in GROUPS.items():
    SEMANTICS.update({op+'_context':'Exact independently qualified observation population and measurement criteria for '+op+'.',
     op+'_lineage':'Unique aligned per-bin independently reconciled observation identity for '+op+'.',
     op+'_complete':'Complete independently reconciled qualified actual observation of '+op+'.'})
SCENARIOS=(*NEW_SLUGS,'weak-indoor','uplink-coverage','high-band-eligibility','normal','normal-ul','incomplete')
VERSION_DEF='0.17.0'
def build():
    packs,routes,catalog=load_pilot_contracts(ROOT/'knowledge/packs/nr-rf-coverage',EX/'evidence-bindings/nr-rf-coverage-v023-catalog.yaml',EX/'capabilities/telecom-v0.9.yaml')
    pack=next(iter(packs.values()));sources={_key(s):s for s in catalog['sources']};caps={c['id']:c for c in catalog['capabilities']}
    required=sorted({_key(s) for uid,eid in TARGETS for s in routes[uid][eid]['source_contracts']})
    document={'id':'synthetic.calc.v044.normalization','version':VERSION_DEF,'title':'Invented normalized rf calculation fixture definition','access':'synthetic_fixture'}
    overlay={'schema_version':'0.1','mode':'synthetic','overlay_id':'synthetic.rf.calculation.overlay.v044','version':VERSION_DEF,
       'context':CTX,'documents':[document],'source_mappings':[],'evidence_mappings':[]}
    definition={'schema_version':'0.1','mode':'synthetic','definition_id':'synthetic.rf.calculation.definition.v044',
       'version':VERSION_DEF,'catalog':{'id':catalog['catalog_id'],'version':catalog['version']},
       'criteria':{'id':'synthetic.rf.illustrative.criteria.v044','version':VERSION_DEF,'values':CRITERIA},'sources':[],'targets':[]}
    for k in required:
        pin={'id':k[0],'version':k[1]};code=k[0].removeprefix(PREFIX)
        definition['sources'].append({'source':pin,'contract_digest':_digest(sources[k])})
        overlay['source_mappings'].append({'source':pin,'document':{'id':document['id'],'version':VERSION_DEF},
          'locator':'invented rf normalization fields, '+code,'native_fields':[
          {'id':'synthetic.calc.'+code+'.'+field,'kind':'record' if spec[1] in ('ms_samples','integer_vector','bounded_numeric_vector','binary_vector','rsrp','fraction_samples') else 'aggregate',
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
        scope={**SCOPE,'direction':direction};request={'schema_version':'0.1','mode':'synthetic','observation_id':'synthetic-rf-calculation-v044-'+direction.lower(),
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
    scope={**SCOPE,'direction':direction};snapshot={'schema_version':'0.1','mode':'synthetic','snapshot_id':'synthetic-v044-'+scenario,
        'plan_digest':plan['plan_digest'],'definition_digest':_digest(definition),'context':CTX,'sources':[]}
    populated={(phase,i):records(scenario,phase,i) for phase in ('current','baseline') for i in range(3)}
    for source in definition['sources']:
        code=source['source']['id'].removeprefix(PREFIX)
        if scenario=='incomplete' and code in ('rf','survey','measurement','model','availability','service','asset','topo'):continue
        entry={**source,'scope':scope,'observed_at':'2026-12-23T12:01:00Z','trace_token':'synthetic-v044-'+scenario+'-'+code+'-trace','records':[]}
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
    previous_case=scenario if scenario in (*PREVIOUS['SLUGS'],'normal-ul') else 'normal'
    r=PREVIOUS['records'](previous_case,phase,i)
    for c in FIELDS:r.setdefault(c,{})
    if phase=='current' and scenario in NEW_SLUGS:
        for c in ('rf','service','measurement'):
            # Identity/reference-power shifts can be observation discrepancies
            # without independently established adverse customer service.
            if scenario in ('sector-identity-mismatch','height-mismatch','reference-power-shift') and c=='service':continue
            r[c]['anomaly_bad']=[1]*8+[0]*2
    token=lambda suffix:'synthetic-v044-'+suffix
    for op,codes in GROUPS.items():
        if op in PREVIOUS['GROUPS']:continue
        slug=op.rsplit('_',1)[0].replace('_','-')
        on=phase=='current' and scenario==slug
        n=10
        for c in codes:
            r[c].update({op+'_context':token(op+'-scope'),op+'_lineage':token(op+'-'+phase+'-'+str(i)),op+'_complete':True})
            for field in G_FIELDS[op][c]:
                name=field.removeprefix(op+'_');kind=FIELDS[c][field][1]
                if kind=='token':
                    value=token(slug+'-'+name)
                    if name=='id':value=token(slug+'-ordered-cohort')
                    if slug=='sector-identity-mismatch' and name in ('expected_a','expected_b','actual_a','actual_b'):
                        side=name[-1]
                        if on and name.startswith('actual'):side='b' if side=='a' else 'a'
                        value=token('identity-panel-'+side)
                else:
                    defaults={'bad':0,'qualified':1,'matched':1,'confounder':0,'eligible':2,'assessed':2,'viable':2,
                       'reference':-85,'observed':-86,'reference_viable':1,'observed_viable':1,
                       'expected_extent':1000,'observed_extent':1000,'target_power':-95,'local_power':-85,
                       'intended':1,'planned':350,'actual':350,'uncertainty':1,'reference_heading':350,'observed_heading':350,
                       'modeled_height':30,'actual_height':30,'uncertainty_m':1,'measured':-90,'original_prediction':-90,'corrected_prediction':-90,
                       'signature_a':20,'signature_b':200,'design_a':20,'design_b':200,'alternate_a':200,'alternate_b':20,
                       'expected_loss':1,'actual_loss':1,'control_reference':-85,'control_observed':-85,
                       'branch_a_power':-30,'branch_b_power':-30,'expected_branch_delta':0,'a_quality_delta':0,'b_quality_delta':0,
                       'configured_before':10,'configured_after':10,'quality_before':12,'quality_after':12,'reference_rate':50,'observed_rate':50,
                       'outage_start':0,'outage_end':0,'impact_start':0,'impact_end':0,'moved':0,'no_service':0,
                       'serving_power':-80,'alternate_power':-90,'repeat_serving':-80,'repeat_alternate':-90,
                       'approved_max':2,'required_overlap':2,'resource_overlap':.8,'required_extent':50}
                    value=list(range(0,n*10,10)) if name=='distance' else [defaults[name]]*n
                    if slug=='downtilt-mismatch' and name in ('planned','actual','reference_heading','observed_heading'):value=[5]*n
                    if slug=='excess-overlap' and name in ('eligible','assessed'):value=[3]*n
                    if on:
                        changed={}
                        if slug=='overshoot':
                            changed={'observed_extent':1600,'target_power':-82}
                        elif slug=='undershoot':
                            changed={'observed_extent':600,'viable':0,'bad':1}
                        elif slug=='azimuth-mismatch':
                            changed={'actual':10,'observed_heading':10}
                        elif slug=='downtilt-mismatch':
                            changed={'actual':12,'observed_heading':12}
                        elif slug=='height-mismatch':
                            changed={'actual_height':45,'original_prediction':-75,'corrected_prediction':-89}
                        elif slug=='sector-identity-mismatch':
                            changed={'signature_a':200,'signature_b':20}
                        elif slug=='tx-path-loss':
                            changed={'actual_loss':9,'observed':-101}
                        elif slug=='branch-imbalance':
                            changed={'branch_a_power':-20,'b_quality_delta':-8}
                        elif slug=='reference-power-shift':
                            changed={'configured_after':16,'observed':-79}
                        elif slug=='unavailable-layer':
                            changed={'outage_end':270,'impact_start':30,'impact_end':250,'observed_viable':0,'moved':1}
                        elif slug=='dominance-tie':
                            changed={'alternate_power':-81,'repeat_alternate':-82,'bad':1}
                        elif slug=='excess-overlap':
                            changed={'viable':3,'bad':1}
                        elif slug=='insufficient-overlap':
                            changed={'viable':1,'bad':1}
                        elif slug=='better-neighbor':
                            changed={'alternate_power':-70,'bad':1}
                        if name in changed:
                            # Exact complete cohorts, 8 affected of 10, except
                            # the contiguous transition and effective setting.
                            if slug in ('insufficient-overlap','reference-power-shift','azimuth-mismatch','downtilt-mismatch','height-mismatch','sector-identity-mismatch'):
                                value=[changed[name]]*n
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
    print('Synthetic RF footprint fixtures reproducible:',len(outputs))
if __name__=='__main__':main()

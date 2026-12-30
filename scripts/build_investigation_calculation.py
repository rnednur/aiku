"""Generate or expand digest-pinned synthetic investigation snapshots for a release."""
from datetime import timedelta
from functools import lru_cache
from pathlib import Path
import argparse
import importlib
import json
from aiku.calculation import VERSION,PREFIX,load_pilot_contracts,calculate_evidence
from aiku.integration import _digest,_key,compile_plan
from aiku.core import _stamp,PackError,load_pack
ROOT=Path(__file__).resolve().parents[1];EX=ROOT/'examples'
CTX={'vendor':'synthetic-fixture','product':'synthetic-fixture','software':'1.0.0','technology':'NR'}
SCOPE={'anchor_token':'synthetic-serving-cell','cohort_token':'synthetic-independent-investigation-fixture-populations','area_token':'synthetic-service-area',
       'frequency_scope_token':'synthetic-investigation-resource','measurement_context_token':'synthetic-procedure-context',
       'window_start':'2026-12-23T11:45:00Z','window_end':'2026-12-23T12:00:00Z',
       'baseline_token':'synthetic-approved-investigation-reference','baseline_start':'2026-12-22T11:45:00Z','baseline_end':'2026-12-22T12:00:00Z'}
def registry(release):return importlib.import_module('aiku.calculation_v'+str(release).zfill(3)).R
def output_folder(release):return EX/('evidence-calculation-v'+str(release).zfill(3))
@lru_cache(maxsize=1)
def load():return load_pilot_contracts(ROOT/'knowledge/packs/investigation-intelligence',EX/'evidence-bindings/investigation-intelligence-v027-catalog.yaml',EX/'capabilities/telecom-v0.13.yaml')
def schemas(release):
    r=registry(release);d=ROOT/'src/aiku/schemas';base=json.loads((d/'calculation-definition-v043.schema.json').read_text())
    base['$id']='urn:aiku:0.'+str(release)+':calculation-definition';v=base['properties']['criteria']['properties']['values']
    props={}
    for k,value in r.criteria.items():
        if k in ('sustained_bin_fraction','adverse_floor','deficit_increase','admission_pressure','loss_fraction'):
            props[k]={'type':'number','exclusiveMinimum':0,'maximum':1}
        elif k in ('bin_seconds','min_events','min_crossings'):props[k]={'type':'integer','minimum':1,'maximum':86400}
        else:props[k]={'type':'number','exclusiveMinimum':0,'maximum':10000000}
    v['required']=list(props);v['properties']=props;base['properties']['targets']['maxItems']=320
    base['properties']['sources']['maxItems']=max(34,len(r.fields))
    path=d/('calculation-definition-v'+str(release).zfill(3)+'.schema.json');path.write_text(json.dumps(base,indent=2)+'\n')
    base=json.loads((d/'calculation-snapshot-v046.schema.json').read_text());base['$id']='urn:aiku:0.'+str(release)+':calculation-snapshot'
    base['properties']['context']['properties']['technology']={'enum':['NR','LTE']}
    base['properties']['sources']['maxItems']=max(34,len(r.fields))
    base['properties']['sources']['items']['properties']['records']['items']['properties']['values']['maxProperties']=max(1024,max(map(len,r.fields.values())))
    (d/('calculation-snapshot-v'+str(release).zfill(3)+'.schema.json')).write_text(json.dumps(base,indent=2)+'\n')
def build_context(release,technology):
    from aiku.qos_calculation import family_for
    R=registry(release);packs,routes,catalog=load();F=family_for(R,packs,technology);targets=F['target_map'];version=F['definition_version'];label='v'+str(release).zfill(3)+('-lte' if technology=='LTE' else '')
    context={**CTX,'technology':technology};pack=next(iter(packs.values()));sources={_key(s):s for s in catalog['sources']};caps={c['id']:c for c in catalog['capabilities']}
    required=sorted({_key(s) for uid,eid in targets for s in routes[uid][eid]['source_contracts']})
    document={'id':'synthetic.calc.'+label+'.normalization','version':version,'title':'Invented normalized investigation calculation fixture definition','access':'synthetic_fixture'}
    overlay={'schema_version':'0.1','mode':'synthetic','overlay_id':'synthetic.investigation.calculation.overlay.'+label,'version':version,'context':context,'documents':[document],'source_mappings':[],'evidence_mappings':[]}
    definition={'schema_version':'0.1','mode':'synthetic','definition_id':'synthetic.investigation.calculation.definition.'+label,
        'version':version,'catalog':{'id':catalog['catalog_id'],'version':catalog['version']},
        'criteria':{'id':'synthetic.investigation.illustrative.criteria.'+label,'version':version,'values':R.criteria},'sources':[],'targets':[]}
    for k in required:
        pin={'id':k[0],'version':k[1]};code=k[0].removeprefix(PREFIX)
        definition['sources'].append({'source':pin,'contract_digest':_digest(sources[k])})
        overlay['source_mappings'].append({'source':pin,'document':{'id':document['id'],'version':version},
            'locator':'invented normalized investigation observations '+code,'native_fields':[
            {'id':'synthetic.calc.'+code+'.'+field,'kind':'record' if spec[1].endswith('vector') or spec[1] in ('rsrp','fraction_samples') else 'aggregate',
             'unit':spec[0],'semantics':R.defs.get(code,{}).get(field,'Independently verified comparison context or approved baseline.')} for field,spec in R.fields[code].items()],
             'normalization_notes':'Fabricated independently prequalified investigation observations; not vendor fields or queries.'})
    for (uid,eid),calc in targets.items():
        unit=pack.units[uid];predicate=next(e for e in unit['evidence'] if e['id']==eid);route=routes[uid][eid]
        pin={'id':F['calculator_prefix']+calc,'version':VERSION}
        definition['targets'].append({'unit_id':uid,'unit_revision':unit['revision'],'evidence_id':eid,'route_digest':_digest(route),'predicate_digest':_digest(predicate),
            'capability_digest':_digest(caps[route['capability_id']]),'calculator':pin})
        overlay['evidence_mappings'].append({'unit_id':uid,'unit_revision':unit['revision'],'evidence_id':eid,'route':route,'harness_recipe':pin})
    definition['overlay_digest']=_digest(overlay);outputs={'definition.json':definition,'overlay.json':overlay}
    requests={};plans={}
    for direction in ('DL','UL'):
        scope={**SCOPE,'direction':direction};request={'schema_version':'0.1','mode':'synthetic','observation_id':'synthetic-investigation-'+label+'-'+direction.lower(),
            'as_of':'2026-12-23T12:05:00Z','overlay':{'id':overlay['overlay_id'],'version':version},'context':context,'requests':[]}
        for uid,eid in targets:request['requests'].append({'request_id':'synthetic-'+uid+'-'+eid,'unit_id':uid,'unit_revision':pack.units[uid]['revision'],'evidence_id':eid,'scope':scope})
        requests[direction]=request;plans[direction]=compile_plan(overlay,request,packs,routes);outputs['request-'+direction.lower()+'.json']=request
    active=[slug for slug in R.slugs if ('invest.int.'+slug,'symptom') in targets]
    suffix='-lte' if technology=='LTE' else ''
    scenarios=('positive'+suffix,'positive-ul'+suffix,'normal'+suffix,'normal-ul'+suffix,'incomplete'+suffix)
    summary={};manifest={}
    for scenario in scenarios:
        direction='UL' if scenario.startswith(('positive-ul','normal-ul')) else 'DL'
        snap=make_snapshot(release,scenario,plans[direction],definition,direction)
        report=calculate_evidence(definition,snap,overlay,requests[direction],packs,routes,catalog)
        supported=sorted(a['unit_id'] for a in report['replay']['assessments'] if a['all_required_supported'])
        historical=set()
        off_direction=set()
        intended=sorted('invest.int.'+slug for slug in active if slug not in historical|off_direction) if scenario.startswith('positive') else []
        if supported!=intended:
            data={t['unit_id']+'/'+t['evidence_id']:(t['state'],t['reason']) for t in report['traces'] if t['unit_id'] in set(intended)-set(supported)}
            raise PackError('Synthetic investigation scenario '+scenario+' did not reconcile: '+str(supported)+' '+str(data))
        if scenario.startswith('positive'):
            for t in report['traces']:
                expected='unknown' if t['unit_id'].removeprefix('invest.int.') in off_direction and t['evidence_id']!='symptom' else 'supported'
                if t['state']!=expected:raise PackError('Positive predicate did not match direction: '+str(t['unit_id'])+'/'+t['evidence_id']+' '+t['reason'])
        store=False
        manifest[scenario]={'digest':_digest(snap),'snapshot_id':snap['snapshot_id'],'direction':direction,'technology':technology,'stored':store}
        if store:outputs[scenario+'.json']=snap
        summary[scenario]={'direction':direction,'fully_supported':supported,'predicate_states':{t['unit_id']+'/'+t['evidence_id']:t['state'] for t in report['traces']},
            'result_counts':{s:sum(t['state']==s for t in report['traces']) for s in ('supported','refuted','unknown')}}
    outputs['expected-summary.json']=summary;outputs['scenario-manifest.json']=manifest
    return outputs

def build(release):
    nr=build_context(release,'NR')
    definitions=[nr['definition.json']]
    from aiku.qos_calculation import family_for
    packs,_,_=load()
    if family_for(registry(release),packs,'LTE')['target_map']:
        lte=build_context(release,'LTE')
        for name in ('definition.json','overlay.json','request-dl.json','request-ul.json'):
            nr[name[:-5]+'-lte.json']=lte.pop(name)
        for name in ('expected-summary.json','scenario-manifest.json'):
            nr[name].update(lte.pop(name))
        nr.update(lte);definitions.append(nr['definition-lte.json'])
    try:
        from scripts.build_investigation_session import build as build_session
    except ModuleNotFoundError:
        from build_investigation_session import build as build_session
    from aiku.investigation_session_calculation import CONTRACTS
    for kind,(first,_,_,_) in CONTRACTS.items():
        if release>=first:
            historical=build_session(kind);nr.update(historical);definitions.append(historical['definition-'+kind+'.json'])
    nr['coverage-summary.json']=coverage_summary(definitions,release)
    return nr

def coverage_summary(definitions,release):
    """Exact required route inventory across the 16 current public packs."""
    covered=set();calculators=set();pins=[]
    for d in [json.loads((EX/f'evidence-calculation-v{v:03}'/'definition.json').read_text()) for v in (32,37,42,47,53,60,66)]+[json.loads((EX/'evidence-calculation-v072'/name).read_text()) for name in ('definition.json','definition-lte.json','definition-pdb.json')]+[json.loads((EX/'evidence-calculation-v078'/name).read_text()) for name in ('definition.json','definition-lte.json','definition-stream.json')]+[json.loads((EX/'evidence-calculation-v085'/name).read_text()) for name in ('definition.json','definition-lte.json','definition-boundary.json','definition-upf.json')]+[json.loads((EX/'evidence-calculation-v091'/name).read_text()) for name in ('definition.json','definition-scg.json')]+[json.loads((EX/'evidence-calculation-v099'/name).read_text()) for name in ('definition.json','definition-qualification.json','definition-busy-hour.json','definition-wifi.json')]+[json.loads((EX/'evidence-calculation-v107'/name).read_text()) for name in ('definition.json','definition-coverage.json','definition-corridor.json','definition-residual.json','definition-outage.json')]+[json.loads((EX/'evidence-calculation-v115'/name).read_text()) for name in ('definition.json','definition-silent.json','definition-cohort.json','definition-flapping.json','definition-change.json','definition-forecast.json','definition-priority.json')]+[json.loads((EX/'evidence-calculation-v120'/name).read_text()) for name in ('definition.json','definition-meter-boundary-gap.json','definition-energy-per-gb.json','definition-energy-per-active-user.json','definition-idle-baseload.json','definition-cooling-overhead.json','definition-low-utilization.json','definition-coverage-obligation.json','definition-sector-band-imbalance.json','definition-sleep-opportunity.json','definition-cluster-energy-comparison.json','definition-post-saving-service-gap.json','definition-investment-priority-gap.json')]+definitions:
        pins.append({'definition_id':d['definition_id'],'version':d['version'],'digest':_digest(d)})
        covered.update((t['unit_id'],t['evidence_id']) for t in d['targets'])
        calculators.update(t['calculator']['id'] for t in d['targets'])
    required=set();domains=[]
    for geo in sorted((ROOT/'knowledge/packs').iterdir()):
        if not (geo/'pack.yaml').is_file():continue
        pack=load_pack(geo)
        by_unit={u:{(u,e['id']) for e in v['evidence'] if e['required']} for u,v in pack.units.items()}
        routes=set().union(*by_unit.values())
        if required & routes:raise PackError('Duplicate required route identity across packs')
        required.update(routes)
        domains.append({'pack':geo.name,'pack_id':pack.manifest['pack_id'],'pack_version':pack.manifest['version'],
            'required_routes':len(routes),'implemented_routes':len(covered & routes),'hypotheses':len(by_unit),
            'complete_hypotheses':sum(bool(r) and r<=covered for r in by_unit.values())})
    if covered-required:raise PackError('Calculated target outside required corpus route inventory')
    return {'release':f'0.{release}.0','scope':'Synthetic calculated-evidence implementation coverage only; no vendor mapping or field validation.',
        'definition_pins':pins,'required_routes':len(required),'implemented_routes':len(covered),
        'hypotheses':sum(d['hypotheses'] for d in domains),'complete_hypotheses':sum(d['complete_hypotheses'] for d in domains),
        'distinct_calculator_ids':len(calculators),'domains':domains}

def records(release,scenario,phase,i):
    R=registry(release);r={c:{} for c in R.fields};r['ctx']={'comparison_eligible':True,'baseline_approved':True}
    for op,codes in R.groups.items():
        slug=op.rsplit('_',1)[0].replace('_','-')
        normal,changes=R.samples.get(slug,({},{}));on=phase=='current' and scenario.startswith('positive')
        for code in codes:
            r[code].update({op+'_context':'synthetic-'+op+'-scope',op+'_lineage':'synthetic-'+op+'-'+phase+'-'+str(i),op+'_complete':True})
            for field in R.keys[op][code]:
                unit,kind=R.fields[code][op+'_'+field]
                if kind=='token':
                    if field=='anchor':value=SCOPE['anchor_token']
                    elif field=='resource_context':value=SCOPE['frequency_scope_token']
                    elif field=='cohort_context':value=SCOPE['cohort_token']
                    elif field=='procedure_context':value=SCOPE['measurement_context_token']
                    elif field in normal:
                        value='synthetic-'+str(changes.get(field,normal[field]) if on else normal[field])
                    else:value='synthetic-'+slug+'-'+field
                elif field=='qualified':value=[1]*10
                elif field=='sample_id':value=[i*10+j+1 for j in range(10)]
                elif op.startswith('anomaly'):
                    value=[10]*10 if field=='eligible_count' else [8]*10 if on else [0]*10
                else:
                    if field not in normal:raise PackError('Missing explicit normal fixture field: '+slug+'/'+field)
                    value=[changes.get(field,normal[field]) if on and j<8 else normal[field] for j in range(10)]
                r[code][op+'_'+field]=value
    return r
def make_snapshot(release,scenario,plan,definition,direction):
    R=registry(release);label='v'+str(release).zfill(3);scope={**SCOPE,'direction':direction}
    snapshot={'schema_version':'0.1','mode':'synthetic','snapshot_id':'synthetic-'+label+'-'+scenario,'plan_digest':plan['plan_digest'],
              'definition_digest':_digest(definition),'context':plan['context'],'sources':[]}
    populated={(phase,i):records(release,scenario,phase,i) for phase in ('current','baseline') for i in range(3)}
    for source in definition['sources']:
        code=source['source']['id'].removeprefix(PREFIX)
        if scenario.startswith('incomplete') and code not in ('ctx',):continue
        entry={**source,'scope':scope,'observed_at':'2026-12-23T12:01:00Z','trace_token':'synthetic-'+label+'-'+scenario+'-'+code,'records':[]}
        for phase,start in [('current',scope['window_start']),('baseline',scope['baseline_start'])]:
            for i in range(3):
                when=_stamp(start)+timedelta(seconds=300*i);end=when+timedelta(seconds=300)
                values=populated[phase,i][code];assert values.keys()==R.fields[code].keys(),code
                if phase=='baseline':values={k:v for k,v in values.items() if code=='ctx' or k.startswith('anomaly')}

                entry['records'].append({'phase':phase,'start':when.isoformat().replace('+00:00','Z'),'end':end.isoformat().replace('+00:00','Z'),
                    'quality':'qualified','values':{k:{'unit':R.fields[code][k][0],'value':v} for k,v in values.items()}})
        snapshot['sources'].append(entry)
    return snapshot
def expand(release,scenario,path):
    out=output_folder(release);read=lambda n:json.loads((out/(n+'.json')).read_text())
    manifest=read('scenario-manifest')[scenario];suffix='-lte' if manifest['technology']=='LTE' else '';definition,overlay=read('definition'+suffix),read('overlay'+suffix)
    packs,routes,_=load();request=read('request-'+manifest['direction'].lower()+suffix)
    snap=make_snapshot(release,scenario,compile_plan(overlay,request,packs,routes),definition,manifest['direction'])
    if _digest(snap)!=manifest['digest']:raise PackError('Expanded scenario digest mismatch')
    path.write_text(json.dumps(snap,separators=(',',':'),allow_nan=False)+'\n')
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--release',type=int,required=True,choices=range(121,125));ap.add_argument('--check',action='store_true')
    ap.add_argument('--schemas',action='store_true');ap.add_argument('--expand');ap.add_argument('--output',type=Path);a=ap.parse_args()
    if a.schemas:schemas(a.release);return
    if a.expand:expand(a.release,a.expand,a.output);return
    out=output_folder(a.release);out.mkdir(exist_ok=True)
    data=build(a.release)
    for name,obj in data.items():
        value=(json.dumps(obj,separators=(',',':'),allow_nan=False) if 'snapshot_id' in obj or name.startswith(('overlay','request-')) else json.dumps(obj,indent=2,allow_nan=False))+'\n'
        if a.check:
            if (out/name).read_text()!=value:raise PackError('Stale investigation artifact: '+name)
        else:(out/name).write_text(value)
    print('Synthetic investigation scenarios reconciled:',len(data['scenario-manifest.json']),'; routes:',len(registry(a.release).family['target_map']))
if __name__=='__main__':main()

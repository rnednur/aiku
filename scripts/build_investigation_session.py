"""Digest-pinned historical directionless investigation boundary fixtures."""
from datetime import timedelta
from functools import lru_cache
from pathlib import Path
from aiku.calculation import VERSION,load_pilot_contracts,calculate_evidence
from aiku.investigation_session_calculation import family,CRITERIA,CONTRACTS,DEFAULTS,NORMAL,CONFOUNDER
from aiku.integration import compile_plan,_digest,_key
from aiku.core import _stamp,PackError
ROOT=Path(__file__).resolve().parents[1];EX=ROOT/'examples'
CTX={'vendor':'synthetic-fixture','product':'synthetic-fixture','software':'1.0.0','technology':'NR'}
BASE={'window_start':'2026-12-23T11:45:00Z','window_end':'2026-12-23T12:00:00Z'}
BINDINGS={k:'investigation-'+k+'-catalog' for k in CONTRACTS}
@lru_cache(maxsize=10)
def load(kind):
    return load_pilot_contracts(ROOT/'knowledge/packs/investigation-intelligence',EX/'evidence-bindings'/(BINDINGS[kind]+'.yaml'),EX/'capabilities/telecom-v0.8.yaml')
def scope(kind):
    times={'as_of':'2026-12-23T12:05:00Z','outcome_start':'2026-12-23T12:00:00Z','outcome_end':'2026-12-23T12:04:00Z'}
    return {**BASE,**{k:times.get(k,'synthetic-'+k.replace('_token','').replace('_','-'))
         for k in family(kind)['session_scope_fields'] if k not in BASE}}
def contracts(kind):
    F=family(kind);fields=F['fields'];targets=F['target_map'];version=F['definition_version']
    packs,routes,catalog=load(kind);pack=next(iter(packs.values()));sources={_key(s):s for s in catalog['sources']};caps={c['id']:c for c in catalog['capabilities']}
    doc={'id':'synthetic.calc.geo.'+kind+'.normalization','version':version,'title':'Invented exact case and scope boundary observations','access':'synthetic_fixture'}
    overlay={'schema_version':'0.1','mode':'synthetic','overlay_id':'synthetic.investigation.session.'+kind+'.overlay','version':version,'context':CTX,'documents':[doc],'source_mappings':[],'evidence_mappings':[]}
    definition={'schema_version':'0.1','mode':'synthetic','definition_id':'synthetic.investigation.session.'+kind+'.definition','version':version,
     'catalog':{'id':catalog['catalog_id'],'version':catalog['version']},'criteria':{'id':'synthetic.investigation.session.'+kind+'.criteria','version':version,'values':CRITERIA},'sources':[],'targets':[]}
    for code,fs in fields.items():
        pin={'id':'synthetic.'+code,'version':VERSION};definition['sources'].append({'source':pin,'contract_digest':_digest(sources[_key(pin)])})
        overlay['source_mappings'].append({'source':pin,'document':{'id':doc['id'],'version':version},'locator':'invented normalized investigation '+code,'native_fields':[
          {'id':'synthetic.calc.'+code+'.'+field,'kind':'record' if (spec[1].endswith('vector') or spec[1]=='fraction_samples') else 'aggregate','unit':spec[0],'semantics':'Independent exact case-scope '+field.replace('_',' ')+'; normalized synthetic observations.'} for field,spec in fs.items()],
          'normalization_notes':'Synthetic qualified observations only; no vendor mapping or queries.'})
    for (uid,eid),calc in targets.items():
        unit=pack.units[uid];predicate=next(e for e in unit['evidence'] if e['id']==eid);route=routes[uid][eid];pin={'id':F['calculator_prefix']+calc,'version':VERSION}
        definition['targets'].append({'unit_id':uid,'unit_revision':unit['revision'],'evidence_id':eid,'route_digest':_digest(route),'predicate_digest':_digest(predicate),'capability_digest':_digest(caps[route['capability_id']]),'calculator':pin})
        overlay['evidence_mappings'].append({'unit_id':uid,'unit_revision':unit['revision'],'evidence_id':eid,'route':route,'harness_recipe':pin})
    definition['overlay_digest']=_digest(overlay)
    request={'schema_version':'0.1','mode':'synthetic','observation_id':'synthetic-investigation-'+kind,
      'as_of':'2026-12-23T12:05:00Z','overlay':{'id':overlay['overlay_id'],'version':version},'context':CTX,
      'requests':[{'request_id':'synthetic-investigation-'+eid,'unit_id':uid,'unit_revision':pack.units[uid]['revision'],'evidence_id':eid,'scope':scope(kind)} for uid,eid in targets]}
    return definition,overlay,request,packs,routes,catalog
def snapshot(kind,definition,plan,scenario):
    F=family(kind);fields=F['fields'];sc=scope(kind)
    out={'schema_version':'0.1','mode':'synthetic','snapshot_id':'synthetic-investigation-'+kind+'-'+scenario,'plan_digest':plan['plan_digest'],'definition_digest':_digest(definition),'context':CTX,'sources':[]}
    defaults={k:1 for fs in fields.values() for k,spec in fs.items() if spec[1]=='binary_vector'}
    defaults.update(DEFAULTS)
    unknown={next(k for fs in fields.values() for k in fs if k.endswith('_verified')):0}
    impossible={'silent-trigger-gap':{'eligible':50},'contradictory-evidence':{'assertion_a':0},
       'route-access-gap':{'required_predicates':0},'budget-exhaustion':{'independent_count':0},
       'stop-premature':{'applicable_candidates':0},'feedback-trace-gap':{'required_material_steps':0}}.get(kind,unknown)
    edits={'normal':NORMAL[kind],'specific-confounder':CONFOUNDER[kind],
      'unknown-scope':unknown,'impossible':impossible,'unqualified':{'source_qualified':0}}
    unresolved={'silent-trigger-gap':{'unknown_outcomes':1,'successful':29},'contradictory-evidence':{'assertion_a':0},
       'route-access-gap':{'unknown_predicates':4},'stop-premature':{'complete_candidate_universe':0},
       'feedback-trace-gap':{'independent_expected_steps':0}}.get(kind,unknown)
    edits['unresolved']=unresolved
    for pin in definition['sources']:
        code=pin['source']['id'].removeprefix('synthetic.')
        if scenario=='missing-source' and code==next(iter(fields)):continue
        src={**pin,'scope':sc,'observed_at':'2026-12-23T12:01:00Z','trace_token':'synthetic-investigation-'+scenario+'-'+code,'records':[]}
        for i in range(3):
            start=_stamp(sc['window_start'])+timedelta(seconds=i*300);end=start+timedelta(seconds=300);values={}
            for k,spec in fields[code].items():
                if k=='sample_ids':v=[i*10+j+1 for j in range(10)]
                elif k=='capture_complete':v=True
                elif k in sc:v=sc[k]
                else:v=[edits.get(scenario,{}).get(k,defaults[k])]*10
                values[k]={'unit':spec[0],'value':v}
            src['records'].append({'phase':'current','start':start.isoformat().replace('+00:00','Z'),'end':end.isoformat().replace('+00:00','Z'),'quality':'qualified','values':values})
        out['sources'].append(src)
    return out
def build(kind):
    d,o,req,packs,routes,catalog=contracts(kind)
    outputs={'definition-'+kind+'.json':d,'overlay-'+kind+'.json':o,'request-'+kind+'.json':req}
    expected={}
    states={'positive':('supported','supported','supported','supported'),
      'normal':('refuted','refuted','refuted','supported'),
      'specific-confounder':('supported','unknown','unknown','refuted'),
      'unresolved':('unknown',)*4,'unknown-scope':('unknown',)*4,'impossible':('unknown',)*4,
      'unqualified':('unknown',)*4,'missing-source':('unknown',)*4}
    for name,want in states.items():
        s=snapshot(kind,d,compile_plan(o,req,packs,routes),name)
        report=calculate_evidence(d,s,o,req,packs,routes,catalog)
        actual=tuple(t['state'] for t in report['traces'])
        if actual!=want:raise PackError('investigation '+kind+'/'+name+' scenario failed: '+str(actual)+str([(t['state'],t['reason']) for t in report['traces']]))
        if name=='positive':outputs['positive-'+kind+'.json']=s
        expected[name]={'digest':_digest(s),'states':list(actual)}
    outputs['expected-'+kind+'-summary.json']=expected;return outputs

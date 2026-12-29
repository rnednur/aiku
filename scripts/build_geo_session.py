"""Digest-pinned historical spatial zone boundary fixtures."""
from datetime import timedelta
from functools import lru_cache
from pathlib import Path
from aiku.calculation import VERSION,load_pilot_contracts,calculate_evidence
from aiku.geo_session_calculation import family,CRITERIA
from aiku.integration import compile_plan,_digest,_key
from aiku.core import _stamp,PackError
ROOT=Path(__file__).resolve().parents[1];EX=ROOT/'examples'
CTX={'vendor':'synthetic-fixture','product':'synthetic-fixture','software':'1.0.0','technology':'NR'}
BASE={'window_start':'2026-12-23T11:45:00Z','window_end':'2026-12-23T12:00:00Z'}
BINDINGS={k:'geo-'+k+'-catalog' for k in ('coverage','corridor','residual','outage')}
@lru_cache(maxsize=4)
def load(kind):
    return load_pilot_contracts(ROOT/'knowledge/packs/geospatial-intelligence',EX/'evidence-bindings'/(BINDINGS[kind]+'.yaml'),EX/'capabilities/telecom-v0.5.yaml')
def scope(kind,direction):
    return {**BASE,'direction':direction,**{k:'synthetic-'+k.replace('_token','').replace('_','-') for k in family(kind)['session_scope_fields'] if k not in (*BASE,'direction')}}
def contracts(kind):
    F=family(kind);fields=F['fields'];targets=F['target_map'];version=F['definition_version']
    packs,routes,catalog=load(kind);pack=next(iter(packs.values()));sources={_key(s):s for s in catalog['sources']};caps={c['id']:c for c in catalog['capabilities']}
    doc={'id':'synthetic.calc.geo.'+kind+'.normalization','version':version,'title':'Invented exact zone and spatial boundary observations','access':'synthetic_fixture'}
    overlay={'schema_version':'0.1','mode':'synthetic','overlay_id':'synthetic.geo.session.'+kind+'.overlay','version':version,'context':CTX,'documents':[doc],'source_mappings':[],'evidence_mappings':[]}
    definition={'schema_version':'0.1','mode':'synthetic','definition_id':'synthetic.geo.session.'+kind+'.definition','version':version,
     'catalog':{'id':catalog['catalog_id'],'version':catalog['version']},'criteria':{'id':'synthetic.geo.session.'+kind+'.criteria','version':version,'values':CRITERIA},'sources':[],'targets':[]}
    for code,fs in fields.items():
        pin={'id':'synthetic.'+code,'version':VERSION};definition['sources'].append({'source':pin,'contract_digest':_digest(sources[_key(pin)])})
        overlay['source_mappings'].append({'source':pin,'document':{'id':doc['id'],'version':version},'locator':'invented normalized spatial '+code,'native_fields':[
          {'id':'synthetic.calc.'+code+'.'+field,'kind':'record' if (spec[1].endswith('vector') or spec[1]=='rsrp') else 'aggregate','unit':spec[0],'semantics':'Independent exact zone-scope '+field.replace('_',' ')+'; normalized synthetic observations.'} for field,spec in fs.items()],
          'normalization_notes':'Synthetic qualified observations only; no vendor mapping or queries.'})
    for (uid,eid),calc in targets.items():
        unit=pack.units[uid];predicate=next(e for e in unit['evidence'] if e['id']==eid);route=routes[uid][eid];pin={'id':F['calculator_prefix']+calc,'version':VERSION}
        definition['targets'].append({'unit_id':uid,'unit_revision':unit['revision'],'evidence_id':eid,'route_digest':_digest(route),'predicate_digest':_digest(predicate),'capability_digest':_digest(caps[route['capability_id']]),'calculator':pin})
        overlay['evidence_mappings'].append({'unit_id':uid,'unit_revision':unit['revision'],'evidence_id':eid,'route':route,'harness_recipe':pin})
    definition['overlay_digest']=_digest(overlay);requests={}
    for d in ('DL','UL'):
        requests[d]={'schema_version':'0.1','mode':'synthetic','observation_id':'synthetic-geo-'+kind+'-'+d.lower(),'as_of':'2026-12-23T12:05:00Z','overlay':{'id':overlay['overlay_id'],'version':version},'context':CTX,
                     'requests':[{'request_id':'synthetic-geo-'+eid,'unit_id':uid,'unit_revision':pack.units[uid]['revision'],'evidence_id':eid,'scope':scope(kind,d)} for uid,eid in targets]}
    return definition,overlay,requests,packs,routes,catalog
def snapshot(kind,definition,plan,scenario,direction):
    F=family(kind);fields=F['fields'];sc=scope(kind,direction)
    out={'schema_version':'0.1','mode':'synthetic','snapshot_id':'synthetic-geo-'+kind+'-'+scenario,'plan_digest':plan['plan_digest'],'definition_digest':_digest(definition),'context':CTX,'sources':[]}
    defaults={k:1 for fs in fields.values() for k,spec in fs.items() if spec[1]=='binary_vector'}
    defaults.update(confounder=0,network_change=0,alternate_available=0,
        population=100,confirmed_failures=70,successful=30,unresolved=0,
        baseline_failures=5,baseline_pairs=100,baseline_same_sign=20,
        measured_a=-100,measured_b=-100,predicted_a=-85,predicted_b=-85,preexisting_failures=5)
    normal={'coverage':{'confirmed_failures':0,'successful':100},
         'corridor':{'confirmed_failures':5,'successful':95},
         'residual':{'measured_a':-85,'measured_b':-85},
         'outage':{'confirmed_failures':5,'successful':95}}
    confounder={'coverage':{'no_viable_alternative':0},'corridor':{'moving':0},
         'residual':{'network_change':1},'outage':{'alternate_available':1}}
    edits={'normal':normal[kind],'specific-confounder':confounder[kind],
         'unresolved':{'unresolved':1,'successful':29},'unknown-scope':{'grid_verified':0},
         'impossible':{'population':50},'unqualified':{'source_qualified':0}}
    for pin in definition['sources']:
        code=pin['source']['id'].removeprefix('synthetic.')
        if scenario=='missing-source' and code=='spatial_observation_index':continue
        src={**pin,'scope':sc,'observed_at':'2026-12-23T12:01:00Z','trace_token':'synthetic-geo-'+scenario+'-'+code,'records':[]}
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
    d,o,requests,packs,routes,catalog=contracts(kind)
    outputs={'definition-'+kind+'.json':d,'overlay-'+kind+'.json':o,'request-dl-'+kind+'.json':requests['DL'],'request-ul-'+kind+'.json':requests['UL']}
    expected={}
    states={'positive':('supported','supported'),'normal':('refuted','supported'),
      'specific-confounder':('unknown','refuted'),'unresolved':('unknown','unknown'),
      'unknown-scope':('unknown','unknown'),'impossible':('unknown','unknown'),
      'unqualified':('unknown','unknown'),'missing-source':('unknown','unknown'),'positive-ul':('supported','supported')}
    for name,want in states.items():
        direction='UL' if name=='positive-ul' else 'DL'
        s=snapshot(kind,d,compile_plan(o,requests[direction],packs,routes),name,direction)
        report=calculate_evidence(d,s,o,requests[direction],packs,routes,catalog)
        actual=tuple(t['state'] for t in report['traces'])
        if actual!=want:raise PackError('spatial '+kind+'/'+name+' scenario failed: '+str(actual)+str(report['traces']))
        if name=='positive':outputs['positive-'+kind+'.json']=s
        expected[name]={'direction':direction,'digest':_digest(s),'states':list(actual)}
    outputs['expected-'+kind+'-summary.json']=expected;return outputs

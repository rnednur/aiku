"""Digest-pinned historical FWA premise/gateway boundary fixtures."""
from datetime import timedelta
from pathlib import Path
from aiku.calculation import VERSION,load_pilot_contracts,calculate_evidence
from aiku.fwa_session_calculation import family,CRITERIA
from aiku.integration import compile_plan,_digest,_key
from aiku.core import _stamp,PackError
ROOT=Path(__file__).resolve().parents[1];EX=ROOT/'examples'
CTX={'vendor':'synthetic-fixture','product':'synthetic-fixture','software':'1.0.0','technology':'NR'}
BASE={'window_start':'2026-12-23T11:45:00Z','window_end':'2026-12-23T12:00:00Z'}
BINDINGS={'qualification':'fwa-qualification-catalog','busy-hour':'fwa-busy-hour-catalog','wifi':'fwa-home-wifi-catalog'}
def load(kind):
    return load_pilot_contracts(ROOT/'knowledge/packs/fwa-experience',EX/'evidence-bindings'/(BINDINGS[kind]+'.yaml'),EX/'capabilities/telecom-v0.4.yaml')
def scope(kind,direction):
    return {**BASE,'direction':direction,**{k:'synthetic-'+k.replace('_token','').replace('_','-') for k in family(kind)['session_scope_fields'] if k not in (*BASE,'direction')}}
def contracts(kind):
    F=family(kind);fields=F['fields'];targets=F['target_map'];version=F['definition_version']
    packs,routes,catalog=load(kind);pack=next(iter(packs.values()));sources={_key(s):s for s in catalog['sources']};caps={c['id']:c for c in catalog['capabilities']}
    doc={'id':'synthetic.calc.fwa.'+kind+'.normalization','version':version,'title':'Invented exact premise and FWA boundary observations','access':'synthetic_fixture'}
    overlay={'schema_version':'0.1','mode':'synthetic','overlay_id':'synthetic.fwa.session.'+kind+'.overlay','version':version,'context':CTX,'documents':[doc],'source_mappings':[],'evidence_mappings':[]}
    definition={'schema_version':'0.1','mode':'synthetic','definition_id':'synthetic.fwa.session.'+kind+'.definition','version':version,
     'catalog':{'id':catalog['catalog_id'],'version':catalog['version']},'criteria':{'id':'synthetic.fwa.session.'+kind+'.criteria','version':version,'values':CRITERIA},'sources':[],'targets':[]}
    for code,fs in fields.items():
        pin={'id':'synthetic.'+code,'version':VERSION};definition['sources'].append({'source':pin,'contract_digest':_digest(sources[_key(pin)])})
        overlay['source_mappings'].append({'source':pin,'document':{'id':doc['id'],'version':version},'locator':'invented normalized FWA '+code,'native_fields':[
          {'id':'synthetic.calc.'+code+'.'+field,'kind':'record' if spec[1].endswith('vector') else 'aggregate','unit':spec[0],'semantics':'Independent exact premise-scope '+field.replace('_',' ')+'; normalized synthetic observations.'} for field,spec in fs.items()],
          'normalization_notes':'Synthetic qualified observations only; no vendor mapping or queries.'})
    for (uid,eid),calc in targets.items():
        unit=pack.units[uid];predicate=next(e for e in unit['evidence'] if e['id']==eid);route=routes[uid][eid];pin={'id':F['calculator_prefix']+calc,'version':VERSION}
        definition['targets'].append({'unit_id':uid,'unit_revision':unit['revision'],'evidence_id':eid,'route_digest':_digest(route),'predicate_digest':_digest(predicate),'capability_digest':_digest(caps[route['capability_id']]),'calculator':pin})
        overlay['evidence_mappings'].append({'unit_id':uid,'unit_revision':unit['revision'],'evidence_id':eid,'route':route,'harness_recipe':pin})
    definition['overlay_digest']=_digest(overlay);requests={}
    for d in ('DL','UL'):
        requests[d]={'schema_version':'0.1','mode':'synthetic','observation_id':'synthetic-fwa-'+kind+'-'+d.lower(),'as_of':'2026-12-23T12:05:00Z','overlay':{'id':overlay['overlay_id'],'version':version},'context':CTX,
                     'requests':[{'request_id':'synthetic-fwa-'+eid,'unit_id':uid,'unit_revision':pack.units[uid]['revision'],'evidence_id':eid,'scope':scope(kind,d)} for uid,eid in targets]}
    return definition,overlay,requests,packs,routes,catalog
def snapshot(kind,definition,plan,scenario,direction):
    F=family(kind);fields=F['fields'];sc=scope(kind,direction)
    out={'schema_version':'0.1','mode':'synthetic','snapshot_id':'synthetic-fwa-'+kind+'-'+scenario,'plan_digest':plan['plan_digest'],'definition_digest':_digest(definition),'context':CTX,'sources':[]}
    defaults={k:1 for fs in fields.values() for k,spec in fs.items() if spec[1]=='binary_vector'}
    for k in ('rf_shift','gateway_limit','local_limit','path_changed','transport_limit','wrong_install','policy_changed','load_changed','rate_policy','core_limit'):defaults[k]=0
    defaults.update(eligible_bytes=1000,unresolved_bytes=0,measured_rate=20_000_000,forecast_lower=60_000_000,forecast_upper=100_000_000,
       reference_rate=100_000_000,actual_rate=20_000_000,used_resources=9,usable_resources=10,granted_bytes=500,radio_unique_bytes=100,
       wifi_unique_bytes=100,wifi_eligible_bytes=1000,wan_unique_bytes=1800,wan_eligible_bytes=2000)
    normal={'qualification':{'measured_rate':80_000_000},'busy-hour':{'actual_rate':100_000_000,'used_resources':3,'granted_bytes':1000,'radio_unique_bytes':1000},'wifi':{'wifi_unique_bytes':900,'wifi_link_limit':0}}
    edits={'normal':normal[kind],'rf-shift':{'rf_shift':1},'gateway-limit':{'gateway_limit':1},'transport-limit':{'transport_limit':1},'path-change':{'path_changed':1},
           'no-demand':{'active_demand':0},'unresolved':{'unresolved_bytes':100},'unknown-scope':{'path_verified':0},
           'specific-confounder':({'wrong_install':1} if kind=='qualification' else {'rate_policy':1} if kind=='busy-hour' else {'wan_unique_bytes':100}),
           'impossible':({'forecast_lower':200_000_000} if kind=='qualification' else {'used_resources':20} if kind=='busy-hour' else {'wifi_unique_bytes':2000})}
    for pin in definition['sources']:
        code=pin['source']['id'].removeprefix('synthetic.')
        if scenario=='missing-source' and code=='delivery_outcomes':continue
        src={**pin,'scope':sc,'observed_at':'2026-12-23T12:01:00Z','trace_token':'synthetic-fwa-'+scenario+'-'+code,'records':[]}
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
    states={'positive':('supported','supported'),'normal':('refuted','supported'),'rf-shift':('unknown','refuted'),'gateway-limit':('unknown','refuted'),'transport-limit':('unknown','refuted'),
      'path-change':('unknown','refuted'),'no-demand':('unknown','refuted'),'specific-confounder':('unknown','refuted'),'unresolved':('unknown','unknown'),
      'unknown-scope':('unknown','unknown'),'impossible':('unknown','unknown'),'missing-source':('unknown','unknown'),'positive-ul':('supported','supported')}
    for name,want in states.items():
        direction='UL' if name=='positive-ul' else 'DL'
        s=snapshot(kind,d,compile_plan(o,requests[direction],packs,routes),name,direction)
        report=calculate_evidence(d,s,o,requests[direction],packs,routes,catalog)
        actual=tuple(t['state'] for t in report['traces'])
        if actual!=want:raise PackError('FWA '+kind+'/'+name+' scenario failed: '+str(actual)+str(report['traces']))
        if name=='positive':outputs['positive-'+kind+'.json']=s
        expected[name]={'direction':direction,'digest':_digest(s),'states':list(actual)}
    outputs['expected-'+kind+'-summary.json']=expected;return outputs

"""Build original session-scoped PDB fixtures with unchanged historical route pins."""
from datetime import timedelta
from pathlib import Path
from aiku.calculation import VERSION,load_pilot_contracts,calculate_evidence
from aiku.calculation_v072 import R
from aiku.qos_session_calculation import FAMILY,FIELDS,TARGETS
from aiku.integration import compile_plan,_digest,_key
from aiku.core import _stamp,PackError
ROOT=Path(__file__).resolve().parents[1]
EX=ROOT/'examples'
CTX={'vendor':'synthetic-fixture','product':'synthetic-fixture','software':'1.0.0','technology':'NR'}
SCOPE={'session_token':'synthetic-pdb-session','window_start':'2026-12-23T11:45:00Z','window_end':'2026-12-23T12:00:00Z'}
VERSION_PDB=FAMILY['definition_version']
def load():
    return load_pilot_contracts(ROOT/'knowledge/packs/qos-latency',EX/'evidence-bindings/qos-latency-catalog.yaml',EX/'capabilities/telecom-v0.2.yaml')
def contracts():
    packs,routes,catalog=load()
    pack=next(iter(packs.values())); sources={_key(s):s for s in catalog['sources']};caps={c['id']:c for c in catalog['capabilities']}
    doc={'id':'synthetic.calc.v072.pdb.normalization','version':VERSION_PDB,'title':'Invented session-scoped packet timing definition','access':'synthetic_fixture'}
    overlay={'schema_version':'0.1','mode':'synthetic','overlay_id':'synthetic.qos.session.pdb.overlay','version':VERSION_PDB,'context':CTX,'documents':[doc],'source_mappings':[],'evidence_mappings':[]}
    definition={'schema_version':'0.1','mode':'synthetic','definition_id':'synthetic.qos.session.pdb.definition','version':VERSION_PDB,'catalog':{'id':catalog['catalog_id'],'version':catalog['version']},
                'criteria':{'id':'synthetic.qos.session.pdb.criteria','version':VERSION_PDB,'values':R.criteria},'sources':[],'targets':[]}
    for code,fs in FIELDS.items():
        pin={'id':'synthetic.'+code,'version':VERSION}
        definition['sources'].append({'source':pin,'contract_digest':_digest(sources[_key(pin)])})
        overlay['source_mappings'].append({'source':pin,'document':{'id':doc['id'],'version':VERSION_PDB},'locator':'invented session packet observations '+code,
          'native_fields':[{'id':'synthetic.calc.'+code+'.'+field,'kind':'record' if spec[1].endswith('vector') else 'aggregate','unit':spec[0],
                            'semantics':'Independently verified session-scoped '+field.replace('_',' ')+'; same pseudonymous eligible packet identity.'} for field,spec in fs.items()],
          'normalization_notes':'Fabricated independently prequalified session observations, not live vendor fields or queries.'})
    for (uid,eid),calc in TARGETS.items():
        unit=pack.units[uid];predicate=next(e for e in unit['evidence'] if e['id']==eid);route=routes[uid][eid]
        pin={'id':FAMILY['calculator_prefix']+calc,'version':VERSION}
        definition['targets'].append({'unit_id':uid,'unit_revision':unit['revision'],'evidence_id':eid,'route_digest':_digest(route),'predicate_digest':_digest(predicate),'capability_digest':_digest(caps[route['capability_id']]),'calculator':pin})
        overlay['evidence_mappings'].append({'unit_id':uid,'unit_revision':unit['revision'],'evidence_id':eid,'route':route,'harness_recipe':pin})
    definition['overlay_digest']=_digest(overlay)
    requests={}
    for d in ('DL','UL'):
        requests[d]={'schema_version':'0.1','mode':'synthetic','observation_id':'synthetic-pdb-session-'+d.lower(),'as_of':'2026-12-23T12:05:00Z',
            'overlay':{'id':overlay['overlay_id'],'version':VERSION_PDB},'context':CTX,'requests':[
             {'request_id':'synthetic-session-'+eid,'unit_id':uid,'unit_revision':pack.units[uid]['revision'],'evidence_id':eid,'scope':{**SCOPE,'direction':d}} for uid,eid in TARGETS]}
    return definition,overlay,requests,packs,routes,catalog

def snapshot(definition,plan,scenario,direction):
    scope={**SCOPE,'direction':direction}
    out={'schema_version':'0.1','mode':'synthetic','snapshot_id':'synthetic-session-pdb-'+scenario,'plan_digest':plan['plan_digest'],'definition_digest':_digest(definition),'context':CTX,'sources':[]}
    defaults={'profile_id':1,'budget_ms':50,'effective':1,'scope_verified':1,'send_ms':10,'receive_ms':100,'one_way':1,'boundary_matched':1,'clock_error_ms':1,'app_delay':0,'aggregate_only':0,
              'mapping_verified':1,'eligible':1,'conforming':1,'permitted_exception':0,'delivered':1,'known_lost':0,'unresolved':0,'opportunity_verified':1,'direction_matched':1}
    edits={'normal':{'receive_ms':30},'rtt':{'one_way':0},'nonconforming':{'conforming':0},'exception':{'permitted_exception':1},'ambiguous':{'receive_ms':60},'unknown-outcome':{'unresolved':1,'delivered':0},'known-loss':{'delivered':0,'known_lost':1}}
    for pin in definition['sources']:
        code=pin['source']['id'].removeprefix('synthetic.')
        if scenario=='missing-source' and code=='scheduler_events':continue
        source={**pin,'scope':scope,'observed_at':'2026-12-23T12:01:00Z','trace_token':'synthetic-session-'+scenario+'-'+code,'records':[]}
        for i in range(3):
            start=_stamp(scope['window_start'])+timedelta(seconds=i*300);end=start+timedelta(seconds=300);values={}
            for k,spec in FIELDS[code].items():
                if k=='sample_ids':v=[i*10+j+1 for j in range(10)]
                elif k=='session':v=scope['session_token']
                elif k=='capture_complete':v=True
                else:v=[edits.get(scenario,{}).get(k,defaults[k])]*10
                values[k]={'unit':spec[0],'value':v}
            source['records'].append({'phase':'current','start':start.isoformat().replace('+00:00','Z'),'end':end.isoformat().replace('+00:00','Z'),'quality':'qualified','values':values})
        out['sources'].append(source)
    return out

def build():
    definition,overlay,requests,packs,routes,catalog=contracts()
    out={'definition-pdb.json':definition,'overlay-pdb.json':overlay,'request-dl-pdb.json':requests['DL'],'request-ul-pdb.json':requests['UL']}
    expected={}
    states={'positive':('supported','supported'),'normal':('refuted','supported'),'rtt':('unknown','refuted'),
            'nonconforming':('unknown','refuted'),'exception':('unknown','refuted'),'ambiguous':('unknown','unknown'),'unknown-outcome':('unknown','unknown'),'known-loss':('unknown','unknown'),'missing-source':('unknown','unknown'),'positive-ul':('supported','supported')}
    for scenario,want in states.items():
        d='UL' if scenario=='positive-ul' else 'DL'
        plan=compile_plan(overlay,requests[d],packs,routes);s=snapshot(definition,plan,scenario,d)
        report=calculate_evidence(definition,s,overlay,requests[d],packs,routes,catalog)
        actual=tuple(t['state'] for t in report['traces'])
        if actual!=want:raise PackError('Session PDB scenario '+scenario+' failed: '+str(actual)+str(report['traces']))
        if scenario=='positive':out['pdb-session.json']=s
        expected[scenario]={'digest':_digest(s),'direction':d,'states':list(actual)}
    out['expected-session-summary.json']=expected
    return out

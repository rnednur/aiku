"""Build original stream-scoped STREAM fixtures with unchanged historical route pins."""
from datetime import timedelta
from pathlib import Path
from aiku.calculation import VERSION,load_pilot_contracts,calculate_evidence
from aiku.calculation_v075 import R
from aiku.voice_stream_calculation import FAMILY,FIELDS,TARGETS
from aiku.integration import compile_plan,_digest,_key
from aiku.core import _stamp,PackError
ROOT=Path(__file__).resolve().parents[1]
EX=ROOT/'examples'
CTX={'vendor':'synthetic-fixture','product':'synthetic-fixture','software':'1.0.0','technology':'NR'}
SCOPE={'session_token':'synthetic-stream-session','stream_token':'synthetic-directional-stream','window_start':'2026-12-23T11:45:00Z','window_end':'2026-12-23T12:00:00Z'}
VERSION_STREAM=FAMILY['definition_version']
def load():
    return load_pilot_contracts(ROOT/'knowledge/packs/ims-voice',EX/'evidence-bindings/ims-voice-catalog.yaml',EX/'capabilities/telecom.yaml')
def contracts():
    packs,routes,catalog=load()
    pack=next(iter(packs.values())); sources={_key(s):s for s in catalog['sources']};caps={c['id']:c for c in catalog['capabilities']}
    doc={'id':'synthetic.calc.v072.stream.normalization','version':VERSION_STREAM,'title':'Invented stream-scoped directional media metadata definition','access':'synthetic_fixture'}
    overlay={'schema_version':'0.1','mode':'synthetic','overlay_id':'synthetic.voice.session.stream.overlay','version':VERSION_STREAM,'context':CTX,'documents':[doc],'source_mappings':[],'evidence_mappings':[]}
    definition={'schema_version':'0.1','mode':'synthetic','definition_id':'synthetic.voice.session.stream.definition','version':VERSION_STREAM,'catalog':{'id':catalog['catalog_id'],'version':catalog['version']},
                'criteria':{'id':'synthetic.voice.session.stream.criteria','version':VERSION_STREAM,'values':R.criteria},'sources':[],'targets':[]}
    for code,fs in FIELDS.items():
        pin={'id':'synthetic.'+code,'version':VERSION}
        definition['sources'].append({'source':pin,'contract_digest':_digest(sources[_key(pin)])})
        overlay['source_mappings'].append({'source':pin,'document':{'id':doc['id'],'version':VERSION_STREAM},'locator':'invented stream packet observations '+code,
          'native_fields':[{'id':'synthetic.calc.'+code+'.'+field,'kind':'record' if spec[1].endswith('vector') else 'aggregate','unit':spec[0],
                            'semantics':'Independently verified stream-scoped '+field.replace('_',' ')+'; same pseudonymous eligible packet identity.'} for field,spec in fs.items()],
          'normalization_notes':'Fabricated independently prequalified session observations, not live vendor fields or queries.'})
    for (uid,eid),calc in TARGETS.items():
        unit=pack.units[uid];predicate=next(e for e in unit['evidence'] if e['id']==eid);route=routes[uid][eid]
        pin={'id':FAMILY['calculator_prefix']+calc,'version':VERSION}
        definition['targets'].append({'unit_id':uid,'unit_revision':unit['revision'],'evidence_id':eid,'route_digest':_digest(route),'predicate_digest':_digest(predicate),'capability_digest':_digest(caps[route['capability_id']]),'calculator':pin})
        overlay['evidence_mappings'].append({'unit_id':uid,'unit_revision':unit['revision'],'evidence_id':eid,'route':route,'harness_recipe':pin})
    definition['overlay_digest']=_digest(overlay)
    requests={}
    for d in ('DL','UL'):
        requests[d]={'schema_version':'0.1','mode':'synthetic','observation_id':'synthetic-stream-session-'+d.lower(),'as_of':'2026-12-23T12:05:00Z',
            'overlay':{'id':overlay['overlay_id'],'version':VERSION_STREAM},'context':CTX,'requests':[
             {'request_id':'synthetic-session-'+eid,'unit_id':uid,'unit_revision':pack.units[uid]['revision'],'evidence_id':eid,'scope':{**SCOPE,'direction':d}} for uid,eid in TARGETS]}
    return definition,overlay,requests,packs,routes,catalog

def snapshot(definition,plan,scenario,direction):
    scope={**SCOPE,'direction':direction}
    out={'schema_version':'0.1','mode':'synthetic','snapshot_id':'synthetic-session-stream-'+scenario,'plan_digest':plan['plan_digest'],'definition_digest':_digest(definition),'context':CTX,'sources':[]}
    defaults={'dialog_verified':1,'early_media':0,'direction_expected':1,'hold':0,'mute':0,'path_verified':1,'direction_matched':1,'generated':1,'received':0,'lost':1,'unknown':0,'receiver_verified':1,'dtx':0,'boundary_seen':1,'boundary_verified':1}
    edits={'normal':{'received':1,'lost':0},'unidirectional':{'direction_expected':0},'hold':{'hold':1},'mute':{'mute':1},'dtx':{'dtx':1},'early-media':{'early_media':1},'unknown-outcome':{'unknown':1,'lost':0},'no-generation':{'generated':0,'lost':0,'boundary_seen':0},'before-boundary':{'boundary_seen':0}}
    for pin in definition['sources']:
        code=pin['source']['id'].removeprefix('synthetic.')
        if scenario=='missing-source' and code=='media_boundary_reports':continue
        source={**pin,'scope':scope,'observed_at':'2026-12-23T12:01:00Z','trace_token':'synthetic-session-'+scenario+'-'+code,'records':[]}
        for i in range(3):
            start=_stamp(scope['window_start'])+timedelta(seconds=i*300);end=start+timedelta(seconds=300);values={}
            for k,spec in FIELDS[code].items():
                if k=='sample_ids':v=[i*10+j+1 for j in range(10)]
                elif k=='session':v=scope['session_token']
                elif k=='stream':v=scope['stream_token']
                elif k=='capture_complete':v=True
                else:v=[edits.get(scenario,{}).get(k,defaults[k])]*10
                values[k]={'unit':spec[0],'value':v}
            source['records'].append({'phase':'current','start':start.isoformat().replace('+00:00','Z'),'end':end.isoformat().replace('+00:00','Z'),'quality':'qualified','values':values})
        out['sources'].append(source)
    return out

def build():
    definition,overlay,requests,packs,routes,catalog=contracts()
    out={'definition-stream.json':definition,'overlay-stream.json':overlay,'request-dl-stream.json':requests['DL'],'request-ul-stream.json':requests['UL']}
    expected={}
    states={'positive':('supported','supported'),'normal':('refuted','supported'),'unidirectional':('unknown','refuted'),
       'hold':('unknown','refuted'),'mute':('unknown','refuted'),'dtx':('unknown','refuted'),'early-media':('unknown','refuted'),
       'unknown-outcome':('unknown','unknown'),'no-generation':('unknown','unknown'),'missing-source':('unknown','unknown'),
       'before-boundary':('supported','supported'),'positive-ul':('supported','supported')}
    for scenario,want in states.items():
        d='UL' if scenario=='positive-ul' else 'DL'
        plan=compile_plan(overlay,requests[d],packs,routes);s=snapshot(definition,plan,scenario,d)
        report=calculate_evidence(definition,s,overlay,requests[d],packs,routes,catalog)
        actual=tuple(t['state'] for t in report['traces'])
        if actual!=want:raise PackError('Session STREAM scenario '+scenario+' failed: '+str(actual)+str(report['traces']))
        if scenario=='positive':out['positive-stream.json']=s
        expected[scenario]={'digest':_digest(s),'direction':d,'states':list(actual)}
    out['expected-stream-summary.json']=expected
    return out

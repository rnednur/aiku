"""Build advanced NR UL radio calculation fixtures, retaining exact v0.33 targets."""
from datetime import timedelta
from pathlib import Path
import argparse
import json
import runpy

from aiku.calculation import VERSION, PREFIX, load_pilot_contracts, calculate_evidence
from aiku.calculation_v037 import TARGETS,FIELDS,DEFS,GROUPS,CALC_PREFIX,BY_UNIT,G_FIELDS

from aiku.integration import _digest,_key,compile_plan
from aiku.core import _stamp,PackError

ROOT=Path(__file__).resolve().parents[1];EX=ROOT/'examples';OUT=EX/'evidence-calculation-v037'
CTX={'vendor':'synthetic-fixture','product':'synthetic-fixture','software':'1.0.0','technology':'NR'}
SCOPE={'anchor_token':'synthetic-cell-a','cohort_token':'synthetic-ul-matched-cohort-a',
       'area_token':'synthetic-area-a','frequency_scope_token':'synthetic-ul-band-a',
       'measurement_context_token':'synthetic-ul-payload-context-a','direction':'UL',
       'window_start':'2026-12-22T11:45:00Z','window_end':'2026-12-22T12:00:00Z',
       'baseline_token':'synthetic-approved-ul-reference-a',
       'baseline_start':'2026-12-21T11:45:00Z','baseline_end':'2026-12-21T12:00:00Z'}
PREVIOUS=runpy.run_path(str(ROOT/'scripts/build_ul_calculation_v036.py'))
CRITERIA={**PREVIOUS['CRITERIA'],
 'bearer_adverse_share':.3,'bearer_adverse_excess':.2,'bearer_rate_deficit':.25,
 'bearer_rate_stability':.1,'bearer_radio_delivery_floor':.9,'bearer_delay_excess_ms':20,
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
    document={'id':'synthetic.calc.v037.normalization','version':'0.10.0',
              'title':'Invented normalized UL calculation fixture definition','access':'synthetic_fixture'}
    overlay={'schema_version':'0.1','mode':'synthetic','overlay_id':'synthetic.ul.calculation.overlay.v037',
             'version':'0.10.0','context':CTX,'documents':[document],'source_mappings':[],'evidence_mappings':[]}
    request={'schema_version':'0.1','mode':'synthetic','observation_id':'synthetic-ul-calculation-demo-v037',
             'as_of':'2026-12-22T12:05:00Z','overlay':{'id':overlay['overlay_id'],'version':'0.10.0'},'context':CTX,'requests':[]}
    definition={'schema_version':'0.1','mode':'synthetic','definition_id':'synthetic.ul.calculation.definition.v037',
                'version':'0.10.0','catalog':{'id':catalog['catalog_id'],'version':catalog['version']},
                'criteria':{'id':'synthetic.ul.illustrative.criteria.v037','version':'0.10.0','values':CRITERIA},
                'sources':[],'targets':[]}
    for k in required:
        pin={'id':k[0],'version':k[1]};code=k[0].removeprefix(PREFIX)
        definition['sources'].append({'source':pin,'contract_digest':_digest(sources[k])})
        overlay['source_mappings'].append({'source':pin,'document':{'id':document['id'],'version':'0.10.0'},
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
    snapshot={'schema_version':'0.1','mode':'synthetic','snapshot_id':'synthetic-v037-'+scenario,
              'plan_digest':plan['plan_digest'],'definition_digest':_digest(definition),'context':CTX,'sources':[]}
    for source in definition['sources']:
        code=source['source']['id'].removeprefix(PREFIX)
        if scenario=='incomplete' and code in ('rlc','pdcp','flow','qos','measurement','transport'):continue
        entry={**source,'scope':SCOPE,'observed_at':'2026-12-22T12:01:00Z','trace_token':'synthetic-v037-'+scenario+'-'+code+'-trace','records':[]}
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
    token=lambda x:'synthetic-v037-'+x
    for code in FIELDS:r.setdefault(code,{})
    for op,codes in GROUPS.items():
        for code in codes:r[code].update({op+'_context':token(op+'-ul-scope'),op+'_lineage':token(op+'-'+phase+'-'+str(i)),op+'_complete':True})
    impaired=cur and scenario not in ('normal','incomplete')
    active=lambda label:impaired and scenario==label
    payload=750000000 if impaired else 1500000000
    r['rate']['unique_payload_bytes']=payload
    if active('application-limited'):
        r['demand'].update(backlogged_bearer_seconds=30,ue_queue_backlogged_opportunities=3)
    def put(op,code,**values):
        assert set(op+'_'+k for k in values)==set(G_FIELDS[op][code]),(op,code,values)
        r[code].update({op+'_'+k:v for k,v in values.items()})
    def partition(op,code,total,bad,**extras):
        put(op,code,total=total,bad=bad,good=total-bad,unknown=0,**extras)
    op='lch_backlog_disparity'
    put(op,'demand',eligible=300,backlogged=270)
    put(op,'sched',eligible=300,grant=1000,affected=100 if active('logical-channel-priority') else 800,other=900 if active('logical-channel-priority') else 200,unknown=0)
    op='lch_policy_match'
    for c in ('conf','qos'):put(op,c,id=token('lch-policy-a'),applicable=True)
    put(op,'demand',total=100)
    partition(op,'sched',100,80 if active('logical-channel-priority') else 5,id=token('lch-policy-a'))
    retrans=800000000 if active('rlc-retransmission') else 100000000
    partition('rlc_am_retx_high','rlc',2000000000,retrans,id=token('am-bearer-a'),am=True)
    partition('rlc_new_payload_loss','rlc',2000000000,retrans,am=True,delivered=payload)
    put('rlc_new_payload_loss','rate',bytes=payload,seconds=300)
    put('rlc_new_payload_loss','sched',resources=10000000,rlc_total=2000000000)
    for op,code,label in (('rlc_rx_segment_gap','rlc','rlc-reassembly'),('pdcp_sequence_gap','pdcp','pdcp-reordering'),('pdcp_age_discard','pdcp','pdcp-discard')):
        partition(op,code,100,50 if active(label) else 5,id=token(op+'-bearer-a'))
    for op,code,label in (('rlc_reassembly_delay','rlc','rlc-reassembly'),('pdcp_delivery_wait','pdcp','pdcp-reordering')):
        for c in (code,'rate'):put(op,c,a_n=10,b_n=10,a_delay=[60 if active(label) else 12]*10,b_delay=[10]*10)
    op='pdcp_queue_age_high'
    put(op,'conf',id=token('discard-policy-a'),limit=100)
    put(op,'pdcp',id=token('discard-policy-a'),discard_age=[130 if active('pdcp-discard') else 100]*10,retained_age=[20 if active('pdcp-discard') else 95]*10,discard_n=10,retained_n=10)
    radio=1500000000 if active('transport-loss') or active('downstream-bottleneck') else payload
    offer=780000000 if active('application-limited') else 1500000000
    put('radio_delivery_normal','demand',bytes=offer,seconds=300)
    put('radio_delivery_normal','flow',bytes=radio,seconds=300,offered=offer)
    put('radio_delivery_normal','rate',bytes=radio,seconds=300)
    for c in ('flow','transport'):partition('post_radio_loss',c,100,50 if active('transport-loss') else 5,id=token('path-a'))
    put('post_radio_loss','paths',id=token('path-a'))
    op='post_radio_queue';queued=active('downstream-bottleneck')
    # Loss-only scenario is distinct from accumulating queue: its known loss is discarded.
    arrivals=radio;departures=payload;discard=arrivals-departures if active('transport-loss') else 0
    put(op,'flow',bytes=arrivals,seconds=300,id=token('path-a'))
    put(op,'paths',id=token('path-a'))
    put(op,'transport',id=token('path-a'),arrival=arrivals,departure=departures,discard=discard,buffer_start=0,buffer_end=arrivals-departures-discard,seconds=300,paced=240 if queued else 0)
    op='downstream_rate_disparity'
    put(op,'app',bytes=payload,seconds=300)
    put(op,'flow',bytes=radio,seconds=300,downstream=payload,id=token('path-a'))
    put(op,'paths',id=token('path-a'));put(op,'rate',bytes=payload,seconds=300)
    for kind in ('ambr','mfbr'):
        on=active('qos-'+kind);policy=dict(id=token(kind+'-policy-a'),cap=20000000,active=on,**{'class':'synthetic-non-gbr' if kind=='ambr' else 'synthetic-gbr'})
        for suffix in ('enforcement','plateau'):put(kind+'_'+suffix,'qos',**policy)
        put(kind+'_enforcement','flow',id=policy['id'],offered=1500000000,admitted=payload,seconds=300,limited=270 if on else 0)
        put(kind+'_plateau','demand',id=policy['id'],bytes=1500000000,seconds=300)
        put(kind+'_plateau','rate',id=policy['id'],bytes=payload,seconds=300)
    put('offered_load_low','app',bytes=offer,seconds=300)
    put('offered_load_low','demand',bytes=offer,seconds=300,backlogged=30 if active('application-limited') else 270,capacity=40000000)
    op='controlled_transfer_normal';ordinary=token('ordinary-'+phase+'-'+str(i))
    put(op,'app',bytes=1500000000,seconds=300,authorized=True,ordinary_lineage=ordinary)
    put(op,'paths',id=token('control-transfer-path-a'));put(op,'rate',bytes=1500000000,seconds=300,ordinary_lineage=ordinary)
    put(op,'rf',matched=True)
    metadata=dict(payload=token('payload-a'),duration=token('duration-a'),aggregation=token('aggregation-a'),filter=token('filter-b' if active('measurement-artifact') else 'filter-a'),direction=token('ul'))
    put('kpi_semantics_shift','measurement',**metadata)
    recalculated=1500000000 if active('measurement-artifact') else payload
    common=dict(method=token('independent-method-a'),reported_lineage=token('reported-'+phase+'-'+str(i)),bytes=recalculated,seconds=300)
    put('recomputed_rate_normal','measurement',**metadata,**common);put('recomputed_rate_normal','rate',**common)
    exp=[75,225] if active('cohort-mix') else [225,75]
    if active('cohort-mix'):parts=[468750000,281250000]
    elif impaired:parts=[703125000,46875000]
    else:parts=[1406250000,93750000]
    for op in ('cohort_mix_changed','within_cohort_stable'):
        common=dict(definition=token('ordered-fixed-cohorts-a-b'),exposure=exp)
        for c in ('cap','rf','demand'):put(op,c,**common)
        put(op,'rate',**common,payload=parts)
    return r

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--check',action='store_true');args=ap.parse_args()
    outputs=build()
    for name,data in outputs.items():
        path=OUT/name;rendered=json.dumps(data,indent=None if 'snapshot_id' in data else 2,allow_nan=False)+'\n'
        if args.check:
            if path.read_text()!=rendered:raise PackError('Stale synthetic UL fixture: '+name)
        else:path.write_text(rendered)
    print('Synthetic UL bearer/policy/path/measurement fixtures reproducible:',len(outputs))
if __name__=='__main__':main()

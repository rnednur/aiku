"""Reproducibly author synthetic normalized pilot fixtures (never source queries)."""
from datetime import timedelta
from pathlib import Path
import argparse
import json

from aiku.calculation import (VERSION, PREFIX, CALC_PREFIX, TARGETS, FIELDS, load_pilot_contracts,
                              calculate_evidence)
from aiku.integration import _digest, _key, compile_plan
from aiku.core import _stamp, PackError

ROOT=Path(__file__).resolve().parents[1]
EX=ROOT/'examples'
OUT=EX/'evidence-calculation'
CTX={'vendor':'synthetic-fixture','product':'synthetic-fixture','software':'1.0.0','technology':'NR'}
SCOPE={'anchor_token':'synthetic-cell-a','cohort_token':'synthetic-matched-cohort-a',
       'area_token':'synthetic-area-a','frequency_scope_token':'synthetic-band-a',
       'measurement_context_token':'synthetic-dl-payload-context-a','direction':'DL',
       'window_start':'2026-12-22T11:45:00Z','window_end':'2026-12-22T12:00:00Z',
       'baseline_token':'synthetic-approved-reference-a',
       'baseline_start':'2026-12-21T11:45:00Z','baseline_end':'2026-12-21T12:00:00Z'}
CRITERIA={'bin_seconds':300,'min_eligible_samples_per_bin':10,'min_rf_samples_per_bin':6,
          'throughput_drop_fraction':0.20,'sustained_bin_fraction':0.66,
          'prb_utilization_floor':0.90,'backlog_time_fraction_floor':0.70,
          'dl_symbol_fraction_drop':0.20,'normal_cqi_cdf_distance_max':0.10,
          'low_cqi_cutoff':8,'low_cqi_share_increase':0.20,'median_cqi_drop':2,
          'rsrp_median_drop_db':6}
# Fictional normalized fields; not native vendor counters.
SEMANTICS={
 'comparison_eligible':'Independent attestation of comparable eligible cohort, semantics and window.',
 'baseline_approved':'Independent attestation that the matched reference is approved normal.',
 'unique_payload_bytes':'Distinct useful delivered DL payload octets excluding retransmissions/duplicates at the fixed boundary.',
 'eligible_active_seconds':'Sum of nonoverlapping eligible active-bearer seconds; not wall-time average of UE rates.',
 'eligible_samples':'Support count for qualified eligible payload observations.',
 'payload_definition':'Versioned exact payload observation boundary and inclusion rules.',
 'time_definition':'Versioned exact eligible active time rules.',
 'backlogged_bearer_seconds':'Eligible bearer-time observed backlogged, independently sampled and reconciled.',
 'eligible_bearer_seconds':'Total qualified eligible bearer-time; not distinct UE count.',
 'controlled_transfer_absent':'Existing controlled-transfer branch absent in this fixture; do not infer it from no backlog.',
 'allocated_prb_symbols':'Allocated DL PRB-symbol units within available eligible resource denominator.',
 'available_prb_symbols':'Actual available DL PRB-symbol units, matched overhead and eligibility definition.',
 'usable_dl_symbols':'Effective usable direction-specific DL symbols, not nominal slot labels.',
 'candidate_symbols':'Comparable eligible candidate symbol opportunities.',
 'resource_definition':'Versioned qualified resource denominator definition.',
 'symbol_definition':'Versioned qualified symbol eligibility definition.',
 'cqi_table':'Actual comparable CQI table and applicable measurement semantics.',
 'bwp_context':'Actual compatible BWP/configuration context for CQI.',
 'rf_context':'Qualified matched RF measurement and cohort context.',
 'reference_signal_type':'Matched reference-signal measurement type, not interchangeable SS and CSI.',
 'cqi_histogram':'Complete 16-bin ordinal CQI counts for the qualified cohort.',
 'rsrp_dbm_samples':'Qualified matched reference-power samples in dBm; median only, no arithmetic sum.',
 'matched_location_band_device':'Independent spatial and device/band comparator qualification.',
}


def build():
    packs,routes,catalog=load_pilot_contracts(ROOT/'knowledge/packs/nr-dl-throughput',
                    EX/'evidence-bindings/nr-dl-throughput-v023-catalog.yaml',EX/'capabilities/telecom-v0.9.yaml')
    pack=next(iter(packs.values()))
    sources={_key(s):s for s in catalog['sources']}
    caps={c['id']:c for c in catalog['capabilities']}
    required=sorted({_key(s) for uid,eid in TARGETS for s in routes[uid][eid]['source_contracts']})
    document={'id':'synthetic.calc.normalization','version':VERSION,
              'title':'Invented normalized DL calculation fixture definition','access':'synthetic_fixture'}
    overlay={'schema_version':'0.1','mode':'synthetic','overlay_id':'synthetic.dl.calculation.overlay',
             'version':VERSION,'context':CTX,'documents':[document],'source_mappings':[],'evidence_mappings':[]}
    request={'schema_version':'0.1','mode':'synthetic','observation_id':'synthetic-dl-calculation-demo',
             'as_of':'2026-12-22T12:05:00Z','overlay':{'id':overlay['overlay_id'],'version':VERSION},
             'context':CTX,'requests':[]}
    targets=[]
    definition={'schema_version':'0.1','mode':'synthetic','definition_id':'synthetic.dl.calculation.definition',
                'version':VERSION,'catalog':{'id':catalog['catalog_id'],'version':catalog['version']},
                'criteria':{'id':'synthetic.dl.illustrative.criteria','version':VERSION,'values':CRITERIA},
                'sources':[],'targets':targets}
    for k in required:
        pin={'id':k[0],'version':k[1]}
        code=k[0].removeprefix(PREFIX)
        definition['sources'].append({'source':pin,'contract_digest':_digest(sources[k])})
        overlay['source_mappings'].append({'source':pin,'document':{'id':document['id'],'version':VERSION},
            'locator':'invented fixture fields, '+code,'native_fields':[
                {'id':'synthetic.calc.'+code+'.'+field,'kind':'record' if spec[1] in ('hist','rsrp') else 'aggregate',
                 'unit':spec[0],'semantics':SEMANTICS[field]} for field,spec in FIELDS[code].items()],
            'normalization_notes':'Fabricated prequalified typed records, not a physical table, counter or approved operator definition.'})
    for (uid,eid),calc in TARGETS.items():
        unit=pack.units[uid]
        predicate=next(e for e in unit['evidence'] if e['id']==eid)
        route=routes[uid][eid]
        pin={'id':CALC_PREFIX+calc,'version':VERSION}
        targets.append({'unit_id':uid,'unit_revision':unit['revision'],'evidence_id':eid,
                        'route_digest':_digest(route),'predicate_digest':_digest(predicate),
                        'capability_digest':_digest(caps[route['capability_id']]),'calculator':pin})
        overlay['evidence_mappings'].append({'unit_id':uid,'unit_revision':unit['revision'],'evidence_id':eid,
            'route':route,'harness_recipe':pin})
        request['requests'].append({'request_id':'synthetic-'+uid+'-'+eid,'unit_id':uid,
                                    'unit_revision':unit['revision'],'evidence_id':eid,'scope':SCOPE})
    definition['overlay_digest']=_digest(overlay)
    plan=compile_plan(overlay,request,packs,routes)
    outputs={'definition.json':definition,'overlay.json':overlay,'request.json':request}
    summary={}
    for scenario in ('congestion','coverage','slot-scarcity','incomplete'):
        snapshot=make_snapshot(scenario,plan,definition)
        report=calculate_evidence(definition,snapshot,overlay,request,packs,routes,catalog)
        outputs[scenario+'.json']=snapshot
        summary[scenario]={'predicate_states':{t['unit_id']+'/'+t['evidence_id']:t['state'] for t in report['traces']},
                           'fully_supported':sorted(a['unit_id'] for a in report['replay']['assessments'] if a['all_required_supported']),
                           'result_counts':{s:sum(t['state']==s for t in report['traces']) for s in ('supported','refuted','unknown')}}
    outputs['expected-summary.json']=summary
    return outputs


def make_snapshot(scenario,plan,definition):
    snapshot={'schema_version':'0.1','mode':'synthetic','snapshot_id':'synthetic-calculation-'+scenario,
              'plan_digest':plan['plan_digest'],'definition_digest':_digest(definition),'context':CTX,'sources':[]}
    for source in definition['sources']:
        code=source['source']['id'].removeprefix(PREFIX)
        if scenario=='incomplete' and code=='rf':continue
        entry={**source,'scope':SCOPE,'observed_at':'2026-12-22T12:01:00Z',
               'trace_token':'synthetic-'+scenario+'-'+code+'-trace','records':[]}
        for phase,start in [('current',SCOPE['window_start']),('baseline',SCOPE['baseline_start'])]:
            for i in range(3):
                when=_stamp(start)+timedelta(seconds=300*i)
                end=when+timedelta(seconds=300)
                values=records(scenario,phase,i)[code]
                entry['records'].append({'phase':phase,'start':when.isoformat().replace('+00:00','Z'),
                    'end':end.isoformat().replace('+00:00','Z'),'quality':'qualified',
                    'values':{f:{'unit':FIELDS[code][f][0],'value':v} for f,v in values.items()}})
        snapshot['sources'].append(entry)
    return snapshot


def records(scenario,phase,i):
    current=phase=='current'
    coverage=current and scenario=='coverage'
    slots=current and scenario=='slot-scarcity'
    load=45 if coverage else (95 if current else 65)
    cqi=[0]*16
    for k in ([4,5,6,6,7,8,8,9,9,10,11,12] if coverage else [8,9,10,10,11,11,12,12,12,13,13,14]):
        cqi[k]+=1
    return {
      'ctx':{'comparison_eligible':True,'baseline_approved':True},
      'rate':{'unique_payload_bytes':1500000000 if current else 3000000000,'eligible_active_seconds':300,
              'eligible_samples':30,'payload_definition':'synthetic-unique-delivered-payload',
              'time_definition':'synthetic-eligible-active-bearer-time'},
      'demand':{'backlogged_bearer_seconds':270,'eligible_bearer_seconds':300,'controlled_transfer_absent':True},
      'sched':{'allocated_prb_symbols':load*100,'available_prb_symbols':10000,
                'usable_dl_symbols':500 if slots else 750,'candidate_symbols':1000,
                'resource_definition':'synthetic-prb-symbol-denominator','symbol_definition':'synthetic-candidate-symbols'},
      'conf':{'resource_definition':'synthetic-prb-symbol-denominator','symbol_definition':'synthetic-candidate-symbols',
              'cqi_table':'synthetic-cqi-table-a','bwp_context':'synthetic-bwp-context-a'},
      'rf':{'cqi_histogram':cqi,'rsrp_dbm_samples':[x-(10 if coverage else 0) for x in [-95,-94,-93,-92,-91,-90,-89,-88]],
            'cqi_table':'synthetic-cqi-table-a','bwp_context':'synthetic-bwp-context-a',
            'rf_context':'synthetic-rf-measurement-cohort','reference_signal_type':'synthetic-ss-rsrp'},
      'spatial':{'matched_location_band_device':True}}


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--check',action='store_true')
    args=ap.parse_args()
    outputs=build()
    for name,data in outputs.items():
        path=OUT/name
        rendered=json.dumps(data,indent=2,allow_nan=False)+'\n'
        if args.check:
            if path.read_text()!=rendered:
                raise PackError(f'Stale synthetic calculation fixture: {name}')
        else:
            path.write_text(rendered)
    print('Synthetic DL calculation fixtures reproducible:',len(outputs))


if __name__=='__main__':
    main()

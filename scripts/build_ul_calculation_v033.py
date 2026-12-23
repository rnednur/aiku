"""Build the versioned vendor-neutral UL calculation family and synthetic cases."""
from datetime import timedelta
from pathlib import Path
import argparse
import json

from aiku.calculation import VERSION, PREFIX, load_pilot_contracts, calculate_evidence
from aiku.calculation_v033 import TARGETS,FIELDS,FIELD_DEFS,GROUPS,CALC_PREFIX
from aiku.integration import _digest,_key,compile_plan
from aiku.core import _stamp,PackError

ROOT=Path(__file__).resolve().parents[1];EX=ROOT/'examples';OUT=EX/'evidence-calculation-v033'
CTX={'vendor':'synthetic-fixture','product':'synthetic-fixture','software':'1.0.0','technology':'NR'}
SCOPE={'anchor_token':'synthetic-cell-a','cohort_token':'synthetic-ul-matched-cohort-a',
       'area_token':'synthetic-area-a','frequency_scope_token':'synthetic-ul-band-a',
       'measurement_context_token':'synthetic-ul-payload-context-a','direction':'UL',
       'window_start':'2026-12-22T11:45:00Z','window_end':'2026-12-22T12:00:00Z',
       'baseline_token':'synthetic-approved-ul-reference-a',
       'baseline_start':'2026-12-21T11:45:00Z','baseline_end':'2026-12-21T12:00:00Z'}
CRITERIA={
 'bin_seconds':300,'min_eligible_samples_per_bin':10,'min_events_per_bin':6,
 'throughput_drop_fraction':.2,'sustained_bin_fraction':.66,'backlog_time_fraction_floor':.7,
 'prb_utilization_floor':.9,'prb_headroom_floor':.3,'joint_exposure_floor':.6,
 'near_ceiling_db':1.5,'power_tolerance_db':.5,'tx_stability_db':1.5,'phr_low_db':2,
 'phr_max_age_ms':40,'limited_occasion_fraction':.7,'psd_drop_db':3,
 'grant_rate_drop':.25,'queue_growth_bytes':1000,'interference_rise_db':3,
 'signal_stability_db':1.5,'rx_quality_drop_db':3,'bler_increase':.1,'retx_share_increase':.15,
 'payload_efficiency_drop':.2,'sr_pending_increase_ms':10,'sr_grant_increase_ms':10,
 'sr_residual_stability_ms':5,'bsr_max_age_ms':40,'bsr_mismatch_bytes':200,
 'failed_grant_share_floor':.1,
}
SEMANTICS={
 'comparison_eligible':'Independent attestation of comparable eligible UL cohort, measurement boundary and window.',
 'baseline_approved':'Independent attestation that matched UL reference is approved normal.',
 'unique_payload_bytes':'Distinct useful successfully delivered UL payload bytes, excludes repeat/duplicate bytes at fixed boundary.',
 'eligible_active_seconds':'Sum of nonoverlapping eligible UL active bearer seconds, never average UE throughput.',
 'eligible_samples':'Independent qualified eligible samples for UL payload observation.',
 'payload_definition':'Exact versioned UL payload inclusion and observation boundary.',
 'time_definition':'Exact versioned UL active-time denominator.',
 'backlogged_bearer_seconds':'Independently observed UL new-payload backlogged eligible bearer time.',
 'eligible_bearer_seconds':'Independently observed eligible UL bearer time.',
 'controlled_transfer_absent':'Existing separate controlled-transfer demand alternative known absent; cannot infer from no queue.',
}
for group,codes in GROUPS.items():
    SEMANTICS.update({group+'_context':'Exact source-independent matched UL population, physical measurement method, accounting boundary and comparator identity for '+group+'.',
                      group+'_lineage':'Unique per-bin independently reconciled aligned observation identity for '+group+'.',
                      group+'_complete':'Independent complete qualified UL observation for '+group+'; distinct identity, paired order and any applicable follow-up/eligibility requirements resolved.'})
SCENARIOS=('power-limited','ul-prb-congestion','grant-underallocation','interference','harq-retransmission','sr-delay',
           'bsr-stale','missed-ul-grant','normal','incomplete')

def build():
    packs,routes,catalog=load_pilot_contracts(ROOT/'knowledge/packs/nr-ul-throughput',
                    EX/'evidence-bindings/nr-ul-throughput-v023-catalog.yaml',EX/'capabilities/telecom-v0.9.yaml')
    pack=next(iter(packs.values()))
    sources={_key(s):s for s in catalog['sources']};caps={c['id']:c for c in catalog['capabilities']}
    required=sorted({_key(s) for uid,eid in TARGETS for s in routes[uid][eid]['source_contracts']})
    document={'id':'synthetic.calc.v033.normalization','version':'0.6.0',
              'title':'Invented normalized UL calculation fixture definition','access':'synthetic_fixture'}
    overlay={'schema_version':'0.1','mode':'synthetic','overlay_id':'synthetic.ul.calculation.overlay.v033',
             'version':'0.6.0','context':CTX,'documents':[document],'source_mappings':[],'evidence_mappings':[]}
    request={'schema_version':'0.1','mode':'synthetic','observation_id':'synthetic-ul-calculation-demo-v033',
             'as_of':'2026-12-22T12:05:00Z','overlay':{'id':overlay['overlay_id'],'version':'0.6.0'},'context':CTX,'requests':[]}
    definition={'schema_version':'0.1','mode':'synthetic','definition_id':'synthetic.ul.calculation.definition.v033',
                'version':'0.6.0','catalog':{'id':catalog['catalog_id'],'version':catalog['version']},
                'criteria':{'id':'synthetic.ul.illustrative.criteria.v033','version':'0.6.0','values':CRITERIA},
                'sources':[],'targets':[]}
    for k in required:
        pin={'id':k[0],'version':k[1]};code=k[0].removeprefix(PREFIX)
        definition['sources'].append({'source':pin,'contract_digest':_digest(sources[k])})
        overlay['source_mappings'].append({'source':pin,'document':{'id':document['id'],'version':'0.6.0'},
            'locator':'invented UL normalization fields, '+code,'native_fields':[
             {'id':'synthetic.calc.'+code+'.'+field,'kind':'record' if spec[1] in ('rsrp','ms_samples','integer_vector') else 'aggregate',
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
    snapshot={'schema_version':'0.1','mode':'synthetic','snapshot_id':'synthetic-v033-'+scenario,
              'plan_digest':plan['plan_digest'],'definition_digest':_digest(definition),'context':CTX,'sources':[]}
    for source in definition['sources']:
        code=source['source']['id'].removeprefix(PREFIX)
        if scenario=='incomplete' and code in ('power','ctrl','harq','interf'):continue
        entry={**source,'scope':SCOPE,'observed_at':'2026-12-22T12:01:00Z','trace_token':'synthetic-v033-'+scenario+'-'+code+'-trace','records':[]}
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
    def iscase(name):return cur and scenario==name
    power=iscase('power-limited');congest=iscase('ul-prb-congestion');grant=iscase('grant-underallocation')
    interf=iscase('interference');harq=iscase('harq-retransmission');sr=iscase('sr-delay')
    bsr=iscase('bsr-stale');missed=iscase('missed-ul-grant')
    impair=cur and scenario!='normal'
    token=lambda x:'synthetic-v033-'+x
    # Six distinct paired occasion samples per bin. Matching is an external
    # attestation, never inferred by equal vector lengths alone.
    six=lambda x:[x]*6
    r={code:{} for code in FIELDS}
    for group,codes in GROUPS.items():
        for code in codes:
            r[code].update({group+'_context':token(group+'-ul-scope'),group+'_lineage':token(group+'-'+phase+'-'+str(i)),
                            group+'_complete':True})
    r['ctx'].update(comparison_eligible=True,baseline_approved=True)
    r['rate'].update(unique_payload_bytes=750000000 if impair else 1500000000,eligible_active_seconds=300,
        eligible_samples=30,payload_definition=token('ul-useful-payload'),time_definition=token('ul-active-time'),
        psd_pairs=6,psd_small_bytes=6000000,psd_large_bytes=4500000 if power else 9000000,
        psd_small_seconds=6,psd_large_seconds=6,retx_payload_bytes=500000 if harq else 1000000)
    r['demand'].update(backlogged_bearer_seconds=270,eligible_bearer_seconds=300,controlled_transfer_absent=True,
        ue_queue_authorized=True,ue_queue_eligible_opportunities=30,ue_queue_backlogged_opportunities=27,
        multiue_backlogged_occupied_seconds=245 if congest else 30,multiue_eligible_seconds=300,
        grant_backlogged_seconds=270,queue_headroom_start_bytes=10000,queue_headroom_end_bytes=20000 if grant else 10000,
        queue_headroom_opportunities=30,sr_new_backlog_events=6,sr_grant_events=6,
        bsr_queue_bytes=six(1600 if bsr else 500),bsr_queue_valid=True)
    r['conf'].update(resource_definition=token('actual-ul-eligible-prb-symbols'))
    r['sched'].update(resource_definition=token('actual-ul-eligible-prb-symbols'),allocated_prb_symbols=9500 if congest else 5000,
        available_prb_symbols=10000,multiue_eligible_seconds=300,multiue_occupied_seconds=260 if congest else 40,
        grant_backlogged_seconds=270,grant_new_payload_capacity_bytes=750000000 if grant else 1500000000,
        queue_headroom_opportunities=30,queue_headroom_allocated=950 if congest else 500,queue_headroom_available=1000,
        tx_eligible_occasions=6,psd_small_prbs=10,psd_large_prbs=40,psd_pairs=6,signal_prbs=20,
        retx_allocated=10000,retx_payload_allocated=10000,sr_grant_events=6,sr_grant_delay_ms=six(45 if sr else 15),
        issued_grants=100,no_tx_after_failed_grant=20 if missed else 1,failed_grant_tx=0,failed_grant_unresolved=0)
    r['power'].update(tx_dbm=six(22.5 if power else 13),tx_ceiling_dbm=six(23),tx_actual_qualified=True,
        phr_db=six(1 if power else 10),phr_age_ms=six(10),phr_tx_dbm=six(22.5 if power else 13),phr_ceiling_dbm=six(23),
        phr_actual_applicable=True,psd_small_tx_dbm=six(22 if power else 10),psd_large_tx_dbm=six(23 if power else 16),
        psd_large_ceiling_dbm=six(23),signal_tx_dbm=six(13))
    r['rf'].update(rx_sinr_db=six(1 if interf else 10),psd_small_dbm_per_prb=six(-90),
        psd_large_dbm_per_prb=six(-95 if power else -90),signal_desired_dbm=six(-85))
    r['interf'].update(interference_dbm=six(-86 if interf else -96),signal_interference_dbm=six(-86 if interf else -96))
    r['harq'].update(first_attempts=100,first_crc_ok=70 if harq else 90,first_crc_fail=25 if harq else 5,
        first_dtx=5,first_unresolved=0,retx_new=5000 if harq else 8000,retx_repeat=4000 if harq else 1000,
        retx_configured_repetition=500,retx_other=500,retx_unresolved=0,
        retx_payload_new=5000 if harq else 8000,retx_payload_repeat=4000 if harq else 1000,
        retx_payload_repetition=500,retx_payload_other=500,retx_payload_unresolved=0)
    r['ctrl'].update(sr_events=6,sr_pending_ms=six(35 if sr else 5),sr_grant_events=6,sr_grant_pending_ms=six(35 if sr else 5),
        bsr_age_ms=six(100 if bsr else 10),bsr_lcg_applicable=True,bsr_lower_bytes=six(400),bsr_upper_bytes=six(600),
        bsr_bounds_valid=True,bsr_observed_queue_delta_bytes=six(100),decoded_grants=80 if missed else 99,
        failed_grants=20 if missed else 1,unresolved_grants=0)
    return r

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--check',action='store_true');args=ap.parse_args()
    outputs=build()
    for name,data in outputs.items():
        path=OUT/name;rendered=json.dumps(data,indent=2,allow_nan=False)+'\n'
        if args.check:
            if path.read_text()!=rendered:raise PackError('Stale synthetic UL fixture: '+name)
        else:path.write_text(rendered)
    print('Synthetic UL calculation fixtures reproducible:',len(outputs))

if __name__=='__main__':main()

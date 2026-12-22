"""Deterministic expanded synthetic DL fixtures, independent of the v0.28 files."""
from datetime import timedelta
from pathlib import Path
import argparse
import json
import runpy

from aiku.calculation import VERSION, PREFIX, CALC_PREFIX, load_pilot_contracts, calculate_evidence
from aiku.calculation_v029 import TARGETS, FIELDS
from aiku.integration import _digest, _key, compile_plan
from aiku.core import _stamp, PackError

ROOT=Path(__file__).resolve().parents[1]
EX=ROOT/'examples';OUT=EX/'evidence-calculation-v029'
PREVIOUS=runpy.run_path(str(ROOT/'scripts/build_dl_calculation_v028.py'))
CTX=PREVIOUS['CTX']
SCOPE=PREVIOUS['SCOPE']
CRITERIA={**PREVIOUS['CRITERIA'],
    'min_events_per_bin':10,'min_wait_samples_per_bin':6,
    'bler_increase':0.05,'bler_normal_abs_delta_max':0.03,'harq_resource_fraction_increase':0.05,
    'feedback_invalid_fraction_increase':0.10,'ul_control_decode_failure_increase':0.10,
    'mcs_median_delta':2,'scheduler_relative_drop':0.20,'scheduler_peer_ratio_max':0.80,
    'control_occupancy_increase':0.15,'control_headroom_floor':0.20,'grant_wait_increase_ms':5,
    'prb_headroom_floor':0.15,'rlc_retx_ratio_increase':0.10,'rlc_expiry_fraction_increase':0.05,
    'pdcp_discard_fraction_increase':0.05,'pdcp_queue_age_ratio_increase':0.15,
    'pdcp_reordering_wait_increase_ms':5,'path_delay_diff_increase_ms':5,
}
# Explicit semantics for invented typed fields, not vendor definitions.
SEMANTICS={**PREVIOUS['SEMANTICS'],
    'mcs_table':'Approved comparable actual initial PDSCH MCS table identity.',
    'mcs_allowed_indices':'Explicit applicable nonreserved ordinal indices from the qualified context.',
    'initial_mcs_histogram':'Per-bin counts of actual initial PDSCH transmission assignments by ordinal MCS index under the actual table.',
    'link_stratum':'Independently matched CSI, assignment and initial-decode cohort scope; no CQI-to-MCS inference.',
    'pdsch_resource_context':'Matched directional PDSCH allocated resource definition and scope including repetitions classification.',
    'pdsch_tx_prb_symbols':'PDSCH actual initial and retransmission PRB-symbol resource units in the exact qualified boundary.',
    'initial_tx_count':'Eligible first-transmission PDSCH assignments with actual receive outcome observation; distinct from retransmission attempts.',
    'initial_decode_failures':'Qualified first-transmission decoding failures; not missing HARQ feedback or DTX.',
    'initial_decode_unknown':'Unresolved eligible initial decode outcomes, never treated as failures or successes.',
    'tx_prb_symbols':'Independently reconciled total initial and retransmission PDSCH resource units with the same denominator.',
    'retx_prb_symbols':'Qualified PDSCH HARQ retransmission resource units, excluding deliberate repetition by the declared semantics.',
    'feedback_context':'Exact eligible feedback opportunity direction, format and receiver scope.',
    'feedback_expected':'Actual independently matched expected feedback opportunities for affected DL assignments.',
    'feedback_dtx_or_invalid':'Qualified missing/DTX or invalid feedback outcomes, distinct from missing capture.',
    'feedback_observation_unknown':'Unobserved feedback opportunities; not DTX or valid decode.',
    'expected_feedback_count':'Independent eligible expected feedback opportunity count.',
    'observed_feedback_tx_count':'Independently observed actual UL feedback transmissions eligible for decode observation.',
    'ul_feedback_eligible':'Qualified actual transmitted UL feedback decode observations, excluding untransmitted opportunities.',
    'ul_feedback_decode_failures':'Actual qualified UL control decode failures on those observed transmissions.',
    'ul_feedback_unknown':'Unresolved UL control receive outcomes among eligible actual transmissions.',
    'peer_context':'Matched target and disjoint comparable peers in fixed direction, radio, QoS and demand scope.',
    'target_peer_prb_symbols':'Actual allocated PRB-symbols for the target in the peer comparison.',
    'other_peer_prb_symbols':'Actual allocated PRB-symbols for the other disjoint peers, not inclusive of the target.',
    'target_backlogged_seconds':'Qualified target eligible backlogged bearer-time.',
    'other_peer_backlogged_seconds':'Qualified disjoint peer eligible backlogged bearer-time.',
    'peer_quality_matched':'Independent attestation of comparable peer/target applicable radio-quality context.',
    'peer_qos_matched':'Independent attestation of comparable peer/target applicable QoS treatment and eligibility.',
    'control_context':'Actual comparable CORESET/search/monitoring opportunity resource definition.',
    'control_opportunity_eligible':'Actual qualified scheduling opportunity eligibility, not guaranteed grant.',
    'occupied_control_elements':'Allocated occupied CCE units in the defined eligible control opportunities.',
    'eligible_control_elements':'Actual available eligible CCE units in the exact matching control resource definition.',
    'grant_wait_context':'Matched eligible backlog-to-grant interval and population semantics.',
    'grant_wait_ms':'Existing elapsed time from eligible backlogged data availability to valid DL grant for matched observations.',
    'grant_wait_complete':'Complete uncensored eligible wait observation attestation.',
    'eligible_grant_wait_count':'Independent count of eligible waits expected in the qualified interval.',
    'rlc_bearer_context':'Versioned applicable effective RLC bearer scope and direction.',
    'rlc_mode':'Actually configured or observed effective RLC mode token (AM/UM/TM); no mode inferred from counters.',
    'tx_segment_definition':'Exact normalized AM transmitter initial versus repeated segment accounting including segmentation scope.',
    'initial_segment_bytes':'Qualified initial-delivery RLC AM segment volume, independently reconciled within the affected bearer; never assumed from attempted transmission.',
    'retx_segment_bytes':'Repeated AM transmitter segment volume, including multiple repeats, not distinct delivered SDUs.',
    'initial_segment_count':'Qualified initial segment delivery support.',
    'initial_delivery_qualified':'Independent attestation of valid initial segment delivery denominator.',
    'rx_context':'Applicable receiver capture and timer/sequence scope.',
    'rx_timer_starts':'Qualified receiving reassembly timer starts during attributable observation windows.',
    'rx_timer_expiries':'Matched reassembly timer expiry outcomes for those starts, not sender retransmissions.',
    'rx_timer_unknown':'Unresolved receiving timer outcomes among scoped starts.',
    'eligible_sequence_positions':'Qualified point-in-bin receiving sequence position observation support.',
    'pending_missing_positions':'Distinct positions or incomplete segments awaiting delivery at the qualified point observation.',
    'sequence_observation_complete':'Independent full receiver sequence visibility attestation for the point sample.',
    'pdcp_tx_context':'Matched PDCP transmitter bearer and eligible SDU lifecycle accounting scope.',
    'tx_eligible_sdu':'Distinct eligible transmitter SDU lifecycle outcomes with defined follow-up window.',
    'tx_discarded_sdu':'Qualified actual transmitter SDU discard outcomes.',
    'tx_outcome_unknown':'Unresolved eligible SDU outcomes, not assumed discards.',
    'discard_event_qualified':'Discard event reason/timestamp and scope qualification (synthetic prequalified source).',
    'queued_sdu_age_ms':'Qualified existing transmitter queued SDU age samples; not inferred from throughput.',
    'queue_age_complete':'Complete qualified queue-age sampling under the declared exposure.',
    'pdcp_discard_timer_ms':'Actual finite applicable configured discard timer in scope; no assumed universal timer.',
    'pdcp_rx_context':'Exact receiver bearer and reordering observation semantics.',
    'reordering_wait_ms':'Qualified independently captured reordering waits at receiving PDCP endpoint.',
    'reordering_wait_complete':'Complete uncensored eligible receiver wait sample capture.',
    'path_pair_context':'Actual versioned independent distinct effective path pair on the same PDCP bearer.',
    'pair_lineage':'Per-bin privacy-safe lineage identity of matched same-bearer paired SDUs; no addresses or raw identifiers.',
    'paired_sdu_count':'Independent qualified matched SDU pair count at the PDCP bearer.',
    'paired_arrival_delta_ms':'Absolute differential arrival delays of simultaneously qualified same-bearer SDU pairs on actual distinct paths.',
    'paired_arrival_complete':'Complete independently matched eligible pair observations within the bin.',
    'distinct_effective_paths':'Independent qualification that the paired paths were distinct and effective during observation.',
}
SCENARIOS=('aggressive-mcs','conservative-mcs','harq-feedback','scheduler-share','pdcch-pressure','bearer-impairment','incomplete')


def build():
    packs,routes,catalog=load_pilot_contracts(ROOT/'knowledge/packs/nr-dl-throughput',
                    EX/'evidence-bindings/nr-dl-throughput-v023-catalog.yaml',EX/'capabilities/telecom-v0.9.yaml')
    pack=next(iter(packs.values()))
    sources={_key(s):s for s in catalog['sources']};caps={c['id']:c for c in catalog['capabilities']}
    required=sorted({_key(s) for uid,eid in TARGETS for s in routes[uid][eid]['source_contracts']})
    document={'id':'synthetic.calc.v029.normalization','version':'0.2.0',
              'title':'Invented normalized expanded DL calculation fixture definition','access':'synthetic_fixture'}
    overlay={'schema_version':'0.1','mode':'synthetic','overlay_id':'synthetic.dl.calculation.overlay.v029',
             'version':'0.2.0','context':CTX,'documents':[document],'source_mappings':[],'evidence_mappings':[]}
    request={'schema_version':'0.1','mode':'synthetic','observation_id':'synthetic-dl-calculation-expanded-demo',
             'as_of':'2026-12-22T12:05:00Z','overlay':{'id':overlay['overlay_id'],'version':'0.2.0'},
             'context':CTX,'requests':[]}
    targets=[]
    definition={'schema_version':'0.1','mode':'synthetic','definition_id':'synthetic.dl.calculation.definition.v029',
                'version':'0.2.0','catalog':{'id':catalog['catalog_id'],'version':catalog['version']},
                'criteria':{'id':'synthetic.dl.illustrative.criteria.v029','version':'0.2.0','values':CRITERIA},
                'sources':[],'targets':targets}
    for k in required:
        pin={'id':k[0],'version':k[1]};code=k[0].removeprefix(PREFIX)
        definition['sources'].append({'source':pin,'contract_digest':_digest(sources[k])})
        overlay['source_mappings'].append({'source':pin,'document':{'id':document['id'],'version':'0.2.0'},
            'locator':'invented expanded fixture fields, '+code,'native_fields':[
             {'id':'synthetic.calc.'+code+'.'+field,'kind':'record' if spec[1] in ('hist','rsrp','mcs_hist','mcs_indices','ms_samples') else 'aggregate',
              'unit':spec[0],'semantics':SEMANTICS[field]} for field,spec in FIELDS[code].items()],
            'normalization_notes':'Fabricated prequalified typed records, not a native vendor or operator mapping.'})
    for (uid,eid),calc in TARGETS.items():
        unit=pack.units[uid]; predicate=next(e for e in unit['evidence'] if e['id']==eid)
        route=routes[uid][eid];pin={'id':CALC_PREFIX+calc,'version':VERSION}
        targets.append({'unit_id':uid,'unit_revision':unit['revision'],'evidence_id':eid,
                        'route_digest':_digest(route),'predicate_digest':_digest(predicate),
                        'capability_digest':_digest(caps[route['capability_id']]),'calculator':pin})
        overlay['evidence_mappings'].append({'unit_id':uid,'unit_revision':unit['revision'],'evidence_id':eid,
            'route':route,'harness_recipe':pin})
        request['requests'].append({'request_id':'synthetic-'+uid+'-'+eid,'unit_id':uid,
                                    'unit_revision':unit['revision'],'evidence_id':eid,'scope':SCOPE})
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
    snapshot={'schema_version':'0.1','mode':'synthetic','snapshot_id':'synthetic-v029-'+scenario,
              'plan_digest':plan['plan_digest'],'definition_digest':_digest(definition),'context':CTX,'sources':[]}
    for source in definition['sources']:
        code=source['source']['id'].removeprefix(PREFIX)
        if scenario=='incomplete' and code in ('harq','paths'):
            continue
        entry={**source,'scope':SCOPE,'observed_at':'2026-12-22T12:01:00Z',
               'trace_token':'synthetic-v029-'+scenario+'-'+code+'-trace','records':[]}
        for phase,start in [('current',SCOPE['window_start']),('baseline',SCOPE['baseline_start'])]:
            for i in range(3):
                when=_stamp(start)+timedelta(seconds=300*i);end=when+timedelta(seconds=300)
                values=records(scenario,phase,i)[code]
                entry['records'].append({'phase':phase,'start':when.isoformat().replace('+00:00','Z'),
                    'end':end.isoformat().replace('+00:00','Z'),'quality':'qualified',
                    'values':{f:{'unit':FIELDS[code][f][0],'value':v} for f,v in values.items()}})
        snapshot['sources'].append(entry)
    return snapshot


def records(scenario,phase,i):
    active=phase=='current'
    aggressive=active and scenario in ('aggressive-mcs','incomplete')
    conservative=active and scenario=='conservative-mcs'
    feedback=active and scenario=='harq-feedback'
    scheduler=active and scenario=='scheduler-share'
    control=active and scenario=='pdcch-pressure'
    bearer=active and scenario=='bearer-impairment'
    result=PREVIOUS['records']('congestion',phase,i)
    allocated=6000 if active else 6500
    result['sched']['allocated_prb_symbols']=allocated
    hist=[0]*32;hist[18 if aggressive else 10 if conservative else 14]=100
    pair='synthetic-matched-pair-'+phase+'-'+str(i)
    result['conf'].update(mcs_table='synthetic-qualified-mcs-table',mcs_allowed_indices=list(range(28)),
        rlc_mode='synthetic-rlc-am',rlc_bearer_context='synthetic-rlc-bearer',pdcp_discard_timer_ms=100,
        pdcp_tx_context='synthetic-pdcp-tx')
    result['sched'].update(mcs_table='synthetic-qualified-mcs-table',initial_mcs_histogram=hist,
        link_stratum='synthetic-matched-csi-stratum',pdsch_resource_context='synthetic-pdsch-resources',
        pdsch_tx_prb_symbols=allocated,peer_context='synthetic-matched-peers',
        target_peer_prb_symbols=500 if scheduler else 2500,other_peer_prb_symbols=4500 if scheduler else 2500,
        control_context='synthetic-control-context',control_opportunity_eligible=True,
        grant_wait_context='synthetic-wait-context',grant_wait_ms=[x+(20 if control else 0) for x in [3,4,5,5,6,7]],
        grant_wait_complete=True)
    result['demand'].update(peer_context='synthetic-matched-peers',target_backlogged_seconds=270,
        other_peer_backlogged_seconds=270,grant_wait_context='synthetic-wait-context',eligible_grant_wait_count=6)
    result['rf'].update(link_stratum='synthetic-matched-csi-stratum',peer_context='synthetic-matched-peers',
        peer_quality_matched=True,feedback_context='synthetic-harq-feedback',
        ul_feedback_eligible=80 if feedback else 98,ul_feedback_decode_failures=15 if feedback else 3,
        ul_feedback_unknown=0)
    result.update({
        'harq':{'link_stratum':'synthetic-matched-csi-stratum','initial_tx_count':100,
                'initial_decode_failures':25 if aggressive else 5,'initial_decode_unknown':0,
                'pdsch_resource_context':'synthetic-pdsch-resources','tx_prb_symbols':allocated,
                'retx_prb_symbols':2000 if aggressive or feedback else 300,
                'feedback_context':'synthetic-harq-feedback','feedback_expected':100,
                'feedback_dtx_or_invalid':35 if feedback else 5,'feedback_observation_unknown':0},
        'ctrl':{'feedback_context':'synthetic-harq-feedback','expected_feedback_count':100,
                'observed_feedback_tx_count':80 if feedback else 98,
                'control_context':'synthetic-control-context','occupied_control_elements':95 if control else 50,
                'eligible_control_elements':100},
        'qos':{'peer_context':'synthetic-matched-peers','peer_qos_matched':True},
        'rlc':{'rlc_bearer_context':'synthetic-rlc-bearer','rlc_mode':'synthetic-rlc-am',
               'tx_segment_definition':'synthetic-am-segment-bytes','initial_segment_bytes':100000,
               'retx_segment_bytes':35000 if bearer else 5000,'initial_segment_count':100,'initial_delivery_qualified':True,
               'rx_context':'synthetic-rlc-receiver','rx_timer_starts':100,
               'rx_timer_expiries':20 if bearer else 2,'rx_timer_unknown':0,
               'eligible_sequence_positions':100,'pending_missing_positions':15 if bearer else 0,
               'sequence_observation_complete':True},
        'pdcp':{'pdcp_tx_context':'synthetic-pdcp-tx','tx_eligible_sdu':100,'tx_discarded_sdu':15 if bearer else 1,
                'tx_outcome_unknown':0,'discard_event_qualified':True,
                'queued_sdu_age_ms':[x+(60 if bearer else 0) for x in [7,8,10,10,12,13]],'queue_age_complete':True,
                'pdcp_rx_context':'synthetic-pdcp-rx','reordering_wait_ms':[x+(25 if bearer else 0) for x in [1,2,3,3,4,5]],
                'reordering_wait_complete':True,'path_pair_context':'synthetic-distinct-path-pair',
                'pair_lineage':pair,'paired_sdu_count':6},
        'flow':{'path_pair_context':'synthetic-distinct-path-pair','pair_lineage':pair,
                'paired_arrival_delta_ms':[x+(18 if bearer else 0) for x in [1,1,2,2,3,3]],'paired_arrival_complete':True},
        'paths':{'path_pair_context':'synthetic-distinct-path-pair','distinct_effective_paths':True},
    })
    return result


def main():
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');args=p.parse_args()
    for name,data in build().items():
        path=OUT/name;rendered=json.dumps(data,indent=2,allow_nan=False)+'\n'
        if args.check:
            if path.read_text()!=rendered:raise PackError(f'Stale expanded calculation artifact: {name}')
        else:path.write_text(rendered)
    print('Expanded synthetic DL calculation artifacts reproducible: 11')

if __name__=='__main__':main()

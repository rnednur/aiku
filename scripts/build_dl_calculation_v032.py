"""Reproducible synthetic transport, QoS and measurement-quality fixtures."""
from datetime import timedelta
from pathlib import Path
import argparse
import json
import runpy

from aiku.calculation import VERSION, PREFIX, CALC_PREFIX, load_pilot_contracts, calculate_evidence
from aiku.calculation_v032 import TARGETS, FIELDS, GROUPS
from aiku.integration import _digest, _key, compile_plan
from aiku.core import _stamp, PackError

ROOT=Path(__file__).resolve().parents[1]
EX=ROOT/'examples';OUT=EX/'evidence-calculation-v032'
PREVIOUS=runpy.run_path(str(ROOT/'scripts/build_dl_calculation_v031.py'))
CTX=PREVIOUS['CTX']; SCOPE=PREVIOUS['SCOPE']
CRITERIA={**PREVIOUS['CRITERIA'],
    'nru_loss_increase':.05,'nru_loss_floor':.08,'transport_loss_increase':.05,'transport_loss_floor':.08,
    'feedback_deficit':.25,'underfeed_fraction_floor':.6,'policy_offered_margin':.25,
    'policy_plateau_tolerance':.1,'policy_engaged_fraction_floor':.7,'policy_min_observed_seconds':30,
    'upstream_arrival_deficit':.25,'upstream_delay_increase_ms':10,'upstream_loss_increase':.05,
    'ordinary_backlog_max':.1,'offered_load_drop':.25,'transfer_normal_drop_max':.1,
    'independent_kpi_stability':.1,'cohort_mix_tv_floor':.25,'within_cohort_stability':.1,'min_cohort_samples_per_bin':6,
}
SEMANTICS={**PREVIOUS['SEMANTICS'],
    'nru_sent':'Distinct qualified NR-U sent sequence identities with reset/wrap/reorder/duplicates resolved.',
    'nru_received':'Distinct qualified delivered NR-U sequences, same send cohort and follow-up.',
    'nru_confirmed_lost':'Distinct confirmed NR-U sequence loss before lower-layer delivery with complete follow-up.',
    'nru_unresolved':'Unresolved sent sequences; pending or incomplete capture never counts as confirmed loss.',
    'nru_effective_path':'Effective affected NR-U path/leg and sending/receiving boundary independently verified.',
    'transport_loss_sent':'Independent paired transport packet cohort sent count, not NR-U count by assumption.',
    'transport_loss_confirmed':'Independent paired transport packet cohort confirmed loss count.',
    'transport_sent':'Distinct eligible sent transport packets in the reconciled path and follow-up scope.',
    'transport_received':'Distinct observed received transport packets, resolved duplicate/reorder/reset.',
    'transport_confirmed_lost':'Distinct confirmed transport packet discards/loss with qualified complete follow-up.',
    'transport_unresolved':'Pending or unobserved outcomes among eligible distinct sent transport packets.',
    'transport_effective_path':'Actual effective affected transport path and same packet observation boundary.',
    'feedback_requested_bps':'Qualified actual decoded requested delivery rate in bit/s, not buffer bytes converted without time.',
    'feedback_eligible_samples':'Number of eligible actual rate-bearing feedback observations in the bin.',
    'feedback_rate_field_valid':'Actual applicable normalized requested rate known; buffer-size-only or unknown feedback is not zero rate.',
    'feedback_expected_bps':'Independent approved expected requested rate for the matched backlogged bearer at the same boundary.',
    'underfeed_upstream_backlogged_seconds':'Qualified eligible independently observed upstream-backlogged bearer-seconds.',
    'underfed_backlogged_seconds':'Subset of upstream-backlogged seconds with lower-layer buffer empty/underfed under qualified configured/observed target.',
    'underfeed_eligible_backlogged_seconds':'Independent scheduled observation of same upstream-backlogged bearer-time.',
    'underfed_with_headroom_seconds':'Qualified actual simultaneous lower-layer underfeed and eligible unused air resource time within upstream backlog.',
    'policy_rule_kind':'Decoded exact applicable rule class: session AMBR, UE AMBR, flow MFBR, or explicitly known no-cap.',
    'policy_flow_class':'Confirmed applicable non-GBR aggregate member or GBR flow class under resolved scope.',
    'policy_authorized':'Existing applicable rule authorization independently qualified; no permission to change policy.',
    'policy_effective_active':'Actual effective applicable rule active through this bin.',
    'policy_rate_bps':'Policy cap normalized in bits/sec at actual enforced accounting boundary; zero only for known no cap.',
    'policy_scope_member':'Resolved exact traffic membership in applicable rule boundary (session/UE non-GBR aggregate or GBR flow).',
    'policy_offered_bytes':'Distinct actual offered bytes at the affected rule accounting scope and direction, not single flow used as AMBR aggregate.',
    'policy_admitted_bytes':'Independently reconciled admitted bytes at same enforcement accounting boundary, not RAN goodput inferred as shaping.',
    'policy_observed_seconds':'Eligible actual same-rule observation seconds, same exposure for offered/admitted rates.',
    'policy_limited_seconds':'Observed rule-engaged constrained exposure, not inferred merely from plateau similarity.',
    'upstream_controlled_authorized':'Existing recorded authorized sender-to-RAN comparison, not a request to initiate a probe.',
    'upstream_nonradio_path':'Resolved affected sender-to-RAN ingress path excludes radio hop, independently matched.',
    'upstream_sent_bytes':'Distinct offered controlled-sender payload bytes in qualified aligned sender/ingress comparison.',
    'upstream_offered_bytes':'Independent offered-load observation of identical sender payload cohort.',
    'upstream_arrived_bytes':'Distinct payload bytes reaching RAN ingress from same sender and qualified interval; deficit alone is not packet loss.',
    'upstream_observed_seconds':'Same eligible sender/ingress observation exposure, including qualified time alignment.',
    'upstream_delay_ms':'Qualified complete delivered-packet timing samples with matched metric type, clock and path scope; not radio RTT.',
    'upstream_sent_packets':'Distinct sent packets on independently resolved upstream nonradio path, separate from NR-U path.',
    'upstream_received_packets':'Qualified delivered subset of those distinct upstream packets.',
    'upstream_lost_packets':'Confirmed upstream packet losses/discards after complete qualified follow-up.',
    'upstream_unresolved_packets':'Pending or unknown upstream packet outcomes, never assumed loss.',
    'ordinary_offered_bytes':'Independent distinct offered ordinary application traffic payload bytes, excludes controlled-transfer observations.',
    'ordinary_eligible_seconds':'Qualified ordinary application active-time observation, disjoint from recorded controlled-transfer exposure.',
    'ordinary_backlogged_seconds':'Qualified ordinary application backlogged bearer-time; not controlled transfer demand.',
    'transfer_authorized_recorded':'Already recorded separately authorized controlled transfer, not an instruction to execute.',
    'transfer_same_path':'Independent same-path controlled and ordinary comparison qualification.',
    'transfer_rf_matched':'Independent same RF, UE and measurement-stratum qualification for controlled and ordinary context.',
    'transfer_delivered_bytes':'Independent matched distinct delivered bytes for the recorded controlled transfer only.',
    'transfer_observed_seconds':'Eligible observed controlled-transfer active seconds for normalized delivered rate.',
    'transfer_eligible_samples':'Qualified independent sample support for the recorded controlled transfer.',
    'transfer_eligible_seconds':'Eligible observed controlled-transfer bearer seconds in the qualified backlog comparison.',
    'transfer_backlogged_seconds':'Independently observed subset of controlled-transfer eligible bearer-time that is backlogged.',
    'transfer_allocated_prb_symbols':'Qualified allocated DL PRB-symbols during the controlled-transfer comparison, not ordinary idle resources.',
    'transfer_available_prb_symbols':'Actual eligible DL PRB-symbols during the same controlled-transfer comparison.',
    'reported_payload_definition':'Actual documented reported KPI byte accounting identity.',
    'reported_time_definition':'Actual documented reported KPI denominator/time identity.',
    'reported_filter_definition':'Actual documented reported KPI filter/cohort selection identity.',
    'reported_aggregation_definition':'Actual documented reported KPI aggregation identity.',
    'reported_reset_definition':'Actual documented reported KPI reset/rollover inclusion identity.',
    'reported_granularity_seconds':'Actual documented reported KPI aggregation granularity in seconds.',
    'independent_payload_definition':'Qualified independent unchanged useful-payload accounting identity.',
    'independent_time_definition':'Qualified independent unchanged active-time denominator identity.',
    'independent_method_distinct':'Independently observed method distinct from the reported KPI and matched to same intended cohort.',
    'independent_bytes':'Independent distinct useful delivered bytes with unchanged semantics.',
    'independent_seconds':'Independent eligible observed active-time denominator with unchanged semantics.',
    'independent_samples':'Independent eligible sample support.',
    'cohort_definition_matched':'Independently established complete ordered mutually exclusive exhaustive invariant capability/service cohort definitions.',
    'cohort_radio_matched':'Independent invariant RF/demand/location comparator qualification within the ordered cohorts.',
    'cohort_active_seconds':'Independent ordered vector of disjoint eligible active time by invariant cohort.',
    'cohort_bytes':'Ordered vector of distinct delivered payload bytes by invariant cohort, exact aggregate reconciliation.',
    'cohort_seconds':'Ordered vector of cohort eligible active seconds, same weighting denominator as aggregate reported goodput.',
    'cohort_samples':'Ordered vector of cohort eligible sample counts; complete disjoint aggregate support.',
}
GROUP_MEANINGS={
    'nru':'resolved NR-U send/receive sequence population and completed follow-up',
    'transport_loss':'paired affected transport packet population and actual path, separately from NR-U sequence accounting',
    'feedback':'actual applicable rate feedback and independently expected backlogged rate measurement',
    'underfeed':'actual upstream-backlogged bearer and simultaneously observed DU underfeed/air resource eligibility',
    'policy':'actual applied rule identity, direction and exact accounting scope including membership and enforcing boundary',
    'upstream':'same controlled sender-to-RAN ingress nonradio path with aligned distinct payload and packet/timing observations',
    'ordinary':'same matched ordinary application traffic population and active-time semantics excluding separately recorded controls',
    'transfer':'same pre-recorded authorized controlled transfer with matched application path/RF and disjoint ordinary observation population',
    'reported_kpi':'same nominal reported KPI and intended cohort; documented metadata may change across comparisons',
    'independent_kpi':'independent normalized comparable measurement of the same intended cohort under unchanged semantics',
    'cohort':'fixed ordered disjoint exhaustive invariant cohort strata and same useful-byte and eligible-time boundary',
}
for name,meaning in GROUP_MEANINGS.items():
    SEMANTICS.update({name+'_context':'Exact qualified scope identity for '+meaning+'.',
    name+'_lineage':'Unique per-bin aligned independent observation identity for '+meaning+'.',
    name+'_complete':'Source-specific independent complete qualified observation for '+meaning+'; unknown or partial capture is not zero.'})
SCENARIOS=('transport-loss','transport-flow-control','qos-ambr','qos-mfbr','upstream-bottleneck',
           'application-limited','measurement-artifact','cohort-mix','incomplete')

def build():
    packs,routes,catalog=load_pilot_contracts(ROOT/'knowledge/packs/nr-dl-throughput',
                    EX/'evidence-bindings/nr-dl-throughput-v023-catalog.yaml',EX/'capabilities/telecom-v0.9.yaml')
    pack=next(iter(packs.values()))
    sources={_key(s):s for s in catalog['sources']};caps={c['id']:c for c in catalog['capabilities']}
    required=sorted({_key(s) for uid,eid in TARGETS for s in routes[uid][eid]['source_contracts']})
    document={'id':'synthetic.calc.v032.normalization','version':'0.5.0',
              'title':'Invented normalized radio DL calculation fixture definition','access':'synthetic_fixture'}
    overlay={'schema_version':'0.1','mode':'synthetic','overlay_id':'synthetic.dl.calculation.overlay.v032',
             'version':'0.5.0','context':CTX,'documents':[document],'source_mappings':[],'evidence_mappings':[]}
    request={'schema_version':'0.1','mode':'synthetic','observation_id':'synthetic-dl-calculation-radio-demo',
             'as_of':'2026-12-22T12:05:00Z','overlay':{'id':overlay['overlay_id'],'version':'0.5.0'},
             'context':CTX,'requests':[]}
    targets=[]
    definition={'schema_version':'0.1','mode':'synthetic','definition_id':'synthetic.dl.calculation.definition.v032',
                'version':'0.5.0','catalog':{'id':catalog['catalog_id'],'version':catalog['version']},
                'criteria':{'id':'synthetic.dl.illustrative.criteria.v032','version':'0.5.0','values':CRITERIA},
                'sources':[],'targets':targets}
    for k in required:
        pin={'id':k[0],'version':k[1]};code=k[0].removeprefix(PREFIX)
        definition['sources'].append({'source':pin,'contract_digest':_digest(sources[k])})
        overlay['source_mappings'].append({'source':pin,'document':{'id':document['id'],'version':'0.5.0'},
            'locator':'invented transport, policy and measurement fixture fields, '+code,'native_fields':[
             {'id':'synthetic.calc.'+code+'.'+field,'kind':'record' if spec[1] in ('hist','rsrp','mcs_hist','mcs_indices','ms_samples','rank_hist','integer_vector','nonnegative_samples','direction_vector','binary_vector','fraction_samples','bounded_numeric_vector') else 'aggregate',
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
    snapshot={'schema_version':'0.1','mode':'synthetic','snapshot_id':'synthetic-v032-'+scenario,
              'plan_digest':plan['plan_digest'],'definition_digest':_digest(definition),'context':CTX,'sources':[]}
    for source in definition['sources']:
        code=source['source']['id'].removeprefix(PREFIX)
        if scenario=='incomplete' and code in ('transport','measurement','app'):
            continue
        entry={**source,'scope':SCOPE,'observed_at':'2026-12-22T12:01:00Z',
               'trace_token':'synthetic-v032-'+scenario+'-'+code+'-trace','records':[]}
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
    loss=active and scenario in ('transport-loss','incomplete')
    feedback=active and scenario=='transport-flow-control'
    ambr=active and scenario=='qos-ambr';mfbr=active and scenario=='qos-mfbr'
    upstream=active and scenario=='upstream-bottleneck'
    application=active and scenario=='application-limited'
    artifact=active and scenario=='measurement-artifact'
    mix=scenario=='cohort-mix'
    r=PREVIOUS['records']('normal',phase,i)
    token=lambda label:'synthetic-v032-'+label
    lineage=lambda name:token(name+'-'+phase+'-'+str(i))
    for prefix,codes in GROUPS.items():
        for code in codes:
            r.setdefault(code,{}).update({prefix+'_context':token(prefix+'-scope'),prefix+'_lineage':lineage(prefix),
                                         prefix+'_complete':True})
    # Confirmed NR-U sequence and independent transport losses with distinct packet populations.
    r['flow'].update(nru_sent=100,nru_received=80 if loss else 99,nru_confirmed_lost=20 if loss else 1,nru_unresolved=0,
        transport_loss_sent=200,transport_loss_confirmed=30 if loss else 2,
        feedback_requested_bps=40000000 if feedback else 80000000,feedback_eligible_samples=30,feedback_rate_field_valid=True,
        underfed_backlogged_seconds=225 if feedback else 10)
    r['paths'].update(nru_effective_path=True,transport_effective_path=True,upstream_nonradio_path=True,transfer_same_path=True)
    r['transport'].update(transport_sent=200,transport_received=170 if loss else 198,
        transport_confirmed_lost=30 if loss else 2,transport_unresolved=0,
        upstream_delay_ms=[x+(40 if upstream else 0) for x in [3,4,5,5,6,7]],
        upstream_sent_packets=100,upstream_received_packets=99,upstream_lost_packets=1,upstream_unresolved_packets=0)
    # Ordinary vs recorded controlled-transfer observations have distinct lineage.
    # The generic complaint's demand is ordinary; only the application-specific
    # headroom route examines the separate controlled backlog.
    ordinary_backlog=15 if application else 270
    ordinary_offered=1500000000 if application else 3000000000
    r['demand'].update(backlogged_bearer_seconds=ordinary_backlog,controlled_transfer_absent=False,
        feedback_expected_bps=80000000,underfeed_upstream_backlogged_seconds=ordinary_backlog,
        upstream_offered_bytes=3000000000,upstream_observed_seconds=300,
        ordinary_offered_bytes=ordinary_offered,ordinary_eligible_seconds=300,ordinary_backlogged_seconds=ordinary_backlog,
        transfer_eligible_seconds=100,transfer_backlogged_seconds=90)
    r['sched'].update(underfeed_eligible_backlogged_seconds=ordinary_backlog,underfed_with_headroom_seconds=210 if feedback else 5,
        transfer_allocated_prb_symbols=6000,transfer_available_prb_symbols=10000)
    if application:
        r['demand']['scell_backlogged_seconds']=15
        r['sched'].update(scell_inactive_backlogged_seconds=0,scell_scheduled_backlogged_seconds=10,scell_backlogged_data_bytes=20000)
    # Compare offered, admitted and independently observed limiting time at the
    # exact actual policy accounting boundary (not implied by generic goodput).
    kind='synthetic-session-ambr' if ambr else 'synthetic-flow-mfbr' if mfbr else 'synthetic-no-cap'
    cl='synthetic-gbr' if mfbr else 'synthetic-non-gbr'
    cap_active=ambr or mfbr
    r['qos'].update(policy_rule_kind=kind,policy_flow_class=cl,policy_authorized=cap_active,
                   policy_effective_active=cap_active,policy_rate_bps=40000000 if cap_active else 0)
    r['paths'].update(policy_flow_class=cl,policy_scope_member=cap_active)
    admitted=1500000000 if active else 3000000000
    r['flow'].update(policy_offered_bytes=3000000000,policy_admitted_bytes=admitted,
        policy_observed_seconds=300,policy_limited_seconds=240 if cap_active else 0,
        upstream_arrived_bytes=1500000000 if upstream else 3000000000,upstream_observed_seconds=300)
    r['rate'].update(policy_admitted_bytes=admitted,policy_observed_seconds=300)
    transfer=1000000000 if application or not active else 500000000
    r['app'].update(upstream_controlled_authorized=True,upstream_sent_bytes=3000000000,upstream_observed_seconds=300,
        ordinary_offered_bytes=ordinary_offered,ordinary_eligible_seconds=300,transfer_authorized_recorded=True,
        transfer_delivered_bytes=transfer,transfer_observed_seconds=100)
    r['rate'].update(transfer_delivered_bytes=transfer,transfer_observed_seconds=100,transfer_eligible_samples=30)
    r['rf']['transfer_rf_matched']=True
    # Changed semantics: apparent 40 vs 80, independent 80 vs 80. No false
    # claim of verified real throughput decline: shared symptom is unknown.
    if artifact:r['rate']['time_definition']=token('changed-reported-denominator')
    r['measurement'].update(reported_payload_definition=r['rate']['payload_definition'],
        reported_time_definition=r['rate']['time_definition'],reported_filter_definition=token('filter'),
        reported_aggregation_definition=token('aggregation'),reported_reset_definition=token('reset'),
        reported_granularity_seconds=300,independent_payload_definition=token('independent-payload'),
        independent_time_definition=token('independent-time'),independent_method_distinct=True)
    r['rate'].update(independent_payload_definition=token('independent-payload'),
        independent_time_definition=token('independent-time'),independent_bytes=3000000000 if artifact or not active else 1500000000,
        independent_seconds=300,independent_samples=30)
    # Cohort weights use actual disjoint active-time denominator, not user counts.
    # 20 and 100 Mbit/s stratum rates remain unchanged; weights swap 20/80
    # to 80/20, explaining 84 -> 36 Mbit/s without an intra-stratum decline.
    sec=[240,60] if mix and active else [60,240] if mix else [150,150]
    by=[20*1000000*sec[0]//8,100*1000000*sec[1]//8] if mix else [r['rate']['unique_payload_bytes']//2]*2
    if mix:r['rate']['unique_payload_bytes']=sum(by)
    r['rate'].update(cohort_bytes=by,cohort_seconds=sec,cohort_samples=[15,15])
    r['demand']['cohort_active_seconds']=sec
    r['cap']['cohort_definition_matched']=True;r['rf']['cohort_radio_matched']=True
    return r


def main():
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');args=p.parse_args()
    if not args.check:OUT.mkdir(parents=True,exist_ok=True)
    outputs=build()
    for name,data in outputs.items():
        path=OUT/name
        rendered=(json.dumps(data,separators=(',',':'),allow_nan=False) if name in {n+'.json' for n in SCENARIOS}
                  else json.dumps(data,indent=2,allow_nan=False))+'\n'
        if args.check:
            if path.read_text()!=rendered:raise PackError(f'Stale v0.32 calculation artifact: {name}')
        else:path.write_text(rendered)
    print(f'Complete downlink synthetic calculation artifacts reproducible: {len(outputs)}')

if __name__=='__main__':main()

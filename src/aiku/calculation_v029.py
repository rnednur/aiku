"""Second DL calculation family: initial decoding, scheduling and bearer stages.

The v0.28 definitions and calculator IDs remain unchanged. These additions use
only independently qualified normalized synthetic records, never vendor tables.
"""
from copy import deepcopy
from fractions import Fraction
from statistics import median

from . import calculation as base
from .calculation import _require, _ratio, _q, _metric, _fraction_true

FIELDS = deepcopy(base.FIELDS)
FIELDS['conf'].update({
    'mcs_table':('token','token'), 'mcs_allowed_indices':('index','mcs_indices'),
    'rlc_mode':('token','token'), 'rlc_bearer_context':('token','token'),
    'pdcp_discard_timer_ms':('ms','num'), 'pdcp_tx_context':('token','token'),
})
FIELDS['sched'].update({
    'mcs_table':('token','token'), 'initial_mcs_histogram':('count','mcs_hist'),
    'link_stratum':('token','token'), 'pdsch_resource_context':('token','token'),
    'pdsch_tx_prb_symbols':('prb_symbol','int'),
    'peer_context':('token','token'), 'target_peer_prb_symbols':('prb_symbol','int'),
    'other_peer_prb_symbols':('prb_symbol','int'),
    'control_context':('token','token'), 'control_opportunity_eligible':('flag','bool'),
    'grant_wait_context':('token','token'), 'grant_wait_ms':('ms','ms_samples'),
    'grant_wait_complete':('flag','bool'),
})
FIELDS['demand'].update({
    'peer_context':('token','token'), 'target_backlogged_seconds':('s','num'),
    'other_peer_backlogged_seconds':('s','num'), 'grant_wait_context':('token','token'),
    'eligible_grant_wait_count':('count','int'),
})
FIELDS['rf'].update({
    'link_stratum':('token','token'), 'peer_context':('token','token'),
    'peer_quality_matched':('flag','bool'), 'feedback_context':('token','token'),
    'ul_feedback_eligible':('count','int'), 'ul_feedback_decode_failures':('count','int'),
    'ul_feedback_unknown':('count','int'),
})
FIELDS.update({
    'harq': {
        'link_stratum':('token','token'), 'initial_tx_count':('count','int'),
        'initial_decode_failures':('count','int'), 'initial_decode_unknown':('count','int'),
        'pdsch_resource_context':('token','token'), 'tx_prb_symbols':('prb_symbol','int'),
        'retx_prb_symbols':('prb_symbol','int'),
        'feedback_context':('token','token'), 'feedback_expected':('count','int'),
        'feedback_dtx_or_invalid':('count','int'), 'feedback_observation_unknown':('count','int'),
    },
    'ctrl': {
        'feedback_context':('token','token'), 'expected_feedback_count':('count','int'),
        'observed_feedback_tx_count':('count','int'),
        'control_context':('token','token'), 'occupied_control_elements':('CCE','int'),
        'eligible_control_elements':('CCE','int'),
    },
    'qos': {'peer_context':('token','token'),'peer_qos_matched':('flag','bool')},
    'rlc': {
        'rlc_bearer_context':('token','token'),'rlc_mode':('token','token'),
        'tx_segment_definition':('token','token'),'initial_segment_bytes':('bytes','int'),
        'retx_segment_bytes':('bytes','int'),'initial_segment_count':('count','int'),
        'initial_delivery_qualified':('flag','bool'),
        'rx_context':('token','token'),'rx_timer_starts':('count','int'),
        'rx_timer_expiries':('count','int'),'rx_timer_unknown':('count','int'),
        'eligible_sequence_positions':('count','int'),'pending_missing_positions':('count','int'),
        'sequence_observation_complete':('flag','bool'),
    },
    'pdcp': {
        'pdcp_tx_context':('token','token'),'tx_eligible_sdu':('count','int'),
        'tx_discarded_sdu':('count','int'),'tx_outcome_unknown':('count','int'),
        'discard_event_qualified':('flag','bool'),'queued_sdu_age_ms':('ms','ms_samples'),
        'queue_age_complete':('flag','bool'),'pdcp_rx_context':('token','token'),
        'reordering_wait_ms':('ms','ms_samples'),'reordering_wait_complete':('flag','bool'),
        'path_pair_context':('token','token'),'pair_lineage':('token','token'),
        'paired_sdu_count':('count','int'),
    },
    'flow': {'path_pair_context':('token','token'),'pair_lineage':('token','token'),
             'paired_arrival_delta_ms':('ms','ms_samples'),'paired_arrival_complete':('flag','bool')},
    'paths': {'path_pair_context':('token','token'),'distinct_effective_paths':('flag','bool')},
})
# Add only fully implemented exact target routes. All v0.28 ops remain pinned.
TARGETS=dict(base.TARGETS)
NEW_BY_UNIT={
    'aggressive-mcs':('throughput_drop','mcs_high','bler_high','harq_retx_high'),
    'conservative-mcs':('throughput_drop','mcs_low','cqi_normal','bler_normal','sustained_demand'),
    'harq-feedback':('throughput_drop','harq_feedback_dtx','harq_retx_high','ul_control_quality_low'),
    'scheduler-share':('throughput_drop','scheduler_share_low','sustained_demand','control_headroom'),
    'pdcch-pressure':('throughput_drop','pdcch_pressure','grant_wait_high','prb_headroom'),
    'rlc-retransmission':('throughput_drop','rlc_am_retx_high','rlc_am_configured','sustained_demand'),
    'rlc-reassembly':('throughput_drop','rlc_reassembly_expiry_high','rlc_sequence_gaps','sustained_demand'),
    'pdcp-discard':('throughput_drop','pdcp_discard_high','pdcp_queue_age_high','sustained_demand'),
    'pdcp-reordering':('throughput_drop','pdcp_reorder_delay','path_delay_imbalance','sustained_demand'),
}
for slug,ops in NEW_BY_UNIT.items():
    for i,op in enumerate(ops):
        TARGETS['nr.dl.'+slug,'symptom' if i==0 else f'e{i}']=op
METRICS={**base.METRICS,'mcs_high':'mcs_high_relative_csi','mcs_low':'mcs_low','bler_high':'bler_high',
         'harq_retx_high':'harq_retx_high','bler_normal':'bler_normal','harq_feedback_dtx':'harq_feedback_dtx',
         'ul_control_quality_low':'ul_control_quality_low','scheduler_share_low':'scheduler_share_low',
         'control_headroom':'control_headroom','pdcch_pressure':'pdcch_pressure','grant_wait_high':'grant_wait_high',
         'prb_headroom':'prb_headroom','rlc_am_retx_high':'rlc_am_retx_high','rlc_am_configured':'rlc_am_configured',
         'rlc_reassembly_expiry_high':'rlc_reassembly_expiry_high','rlc_sequence_gaps':'rlc_sequence_gaps',
         'pdcp_discard_high':'pdcp_discard_high','pdcp_queue_age_high':'pdcp_queue_age_high',
         'pdcp_reorder_delay':'pdcp_reorder_delay','path_delay_imbalance':'path_delay_imbalance'}
REQUIRED={**base.REQUIRED,
    'mcs_high':{'ctx','conf','sched','harq','rf'}, 'mcs_low':{'ctx','conf','rate','sched'},
    'bler_high':{'ctx','harq'},'bler_normal':{'ctx','harq'},'harq_retx_high':{'ctx','harq','sched'},
    'harq_feedback_dtx':{'ctx','ctrl','harq'},'ul_control_quality_low':{'ctx','ctrl','rf'},
    'scheduler_share_low':{'ctx','demand','qos','rf','sched'},'control_headroom':{'ctx','ctrl','sched'},
    'pdcch_pressure':{'ctx','ctrl','sched'},'grant_wait_high':{'ctx','demand','sched'},
    'prb_headroom':{'ctx','demand','sched'},'rlc_am_retx_high':{'ctx','rlc'},
    'rlc_am_configured':{'ctx','conf','rlc'},'rlc_reassembly_expiry_high':{'ctx','rlc'},
    'rlc_sequence_gaps':{'ctx','rlc'},'pdcp_discard_high':{'ctx','pdcp'},
    'pdcp_queue_age_high':{'ctx','conf','pdcp'},'pdcp_reorder_delay':{'ctx','pdcp'},
    'path_delay_imbalance':{'ctx','flow','paths','pdcp'}}
PHASES=('current','baseline')


def _compare(current,baseline,threshold,unit='fraction',*,decrease=False,relative=False):
    delta=(baseline-current) if decrease else (current-baseline)
    if relative:
        delta=_ratio(delta,baseline,'comparison reference')
    enough=delta>=threshold
    return enough,{'current':_metric(current,unit),'baseline':_metric(baseline,unit),
                   'relative_change' if relative else 'change':_metric(delta,'fraction' if relative else unit),
                   'criterion':_metric(threshold,'fraction' if relative else unit)}


def _paired_context(b,*pairs,phases=PHASES):
    """Exact token across bins, phases and specified source records."""
    actual=[b.matched(code,[field],phases)[field] for code,field in pairs]
    _require(all(x==actual[0] for x in actual),'independent source context tokens disagree')
    return actual[0]


def _count_ratio(b,phase,code,numerator,denominator,unknown=None):
    fields=[numerator,denominator]+([unknown] if unknown else [])
    rows=b.values(code,phase,fields)
    for row in rows:
        _require(row[denominator]>=b.criteria['min_events_per_bin'],f'insufficient {code} opportunities: {phase}')
        if unknown:
            _require(row[unknown]==0,f'unresolved {code} outcomes: {phase}')
        _ratio(row[numerator],row[denominator],f'{code} opportunity count',bounded=True)
    return _ratio(sum(row[numerator] for row in rows),sum(row[denominator] for row in rows),f'{code} pooled count',bounded=True)


def _bler_rates(b):
    b.context(*PHASES,baseline_normal=True)
    b.matched('harq',['link_stratum'])
    return tuple(_count_ratio(b,phase,'harq','initial_decode_failures','initial_tx_count','initial_decode_unknown') for phase in PHASES)


def _bler_high(b):
    return _compare(*_bler_rates(b),_q(b.criteria['bler_increase']))


def _bler_normal(b):
    cur,ref=_bler_rates(b)
    delta=abs(cur-ref);limit=_q(b.criteria['bler_normal_abs_delta_max'])
    return delta<=limit,{'current':_metric(cur,'fraction'),'baseline':_metric(ref,'fraction'),
        'absolute_change':_metric(delta,'fraction'),'criterion':_metric(limit,'fraction')}


def _median_index(hist):
    total=sum(hist); cumulative=0
    for i,n in enumerate(hist):
        cumulative+=n
        if 2*cumulative>=total:return i
    raise AssertionError('nonempty qualified histogram required')


def _mcs_medians(b):
    b.context(*PHASES,baseline_normal=True)
    _paired_context(b,('conf','mcs_table'),('sched','mcs_table'))
    b.matched('sched',['link_stratum'])
    allowed=set(b.matched('conf',['mcs_allowed_indices'])['mcs_allowed_indices'])
    medians=[]
    for phase in PHASES:
        rows=b.values('sched',phase,['initial_mcs_histogram'])
        for r in rows:
            hist=r['initial_mcs_histogram']
            _require(sum(hist)>=b.criteria['min_events_per_bin'],f'insufficient scheduled MCS assignments: {phase}')
            _require(all(i in allowed or n==0 for i,n in enumerate(hist)),'MCS observation outside approved applicable indices')
        medians.append(_median_index([sum(r['initial_mcs_histogram'][i] for r in rows) for i in range(32)]))
    return medians


def _mcs_high(b):
    medians=_mcs_medians(b)
    _paired_context(b,('sched','link_stratum'),('rf','link_stratum'),('harq','link_stratum'))
    _paired_context(b,('conf','cqi_table'),('rf','cqi_table'))
    _paired_context(b,('conf','bwp_context'),('rf','bwp_context'))
    normal,rf_distribution=base._cqi_normal(b)
    _require(normal,'CQI distribution changed; selected MCS not comparable within this pilot stratum')
    for phase in PHASES:
        sched=b.values('sched',phase,['initial_mcs_histogram'])
        harq=b.values('harq',phase,['initial_tx_count'])
        _require(all(sum(s['initial_mcs_histogram'])==h['initial_tx_count'] for s,h in zip(sched,harq)),
                 'scheduled initial assignments and HARQ initial outcomes do not align')
    high,details=_compare(*medians,b.criteria['mcs_median_delta'],'MCS_index')
    elevated,bler=_bler_high(b)
    _require(high==elevated,'MCS shift and initial decoding outcomes disagree')
    return high and elevated,{**details,'qualified_bler':bler,'qualified_cqi_comparison':rf_distribution}


def _mcs_low(b):
    medians=_mcs_medians(b)
    b.matched('rate',['payload_definition','time_definition'])
    rates=[base._paired_rate(b,p)/10**6 for p in PHASES]
    low,details=_compare(*medians,b.criteria['mcs_median_delta'],'MCS_index',decrease=True)
    return low,{**details,'qualified_current_goodput':_metric(rates[0],'Mbit/s'),
                         'qualified_reference_goodput':_metric(rates[1],'Mbit/s')}


def _harq_retx(b):
    b.context(*PHASES,baseline_normal=True)
    _paired_context(b,('sched','pdsch_resource_context'),('harq','pdsch_resource_context'))
    rates=[]
    for phase in PHASES:
        harq=b.values('harq',phase,['tx_prb_symbols','retx_prb_symbols'])
        sched=b.values('sched',phase,['pdsch_tx_prb_symbols'])
        for h,s in zip(harq,sched):
            _require(h['tx_prb_symbols']==s['pdsch_tx_prb_symbols'],'PDSCH resource denominator mismatch')
            _ratio(h['retx_prb_symbols'],h['tx_prb_symbols'],'PDSCH resource denominator',bounded=True)
        rates.append(_ratio(sum(r['retx_prb_symbols'] for r in harq),sum(r['tx_prb_symbols'] for r in harq),
                            'PDSCH resources',bounded=True))
    return _compare(*rates,_q(b.criteria['harq_resource_fraction_increase']))


def _harq_feedback(b):
    b.context(*PHASES,baseline_normal=True)
    _paired_context(b,('ctrl','feedback_context'),('harq','feedback_context'))
    rates=[]
    for phase in PHASES:
        ctrl=b.values('ctrl',phase,['expected_feedback_count','observed_feedback_tx_count'])
        harq=b.values('harq',phase,['feedback_expected','feedback_dtx_or_invalid'])
        _require(all(c['expected_feedback_count']==h['feedback_expected'] and
                     c['observed_feedback_tx_count']<=c['expected_feedback_count'] and
                     h['feedback_dtx_or_invalid']>=c['expected_feedback_count']-c['observed_feedback_tx_count']
                     for c,h in zip(ctrl,harq)), 'expected feedback and observed-transmission dispositions disagree')
        rates.append(_count_ratio(b,phase,'harq','feedback_dtx_or_invalid','feedback_expected','feedback_observation_unknown'))
    return _compare(*rates,_q(b.criteria['feedback_invalid_fraction_increase']))


def _ul_control(b):
    b.context(*PHASES,baseline_normal=True)
    _paired_context(b,('ctrl','feedback_context'),('rf','feedback_context'))
    rates=[]
    for phase in PHASES:
        ctrl=b.values('ctrl',phase,['expected_feedback_count','observed_feedback_tx_count'])
        rf=b.values('rf',phase,['ul_feedback_eligible'])
        _require(all(c['observed_feedback_tx_count']==r['ul_feedback_eligible'] and
                     c['observed_feedback_tx_count']<=c['expected_feedback_count'] for c,r in zip(ctrl,rf)),
                 'observed UL feedback decode opportunities disagree')
        rates.append(_count_ratio(b,phase,'rf','ul_feedback_decode_failures','ul_feedback_eligible','ul_feedback_unknown'))
    return _compare(*rates,_q(b.criteria['ul_control_decode_failure_increase']))


def _scheduler_share(b):
    b.context(*PHASES,baseline_normal=True)
    _paired_context(b,*[(code,'peer_context') for code in ('sched','demand','rf','qos')])
    b.matched('sched',['resource_definition'])
    ratios=[]
    for phase in PHASES:
        rf=b.values('rf',phase,['peer_quality_matched'])
        qos=b.values('qos',phase,['peer_qos_matched'])
        _require(all(x['peer_quality_matched'] for x in rf) and all(x['peer_qos_matched'] for x in qos),
                 'peer radio-quality or QoS comparability not independently qualified')
        sched=b.values('sched',phase,['target_peer_prb_symbols','other_peer_prb_symbols','available_prb_symbols','allocated_prb_symbols'])
        demand=b.values('demand',phase,['target_backlogged_seconds','other_peer_backlogged_seconds'])
        _require(all(d['target_backlogged_seconds']>0 and d['other_peer_backlogged_seconds']>0 for d in demand),
                 'missing backlogged target or peer exposure')
        _require(all(s['target_peer_prb_symbols']+s['other_peer_prb_symbols']<=s['allocated_prb_symbols']<=s['available_prb_symbols'] and
                     s['available_prb_symbols']>0 for s in sched),'inconsistent disjoint target/peer resource accounting')
        target=_ratio(sum(s['target_peer_prb_symbols'] for s in sched),sum(d['target_backlogged_seconds'] for d in demand),'target backlog time')
        other=_ratio(sum(s['other_peer_prb_symbols'] for s in sched),sum(d['other_peer_backlogged_seconds'] for d in demand),'peer backlog time')
        ratios.append(_ratio(target,other,'peer resource service per backlogged second'))
    down,details=_compare(*ratios,_q(b.criteria['scheduler_relative_drop']),'ratio',decrease=True,relative=True)
    below=ratios[0]<=_q(b.criteria['scheduler_peer_ratio_max'])
    _require(down==below,'relative peer deficit and historical allocation shift disagree')
    return down and below,{**details,'peer_ratio_limit':_metric(_q(b.criteria['scheduler_peer_ratio_max']),'fraction')}


def _control_ratios(b,phase):
    rows=b.values('ctrl',phase,['occupied_control_elements','eligible_control_elements'])
    sched=b.values('sched',phase,['control_opportunity_eligible'])
    _require(all(s['control_opportunity_eligible'] for s in sched),'control opportunity not eligible for comparison')
    return [_ratio(r['occupied_control_elements'],r['eligible_control_elements'],'eligible CCE',bounded=True) for r in rows],rows


def _control_headroom(b):
    b.context('current')
    _paired_context(b,('ctrl','control_context'),('sched','control_context'),phases=('current',))
    ratios,_=_control_ratios(b,'current')
    return _headroom(b,ratios,'control_headroom_floor')


def _headroom(b,ratios,key,active=None):
    floor=_q(b.criteria[key]);criterion=_q(b.criteria['sustained_bin_fraction'])
    active=[True]*len(ratios) if active is None else active
    frac=_fraction_true([a and 1-r>=floor for a,r in zip(active,ratios)])
    return frac>=criterion,{'per_bin_headroom':[_metric(1-r,'fraction') for r in ratios],
        'qualified_headroom_bin_fraction':_metric(frac,'fraction'),'per_bin_floor':_metric(floor,'fraction'),
        'criterion':_metric(criterion,'fraction')}


def _pdcch_pressure(b):
    b.context(*PHASES,baseline_normal=True)
    _paired_context(b,('ctrl','control_context'),('sched','control_context'))
    rates=[]
    for phase in PHASES:
        _,rows=_control_ratios(b,phase)
        rates.append(_ratio(sum(r['occupied_control_elements'] for r in rows),
                           sum(r['eligible_control_elements'] for r in rows),'eligible CCE',bounded=True))
    return _compare(*rates,_q(b.criteria['control_occupancy_increase']))


def _wait_median(b,code,phase,field,complete):
    rows=b.values(code,phase,[field,complete])
    _require(all(r[complete] and len(r[field])>=b.criteria['min_wait_samples_per_bin'] for r in rows),
             f'incomplete or insufficient {code} wait/age samples: {phase}')
    return median([_q(x) for row in rows for x in row[field]]),rows


def _grant_wait(b):
    b.context(*PHASES,baseline_normal=True)
    _paired_context(b,('demand','grant_wait_context'),('sched','grant_wait_context'))
    medians=[]
    for phase in PHASES:
        med,rows=_wait_median(b,'sched',phase,'grant_wait_ms','grant_wait_complete')
        demand=b.values('demand',phase,['eligible_grant_wait_count'])
        _require(all(len(r['grant_wait_ms'])==d['eligible_grant_wait_count'] for r,d in zip(rows,demand)),
                 'eligible grant waits and captured waits disagree; censoring unresolved')
        medians.append(med)
    return _compare(*medians,_q(b.criteria['grant_wait_increase_ms']),'ms')


def _prb_headroom(b):
    b.context('current')
    b.matched('sched',['resource_definition'],('current',))
    _,_,active=base._backlog(b)
    _require(_fraction_true(active)>=_q(b.criteria['sustained_bin_fraction']),
             'insufficient qualified backlog for unused resource comparison')
    rows=b.values('sched','current',['allocated_prb_symbols','available_prb_symbols'])
    ratios=[_ratio(r['allocated_prb_symbols'],r['available_prb_symbols'],'available PRB symbols',bounded=True) for r in rows]
    return _headroom(b,ratios,'prb_headroom_floor',active)


def _rlc_retx(b):
    b.context(*PHASES,baseline_normal=True)
    b.matched('rlc',['rlc_bearer_context','tx_segment_definition'])
    _require(b.matched('rlc',['rlc_mode'])['rlc_mode']=='synthetic-rlc-am','RLC AM retransmission not applicable')
    rates=[]
    for phase in PHASES:
        rows=b.values('rlc',phase,['initial_segment_bytes','retx_segment_bytes','initial_segment_count','initial_delivery_qualified'])
        _require(all(r['initial_delivery_qualified'] and r['initial_segment_count']>=b.criteria['min_events_per_bin'] and r['initial_segment_bytes']>0 for r in rows),
                 'insufficient RLC initial segment exposure')
        # Multiple retransmissions can exceed initial volume.
        rates.append(_ratio(sum(r['retx_segment_bytes'] for r in rows),sum(r['initial_segment_bytes'] for r in rows),'initial AM segment bytes'))
    return _compare(*rates,_q(b.criteria['rlc_retx_ratio_increase']),'ratio')


def _rlc_am(b):
    b.context('current')
    _paired_context(b,('conf','rlc_bearer_context'),('rlc','rlc_bearer_context'),phases=('current',))
    mode=_paired_context(b,('conf','rlc_mode'),('rlc','rlc_mode'),phases=('current',))
    _require(mode in ('synthetic-rlc-am','synthetic-rlc-um','synthetic-rlc-tm'),'RLC effective mode unknown')
    return mode=='synthetic-rlc-am',{'qualified_mode':mode}


def _rlc_expiry(b):
    b.context(*PHASES,baseline_normal=True)
    b.matched('rlc',['rx_context','rlc_bearer_context'])
    rates=[_count_ratio(b,p,'rlc','rx_timer_expiries','rx_timer_starts','rx_timer_unknown') for p in PHASES]
    return _compare(*rates,_q(b.criteria['rlc_expiry_fraction_increase']))


def _rlc_gaps(b):
    b.context('current')
    b.matched('rlc',['rx_context','rlc_bearer_context'],('current',))
    rows=b.values('rlc','current',['eligible_sequence_positions','pending_missing_positions','sequence_observation_complete'])
    _require(all(r['sequence_observation_complete'] and r['eligible_sequence_positions']>=b.criteria['min_events_per_bin'] for r in rows),
             'receiver sequence observation incomplete or insufficient')
    for r in rows:
        _ratio(r['pending_missing_positions'],r['eligible_sequence_positions'],'eligible positions',bounded=True)
    # Point-in-bin distinct pending positions are not additive unique loss.
    return any(r['pending_missing_positions']>0 for r in rows),{'pending_positions_per_bin':[
        _metric(r['pending_missing_positions'],'count') for r in rows]}


def _pdcp_discard(b):
    b.context(*PHASES,baseline_normal=True)
    b.matched('pdcp',['pdcp_tx_context'])
    rates=[]
    for phase in PHASES:
        _require(all(r['discard_event_qualified'] for r in b.values('pdcp',phase,['discard_event_qualified'])),
                 'PDCP transmitter discard event scope not qualified')
        rates.append(_count_ratio(b,phase,'pdcp','tx_discarded_sdu','tx_eligible_sdu','tx_outcome_unknown'))
    return _compare(*rates,_q(b.criteria['pdcp_discard_fraction_increase']))


def _pdcp_age(b):
    b.context(*PHASES,baseline_normal=True)
    _paired_context(b,('conf','pdcp_tx_context'),('pdcp','pdcp_tx_context'))
    ratios=[]
    medians=[]
    for phase in PHASES:
        med,rows=_wait_median(b,'pdcp',phase,'queued_sdu_age_ms','queue_age_complete')
        timers=b.values('conf',phase,['pdcp_discard_timer_ms'])
        _require(all(t['pdcp_discard_timer_ms']>0 for t in timers),'finite applicable discard timer not established')
        # Compare dimensionless ages per actual effective timer (not inferred expiry).
        ratios.append(median([_ratio(_q(x),t['pdcp_discard_timer_ms'],'discard timer') for r,t in zip(rows,timers) for x in r['queued_sdu_age_ms']]))
        medians.append(med)
    elevated,details=_compare(*ratios,_q(b.criteria['pdcp_queue_age_ratio_increase']),'ratio')
    _require(not elevated or medians[0]>medians[1],'normalized age shift could reflect a timer change without an actual age increase')
    return elevated,{**details,'current_age_median':_metric(medians[0],'ms'),'baseline_age_median':_metric(medians[1],'ms')}


def _pdcp_reorder(b):
    b.context(*PHASES,baseline_normal=True)
    b.matched('pdcp',['pdcp_rx_context'])
    medians=[_wait_median(b,'pdcp',p,'reordering_wait_ms','reordering_wait_complete')[0] for p in PHASES]
    return _compare(*medians,_q(b.criteria['pdcp_reordering_wait_increase_ms']),'ms')


def _path_imbalance(b):
    b.context(*PHASES,baseline_normal=True)
    _paired_context(b,*[(code,'path_pair_context') for code in ('flow','paths','pdcp')])
    b.matched('pdcp',['pdcp_rx_context'])
    medians=[];seen=set()
    for phase in PHASES:
        paths=b.values('paths',phase,['distinct_effective_paths'])
        _require(all(p['distinct_effective_paths'] for p in paths),'effective distinct path pair not qualified')
        med,rows=_wait_median(b,'flow',phase,'paired_arrival_delta_ms','paired_arrival_complete')
        flow=b.values('flow',phase,['pair_lineage'])
        pdcp=b.values('pdcp',phase,['pair_lineage','paired_sdu_count'])
        _require(all(f['pair_lineage']==p['pair_lineage'] and len(r['paired_arrival_delta_ms'])==p['paired_sdu_count']
                     for r,f,p in zip(rows,flow,pdcp)),'paired differential observations do not reconcile with same-bearer SDU lineage')
        for f in flow:
            _require(f['pair_lineage'] not in seen,'paired arrival lineage repeats across bins or windows')
            seen.add(f['pair_lineage'])
        medians.append(med)
    return _compare(*medians,_q(b.criteria['path_delay_diff_increase_ms']),'ms')


CALCULATORS={**base.CALCULATORS,
    'mcs_high':_mcs_high,'mcs_low':_mcs_low,'bler_high':_bler_high,'bler_normal':_bler_normal,
    'harq_retx_high':_harq_retx,'harq_feedback_dtx':_harq_feedback,'ul_control_quality_low':_ul_control,
    'scheduler_share_low':_scheduler_share,'control_headroom':_control_headroom,
    'pdcch_pressure':_pdcch_pressure,'grant_wait_high':_grant_wait,'prb_headroom':_prb_headroom,
    'rlc_am_retx_high':_rlc_retx,'rlc_am_configured':_rlc_am,'rlc_reassembly_expiry_high':_rlc_expiry,
    'rlc_sequence_gaps':_rlc_gaps,'pdcp_discard_high':_pdcp_discard,'pdcp_queue_age_high':_pdcp_age,
    'pdcp_reorder_delay':_pdcp_reorder,'path_delay_imbalance':_path_imbalance}
FAMILY={'definition_version':'0.2.0','definition_schema':'calculation-definition-v029',
        'target_map':TARGETS,'required_map':REQUIRED,'metrics':METRICS,'fields':FIELDS,'calculators':CALCULATORS}

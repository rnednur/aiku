"""Qualified radio configuration, spatial multiplexing and connectivity calculations.

Normalized input fields are synthetic and independently qualified. None of the
operations decodes UE capability messages, reconstructs beam state, or queries a network.
"""
from statistics import median

from . import calculation as base
from . import calculation_v029 as prev
from .calculation import _require, _q, _ratio, _metric, _fraction_true
from .calculation_v029 import _paired_context, _compare, PHASES

FIELDS={k:dict(v) for k,v in prev.FIELDS.items()}
FIELDS['cap']={
    'rank_context':('token','token'),'capability_complete':('flag','bool'),
    'supported_layers':('layers','int'),'expected_layers':('layers','int'),
    'bwp_feature_context':('token','token'),'max_bwp_prbs':('PRB','int'),
    'bwp_compatible':('flag','bool'),'desired_combo':('token','token'),
    'combo_supported':('flag','bool'),'scell_context':('token','token'),
    'scell_eligible':('flag','bool'),'device_peer_context':('token','token'),
    'device_peer_matched':('flag','bool'),'distinct_capability_cohorts':('flag','bool'),
    'ceiling_context':('token','token'),'simultaneous_features_qualified':('flag','bool'),
    'target_cap_prbs':('PRB','integer_vector'),'peer_cap_prbs':('PRB','integer_vector'),
    'target_cap_layers':('layers','integer_vector'),'peer_cap_layers':('layers','integer_vector'),
    'target_mod_bits':('bits','integer_vector'),'peer_mod_bits':('bits','integer_vector'),
    'target_code_rate_permille':('permille','integer_vector'),'peer_code_rate_permille':('permille','integer_vector'),
    'dc_context':('token','token'),'dc_supported':('flag','bool'),
}
FIELDS['conf'].update({
    'rank_context':('token','token'),'expected_layers':('layers','int'),
    'configured_layers':('layers','int'),
    'bwp_feature_context':('token','token'),'expected_bwp_prbs':('PRB','int'),
    'configured_active_bwp_prbs':('PRB','int'),'configured_wide_bwp_prbs':('PRB','int'),
    'wide_bwp_eligible':('flag','bool'),
    'desired_combo':('token','token'),'scell_context':('token','token'),'scell_configured_eligible':('flag','bool'),
    'ceiling_context':('token','token'),'ceiling_resources_qualified':('flag','bool'),
    'target_conf_prbs':('PRB','integer_vector'),'peer_conf_prbs':('PRB','integer_vector'),
    'target_conf_layers':('layers','integer_vector'),'peer_conf_layers':('layers','integer_vector'),
    'data_re_per_prb_second':('RE/s/PRB','integer_vector'),
    'dc_context':('token','token'),'dc_configured':('flag','bool'),
})
FIELDS['sched'].update({
    'rank_context':('token','token'),'scheduled_layer_histogram':('count','rank_hist'),
    'scheduled_rank_count':('count','int'),
    'csi_age_context':('token','token'),'csi_age_lineage':('token','token'),
    'csi_age_ms':('ms','ms_samples'),'csi_age_complete':('flag','bool'),
    'bwp_feature_context':('token','token'),'active_bwp_prbs':('PRB','int'),
    'bwp_state_complete':('flag','bool'),'scell_context':('token','token'),
    'scell_state_complete':('flag','bool'),
    'scell_inactive_backlogged_seconds':('s','num'),'scell_scheduled_backlogged_seconds':('s','num'),
    'scell_backlogged_data_bytes':('bytes','int'),
})
FIELDS['rf'].update({
    'rank_context':('token','token'),'rank_stratum_matched':('flag','bool'),
    'ri_histogram':('count','rank_hist'),'ri_eligible_count':('count','int'),'ri_complete':('flag','bool'),
    'csi_age_context':('token','token'),'csi_age_lineage':('token','token'),
    'csi_age_eligible_count':('count','int'),'csi_age_join_qualified':('flag','bool'),
    'channel_variation_context':('token','token'),'channel_sample_lag_ms':('ms','num'),
    'channel_change_db':('dB','nonnegative_samples'),'channel_pairs_complete':('flag','bool'),
    'beam_pair_context':('token','token'),'serving_beam_quality_db':('dB','rsrp'),
    'alternate_beam_quality_db':('dB','rsrp'),'beam_pair_lineage':('token','token'),
    'beam_pairs_complete':('flag','bool'),
    'scell_context':('token','token'),'scell_rsrp_samples':('dBm','rsrp'),'scell_sinr_samples':('dB','rsrp'),
    'scell_reference_context':('token','token'),'scell_rf_matched':('flag','bool'),
})
FIELDS['beam']={
    'beam_event_context':('token','token'),'beam_event_lineage':('token','token'),
    'beam_event_intervals':('count','int'),'beam_event_impaired_intervals':('count','int'),
    'beam_event_complete':('flag','bool'),'beam_pair_context':('token','token'),
    'beam_pair_lineage':('token','token'),'paired_beam_count':('count','int'),
    'actual_data_beam_qualified':('flag','bool'),'viable_alternate_qualified':('flag','bool'),
    'scell_context':('token','token'),'scell_measurement_qualified':('flag','bool'),
}
FIELDS['rate'].update({
    'beam_event_context':('token','token'),'beam_event_lineage':('token','token'),
    'beam_compared_intervals':('count','int'),'beam_impaired_intervals':('count','int'),
    'beam_event_impaired_intervals':('count','int'),'beam_rate_join_qualified':('flag','bool'),
    'device_peer_context':('token','token'),'peer_payload_bytes':('bytes','int'),
    'peer_active_seconds':('s','num'),'peer_eligible_samples':('count','int'),
    'peer_rate_matched':('flag','bool'),
    'dc_context':('token','token'),'dc_event_lineage':('token','token'),
    'dc_eligible_intervals':('count','int'),'dc_aligned_loss_intervals':('count','int'),
    'dc_rate_join_qualified':('flag','bool'),
})
FIELDS['spatial'].update({'beam_pair_context':('token','token'),
                          'device_peer_context':('token','token'),'device_peer_spatial_matched':('flag','bool')})
FIELDS['demand'].update({'scell_context':('token','token'),'scell_backlogged_seconds':('s','num')})
FIELDS['paths'].update({'dc_context':('token','token'),'dc_event_lineage':('token','token'),
    'dc_path_complete':('flag','bool'),'secondary_active':('flag','bool'),
    'secondary_unique_bytes':('bytes','int'),'dc_aligned_loss_intervals':('count','int')})
FIELDS['mob']={'dc_context':('token','token'),'dc_event_lineage':('token','token'),
               'dc_eligible_intervals':('count','int'),'dc_aligned_loss_intervals':('count','int'),
               'dc_event_order_qualified':('flag','bool')}
NEW_BY_UNIT={
    'low-rank':('throughput_drop','rank_low','ri_low','ue_layers_supported'),
    'beam-quality':('throughput_drop','beam_switch_cluster','beam_quality_disparity','sustained_demand'),
    'stale-csi':('throughput_drop','csi_report_stale','channel_fast_change','bler_high'),
    'narrow-bwp':('throughput_drop','active_bwp_narrow','wide_bwp_configured','sustained_demand'),
    'scell-inactive':('throughput_drop','scell_configured','scell_inactive','scell_coverage_good','sustained_demand'),
    'ca-unsupported':('throughput_drop','ca_combo_unsupported','ca_device_cohort_specific','sustained_demand'),
    'device-capability':('throughput_drop','device_cap_ceiling_low','device_cohort_specific','sustained_demand'),
    'secondary-leg-loss':('throughput_drop','scg_failure_align','dual_connectivity_configured','sustained_demand'),
}
TARGETS=dict(prev.TARGETS)
for slug,ops in NEW_BY_UNIT.items():
    for i,op in enumerate(ops):
        TARGETS['nr.dl.'+slug,'symptom' if not i else f'e{i}']=op
REQUIRED={**prev.REQUIRED,
    'rank_low':{'ctx','cap','rf','sched'},'ri_low':{'ctx','conf','rf'},
    'ue_layers_supported':{'ctx','cap','conf'},
    'beam_switch_cluster':{'ctx','beam','rate'},'beam_quality_disparity':{'ctx','beam','rf','spatial'},
    'csi_report_stale':{'ctx','rf','sched'},'channel_fast_change':{'ctx','rf'},
    'active_bwp_narrow':{'ctx','cap','conf','sched'},'wide_bwp_configured':{'ctx','cap','conf'},
    'scell_configured':{'ctx','cap','conf'},'scell_inactive':{'ctx','conf','demand','sched'},
    'scell_coverage_good':{'ctx','beam','rf'},'ca_combo_unsupported':{'ctx','cap'},
    'ca_device_cohort_specific':{'ctx','cap','rate','spatial'},'device_cohort_specific':{'ctx','cap','rate'},
    'device_cap_ceiling_low':{'ctx','cap','conf'},'scg_failure_align':{'ctx','mob','paths','rate'},
    'dual_connectivity_configured':{'ctx','cap','conf','paths'}}
METRICS={**prev.METRICS,**{k:k for k in REQUIRED if k not in prev.REQUIRED},
         'ca_device_cohort_specific':'device_cohort_specific'}


def _complete(b,code,phase,field):
    _require(all(r[field] for r in b.values(code,phase,[field])),f'{code}/{phase} {field} not qualified')


def _rank_median(b,code,phase,hist_field,count_field,upper):
    rows=b.values(code,phase,[hist_field,count_field])
    for row in rows:
        hist=row[hist_field]
        _require(sum(hist)==row[count_field] and row[count_field]>=b.criteria['min_events_per_bin'],
                 'rank histogram does not reconcile with qualified opportunities')
        _require(all(n==0 for n in hist[int(upper):]),'observed rank exceeds applicable layer limit')
    return 1+prev._median_index([sum(r[hist_field][i] for r in rows) for i in range(8)])


def _rank_low(b):
    b.context(*PHASES,baseline_normal=True)
    _paired_context(b,*[(c,'rank_context') for c in ('cap','rf','sched')])
    cap=b.matched('cap',['supported_layers','expected_layers','capability_complete'])
    _require(cap['capability_complete'] and 1<=cap['expected_layers']<=cap['supported_layers']<=8,
             'matched applicable expected/supported layer envelope not established')
    medians=[]
    for p in PHASES:
        _complete(b,'rf',p,'rank_stratum_matched')
        medians.append(_rank_median(b,'sched',p,'scheduled_layer_histogram','scheduled_rank_count',cap['supported_layers']))
    down,details=_compare(*medians,b.criteria['rank_median_drop'],'layers',decrease=True)
    _require(medians[1]>=cap['expected_layers'],'approved reference did not realize expected layers')
    return down and medians[0]<cap['expected_layers'],{**details,'expected_layers':_metric(cap['expected_layers'],'layers')}


def _ri_low(b):
    b.context(*PHASES,baseline_normal=True)
    _paired_context(b,('conf','rank_context'),('rf','rank_context'))
    limit=b.matched('conf',['configured_layers'])['configured_layers']
    _require(1<=limit<=8,'applicable configured layer envelope unknown')
    medians=[]
    for p in PHASES:
        _complete(b,'rf',p,'ri_complete')
        _complete(b,'rf',p,'rank_stratum_matched')
        medians.append(_rank_median(b,'rf',p,'ri_histogram','ri_eligible_count',limit))
    return _compare(*medians,b.criteria['rank_median_drop'],'layers',decrease=True)


def _ue_layers_supported(b):
    b.context('current')
    _paired_context(b,('cap','rank_context'),('conf','rank_context'),phases=('current',))
    c=b.matched('cap',['capability_complete','supported_layers','expected_layers'],('current',))
    f=b.matched('conf',['configured_layers','expected_layers'],('current',))
    _require(c['capability_complete'] and c['expected_layers']==f['expected_layers'] and
             all(1<=n<=8 for n in (c['supported_layers'],c['expected_layers'],f['configured_layers'])),
             'capability or expected layer domain not qualified')
    return min(c['supported_layers'],f['configured_layers'])>=c['expected_layers'],{
        'supported_layers':_metric(c['supported_layers'],'layers'),'configured_layers':_metric(f['configured_layers'],'layers'),
        'expected_layers':_metric(c['expected_layers'],'layers')}


def _unique_lineage(rows,other,field,seen):
    for a,c in zip(rows,other):
        _require(a[field]==c[field] and a[field] not in seen,'paired observation lineage mismatch or reuse')
        seen.add(a[field])


def _beam_switch_cluster(b):
    b.context('current')
    _paired_context(b,('beam','beam_event_context'),('rate','beam_event_context'),phases=('current',))
    beam=b.values('beam','current',['beam_event_lineage','beam_event_intervals','beam_event_impaired_intervals','beam_event_complete'])
    rate=b.values('rate','current',['beam_event_lineage','beam_compared_intervals','beam_impaired_intervals','beam_event_impaired_intervals','beam_rate_join_qualified'])
    _unique_lineage(beam,rate,'beam_event_lineage',set())
    event=event_bad=other=other_bad=0
    for x,y in zip(beam,rate):
        n=x['beam_event_intervals'];bad=x['beam_event_impaired_intervals']
        o=y['beam_compared_intervals']-n;obad=y['beam_impaired_intervals']-bad
        _require(x['beam_event_complete'] and y['beam_rate_join_qualified'] and bad==y['beam_event_impaired_intervals'],
                 'actual data-beam event/rate interval join incomplete')
        _require(min(n,o)>=b.criteria['min_events_per_bin'] and 0<=bad<=n and 0<=obad<=o,
                 'insufficient comparable event and non-event intervals or inconsistent outcomes')
        event+=n;event_bad+=bad;other+=o;other_bad+=obad
    event_rate=_ratio(event_bad,event,'beam event intervals',bounded=True)
    other_rate=_ratio(other_bad,other,'non-event intervals',bounded=True)
    excess=event_rate-other_rate;threshold=_q(b.criteria['beam_event_impairment_excess'])
    return excess>=threshold,{'event_impairment_fraction':_metric(event_rate,'fraction'),
        'non_event_impairment_fraction':_metric(other_rate,'fraction'),'excess':_metric(excess,'fraction'),
        'criterion':_metric(threshold,'fraction')}


def _beam_quality_disparity(b):
    b.context(*PHASES,baseline_normal=True)
    _paired_context(b,('beam','beam_pair_context'),('rf','beam_pair_context'),('spatial','beam_pair_context'))
    seen=set();gaps=[];serving=[]
    for p in PHASES:
        _complete(b,'spatial',p,'matched_location_band_device')
        beam=b.values('beam',p,['beam_pair_lineage','paired_beam_count','actual_data_beam_qualified','viable_alternate_qualified'])
        rf=b.values('rf',p,['beam_pair_lineage','serving_beam_quality_db','alternate_beam_quality_db','beam_pairs_complete'])
        _unique_lineage(beam,rf,'beam_pair_lineage',seen)
        diffs=[];data=[]
        for x,y in zip(beam,rf):
            a=y['serving_beam_quality_db'];c=y['alternate_beam_quality_db']
            _require(x['actual_data_beam_qualified'] and x['viable_alternate_qualified'] and y['beam_pairs_complete'] and
                     len(a)==len(c)==x['paired_beam_count']>=b.criteria['min_rf_samples_per_bin'],
                     'actual data/viable alternate beam paired quality not qualified')
            diffs.extend(_q(j)-_q(i) for i,j in zip(a,c));data.extend(_q(i) for i in a)
        gaps.append(median(diffs));serving.append(median(data))
    rise,details=_compare(*gaps,_q(b.criteria['beam_gap_increase_db']),'dB')
    down=serving[1]-serving[0]>=_q(b.criteria['beam_serving_drop_db'])
    _require(rise==down,'serving quality decline and alternate-beam disparity disagree')
    return rise and down and gaps[0]>0,{**details,'serving_quality_current':_metric(serving[0],'dB'),'serving_quality_baseline':_metric(serving[1],'dB')}


def _csi_stale(b):
    b.context(*PHASES,baseline_normal=True)
    _paired_context(b,('rf','csi_age_context'),('sched','csi_age_context'))
    seen=set();ages=[]
    for p in PHASES:
        r=b.values('rf',p,['csi_age_lineage','csi_age_eligible_count','csi_age_join_qualified'])
        s=b.values('sched',p,['csi_age_lineage','csi_age_ms','csi_age_complete'])
        _unique_lineage(r,s,'csi_age_lineage',seen)
        values=[]
        for x,y in zip(r,s):
            _require(x['csi_age_join_qualified'] and y['csi_age_complete'] and
                     len(y['csi_age_ms'])==x['csi_age_eligible_count']>=b.criteria['min_wait_samples_per_bin'],
                     'actual applicable CSI measurement/report-to-scheduling ages not reconciled')
            values.extend(_q(v) for v in y['csi_age_ms'])
        ages.append(median(values))
    rise,details=_compare(*ages,_q(b.criteria['csi_age_increase_ms']),'ms')
    stale=ages[0]>_q(b.criteria['csi_freshness_limit_ms'])
    _require(ages[1]<=_q(b.criteria['csi_freshness_limit_ms']),'reference CSI already outside freshness envelope')
    _require(rise==stale,'CSI age increase and freshness envelope disagree')
    return rise and stale,{**details,'freshness_limit':_metric(_q(b.criteria['csi_freshness_limit_ms']),'ms')}


def _channel_fast(b):
    b.context(*PHASES,baseline_normal=True)
    m=b.matched('rf',['channel_variation_context','channel_sample_lag_ms'])
    _require(m['channel_sample_lag_ms']>0,'positive matched channel-pair lag needed')
    changes=[]
    for p in PHASES:
        med,_=prev._wait_median(b,'rf',p,'channel_change_db','channel_pairs_complete')
        changes.append(med)
    ok,details=_compare(*changes,_q(b.criteria['channel_change_increase_db']),'dB')
    return ok,{**details,'fixed_pair_lag':_metric(m['channel_sample_lag_ms'],'ms')}


def _bwp_envelope(b):
    b.context('current')
    _paired_context(b,('cap','bwp_feature_context'),('conf','bwp_feature_context'),phases=('current',))
    c=b.matched('cap',['capability_complete','max_bwp_prbs','bwp_compatible'],('current',))
    f=b.matched('conf',['expected_bwp_prbs','configured_wide_bwp_prbs','wide_bwp_eligible'],('current',))
    _require(c['capability_complete'] and c['bwp_compatible'] and c['max_bwp_prbs']>0 and
             0<f['expected_bwp_prbs']<=c['max_bwp_prbs'],
             'expected BWP unsupported or applicable SCS/capability unresolved')
    return c,f


def _active_bwp(b):
    c,f=_bwp_envelope(b)
    _paired_context(b,('conf','bwp_feature_context'),('sched','bwp_feature_context'),phases=('current',))
    conf=b.values('conf','current',['configured_active_bwp_prbs'])
    sched=b.values('sched','current',['active_bwp_prbs','bwp_state_complete'])
    fractions=[]
    for x,y in zip(conf,sched):
        _require(y['bwp_state_complete'] and x['configured_active_bwp_prbs']==y['active_bwp_prbs'] and
                 0<y['active_bwp_prbs']<=c['max_bwp_prbs'],'active BWP identity/width not reconciled with effective configuration')
        fractions.append(_ratio(y['active_bwp_prbs'],f['expected_bwp_prbs'],'expected BWP width'))
    threshold=_q(b.criteria['active_bwp_relative_deficit'])
    sustained=_fraction_true([1-v>=threshold for v in fractions])
    return sustained>=_q(b.criteria['sustained_bin_fraction']),{
        'per_bin_active_to_expected':[_metric(v,'ratio') for v in fractions],
        'expected_prbs':_metric(f['expected_bwp_prbs'],'PRB'),'narrow_bin_fraction':_metric(sustained,'fraction')}


def _wide_bwp(b):
    c,f=_bwp_envelope(b)
    active=b.values('conf','current',['configured_active_bwp_prbs'])
    _require(all(0<r['configured_active_bwp_prbs']<=c['max_bwp_prbs'] for r in active),
             'effective active BWP not qualified')
    _require(not f['wide_bwp_eligible'] or 0<f['configured_wide_bwp_prbs']<=c['max_bwp_prbs'],
             'claimed eligible configured BWP exceeds applicable capability')
    wide=f['configured_wide_bwp_prbs']
    sustained=_fraction_true([f['wide_bwp_eligible'] and wide>=f['expected_bwp_prbs'] and
                              wide>r['configured_active_bwp_prbs'] for r in active])
    return sustained>=_q(b.criteria['sustained_bin_fraction']),{'configured_wide_prbs':_metric(wide,'PRB'),
        'eligible_wider_bin_fraction':_metric(sustained,'fraction')}


def _scell_configured(b):
    b.context('current')
    _paired_context(b,('cap','desired_combo'),('conf','desired_combo'),phases=('current',))
    _paired_context(b,('cap','scell_context'),('conf','scell_context'),phases=('current',))
    c=b.matched('cap',['capability_complete','combo_supported','scell_eligible'],('current',))
    f=b.matched('conf',['scell_configured_eligible'],('current',))
    _require(c['capability_complete'],'applicable complete feature set required')
    _require(not f['scell_configured_eligible'] or (c['combo_supported'] and c['scell_eligible']),
             'configured eligible SCell contradicts capability interpretation')
    return f['scell_configured_eligible'] and c['combo_supported'] and c['scell_eligible'],{
        'eligible_configuration':f['scell_configured_eligible'],'combo_supported':c['combo_supported']}


def _scell_inactive(b):
    b.context('current')
    _paired_context(b,*[(c,'scell_context') for c in ('conf','demand','sched')],phases=('current',))
    _require(b.matched('conf',['scell_configured_eligible'],('current',))['scell_configured_eligible'],
             'eligible configured SCell not established')
    _,_,active=base._backlog(b)
    demand=b.values('demand','current',['scell_backlogged_seconds','backlogged_bearer_seconds'])
    sched=b.values('sched','current',['scell_state_complete','scell_inactive_backlogged_seconds','scell_scheduled_backlogged_seconds','scell_backlogged_data_bytes'])
    fractions=[]
    for d,s in zip(demand,sched):
        den=d['scell_backlogged_seconds'];inactive=s['scell_inactive_backlogged_seconds'];scheduled=s['scell_scheduled_backlogged_seconds']
        _require(s['scell_state_complete'] and 0<den<=d['backlogged_bearer_seconds'] and inactive+scheduled<=den and
                 (scheduled>0 or s['scell_backlogged_data_bytes']==0),
                 'effective SCell state, backlog exposure or scheduled data accounting inconsistent')
        fractions.append(_ratio(inactive,den,'SCell eligible backlog time',bounded=True))
    _require(_fraction_true(active)>=_q(b.criteria['sustained_bin_fraction']),'no sustained qualified backlog')
    result=_fraction_true([a and p>=_q(b.criteria['scell_inactive_fraction_floor']) for a,p in zip(active,fractions)])
    return result>=_q(b.criteria['sustained_bin_fraction']),{'per_bin_inactive_backlog_fraction':[_metric(v,'fraction') for v in fractions],
        'qualified_inactive_bin_fraction':_metric(result,'fraction')}


def _scell_good(b):
    b.context(*PHASES,baseline_normal=True)
    _paired_context(b,('beam','scell_context'),('rf','scell_context'))
    b.matched('rf',['scell_reference_context'])
    values=[];sinr=[]
    for p in PHASES:
        _complete(b,'beam',p,'scell_measurement_qualified')
        _complete(b,'rf',p,'scell_rf_matched')
        rows=b.values('rf',p,['scell_rsrp_samples','scell_sinr_samples'])
        _require(all(len(r['scell_rsrp_samples'])==len(r['scell_sinr_samples'])>=b.criteria['min_rf_samples_per_bin'] for r in rows),
                 'insufficient candidate carrier RF samples')
        values.append(median([_q(v) for r in rows for v in r['scell_rsrp_samples']]))
        sinr.append(median([_q(v) for r in rows for v in r['scell_sinr_samples']]))
    floor=_q(b.criteria['scell_rsrp_floor_dbm']);limit=_q(b.criteria['scell_rsrp_drop_limit_db'])
    sfloor=_q(b.criteria['scell_sinr_floor_db']);slimit=_q(b.criteria['scell_sinr_drop_limit_db'])
    _require(values[1]>=floor and sinr[1]>=sfloor,'approved SCell coverage/quality reference does not meet illustrative floors')
    return values[0]>=floor and values[1]-values[0]<=limit and sinr[0]>=sfloor and sinr[1]-sinr[0]<=slimit,{
        'current_rsrp_median':_metric(values[0],'dBm'),'baseline_rsrp_median':_metric(values[1],'dBm'),
        'current_sinr_median':_metric(sinr[0],'dB'),'baseline_sinr_median':_metric(sinr[1],'dB'),
        'rsrp_floor':_metric(floor,'dBm'),'sinr_floor':_metric(sfloor,'dB')}


def _ca_unsupported(b):
    b.context('current')
    c=b.matched('cap',['desired_combo','capability_complete','combo_supported'],('current',))
    _require(c['capability_complete'],'missing or incomplete applicable capability exchange; cannot infer unsupported combination')
    return not c['combo_supported'],{'desired_combo':c['desired_combo'],'qualified_supported':c['combo_supported']}


def _device_cohort(b,spatial=False):
    b.context(*PHASES,baseline_normal=True)
    pairs=[('cap','device_peer_context'),('rate','device_peer_context')]
    if spatial:pairs.append(('spatial','device_peer_context'))
    _paired_context(b,*pairs)
    b.matched('rate',['payload_definition','time_definition'])
    target=[];peer=[]
    for p in PHASES:
        _complete(b,'cap',p,'capability_complete')
        _complete(b,'cap',p,'device_peer_matched')
        _complete(b,'cap',p,'distinct_capability_cohorts')
        _complete(b,'rate',p,'peer_rate_matched')
        if spatial:_complete(b,'spatial',p,'device_peer_spatial_matched')
        target.append(base._paired_rate(b,p)/10**6)
        rows=b.values('rate',p,['peer_payload_bytes','peer_active_seconds','peer_eligible_samples'])
        _require(all(r['peer_eligible_samples']>=b.criteria['min_eligible_samples_per_bin'] and r['peer_active_seconds']>0 for r in rows),
                 'insufficient disjoint matched peer goodput observations')
        peer.append(_ratio(8*sum(r['peer_payload_bytes'] for r in rows),sum(r['peer_active_seconds'] for r in rows),'peer active seconds')/10**6)
    target_drop=_ratio(target[1]-target[0],target[1],'target baseline')
    peer_drop=_ratio(peer[1]-peer[0],peer[1],'peer baseline')
    limit=_q(b.criteria['peer_goodput_stability_limit'])
    _require(abs(peer_drop)<=limit,'matched peer cohort did not remain stable')
    excess=target_drop-peer_drop
    return target_drop>=_q(b.criteria['throughput_drop_fraction']) and excess>=_q(b.criteria['device_drop_excess']),{
        'target_current':_metric(target[0],'Mbit/s'),'target_baseline':_metric(target[1],'Mbit/s'),
        'peer_current':_metric(peer[0],'Mbit/s'),'peer_baseline':_metric(peer[1],'Mbit/s'),
        'target_drop':_metric(target_drop,'fraction'),'peer_drop':_metric(peer_drop,'fraction'),'excess_drop':_metric(excess,'fraction')}


def _device_ceiling(b):
    b.context('current')
    _paired_context(b,('cap','ceiling_context'),('conf','ceiling_context'),phases=('current',))
    cap_fields=['capability_complete','simultaneous_features_qualified']
    conf_fields=['ceiling_resources_qualified','data_re_per_prb_second']
    for cohort in ('target','peer'):
        cap_fields += [cohort+'_'+k for k in ('cap_prbs','cap_layers','mod_bits','code_rate_permille')]
        conf_fields += [cohort+'_'+k for k in ('conf_prbs','conf_layers')]
    c=b.matched('cap',cap_fields,('current',));f=b.matched('conf',conf_fields,('current',))
    _require(c['capability_complete'] and c['simultaneous_features_qualified'] and f['ceiling_resources_qualified'],
             'same-carrier ordering, negotiated simultaneous features or resource envelope not qualified')
    res=f['data_re_per_prb_second'];rates=[]
    for cohort in ('target','peer'):
        vectors=[c[cohort+'_'+k] for k in ('cap_prbs','cap_layers','mod_bits','code_rate_permille')]+[
            f[cohort+'_'+k] for k in ('conf_prbs','conf_layers')]
        _require(all(len(x)==len(res) for x in vectors),'carrier vector dimensions disagree')
        total=0
        for re,p,l,bits,code,cp,cl in zip(res,*vectors):
            _require(re>0 and 0<=l<=8 and 0<=cl<=8 and 0<=bits<=12 and 0<=code<=1000,
                     'invalid normalized capability ceiling components')
            effective_prbs=min(p,cp);effective_layers=min(l,cl)
            if effective_prbs:
                _require(effective_layers>0 and bits>0 and code>0,'enabled carrier has incomplete capability envelope')
            total+=_q(re*effective_prbs*effective_layers*bits*code)/1000
        rates.append(total/10**6)
    _require(rates[0]>0 and rates[1]>0,'no qualified positive radio envelope')
    deficit=_ratio(rates[1]-rates[0],rates[1],'peer feature-envelope ceiling')
    threshold=_q(b.criteria['device_ceiling_relative_deficit'])
    return deficit>=threshold,{'target_ceiling':_metric(rates[0],'Mbit/s'),'peer_ceiling':_metric(rates[1],'Mbit/s'),
        'relative_deficit':_metric(deficit,'fraction'),'criterion':_metric(threshold,'fraction')}


def _dc_configured(b):
    b.context('baseline',baseline_normal=True)
    _paired_context(b,*[(c,'dc_context') for c in ('cap','conf','paths')],phases=('baseline',))
    c=b.matched('cap',['capability_complete','dc_supported'],('baseline',))
    f=b.matched('conf',['dc_configured'],('baseline',))
    rows=b.values('paths','baseline',['dc_path_complete','secondary_active','secondary_unique_bytes'])
    _require(c['capability_complete'] and all(r['dc_path_complete'] for r in rows),'prior configuration/path evidence incomplete')
    _require(not f['dc_configured'] or c['dc_supported'],'DC configuration contradicts capability')
    _require(all(r['secondary_active'] or r['secondary_unique_bytes']==0 for r in rows),'inactive leg has attributed delivered data')
    qualified=f['dc_configured'] and c['dc_supported'] and all(r['secondary_active'] and r['secondary_unique_bytes']>0 for r in rows)
    return qualified,{'baseline_secondary_unique_bytes':_metric(sum(r['secondary_unique_bytes'] for r in rows),'bytes'),
        'configured':f['dc_configured'],'supported':c['dc_supported']}


def _scg_loss(b):
    b.context(*PHASES,baseline_normal=True)
    _paired_context(b,*[(c,'dc_context') for c in ('mob','paths','rate')])
    b.matched('rate',['payload_definition','time_definition'])
    baseline=b.values('paths','baseline',['dc_path_complete','secondary_active','secondary_unique_bytes'])
    current=b.values('paths','current',['dc_path_complete','secondary_active','secondary_unique_bytes','dc_event_lineage','dc_aligned_loss_intervals'])
    reference=b.values('rate','baseline',['unique_payload_bytes'])
    rate=b.values('rate','current',['unique_payload_bytes','dc_event_lineage','dc_eligible_intervals','dc_aligned_loss_intervals','dc_rate_join_qualified'])
    mob=b.values('mob','current',['dc_event_lineage','dc_eligible_intervals','dc_aligned_loss_intervals','dc_event_order_qualified'])
    _unique_lineage(mob,rate,'dc_event_lineage',set())
    aligned=eligible=0
    for pre,post,ref,r,m in zip(baseline,current,reference,rate,mob):
        _require(pre['dc_path_complete'] and post['dc_path_complete'] and r['dc_rate_join_qualified'] and m['dc_event_order_qualified'] and
                 m['dc_event_lineage']==post['dc_event_lineage'] and r['dc_eligible_intervals']==m['dc_eligible_intervals'] and
                 r['dc_aligned_loss_intervals']==m['dc_aligned_loss_intervals']==post['dc_aligned_loss_intervals'] and
                 r['dc_eligible_intervals']>=b.criteria['min_events_per_bin'] and 0<=r['dc_aligned_loss_intervals']<=r['dc_eligible_intervals'],
                 'qualified SCG event, ordered path loss and rate interval accounting do not reconcile')
        _require(pre['secondary_unique_bytes']<=ref['unique_payload_bytes'] and post['secondary_unique_bytes']<=r['unique_payload_bytes'] and
                 (pre['secondary_active'] or pre['secondary_unique_bytes']==0) and (post['secondary_active'] or post['secondary_unique_bytes']==0),
                 'leg payload does not reconcile to distinct useful total delivery')
        if r['dc_aligned_loss_intervals']>0:
            _require(pre['secondary_active'] and pre['secondary_unique_bytes']>0 and not post['secondary_active'] and post['secondary_unique_bytes']==0,
                     'aligned loss claimed without actual prior delivery and subsequent leg loss')
        aligned+=r['dc_aligned_loss_intervals'];eligible+=r['dc_eligible_intervals']
    fraction=_ratio(aligned,eligible,'qualified DC observation intervals',bounded=True)
    drop,_=base._throughput(b)
    _require(not aligned or drop,'SCG path loss and total goodput degradation disagree')
    return fraction>=_q(b.criteria['dc_aligned_fraction_floor']) and drop,{
        'aligned_loss_fraction':_metric(fraction,'fraction'),'aligned_intervals':_metric(aligned,'count'),
        'baseline_secondary_unique_bytes':_metric(sum(r['secondary_unique_bytes'] for r in baseline),'bytes')}


CALCULATORS={**prev.CALCULATORS,'rank_low':_rank_low,'ri_low':_ri_low,'ue_layers_supported':_ue_layers_supported,
    'beam_switch_cluster':_beam_switch_cluster,'beam_quality_disparity':_beam_quality_disparity,
    'csi_report_stale':_csi_stale,'channel_fast_change':_channel_fast,
    'active_bwp_narrow':_active_bwp,'wide_bwp_configured':_wide_bwp,'scell_configured':_scell_configured,
    'scell_inactive':_scell_inactive,'scell_coverage_good':_scell_good,'ca_combo_unsupported':_ca_unsupported,
    'ca_device_cohort_specific':lambda b:_device_cohort(b,True),'device_cohort_specific':_device_cohort,
    'device_cap_ceiling_low':_device_ceiling,'scg_failure_align':_scg_loss,'dual_connectivity_configured':_dc_configured}
FAMILY={'definition_version':'0.3.0','definition_schema':'calculation-definition-v030',
        'snapshot_schema':'calculation-snapshot-v030','target_map':TARGETS,'required_map':REQUIRED,
        'metrics':METRICS,'fields':FIELDS,'calculators':CALCULATORS}

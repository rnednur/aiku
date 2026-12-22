"""Qualified interference, timing and mobility comparisons (synthetic normalized data).

Exact statistics and independently reconciled observations, not raw trace joins,
propagation simulation, causal attribution, or a network execution path.
"""
from statistics import median

from . import calculation as base
from . import calculation_v030 as prev
from .calculation import _require, _q, _ratio, _metric, _fraction_true
from .calculation_v029 import _paired_context, _compare, PHASES

FIELDS={k:dict(v) for k,v in prev.FIELDS.items()}
FIELDS['rf'].update({
    'serving_sinr_db_samples':('dB','rsrp'),'serving_rf_compare_qualified':('flag','bool'),
    'neighbor_corr_context':('token','token'),'neighbor_corr_lineage':('token','token'),
    'neighbor_corr_complete':('flag','bool'),'neighbor_serving_sinr_db':('dB','rsrp'),
})
FIELDS['interf']={
    'neighbor_corr_context':('token','token'),'neighbor_corr_lineage':('token','token'),
    'neighbor_corr_complete':('flag','bool'),'neighbor_undesired_dbm':('dBm','rsrp'),
    'tdd_context':('token','token'),'tdd_lineage':('token','token'),
    'tdd_overlap_complete':('flag','bool'),'tdd_interference_events':('flag','binary_vector'),
}
FIELDS['sched'].update({
    'neighbor_corr_context':('token','token'),'neighbor_corr_lineage':('token','token'),
    'neighbor_corr_complete':('flag','bool'),'neighbor_load_fraction':('fraction','fraction_samples'),
    'serving_load_fraction':('fraction','fraction_samples'),
    'tdd_context':('token','token'),'tdd_lineage':('token','token'),'tdd_grid_complete':('flag','bool'),
    'tdd_victim_directions':('direction_code','direction_vector'),'tdd_neighbor_directions':('direction_code','direction_vector'),
    'tdd_neighbor_actual_tx':('direction_code','direction_vector'),'tdd_victim_dl_observed':('flag','binary_vector'),
    'tdd_actual_tx_complete':('flag','bool'),
})
FIELDS['demand'].update({
    'neighbor_corr_context':('token','token'),'neighbor_corr_lineage':('token','token'),
    'neighbor_corr_complete':('flag','bool'),'neighbor_compare_backlog_fraction':('fraction','fraction_samples'),
})
FIELDS['spatial'].update({
    'neighbor_corr_context':('token','token'),'neighbor_corr_lineage':('token','token'),
    'neighbor_corr_complete':('flag','bool'),
    'motion_context':('token','token'),'motion_lineage':('token','token'),'motion_complete':('flag','bool'),
    'motion_speed_mps':('m/s','ms_samples'),'motion_speed_uncertainty_mps':('m/s','ms_samples'),
    'motion_displacement_m':('m','ms_samples'),'motion_displacement_uncertainty_m':('m','ms_samples'),
})
FIELDS['topo']={
    'neighbor_corr_context':('token','token'),'neighbor_corr_lineage':('token','token'),
    'neighbor_corr_complete':('flag','bool'),'neighbor_cochannel_plausible':('flag','bool'),
    'tdd_context':('token','token'),'tdd_lineage':('token','token'),
    'tdd_grid_qualified':('flag','bool'),
}
FIELDS['sync']={'tdd_context':('token','token'),'tdd_lineage':('token','token'),
                'tdd_alignment_complete':('flag','bool'),'tdd_clock_uncertainty_us':('us','num')}
FIELDS['conf'].update({
    'tdd_context':('token','token'),'tdd_lineage':('token','token'),'tdd_grid_complete':('flag','bool'),
    'tdd_victim_directions':('direction_code','direction_vector'),'tdd_neighbor_directions':('direction_code','direction_vector'),
    'drx_context':('token','token'),'drx_configured':('flag','bool'),
    'measurement_gap_context':('token','token'),'measurement_gap_config_known':('flag','bool'),
    'measurement_gap_configured':('flag','bool'),
})
FIELDS['cap'].update({'measurement_gap_context':('token','token'),'gap_interrupts_serving':('flag','bool')})
FIELDS['mob'].update({
    'ho_rate_context':('token','token'),'ho_trace_complete':('flag','bool'),
    'completed_serving_changes':('count','int'),'eligible_mobility_ue_seconds':('s','num'),
    'pingpong_context':('token','token'),'pingpong_lineage':('token','token'),
    'pingpong_complete':('flag','bool'),'pingpong_followup_seconds':('s','num'),
    'pingpong_outward_changes':('count','int'),'pingpong_return_seconds':('s','ms_samples'),
    'motion_context':('token','token'),'motion_lineage':('token','token'),'motion_complete':('flag','bool'),
    'motion_eligible_count':('count','int'),
})
# Explicit per-source reconciliation of interval contingency tables. For each
# mechanism, the first sources qualify exposure; outcomes are only compared if
# independent eligible/event/outcome counts reconcile across the pinned sources.
INTERVAL_FIELDS={
    'eligible':('count','int'),'event':('count','int'),'impaired':('count','int'),'event_impaired':('count','int'),
    'context':('token','token'),'lineage':('token','token'),'complete':('flag','bool'),
}
# The actual state exposure and jointly captured rate/grant interruption are
# separate observations. Identical counts across sources are necessary, not
# proof that a raw temporal join was valid.
INTERVAL_SOURCES={
    'drx': {'demand':('eligible',),'ctrl':('eligible','event','event_impaired'),
            'sched':('eligible','event','impaired','event_impaired')},
    'gap': {'mob':('eligible','event'),'ctrl':('eligible','event'),
            'rate':('eligible','event','impaired','event_impaired'),
            'sched':('eligible','event','impaired','event_impaired')},
    'ho': {'mob':('eligible','event','event_impaired'),
           'rate':('eligible','event','impaired','event_impaired')},
}
for prefix,sources in INTERVAL_SOURCES.items():
    for code,names in sources.items():
        FIELDS[code].update({prefix+'_'+field:INTERVAL_FIELDS[field]
                             for field in (*names,'context','lineage','complete')})
NEW_BY_UNIT={
    'interference':('throughput_drop','sinr_low','rsrp_stable','neighbor_load_correlation'),
    'tdd-crosslink':('throughput_drop','tdd_pattern_mismatch','opposite_direction_overlap','sinr_low'),
    'drx-latency':('throughput_drop','drx_monitoring_gaps','sustained_demand','grant_wait_high'),
    'measurement-gap':('throughput_drop','measurement_gaps_align','measurement_gap_configured','sustained_demand'),
    'handover-interruption':('throughput_drop','ho_interruption_align','ho_rate_elevated','sustained_demand'),
    'pingpong':('throughput_drop','pingpong_elevated','ho_interruption_align','mobility_low'),
}
TARGETS=dict(prev.TARGETS)
for slug,ops in NEW_BY_UNIT.items():
    for i,op in enumerate(ops):
        TARGETS['nr.dl.'+slug,'symptom' if not i else f'e{i}']=op
REQUIRED={**prev.REQUIRED,
    'sinr_low':{'ctx','rf'},'rsrp_stable':{'ctx','rf'},
    'neighbor_load_correlation':{'ctx','demand','interf','rf','sched','spatial','topo'},
    'tdd_pattern_mismatch':{'conf','ctx','sched','sync','topo'},
    'opposite_direction_overlap':{'ctx','interf','sched','sync','topo'},
    'drx_monitoring_gaps':{'conf','ctrl','ctx','demand','sched'},
    'measurement_gaps_align':{'ctrl','ctx','mob','rate','sched'},
    'measurement_gap_configured':{'cap','conf','ctx'},
    'ho_interruption_align':{'ctx','mob','rate'},
    'ho_rate_elevated':{'ctx','mob'},'pingpong_elevated':{'ctx','mob'},
    'mobility_low':{'ctx','mob','spatial'},
}
METRICS={**prev.METRICS,**{key:key for key in REQUIRED if key not in prev.REQUIRED}}


def _samples(b,code,phase,field):
    rows=b.values(code,phase,[field])
    _require(all(len(r[field])>=b.criteria['min_rf_samples_per_bin'] for r in rows),
             f'insufficient {code}/{field} sample support')
    return [_q(v) for row in rows for v in row[field]]


def _rf_medians(b,field):
    b.context(*PHASES,baseline_normal=True)
    b.matched('rf',['rf_context','reference_signal_type','bwp_context'])
    for p in PHASES:prev._complete(b,'rf',p,'serving_rf_compare_qualified')
    return [median(_samples(b,'rf',p,field)) for p in PHASES]


def _sinr_low(b):
    return _compare(*_rf_medians(b,'serving_sinr_db_samples'),_q(b.criteria['sinr_median_drop_db']),'dB',decrease=True)


def _rsrp_stable(b):
    current,reference=_rf_medians(b,'rsrp_dbm_samples')
    change=abs(current-reference);limit=_q(b.criteria['rsrp_stability_limit_db'])
    return change<=limit,{'current_median':_metric(current,'dBm'),'baseline_median':_metric(reference,'dBm'),
        'absolute_change':_metric(change,'dB'),'criterion':_metric(limit,'dB')}


def _joined_bins(b,phase,codes,prefix,fields,seen,complete_field='complete'):
    """All participants use identical scope token and distinct per-bin lineage."""
    _paired_context(b,*[(c,prefix+'_context') for c in codes],phases=(phase,))
    data={c:b.values(c,phase,[prefix+'_lineage',prefix+'_'+complete_field,*fields.get(c,[])]) for c in codes}
    for rows in zip(*(data[c] for c in codes)):
        lineage=rows[0][prefix+'_lineage']
        _require(lineage not in seen and all(r[prefix+'_lineage']==lineage and r[prefix+'_'+complete_field] for r in rows),
                 f'{prefix} independent bin lineage or completion mismatch')
        seen.add(lineage)
        yield dict(zip(codes,rows))


def _correlation_stats(x,y,label):
    """Exact Pearson sign and r²; no square root, p-value or causal claim."""
    x=list(map(_q,x));y=list(map(_q,y))
    n=len(x)
    xx=n*sum(a*a for a in x)-sum(x)**2
    yy=n*sum(a*a for a in y)-sum(y)**2
    xy=n*sum(a*c for a,c in zip(x,y))-sum(x)*sum(y)
    _require(xx>0 and yy>0,f'no qualified variation: {label}')
    return (1 if xy>0 else -1 if xy<0 else 0),_ratio(xy*xy,xx*yy,label,bounded=True)


def _neighbor_load(b):
    b.context('current')
    codes=('demand','interf','rf','sched','spatial','topo')
    fields={'demand':['neighbor_compare_backlog_fraction'],'interf':['neighbor_undesired_dbm'],
            'rf':['neighbor_serving_sinr_db'],'sched':['neighbor_load_fraction','serving_load_fraction'],
            'topo':['neighbor_cochannel_plausible']}
    threshold=_q(b.criteria['neighbor_corr_abs_min'])**2
    matched_range=_q(b.criteria['neighbor_matched_range_max']);min_range=_q(b.criteria['neighbor_load_range_min'])
    out=[];qualified=[]
    for row in _joined_bins(b,'current',codes,'neighbor_corr',fields,set()):
        loads=row['sched']['neighbor_load_fraction'];sinr=row['rf']['neighbor_serving_sinr_db']
        undesired=row['interf']['neighbor_undesired_dbm'];own=row['sched']['serving_load_fraction']
        backlog=row['demand']['neighbor_compare_backlog_fraction']
        _require(row['topo']['neighbor_cochannel_plausible'] and
                 len(loads)==len(sinr)==len(undesired)==len(own)==len(backlog)>=b.criteria['min_rf_samples_per_bin'],
                 'co-channel neighbor identity or matched synchronized sample counts unqualified')
        span=lambda seq:max(map(_q,seq))-min(map(_q,seq))
        _require(span(loads)>=min_range and span(own)<=matched_range and span(backlog)<=matched_range,
                 'insufficient neighbor variation or serving-load/demand matching')
        sn,sr=_correlation_stats(loads,sinr,'neighbor-load and serving SINR')
        un,ur=_correlation_stats(loads,undesired,'neighbor-load and undesired energy')
        hit=sn<0 and un>0 and sr>=threshold and ur>=threshold
        qualified.append(hit);out.append({'sinr_sign':sn,'sinr_r_squared':_metric(sr,'fraction'),
                                          'undesired_sign':un,'undesired_r_squared':_metric(ur,'fraction')})
    fraction=_fraction_true(qualified)
    return fraction>=_q(b.criteria['sustained_bin_fraction']),{'per_bin_correlations':out,
        'qualified_correlated_bin_fraction':_metric(fraction,'fraction'),'squared_correlation_floor':_metric(threshold,'fraction')}


def _tdd_common(b,configuration=False):
    b.context('current')
    codes=['sched','sync','topo']+(['conf'] if configuration else ['interf'])
    _paired_context(b,*[(c,'tdd_context') for c in codes],phases=('current',))
    fields={'sched':['tdd_lineage','tdd_grid_complete','tdd_victim_directions','tdd_neighbor_directions'],
            'sync':['tdd_lineage','tdd_alignment_complete','tdd_clock_uncertainty_us'],
            'topo':['tdd_lineage','tdd_grid_qualified']}
    if configuration:
        fields['conf']=['tdd_lineage','tdd_grid_complete','tdd_victim_directions','tdd_neighbor_directions']
    else:
        fields['sched']+=['tdd_actual_tx_complete','tdd_neighbor_actual_tx','tdd_victim_dl_observed']
        fields['interf']=['tdd_lineage','tdd_overlap_complete','tdd_interference_events']
    data={c:b.values(c,'current',fields[c]) for c in codes};seen=set()
    for observations in zip(*(data[c] for c in codes)):
        row=dict(zip(codes,observations));s=row['sched'];sync=row['sync'];topo=row['topo']
        token=s['tdd_lineage']
        _require(token not in seen and all(r['tdd_lineage']==token for r in observations) and s['tdd_grid_complete'] and
                 topo['tdd_grid_qualified'] and sync['tdd_alignment_complete'] and
                 sync['tdd_clock_uncertainty_us']<=_q(b.criteria['tdd_clock_uncertainty_max_us']),
                 'TDD grid/clock alignment, unique sample lineage or effective co-channel relation unqualified')
        seen.add(token)
        v=s['tdd_victim_directions'];n=s['tdd_neighbor_directions']
        _require(len(v)==len(n) and sum(d==1 for d in v)>=b.criteria['min_events_per_bin'],
                 'insufficient synchronized victim DL symbol opportunities')
        yield row,v,n


def _tdd_pattern(b):
    counts=[];fractions=[]
    for row,v,n in _tdd_common(b,True):
        c=row['conf']
        _require(c['tdd_grid_complete'] and v==c['tdd_victim_directions'] and n==c['tdd_neighbor_directions'],
                 'effective configured and observed directional patterns disagree')
        expected=sum(d==1 for d in v);opposite=sum(a==1 and z==2 for a,z in zip(v,n))
        f=_ratio(_q(opposite),expected,'DL-eligible opposite-direction symbols',bounded=True)
        counts.append(opposite);fractions.append(f)
    fraction=_fraction_true([f>=_q(b.criteria['tdd_opposite_pattern_floor']) for f in fractions])
    return fraction>=_q(b.criteria['sustained_bin_fraction']),{'opposite_symbol_counts':counts,
        'per_bin_opposite_fraction':[_metric(f,'fraction') for f in fractions],
        'qualified_mismatch_bin_fraction':_metric(fraction,'fraction')}


def _conditional(b,counts,threshold):
    """Two disjoint groups with enough samples per bin; pooled exact fractions."""
    event=event_bad=other=other_bad=0
    per_bin=[];limit=_q(b.criteria[threshold])
    for eligible,n,bad,hit in counts:
        no=eligible-n;no_bad=bad-hit
        _require(min(n,no)>=b.criteria['min_events_per_bin'] and 0<=hit<=n and 0<=no_bad<=no,
                 'inadequate event/non-event exposure or inconsistent impairment counts')
        per_bin.append(_ratio(_q(hit),n,'per-bin event fraction')-_ratio(_q(no_bad),no,'per-bin non-event fraction'))
        event+=n;event_bad+=hit;other+=no;other_bad+=no_bad
    a=_ratio(_q(event_bad),event,'event exposure',bounded=True)
    c=_ratio(_q(other_bad),other,'non-event exposure',bounded=True)
    delta=a-c
    sustained=_fraction_true([x>=limit for x in per_bin])
    pooled=delta>=limit;consistent=sustained>=_q(b.criteria['sustained_bin_fraction'])
    _require(pooled==consistent,'pooled and sustained-bin conditional impairment excess disagree')
    return pooled and consistent,{'event_impairment_fraction':_metric(a,'fraction'),
        'non_event_impairment_fraction':_metric(c,'fraction'),'excess':_metric(delta,'fraction'),
        'event_count':_metric(event,'count'),'non_event_count':_metric(other,'count'),
        'per_bin_excess':[_metric(v,'fraction') for v in per_bin],
        'qualified_excess_bin_fraction':_metric(sustained,'fraction'),
        'criterion':_metric(limit,'fraction')}


def _tdd_overlap(b):
    counts=[]
    for row,v,n in _tdd_common(b):
        s=row['sched'];r=row['interf']
        actual=s['tdd_neighbor_actual_tx'];victim=s['tdd_victim_dl_observed'];bad=r['tdd_interference_events']
        _require(s['tdd_actual_tx_complete'] and r['tdd_overlap_complete'] and
                 len(v)==len(actual)==len(victim)==len(bad),
                 'actual aggressor transmission/victim DL interference observations incomplete')
        _require(all((a==0 or a==d) and (not rx or vd==1) and (not impaired or rx)
                     for a,d,rx,vd,impaired in zip(actual,n,victim,v,bad)),
                 'actual transmission/receive direction disagrees with effective grid')
        event=sum(rx==1 and a==2 for rx,a in zip(victim,actual))
        hit=sum(rx==1 and a==2 and bad_i==1 for rx,a,bad_i in zip(victim,actual,bad))
        counts.append((sum(victim),event,sum(bad),hit))
    return _conditional(b,counts,'tdd_overlap_impairment_excess')


def _interval_compare(b,prefix,threshold):
    b.context('current')
    sources=INTERVAL_SOURCES[prefix]
    fields={c:[prefix+'_'+f for f in names] for c,names in sources.items()}
    if prefix=='ho':fields['mob']+=['completed_serving_changes','ho_trace_complete']
    counts=[]
    for row in _joined_bins(b,'current',tuple(sources),prefix,fields,set()):
        values=[]
        for field in ('eligible','event','impaired','event_impaired'):
            k=prefix+'_'+field;matched=[r[k] for r in row.values() if k in r]
            _require(matched and all(v==matched[0] for v in matched),'independent interval contingency counts disagree')
            values.append(matched[0])
        if prefix=='ho':
            _require(row['mob']['ho_trace_complete'] and values[1]<=row['mob']['completed_serving_changes'],
                     'eligible handover event intervals exceed qualified completed serving-cell changes')
        counts.append(tuple(values))
    return _conditional(b,counts,threshold)


def _drx(b):
    b.context('current')
    _paired_context(b,('conf','drx_context'),('ctrl','drx_context'),('demand','drx_context'),('sched','drx_context'),phases=('current',))
    _require(b.matched('conf',['drx_configured'],('current',))['drx_configured'],'applicable effective DRX configuration not established')
    _,_,active=base._backlog(b)
    _require(_fraction_true(active)>=_q(b.criteria['sustained_bin_fraction']),'insufficient independently qualified sustained demand')
    return _interval_compare(b,'drx','drx_impairment_excess')


def _measurement_gap(b):
    return _interval_compare(b,'gap','measurement_gap_impairment_excess')


def _gap_configured(b):
    b.context('current')
    _paired_context(b,('conf','measurement_gap_context'),('cap','measurement_gap_context'),phases=('current',))
    c=b.matched('cap',['capability_complete','gap_interrupts_serving'],('current',))
    f=b.matched('conf',['measurement_gap_config_known','measurement_gap_configured'],('current',))
    _require(c['capability_complete'] and f['measurement_gap_config_known'],'applicable gap capability/configuration unknown')
    return c['gap_interrupts_serving'] and f['measurement_gap_configured'],{
        'effective_gap_configured':f['measurement_gap_configured'],'serving_interruption_applicable':c['gap_interrupts_serving']}


def _ho_align(b):
    return _interval_compare(b,'ho','ho_interruption_excess')


def _ho_rate(b):
    b.context(*PHASES,baseline_normal=True)
    b.matched('mob',['ho_rate_context'])
    rates=[]
    for p in PHASES:
        prev._complete(b,'mob',p,'ho_trace_complete')
        rows=b.values('mob',p,['completed_serving_changes','eligible_mobility_ue_seconds'])
        _require(all(r['eligible_mobility_ue_seconds']>=_q(b.criteria['min_mobility_ue_seconds_per_bin']) for r in rows),
                 'insufficient matched mobility exposure')
        rates.append(3600*_ratio(sum(r['completed_serving_changes'] for r in rows),
                     sum(r['eligible_mobility_ue_seconds'] for r in rows),'eligible mobility UE-time'))
    return _compare(*rates,_q(b.criteria['ho_rate_increase_per_ue_hour']),'events/UE-hour')


def _pingpong(b):
    b.context(*PHASES,baseline_normal=True)
    b.matched('mob',['pingpong_context'])
    seen=set();rates=[];threshold=_q(b.criteria['pingpong_window_seconds'])
    for p in PHASES:
        rows=b.values('mob',p,['pingpong_lineage','pingpong_complete','pingpong_followup_seconds',
                             'pingpong_outward_changes','pingpong_return_seconds','completed_serving_changes','ho_trace_complete'])
        eligible=short=0
        for r in rows:
            token=r['pingpong_lineage'];values=r['pingpong_return_seconds']
            _require(token not in seen and r['pingpong_complete'] and r['pingpong_followup_seconds']>=threshold and
                     len(values)==r['pingpong_outward_changes']>=b.criteria['min_events_per_bin'] and
                     r['ho_trace_complete'] and r['pingpong_outward_changes']<=r['completed_serving_changes'],
                     'unresolved, incomplete or duplicated outward-change follow-up')
            seen.add(token)
            _require(all(_q(v)<=r['pingpong_followup_seconds'] for v in values),
                     'return timestamp outside qualified follow-up')
            # Zero encodes an observed non-return with complete follow-up, not a
            # instantaneous return or missing observation.
            short+=sum(0<_q(v)<=threshold for v in values);eligible+=len(values)
        rates.append(_ratio(_q(short),eligible,'distinct completed outward changes',bounded=True))
    ok,details=_compare(*rates,_q(b.criteria['pingpong_fraction_increase']))
    return ok,{**details,'return_window_seconds':_metric(threshold,'s')}


def _mobility_low(b):
    b.context('current')
    fields={'mob':['motion_eligible_count'],'spatial':['motion_speed_mps','motion_speed_uncertainty_mps',
                                          'motion_displacement_m','motion_displacement_uncertainty_m']}
    certain=[];possible=[]
    for row in _joined_bins(b,'current',('mob','spatial'),'motion',fields,set()):
        s=row['spatial'];count=row['mob']['motion_eligible_count']
        speed=s['motion_speed_mps'];su=s['motion_speed_uncertainty_mps']
        distance=s['motion_displacement_m'];du=s['motion_displacement_uncertainty_m']
        _require(len(speed)==len(su)==len(distance)==len(du)==count>=b.criteria['min_rf_samples_per_bin'],
                 'same-UE movement samples not reconciled to mobility observation')
        _require(all(_q(x)<=_q(b.criteria['mobility_position_uncertainty_max_m']) for x in du) and
                 all(_q(x)<=_q(b.criteria['mobility_speed_uncertainty_max_mps']) for x in su),
                 'movement measurement uncertainty exceeds comparison envelope')
        vmax=_q(b.criteria['mobility_speed_upper_mps']);dmax=_q(b.criteria['mobility_displacement_upper_m'])
        certain.append(_fraction_true([_q(v)+_q(u)<=vmax and _q(d)+_q(w)<=dmax for v,u,d,w in zip(speed,su,distance,du)]))
        possible.append(_fraction_true([max(0,_q(v)-_q(u))<=vmax and max(0,_q(d)-_q(w))<=dmax for v,u,d,w in zip(speed,su,distance,du)]))
    limit=_q(b.criteria['mobility_low_sample_fraction']);criterion=_q(b.criteria['sustained_bin_fraction'])
    lower=_fraction_true([r>=limit for r in certain]);upper=_fraction_true([r>=limit for r in possible])
    _require(lower>=criterion or upper<criterion,'movement uncertainty straddles low-motion criterion')
    return lower>=criterion,{'per_bin_certain_low_motion_fraction':[_metric(r,'fraction') for r in certain],
        'per_bin_possible_low_motion_fraction':[_metric(r,'fraction') for r in possible],
        'certain_low_motion_bin_fraction':_metric(lower,'fraction'),'possible_low_motion_bin_fraction':_metric(upper,'fraction')}


CALCULATORS={**prev.CALCULATORS,'sinr_low':_sinr_low,'rsrp_stable':_rsrp_stable,
    'neighbor_load_correlation':_neighbor_load,'tdd_pattern_mismatch':_tdd_pattern,
    'opposite_direction_overlap':_tdd_overlap,'drx_monitoring_gaps':_drx,'measurement_gaps_align':_measurement_gap,
    'measurement_gap_configured':_gap_configured,'ho_interruption_align':_ho_align,'ho_rate_elevated':_ho_rate,
    'pingpong_elevated':_pingpong,'mobility_low':_mobility_low}
FAMILY={'definition_version':'0.4.0','definition_schema':'calculation-definition-v031',
    'snapshot_schema':'calculation-snapshot-v030','target_map':TARGETS,'required_map':REQUIRED,'metrics':METRICS,
    'fields':FIELDS,'calculators':CALCULATORS}

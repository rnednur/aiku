"""Direction-separated, normalized NR uplink evidence. No native counter mapping.

All comparisons depend on independent source qualification, not raw telemetry
joins. A source context covers the exact affected scope and measurement method;
a lineage identifies an independently reconciled, aligned observation bin.
"""
from statistics import median

from . import calculation as base
from .calculation import _require, _ratio, _metric, _q, _fraction_true
from .calculation_v029 import _paired_context
from .calculation_v031 import _joined_bins

PHASES=('current','baseline')
CALC_PREFIX='synthetic.calculator.ul.'
FIELDS={code:dict(base.FIELDS[code]) for code in ('ctx','rate','demand')}
GROUPS={
    'ue_queue':('demand',), 'resources':('conf','sched'), 'multiue':('demand','sched'),
    'grant':('demand','sched'), 'queue_headroom':('demand','sched'),
    'tx':('power','sched'), 'phr':('power',), 'psd':('power','rf','sched','rate'),
    'receive':('rf',), 'interference':('interf',), 'signal':('interf','power','rf','sched'),
    'first_tx':('harq',), 'retx':('harq','sched'), 'retx_payload':('harq','rate','sched'),
    'sr':('ctrl','demand'), 'sr_grant':('ctrl','demand','sched'),
    'bsr':('ctrl','demand'), 'missed_grant':('ctrl','sched'),
}
# Each field is explicitly allowlisted with unit, type and source-specific semantics.
FIELD_DEFS={
 'demand':{
    'ue_queue_authorized':('flag','bool','Independent authorized UE queue observation or trustworthy equivalent.'),
    'ue_queue_eligible_opportunities':('count','int','Distinct eligible new-data scheduling opportunities independently observed at UE.'),
    'ue_queue_backlogged_opportunities':('count','int','Subset with independently observed new UL bytes available.'),
    'multiue_backlogged_occupied_seconds':('s','num','Actual simultaneous exposure to occupied resources and at least two independently backlogged distinct UEs.'),
    'multiue_eligible_seconds':('s','num','Eligible cell-time under matched population and actual usable resources.'),
    'grant_backlogged_seconds':('s','num','Qualified new-payload backlogged UE-time in the grant comparison.'),
    'queue_headroom_start_bytes':('bytes','int','Aggregate queue bytes at start of identical qualified paired headroom episodes.'),
    'queue_headroom_end_bytes':('bytes','int','Aggregate queue bytes at end of those same episodes; cohort membership conserved.'),
    'queue_headroom_opportunities':('count','int','Distinct paired queue observation opportunities under actual resource headroom.'),
    'sr_new_backlog_events':('count','int','Distinct SR-applicable new-backlog episodes with complete eligible procedure follow-up.'),
    'sr_grant_events':('count','int','Distinct matched SR-applicable new-backlog episodes with complete first-useful grant follow-up.'),
    'bsr_queue_bytes':('bytes','integer_vector','Independent actual new-data queue bytes at matched decision time for each LCG observation.'),
    'bsr_queue_valid':('flag','bool','Independent queue timestamp, LCG and accounted payload/LCG membership resolved; not BSR used as queue proxy.'),
 },
 'conf':{'resource_definition':('token','token','Exact eligible UL PRB-symbol denominator including unavailable symbols and overhead exclusions.')},
 'sched':{
    'resource_definition':('token','token','Same actual eligible UL resource definition.'),
    'allocated_prb_symbols':('prb_symbol','int','Observed total allocated eligible UL PRB-symbols.'),
    'available_prb_symbols':('prb_symbol','int','Actual eligible UL PRB-symbols after unavailable symbols and overhead exclusions.'),
    'multiue_eligible_seconds':('s','num','Independent same multi-UE observation duration.'),
    'multiue_occupied_seconds':('s','num','Subset of eligible cell-time with qualified saturation envelope occupied.'),
    'grant_backlogged_seconds':('s','num','Independently reconciled matched backlogged UE exposure.'),
    'grant_new_payload_capacity_bytes':('bytes','int','Actual usable new-data UL grant payload capacity in the qualified backlogged population, excludes retransmissions/repetition/overhead.'),
    'queue_headroom_opportunities':('count','int','Independent distinct opportunity count for exactly the paired queue episodes.'),
    'queue_headroom_allocated':('prb_symbol','int','Actual allocated eligible resource in those paired headroom episodes.'),
    'queue_headroom_available':('prb_symbol','int','Actual available resource in the same headroom episodes.'),
    'tx_eligible_occasions':('count','int','Distinct affected actual PUSCH occasions in paired power observation.'),
    'psd_small_prbs':('count','int','Actual small allocation PRBs in matched pairs, same numerology and symbol duration.'),
    'psd_large_prbs':('count','int','Actual larger allocation PRBs in matched pairs, same numerology and symbol duration.'),
    'psd_pairs':('count','int','Distinct qualified paired allocation observations, exact same count across inputs.'),
    'signal_prbs':('count','int','Actual PRB count in matched interference/desired-signal comparison.'),
    'retx_allocated':('prb_symbol','int','Independent total allocated PUSCH resource for HARQ comparison.'),
    'retx_payload_allocated':('prb_symbol','int','Independent total allocated PUSCH for joint useful payload/retransmission comparison.'),
    'sr_grant_events':('count','int','Independent reconciled completed matched first-useful-grant episode count.'),
    'sr_grant_delay_ms':('ms','ms_samples','Queue-to-first-useful-new-data-grant delay per observed episode; excludes unrelated grants.'),
    'issued_grants':('count','int','Distinct relevant actual dynamic grants issued with complete paired UE outcome follow-up.'),
    'no_tx_after_failed_grant':('count','int','Verified failed DCI occasions without corresponding UE actual PUSCH transmission after complete follow-up.'),
    'failed_grant_tx':('count','int','Verified failed DCI occasions with corresponding UE transmit observation.'),
    'failed_grant_unresolved':('count','int','Verified failed DCI occasions with unresolved PUSCH outcome; never treated as no transmission.'),
 },
 'power':{
    'tx_dbm':('dBm','rsrp','Actual or authorized reconstructed total PUSCH transmit power per aligned affected occasion.'),
    'tx_ceiling_dbm':('dBm','rsrp','Applicable effective PUSCH maximum per same occasion, includes effective reductions, not nominal class.'),
    'tx_actual_qualified':('flag','bool','Actual or authorized reconstructed calibrated PUSCH TX and applicable effective ceiling; same occasion/scope.'),
    'phr_db':('dB','rsrp','Decoded actual applicable PUSCH PH in dB, not report index or virtual report.'),
    'phr_age_ms':('ms','ms_samples','Age of each report at matched PUSCH occasion after clock alignment.'),
    'phr_tx_dbm':('dBm','rsrp','Independent actual aligned PUSCH TX power.'),
    'phr_ceiling_dbm':('dBm','rsrp','Actual applicable effective configured maximum for same report and PUSCH occasion.'),
    'phr_actual_applicable':('flag','bool','All reports actual, applicable, decoded, correct serving cell/type, and no intervening invalidating allocation/pathloss change.'),
    'psd_small_tx_dbm':('dBm','rsrp','Matched small-allocation actual total TX power samples.'),
    'psd_large_tx_dbm':('dBm','rsrp','Matched large-allocation actual total TX power samples.'),
    'psd_large_ceiling_dbm':('dBm','rsrp','Matched large-allocation actual applicable maximum output power.'),
    'signal_tx_dbm':('dBm','rsrp','Actual matched total UE TX power for desired-signal comparison.'),
 },
 'rf':{
    'rx_sinr_db':('dB','rsrp','Calibrated gNB PUSCH SINR for same actual resource/beam/cohort; never DL RSRP or CQI.'),
    'psd_small_dbm_per_prb':('dBm/PRB','rsrp','Measured desired received power per PRB for paired smaller allocations, calibrated identical method.'),
    'psd_large_dbm_per_prb':('dBm/PRB','rsrp','Measured desired received power per PRB for paired larger allocations.'),
    'signal_desired_dbm':('dBm','rsrp','Calibrated desired PUSCH received power under matched allocation, beam, and TX power.'),
 },
 'interf':{
    'interference_dbm':('dBm','rsrp','Calibrated interference or noise-plus-interference received power; matched exact bandwidth/resources and method.'),
    'signal_interference_dbm':('dBm','rsrp','Independent same-exposure interference measurement paired with desired signal and TX power.'),
 },
 'rate':{
    'psd_pairs':('count','int','Independent distinct paired allocation observation count.'),
    'psd_small_bytes':('bytes','int','Distinct delivered useful UL payload across paired smaller allocations.'),
    'psd_large_bytes':('bytes','int','Distinct delivered useful UL payload across paired larger allocations.'),
    'psd_small_seconds':('s','num','Eligible observed active time of matched smaller allocations.'),
    'psd_large_seconds':('s','num','Eligible observed active time of matched larger allocations.'),
    'retx_payload_bytes':('bytes','int','Distinct successfully delivered new UL useful payload in joint qualified allocated resource population.'),
 },
 'harq':{
    'first_attempts':('count','int','Distinct first PUSCH attempts with outcome classification.'),
    'first_crc_ok':('count','int','Distinct successfully decoded first transmissions.'),
    'first_crc_fail':('count','int','Distinct observed transmitted but unsuccessfully decoded first transmissions.'),
    'first_dtx':('count','int','Separately resolved DTX/no-transmission first occasions; excluded from decoding failure denominator.'),
    'first_unresolved':('count','int','Unresolved/ambiguous outcomes, never treated as decoding failure.'),
    'retx_new':('prb_symbol','int','Unique allocated new-data first-attempt PUSCH resources.'),
    'retx_repeat':('prb_symbol','int','Unique actual HARQ retransmission resources, excluding configured repetitions.'),
    'retx_configured_repetition':('prb_symbol','int','Separate configured repetition resource population.'),
    'retx_other':('prb_symbol','int','Other resolved allocated resource; partitions mutually exclusive.'),
    'retx_unresolved':('prb_symbol','int','Unresolved resources after duplicate and overlap resolution.'),
    'retx_payload_new':('prb_symbol','int','Joint comparison new-data allocated resource.'),
    'retx_payload_repeat':('prb_symbol','int','Joint comparison actual HARQ retransmission resource.'),
    'retx_payload_repetition':('prb_symbol','int','Joint comparison configured repetition resource.'),
    'retx_payload_other':('prb_symbol','int','Joint comparison other resolved allocated resource.'),
    'retx_payload_unresolved':('prb_symbol','int','Joint comparison unresolved allocated resource.'),
 },
 'ctrl':{
    'sr_events':('count','int','Distinct SR-applicable new-backlog episodes, complete qualified follow-up.'),
    'sr_pending_ms':('ms','ms_samples','Time from applicable SR pending onset to resolved SR procedure completion on paired episodes.'),
    'sr_grant_pending_ms':('ms','ms_samples','SR pending duration on same queue-to-useful-grant episodes; included in measured queue delay.'),
    'sr_grant_events':('count','int','Reconciled completed SR/grant episode count.'),
    'bsr_age_ms':('ms','ms_samples','Actual decoded BSR age at matched grant/queue decision per LCG observation.'),
    'bsr_lcg_applicable':('flag','bool','Reported LCG identity and mapping applicable to independent scoped queue; false means known incompatible context.'),
    'bsr_lower_bytes':('bytes','integer_vector','Decoded inclusive lower bound of applicable finite BSR quantization range per matched observation.'),
    'bsr_upper_bytes':('bytes','integer_vector','Decoded inclusive finite upper bound; open-ended range must be unqualified.'),
    'bsr_bounds_valid':('flag','bool','Applicable BSR format/table and finite bounds decoded, timing uncertainty accounted in bounds.'),
    'bsr_observed_queue_delta_bytes':('bytes','integer_vector','Qualified conservative additional absolute byte uncertainty for each timing-aligned queue comparison.'),
    'decoded_grants':('count','int','Distinct relevant issued grants confirmed received/decoded by UE.'),
    'failed_grants':('count','int','Distinct relevant issued grants verified not received/decoded by UE, not inferred from absent PUSCH.'),
    'unresolved_grants':('count','int','Unresolved paired UE grant outcomes.'),
 },
}
for code,fields in FIELD_DEFS.items():
    FIELDS.setdefault(code,{}).update({key:spec[:2] for key,spec in fields.items()})
for group,codes in GROUPS.items():
    for code in codes:
        FIELDS[code].update({group+'_context':('token','token'),group+'_lineage':('token','token'),
                            group+'_complete':('flag','bool')})

BY_UNIT={
 'power-limited':('throughput_drop','tx_near_ceiling','allocation_psd_tradeoff','phr_limited','demand_present'),
 'ul-prb-congestion':('throughput_drop','prb_saturation','multiue_backlog','demand_present'),
 'grant-underallocation':('throughput_drop','new_grant_shortfall','queue_growth_with_headroom','actual_ue_backlog','prb_headroom'),
 'interference':('throughput_drop','interference_rise','desired_signal_stable','rx_quality_low','demand_present'),
 'harq-retransmission':('throughput_drop','harq_retx_share_high','new_payload_share_low','first_tx_bler_high','demand_present'),
 'sr-delay':('throughput_drop','sr_pending_long','sr_grant_latency','actual_ue_backlog'),
 'bsr-stale':('throughput_drop','bsr_context_stale','bsr_queue_mismatch','actual_ue_backlog'),
 'missed-ul-grant':('throughput_drop','dci_reception_missing','grant_no_tx','actual_ue_backlog'),
}
TARGETS={('nr.ul.'+slug,'symptom' if i==0 else 'e'+str(i)):op
         for slug,ops in BY_UNIT.items() for i,op in enumerate(ops)}
GROUP_OPERATION={
 'tx_near_ceiling':'tx','allocation_psd_tradeoff':'psd','phr_limited':'phr',
 'prb_saturation':'resources','prb_headroom':'resources','multiue_backlog':'multiue',
 'new_grant_shortfall':'grant','queue_growth_with_headroom':'queue_headroom','actual_ue_backlog':'ue_queue',
 'interference_rise':'interference','desired_signal_stable':'signal','rx_quality_low':'receive',
 'harq_retx_share_high':'retx','new_payload_share_low':'retx_payload','first_tx_bler_high':'first_tx',
 'sr_pending_long':'sr','sr_grant_latency':'sr_grant','bsr_context_stale':'bsr','bsr_queue_mismatch':'bsr',
 'dci_reception_missing':'missed_grant','grant_no_tx':'missed_grant',
}
REQUIRED={'throughput_drop':{'ctx','rate'},'demand_present':{'ctx','demand'},
          **{op:{'ctx',*GROUPS[group]} for op,group in GROUP_OPERATION.items()}}
METRICS={op:'ul_'+op for op in REQUIRED}
METRICS['throughput_drop']='ul_throughput_below_baseline'

def _group(b,group,fields,phases=PHASES):
    b.context(*phases,baseline_normal='baseline' in phases)
    codes=GROUPS[group]
    _paired_context(b,*[(code,group+'_context') for code in codes],phases=phases)
    seen=set()
    return [[r for r in _joined_bins(b,p,codes,group,fields,seen)] for p in phases]

def _median(values):
    return median([_q(v) for v in values])

def _support(b,values):
    _require(len(values)>=b.criteria['min_events_per_bin'],'insufficient qualified occasion samples')

def _vectors(b,*values):
    _support(b,values[0])
    _require(all(len(v)==len(values[0]) for v in values),'paired observation vectors do not reconcile')

def _sustained(b,flags,details):
    f=_fraction_true(flags)
    return f>=_q(b.criteria['sustained_bin_fraction']),{**details,'qualified_bin_fraction':_metric(f,'fraction')}

def _change(b,current,reference,key,unit,*,decrease=False,relative=False,delta_unit=None):
    delta=(reference-current) if decrease else (current-reference)
    if relative:delta=_ratio(delta,reference,'positive reference')
    threshold=_q(b.criteria[key])
    return delta>=threshold,{'current':_metric(current,unit),'baseline':_metric(reference,unit),
                             'change':_metric(delta,'fraction' if relative else (delta_unit or unit)),
                             'criterion':_metric(threshold,'fraction' if relative else (delta_unit or unit))}

def _paired_medians(b,group,code,field):
    phases=_group(b,group,{code:[field]})
    result=[]
    for rows in phases:
        values=[]
        for row in rows:
            samples=row[code][field];_support(b,samples);values.extend(samples)
        result.append(_median(values))
    return result

def _tx_near(b):
    rows,=_group(b,'tx',{'power':['tx_dbm','tx_ceiling_dbm','tx_actual_qualified'],
                         'sched':['tx_eligible_occasions']},('current',))
    shares=[]
    for row in rows:
        p,s=row['power'],row['sched']; tx=p['tx_dbm'];maximum=p['tx_ceiling_dbm']
        _vectors(b,tx,maximum)
        _require(p['tx_actual_qualified'] and len(tx)==s['tx_eligible_occasions'],'actual effective power scope or occasion count unresolved')
        gaps=[_q(m)-_q(t) for t,m in zip(tx,maximum)]
        _require(all(g>=-_q(b.criteria['power_tolerance_db']) for g in gaps),'TX exceeds effective ceiling beyond measurement tolerance')
        shares.append(_fraction_true([g<=_q(b.criteria['near_ceiling_db']) for g in gaps]))
    return _sustained(b,[v>=_q(b.criteria['limited_occasion_fraction']) for v in shares],
                      {'near_ceiling_share':[_metric(v,'fraction') for v in shares]})

def _phr(b):
    rows,=_group(b,'phr',{'power':['phr_db','phr_age_ms','phr_tx_dbm','phr_ceiling_dbm','phr_actual_applicable']},('current',))
    shares=[]
    for row in rows:
        p=row['power'];ph,age,tx,cap=(p[k] for k in ('phr_db','phr_age_ms','phr_tx_dbm','phr_ceiling_dbm'))
        _vectors(b,ph,age,tx,cap)
        _require(p['phr_actual_applicable'] and all(a<=b.criteria['phr_max_age_ms'] for a in age),'virtual, stale or inapplicable PHR')
        margins=[_q(c)-_q(t) for t,c in zip(tx,cap)]
        _require(all(m>=-_q(b.criteria['power_tolerance_db']) for m in margins),'inconsistent effective power evidence')
        # PH need not numerically equal actual residual power; require independently
        # measured near-ceiling state on the same occasions, not a reconstructed equality.
        shares.append(_fraction_true([_q(h)<=_q(b.criteria['phr_low_db']) and m<=_q(b.criteria['near_ceiling_db'])
                                      for h,m in zip(ph,margins)]))
        _require(all((_q(h)<=_q(b.criteria['phr_low_db']))==(m<=_q(b.criteria['near_ceiling_db']))
                     for h,m in zip(ph,margins)),'PHR and actual effective constraint indicators disagree')
    return _sustained(b,[v>=_q(b.criteria['limited_occasion_fraction']) for v in shares],
                      {'actual_low_phr_and_ceiling_share':[_metric(v,'fraction') for v in shares]})

def _psd(b):
    fields={'power':['psd_small_tx_dbm','psd_large_tx_dbm','psd_large_ceiling_dbm'],
            'rf':['psd_small_dbm_per_prb','psd_large_dbm_per_prb'],
            'sched':['psd_small_prbs','psd_large_prbs','psd_pairs'],
            'rate':['psd_pairs','psd_small_bytes','psd_large_bytes','psd_small_seconds','psd_large_seconds']}
    rows,=_group(b,'psd',fields,('current',));flags=[];details=[]
    for row in rows:
        p,f,s,r=(row[k] for k in ('power','rf','sched','rate'))
        tx,lg,cap,a,c=(p['psd_small_tx_dbm'],p['psd_large_tx_dbm'],p['psd_large_ceiling_dbm'],
                       f['psd_small_dbm_per_prb'],f['psd_large_dbm_per_prb'])
        _vectors(b,tx,lg,cap,a,c)
        _require(len(tx)==s['psd_pairs']==r['psd_pairs'] and s['psd_small_prbs']>0 and s['psd_large_prbs']>s['psd_small_prbs'],
                 'distinct qualified larger/smaller allocation pairs do not reconcile')
        gaps=[_q(m)-_q(t) for m,t in zip(cap,lg)]
        _require(all(g>=-_q(b.criteria['power_tolerance_db']) for g in gaps),'large allocation TX exceeds effective ceiling')
        constrained=_fraction_true([g<=_q(b.criteria['near_ceiling_db']) and abs(_q(t)-_q(l))<=_q(b.criteria['tx_stability_db'])
                                    for g,t,l in zip(gaps,tx,lg)])
        drop=_median([_q(x)-_q(y) for x,y in zip(a,c)])
        small=_ratio(r['psd_small_bytes']*8,r['psd_small_seconds'],'small allocation active time')
        large=_ratio(r['psd_large_bytes']*8,r['psd_large_seconds'],'large allocation active time')
        rate_drop=_ratio(small-large,small,'positive smaller-allocation goodput')
        flags.append(constrained>=_q(b.criteria['limited_occasion_fraction']) and
                     (drop>=_q(b.criteria['psd_drop_db']) or rate_drop>=_q(b.criteria['throughput_drop_fraction'])))
        details.append({'constrained_stable_tx_share':_metric(constrained,'fraction'),
                        'paired_psd_drop':_metric(drop,'dB'),'relative_goodput_drop':_metric(rate_drop,'fraction')})
    return _sustained(b,flags,{'paired_allocation_comparisons':details})

def _resources(b,headroom=False):
    rows,=_group(b,'resources',{'conf':['resource_definition'],'sched':['resource_definition','allocated_prb_symbols','available_prb_symbols']},('current',))
    b.matched('conf',['resource_definition'],('current',))
    b.matched('sched',['resource_definition'],('current',))
    values=[]
    for row in rows:
        s=row['sched'];_require(s['resource_definition']==row['conf']['resource_definition'],'incompatible configured and actual UL resource definition')
        values.append(_ratio(s['allocated_prb_symbols'],s['available_prb_symbols'],'eligible UL PRB-symbols',bounded=True))
    flags=[1-v>=_q(b.criteria['prb_headroom_floor']) if headroom else v>=_q(b.criteria['prb_utilization_floor']) for v in values]
    return _sustained(b,flags,{'utilization_per_bin':[_metric(v,'fraction') for v in values]})

def _multiue(b):
    rows,=_group(b,'multiue',{'demand':['multiue_backlogged_occupied_seconds','multiue_eligible_seconds'],
                              'sched':['multiue_occupied_seconds','multiue_eligible_seconds']},('current',))
    values=[]
    for row in rows:
        d,s=row['demand'],row['sched'];den=d['multiue_eligible_seconds']
        _require(den==s['multiue_eligible_seconds'] and d['multiue_backlogged_occupied_seconds']<=s['multiue_occupied_seconds']<=den,
                 'simultaneous multi-UE occupied resource exposure inconsistent')
        values.append(_ratio(d['multiue_backlogged_occupied_seconds'],den,'qualified cell exposure',bounded=True))
    return _sustained(b,[v>=_q(b.criteria['joint_exposure_floor']) for v in values],{'joint_exposure':[_metric(v,'fraction') for v in values]})

def _actual_backlog(b):
    rows,=_group(b,'ue_queue',{'demand':['ue_queue_authorized','ue_queue_eligible_opportunities','ue_queue_backlogged_opportunities']},('current',))
    values=[]
    for row in rows:
        d=row['demand'];_require(d['ue_queue_authorized'] and d['ue_queue_eligible_opportunities']>=b.criteria['min_events_per_bin'],
                                 'independent UE queue evidence unavailable')
        values.append(_ratio(d['ue_queue_backlogged_opportunities'],d['ue_queue_eligible_opportunities'],'eligible UL grant opportunities',bounded=True))
    return _sustained(b,[v>=_q(b.criteria['backlog_time_fraction_floor']) for v in values],
                      {'backlogged_opportunity_share':[_metric(v,'fraction') for v in values]})

def _grant_shortfall(b):
    fields={'demand':['grant_backlogged_seconds','backlogged_bearer_seconds','eligible_bearer_seconds'],
            'sched':['grant_backlogged_seconds','grant_new_payload_capacity_bytes']}
    rates=[]
    for rows in _group(b,'grant',fields):
        total=exposure=0
        for row in rows:
            d,s=row['demand'],row['sched'];sec=d['grant_backlogged_seconds']
            _require(0<sec==s['grant_backlogged_seconds']==d['backlogged_bearer_seconds']<=d['eligible_bearer_seconds'] and
                     _ratio(sec,d['eligible_bearer_seconds'],'eligible backlog',bounded=True)>=_q(b.criteria['backlog_time_fraction_floor']),
                     'independent sustained backlog/exposure does not reconcile')
            total+=s['grant_new_payload_capacity_bytes'];exposure+=sec
        rates.append(_ratio(total*8,exposure,'backlogged UE seconds'))
    return _change(b,*rates,'grant_rate_drop','bit/s',decrease=True,relative=True)

def _queue_headroom(b):
    fields={'demand':['queue_headroom_start_bytes','queue_headroom_end_bytes','queue_headroom_opportunities'],
            'sched':['queue_headroom_opportunities','queue_headroom_allocated','queue_headroom_available']}
    rows,=_group(b,'queue_headroom',fields,('current',));flags=[];growth=[]
    for row in rows:
        d,s=row['demand'],row['sched']
        _require(d['queue_headroom_opportunities']==s['queue_headroom_opportunities']>=b.criteria['min_events_per_bin'],
                 'paired UE queue/resource opportunity counts do not reconcile')
        headroom=1-_ratio(s['queue_headroom_allocated'],s['queue_headroom_available'],'eligible paired headroom resources',bounded=True)
        delta=d['queue_headroom_end_bytes']-d['queue_headroom_start_bytes']
        growth.append({'queue_growth':_metric(delta,'bytes'),'actual_headroom':_metric(headroom,'fraction')})
        flags.append(headroom>=_q(b.criteria['prb_headroom_floor']) and delta>=b.criteria['queue_growth_bytes'])
    return _sustained(b,flags,{'joint_queue_resource_exposure':growth})

def _interference(b):
    return _change(b,*_paired_medians(b,'interference','interf','interference_dbm'),'interference_rise_db','dBm',delta_unit='dB')

def _rx_low(b):
    return _change(b,*_paired_medians(b,'receive','rf','rx_sinr_db'),'rx_quality_drop_db','dB',decrease=True)

def _signal_stable(b):
    fields={'interf':['signal_interference_dbm'],'power':['signal_tx_dbm'],'rf':['signal_desired_dbm'],'sched':['signal_prbs']}
    phases=_group(b,'signal',fields);flags=[];details=[]
    for cur,ref in zip(*phases):
        results=[]
        for row in (cur,ref):
            p,f,i,s=(row[k] for k in ('power','rf','interf','sched'))
            x,y,z=p['signal_tx_dbm'],f['signal_desired_dbm'],i['signal_interference_dbm']
            _vectors(b,x,y,z);_require(s['signal_prbs']>0,'allocation unavailable')
            results.append((_median(x),_median(y),_median(z),s['signal_prbs']))
        (tx,rx,noise,n),(tx0,rx0,noise0,n0)=results
        _require(n==n0 and abs(tx-tx0)<=_q(b.criteria['tx_stability_db']),'actual transmit power or resource context not matched')
        change=noise-noise0;delta=abs(rx-rx0)
        flags.append(change>=_q(b.criteria['interference_rise_db']) and delta<=_q(b.criteria['signal_stability_db']))
        details.append({'interference_rise':_metric(change,'dB'),'desired_signal_abs_change':_metric(delta,'dB'),
                        'tx_abs_change':_metric(abs(tx-tx0),'dB')})
    return _sustained(b,flags,{'matched_interference_signal_bins':details})

def _first_bler(b):
    fields={'harq':['first_attempts','first_crc_ok','first_crc_fail','first_dtx','first_unresolved']}
    rates=[];dtx=[]
    for rows in _group(b,'first_tx',fields):
        fail=decoded=excluded=0
        for row in rows:
            h=row['harq'];n=h['first_crc_ok']+h['first_crc_fail']
            _require(h['first_unresolved']==0 and h['first_attempts']==n+h['first_dtx'] and n>=b.criteria['min_events_per_bin'],
                     'incomplete distinct first-transmission outcomes or insufficient actual decoding observations')
            fail+=h['first_crc_fail'];decoded+=n;excluded+=h['first_dtx']
        rates.append(_ratio(fail,decoded,'actual transmitted first-attempt population',bounded=True));dtx.append(int(excluded))
    supported,details=_change(b,*rates,'bler_increase','fraction')
    return supported,{**details,'separately_excluded_dtx_counts':dtx}

def _retx_row(b,h,total,prefix,parts):
    a,r,c,o,u=(h[prefix+x] for x in parts)
    _require(total>0 and u==0 and a+r+c+o==total,'allocated PUSCH partition incomplete, duplicated or unresolved')
    return _ratio(r,total,'all allocated PUSCH resources',bounded=True)

def _retx_share(b):
    parts=('new','repeat','configured_repetition','other','unresolved')
    fields={'harq':['retx_'+x for x in parts],'sched':['retx_allocated']}
    rates=[]
    for rows in _group(b,'retx',fields):
        retx=total=0
        for row in rows:
            h=row['harq'];n=row['sched']['retx_allocated'];_retx_row(b,h,n,'retx_',parts)
            retx+=h['retx_repeat'];total+=n
        rates.append(_ratio(retx,total,'allocated PUSCH resource',bounded=True))
    return _change(b,*rates,'retx_share_increase','fraction')

def _retx_payload(b):
    parts=('new','repeat','repetition','other','unresolved')
    fields={'harq':['retx_payload_'+x for x in parts],'sched':['retx_payload_allocated'],'rate':['retx_payload_bytes']}
    phases=_group(b,'retx_payload',fields);flags=[];details=[]
    for cur,ref in zip(*phases):
        values=[]
        for row in (cur,ref):
            h,s,r=row['harq'],row['sched'],row['rate'];n=s['retx_payload_allocated']
            share=_retx_row(b,h,n,'retx_payload_',parts)
            values.append((share,_ratio(r['retx_payload_bytes'],n,'total allocated PUSCH')))
        (share,rate),(refshare,refrate)=values
        delta=share-refshare;drop=_ratio(refrate-rate,refrate,'positive baseline useful payload/resource')
        flags.append(delta>=_q(b.criteria['retx_share_increase']) and drop>=_q(b.criteria['payload_efficiency_drop']))
        details.append({'retx_share_increase':_metric(delta,'fraction'),'useful_payload_per_resource_drop':_metric(drop,'fraction')})
    return _sustained(b,flags,{'matched_retx_payload_bins':details})

def _sr_pending(b):
    fields={'ctrl':['sr_events','sr_pending_ms'],'demand':['sr_new_backlog_events']}
    medians=[]
    for rows in _group(b,'sr',fields):
        values=[]
        for row in rows:
            c=row['ctrl'];x=c['sr_pending_ms'];_support(b,x)
            _require(len(x)==c['sr_events']==row['demand']['sr_new_backlog_events'],'SR and independently confirmed new-backlog episode support differ')
            values.extend(x)
        medians.append(_median(values))
    return _change(b,*medians,'sr_pending_increase_ms','ms')

def _sr_grant(b):
    fields={'ctrl':['sr_grant_pending_ms','sr_grant_events'],'demand':['sr_grant_events'],'sched':['sr_grant_delay_ms','sr_grant_events']}
    phases=_group(b,'sr_grant',fields);flags=[];details=[]
    for cur,ref in zip(*phases):
        vals=[]
        for row in (cur,ref):
            c,d,s=row['ctrl'],row['demand'],row['sched'];x,y=c['sr_grant_pending_ms'],s['sr_grant_delay_ms']
            _vectors(b,x,y)
            _require(len(x)==c['sr_grant_events']==d['sr_grant_events']==s['sr_grant_events'] and all(a<=z for a,z in zip(x,y)),
                     'SR and queue-to-grant paired episodes do not reconcile')
            vals.append((_median(x),_median(y),_median([_q(z)-_q(a) for a,z in zip(x,y)])))
        (a,g,o),(a0,g0,o0)=vals;delta=g-g0;sr=a-a0
        flags.append(delta>=_q(b.criteria['sr_grant_increase_ms']) and sr>=_q(b.criteria['sr_pending_increase_ms']) and
                     abs(o-o0)<=_q(b.criteria['sr_residual_stability_ms']))
        details.append({'sr_pending_increase':_metric(sr,'ms'),'queue_to_grant_increase':_metric(delta,'ms'),
                        'non_sr_residual_change':_metric(o-o0,'ms')})
    return _sustained(b,flags,{'paired_sr_grant_bins':details})

def _bsr_stale(b):
    fields={'ctrl':['bsr_age_ms','bsr_lcg_applicable'],'demand':['bsr_queue_bytes','bsr_queue_valid']}
    rows,=_group(b,'bsr',fields,('current',));shares=[]
    for row in rows:
        c,d=row['ctrl'],row['demand'];_vectors(b,c['bsr_age_ms'],d['bsr_queue_bytes'])
        _require(d['bsr_queue_valid'],'independent UE queue LCG or timing unresolved')
        shares.append(_fraction_true([not c['bsr_lcg_applicable'] or a>b.criteria['bsr_max_age_ms'] for a in c['bsr_age_ms']]))
    return _sustained(b,[v>=_q(b.criteria['joint_exposure_floor']) for v in shares],{'stale_or_inapplicable_share':[_metric(v,'fraction') for v in shares]})

def _bsr_mismatch(b):
    fields={'ctrl':['bsr_lower_bytes','bsr_upper_bytes','bsr_observed_queue_delta_bytes','bsr_bounds_valid','bsr_lcg_applicable'],
            'demand':['bsr_queue_bytes','bsr_queue_valid']}
    rows,=_group(b,'bsr',fields,('current',));shares=[]
    for row in rows:
        c,d=row['ctrl'],row['demand'];lo,hi,t,q=(c['bsr_lower_bytes'],c['bsr_upper_bytes'],c['bsr_observed_queue_delta_bytes'],d['bsr_queue_bytes'])
        _vectors(b,lo,hi,t,q)
        _require(c['bsr_bounds_valid'] and c['bsr_lcg_applicable'] and d['bsr_queue_valid'] and all(a<=z for a,z in zip(lo,hi)),
                 'BSR finite quantization, LCG membership or independent queue timing unresolved')
        residual=[max(0,a-v-u,v-z-u) for a,z,u,v in zip(lo,hi,t,q)]
        shares.append(_fraction_true([x>=b.criteria['bsr_mismatch_bytes'] for x in residual]))
    return _sustained(b,[v>=_q(b.criteria['joint_exposure_floor']) for v in shares],{'outside_quantization_and_timing_share':[_metric(v,'fraction') for v in shares]})

def _missed_grant(b,no_tx=False):
    fields={'ctrl':['decoded_grants','failed_grants','unresolved_grants'],'sched':['issued_grants']}
    if no_tx:fields['sched']+=['no_tx_after_failed_grant','failed_grant_tx','failed_grant_unresolved']
    rows,=_group(b,'missed_grant',fields,('current',));values=[]
    for row in rows:
        c,s=row['ctrl'],row['sched'];issued=s['issued_grants'];failed=c['failed_grants']
        _require(issued>=b.criteria['min_events_per_bin'] and c['unresolved_grants']==0 and issued==c['decoded_grants']+failed,
                 'paired dynamic grant DCI outcomes incomplete or inconsistent')
        if no_tx:
            _require(s['failed_grant_unresolved']==0 and failed==s['no_tx_after_failed_grant']+s['failed_grant_tx'],
                     'failed grant PUSCH outcome incomplete or inconsistent')
            # Use all issued grants, not a zero failed-grant denominator.
            values.append(_ratio(s['no_tx_after_failed_grant'],issued,'issued grants',bounded=True))
        else:values.append(_ratio(failed,issued,'issued grants',bounded=True))
    return _sustained(b,[v>=_q(b.criteria['failed_grant_share_floor']) for v in values],
                      {'verified_failed_grant_share':[_metric(v,'fraction') for v in values]})

CALCULATORS={
 'throughput_drop':base._throughput,'demand_present':base._demand,'tx_near_ceiling':_tx_near,'allocation_psd_tradeoff':_psd,
 'phr_limited':_phr,'prb_saturation':_resources,'prb_headroom':lambda b:_resources(b,True),'multiue_backlog':_multiue,
 'actual_ue_backlog':_actual_backlog,'new_grant_shortfall':_grant_shortfall,'queue_growth_with_headroom':_queue_headroom,
 'interference_rise':_interference,'rx_quality_low':_rx_low,'desired_signal_stable':_signal_stable,
 'first_tx_bler_high':_first_bler,'harq_retx_share_high':_retx_share,'new_payload_share_low':_retx_payload,
 'sr_pending_long':_sr_pending,'sr_grant_latency':_sr_grant,'bsr_context_stale':_bsr_stale,'bsr_queue_mismatch':_bsr_mismatch,
 'dci_reception_missing':_missed_grant,'grant_no_tx':lambda b:_missed_grant(b,True),
}
FAMILY=dict(definition_version='0.6.0',definition_schema='calculation-definition-v033',
            snapshot_schema='calculation-snapshot-v033',target_map=TARGETS,required_map=REQUIRED,metrics=METRICS,
            fields=FIELDS,calculators=CALCULATORS,calculator_prefix=CALC_PREFIX,direction='UL')

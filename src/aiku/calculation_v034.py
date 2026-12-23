"""Advanced UL radio evidence over independently qualified synthetic input bins."""
from fractions import Fraction

from . import calculation_v033 as prev
from .calculation import _require,_ratio,_q,_metric,_fraction_true
from .calculation_v029 import _paired_context
from .calculation_v031 import _joined_bins,_correlation_stats

PHASES=prev.PHASES
CALC_PREFIX=prev.CALC_PREFIX
FIELDS={k:dict(v) for k,v in prev.FIELDS.items()}
GROUPS={
 'linkbudget':('power','rf','spatial'),
 'spatial_loss':('interf','power','rf','sched','spatial'),
 'power_residual':('conf','power','sched'),
 'power_alignment':('interf','power','rf','sched'),
 'max_reduction':('power',),
 'backoff':('cap','conf','power'),
 'concurrent':('power','sched'),
 'leg':('paths','power','rate'),
 'mcs_high':('conf','rf','sched'),
 'format_loss':('harq','sched'),
 'mcs_low':('cap','conf','sched'),
 'payload_resource':('harq','rate','sched'),
 'slots':('conf','sched'),
 'time_scarcity':('demand','rate','rf','sched'),
 'crosslink':('interf','sched','sync','topo'),
 'overlap_pattern':('interf','sched'),
 'stale_phr':('power','sched'),
 'phr_pair':('power',),
}
# Exact typed input field, unit and normalization meaning. Tokens are not proof
# of the upstream joins; all populations must be qualified before aggregation.
DEFS={
 'power':{
 'linkbudget_tx_dbm':('dBm','rsrp','Calibrated per-occasion transmitted power corrected to agreed link-budget reference plane.'),
 'spatial_tx_dbm':('dBm','rsrp','Actual calibrated transmit power in independently matched location/beam/resource pairs.'),
 'residual_actual_dbm':('dBm','rsrp','Actual or authorized reconstructed PUSCH power for the qualified occasion.'),
 'residual_ceiling_dbm':('dBm','rsrp','Independently resolved effective per-occasion maximum power.'),
 'alignment_actual_dbm':('dBm','rsrp','Actual PUSCH total power at the same occasion as measured receive SINR.'),
 'alignment_expected_dbm':('dBm','rsrp','Independent approved effective power expectation for actual allocation/pathloss, not derived from receive SINR.'),
 'max_nominal_dbm':('dBm','rsrp','Qualified nominal comparison maximum at matching reference plane, not assumed from device class.'),
 'max_effective_dbm':('dBm','rsrp','Actual authorized effective PUSCH maximum for same occasion.'),
 'max_authorized':('flag','bool','Independent actual effective power observation/normalization authorized and qualified.'),
 'backoff_nominal_dbm':('dBm','rsrp','Actual applicable nominal comparison maximum, paired with effective ceiling.'),
 'backoff_effective_dbm':('dBm','rsrp','Actual applicable effective ceiling for same transmission occasion.'),
 'backoff_other_limits_excluded':('flag','bool','Independent evidence differentiates documented reduction regime from thermal, concurrent-transmission and other limits.'),
 'concurrent_eligible':('count','int','Actual distinct eligible affected UE UL transmission occasions.'),
 'concurrent_overlap':('count','int','Distinct occasions with independently observed actual simultaneous relevant UE transmissions.'),
 'leg_overlap_tx_dbm':('dBm','rsrp','Actual effective affected leg TX during overlapping actual transmissions.'),
 'leg_nonoverlap_tx_dbm':('dBm','rsrp','Actual same leg TX during independently matched disjoint non-overlap reference occasions.'),
 'leg_overlap_actual':('flag','bool','Actual overlap/nonoverlap classification, same leg and matched radio/allocation/demand context independently qualified.'),
 'stale_phr_report_age_ms':('ms','ms_samples','Age of actual report used for diagnosis at affected occasion.'),
 'stale_phr_context_applicable':('flag','bool','Known applicability of report type/cell/allocation context to affected observation.'),
 'phr_pair_old_db':('dB','rsrp','Old actual decoded PHR used in diagnosis.'),
 'phr_pair_new_db':('dB','rsrp','Independent fresh actual comparable PUSCH PH report at current occasion.'),
 'phr_pair_old_age_ms':('ms','ms_samples','Age of old report at affected occasion.'),
 'phr_pair_new_age_ms':('ms','ms_samples','Age of fresh actual report at corresponding affected occasion.'),
 'phr_pair_valid':('flag','bool','Same comparable actual PH type/serving cell and units, fresh report applicable and independently qualified; old report known superseded.'),
 },
 'rf':{
 'linkbudget_rx_dbm':('dBm','rsrp','Calibrated desired received power corrected to same link-budget reference convention as TX.'),
 'spatial_rx_dbm':('dBm','rsrp','Calibrated desired receive power for matched location/beam/resource bin.'),
 'alignment_sinr_db':('dB','rsrp','Actual gNB PUSCH SINR in matched residual comparison.'),
 'alignment_expected_sinr_db':('dB','rsrp','Independent matched expected receive quality, not computed from actual residual.'),
 'mcs_high_quality_matched':('flag','bool','Observed receive quality independently matched to approved format envelope and exact allocation/overhead/layer context.'),
 'scarcity_sinr_db':('dB','rsrp','Actual matched receive SINR in slot scarcity comparison.'),
 },
 'spatial':{
 'linkbudget_matched':('flag','bool','Independent calibrated link-budget reference planes and matched location/beam/UE scope.'),
 'spatial_loss_matched':('flag','bool','Same ordered affected location/beam strata with qualified repeat observation in each phase.'),
 },
 'interf':{
 'spatial_loss_interference_dbm':('dBm','rsrp','Calibrated paired same-scope interference level in location comparison.'),
 'alignment_interference_dbm':('dBm','rsrp','Actual interference on residual observation occasions.'),
 'alignment_expected_interference_dbm':('dBm','rsrp','Independently matched reference interference for the residual observation occasions.'),
 'crosslink_victim_ul':('count','int','Distinct calibrated observed victim UL time-frequency resource units in eligible overlap comparison.'),
 'crosslink_overlap':('count','int','Subset independently verified to overlap actual plausible aggressor DL transmission in time AND frequency.'),
 'pattern_overlap_dbm':('dBm','rsrp','Calibrated receiver interference samples during verified time-frequency overlapping aggressor DL.'),
 'pattern_nonoverlap_dbm':('dBm','rsrp','Independent matched same resource/beam receiver interference samples during disjoint non-overlap.'),
 },
 'conf':{
 'residual_expected_dbm':('dBm','rsrp','Approved effective expected power, normalized from applicable documented power-control regime including effective ceiling and actual pathloss/allocation.'),
 'residual_expectation_approved':('flag','bool','Approved expectation matches actual pathloss, allocation, power-control state and ceiling; not inferred from actual measurement.'),
 'backoff_min_db':('dB','rsrp','Applicable documented lower reduction bound by qualified occasion.'),
 'backoff_max_db':('dB','rsrp','Applicable documented upper reduction bound by qualified occasion.'),
 'backoff_regime_applicable':('flag','bool','Exact documented reduction regime applicable for current configured transmit profile; known inactive is false.'),
 'mcs_high_table':('token','token','Actual applicable UL MCS table identity and decoding semantics.'),
 'mcs_high_max_index':('index','integer_vector','Independent approved upper index per matched eligible occasion in exact applicable table.'),
 'mcs_high_max_efficiency':('bit/prb_symbol','bounded_numeric_vector','Approved upper TBS per eligible allocation resource for matched radio/layer/overhead context.'),
 'mcs_low_table':('token','token','Actual applicable UL MCS table identity and decoding semantics.'),
 'mcs_low_min_index':('index','integer_vector','Independent approved lower useful index per matched supported occasion.'),
 'mcs_low_min_efficiency':('bit/prb_symbol','bounded_numeric_vector','Approved lower TBS per eligible allocation resource for comparable supported context.'),
 'slot_expected_symbols':('symbol','int','Approved expected actual usable UL symbols for this candidate interval and active config, includes overhead/unavailability.'),
 'slot_candidate_symbols':('symbol','int','Exact independently qualified candidate symbol denominator for same interval.'),
 },
 'cap':{
 'backoff_supported_profile':('flag','bool','Independent device capability and documented reduction regime matched to actual transmit profile.'),
 'mcs_low_supported':('flag','bool','Actual UE supports comparator format/layers/resources in same effective configuration; not nominal category alone.'),
 },
 'sched':{
 'spatial_loss_prbs':('count','int','Actual matched PUSCH PRBs for independently paired spatial comparison.'),
 'residual_occasions':('count','int','Distinct actual affected occasions with matched pathloss/allocation and effective configuration.'),
 'alignment_occasions':('count','int','Independent distinct affected occasions with matched resource allocation and pathloss.'),
 'concurrent_eligible':('count','int','Independent distinct eligible actual affected UL occasions count.'),
 'concurrent_overlap':('count','int','Independent actual overlapping relevant UE carrier/channel transmissions count.'),
 'mcs_high_table':('token','token','Decoded actual scheduler UL MCS table identity.'),
 'mcs_high_actual_index':('index','integer_vector','Actual valid decoded selected UL MCS indices, excludes reserved/unresolved codes.'),
 'mcs_high_tbs_bits':('bit','integer_vector','Actual new-data TBS bits per qualified occasion, matched layers/overhead.'),
 'mcs_high_resource':('prb_symbol','integer_vector','Actual eligible allocated PRB-symbols of same TBS occasion.'),
 'mcs_low_table':('token','token','Decoded actual scheduler applicable UL MCS table identity.'),
 'mcs_low_actual_index':('index','integer_vector','Actual valid selected UL MCS indices, excludes reserved/unresolved codes.'),
 'mcs_low_tbs_bits':('bit','integer_vector','Actual new-data TBS bits per qualified occasion.'),
 'mcs_low_resource':('prb_symbol','integer_vector','Actual eligible allocated PRB-symbols of same matched new-data TBS occasion.'),
 'format_comparators_qualified':('flag','bool','Independent actual affected high-format population and alternative-format population matched for quality, resources, layers and first-transmission eligibility.'),
 'format_high_first':('count','int','Independent distinct first transmission occasions for qualified high-format population, including resolved DTX.'),
 'format_alt_first':('count','int','Independent distinct first transmission occasions for matched alternative-format population, including resolved DTX.'),
 'payload_resource_total':('prb_symbol','int','Total actual allocated PUSCH resource units, matched layer/overhead and accounting.'),
 'slot_actual_symbols':('symbol','int','Actual observed usable UL symbols in qualified bin, not nominal configured patterns alone.'),
 'slot_candidate_symbols':('symbol','int','Independent actual candidate symbols on same reference grid.'),
 'scarcity_symbols':('symbol','int','Actual usable UL symbols corresponding to same qualified payload/exposure interval.'),
 'scarcity_prbs':('count','int','Actual eligible frequency resource width, matched across time-scarcity comparator.'),
 'crosslink_victim_ul':('count','int','Independent actual eligible victim UL resource units on reconciled common time-frequency grid.'),
 'crosslink_overlap':('count','int','Independent intersection of actual victim UL and aggressor DL eligible resource grid.'),
 'pattern_overlap_count':('count','int','Independent distinct matched overlap interference observation count.'),
 'pattern_nonoverlap_count':('count','int','Independent distinct matched non-overlap interference observation count.'),
 'stale_phr_change_age_ms':('ms','ms_samples','Age of last relevant allocation or pathloss context change at affected PUSCH occasion.'),
 'stale_phr_change_observed':('flag','bool','Whether relevant actual context change occurred, explicitly resolved; false means verified no relevant change.'),
 },
 'harq':{
 'format_high_ok':('count','int','Distinct CRC pass first transmissions in affected high-format stratum.'),
 'format_high_fail':('count','int','Distinct CRC fail actual first transmissions in affected high-format stratum.'),
 'format_high_dtx':('count','int','Distinct resolved DTX in affected high-format stratum; separate from CRC fail.'),
 'format_high_unresolved':('count','int','Unresolved affected high-format outcomes.'),
 'format_alt_ok':('count','int','Distinct CRC pass actual first transmissions in qualified comparable alternative-format stratum.'),
 'format_alt_fail':('count','int','Distinct CRC fail actual first transmissions in comparable alternative-format stratum.'),
 'format_alt_dtx':('count','int','Distinct resolved DTX in alternative stratum.'),
 'format_alt_unresolved':('count','int','Unresolved alternative-format outcomes.'),
 'payload_resource_new':('prb_symbol','int','Resolved new first-attempt PUSCH resources, mutually exclusive accounting.'),
 'payload_resource_retx':('prb_symbol','int','Actual retransmission PUSCH resources, excludes configured repetitions.'),
 'payload_resource_repetition':('prb_symbol','int','Configured repetition resource count.'),
 'payload_resource_other':('prb_symbol','int','Other resolved allocation.'),
 'payload_resource_unresolved':('prb_symbol','int','Unresolved resource population, never normalized as zero.'),
 },
 'rate':{
 'leg_overlap_bytes':('bytes','int','Distinct delivered useful affected leg bytes in actual overlap episodes.'),
 'leg_overlap_seconds':('s','num','Eligible observed active time of those overlap episodes.'),
 'leg_nonoverlap_bytes':('bytes','int','Distinct useful affected leg bytes in matched disjoint non-overlap episodes.'),
 'leg_nonoverlap_seconds':('s','num','Eligible observed active time of those non-overlap episodes.'),
 'payload_resource_bytes':('bytes','int','Distinct useful delivered bytes for exactly the qualified total allocated PUSCH resource comparison.'),
 'scarcity_bytes':('bytes','int','Distinct useful delivered UL bytes corresponding to same observed usable symbol exposure.'),
 'scarcity_seconds':('s','num','Eligible active time corresponding to same observed usable symbol exposure.'),
 },
 'paths':{'leg_effective_matched':('flag','bool','Exact independently resolved effective affected UL leg, carrier/path and comparable payload/time boundaries.')},
 'demand':{
 'scarcity_seconds':('s','num','Independent matched eligible active-time exposure for same qualified UL payload/symbol comparison.'),
 'scarcity_backlogged_seconds':('s','num','Independently observed backlogged subset of this active-time exposure.'),
 },
 'sync':{'crosslink_clock_uncertainty_us':('us','num','Conservative calibrated clock/grid alignment uncertainty bound; overlap resolved after uncertainty.'),
         'crosslink_alignment_verified':('flag','bool','Actual time-frequency overlap verified despite uncertainty, effective grids aligned.')},
 'topo':{'crosslink_coupling_plausible':('flag','bool','Actual candidate aggressor DL path and matched frequency coupling independently qualified as plausible; not causal attribution.')},
}
for code,fields in DEFS.items():
    FIELDS.setdefault(code,{}).update({k:v[:2] for k,v in fields.items()})
for name,codes in GROUPS.items():
    for code in codes:
        FIELDS[code].update({name+'_context':('token','token'),name+'_lineage':('token','token'),name+'_complete':('flag','bool')})

BY_UNIT={
 'high-pathloss':('throughput_drop','pathloss_elevated','spatial_loss_reproducible','rx_quality_low','demand_present'),
 'power-control-bias':('throughput_drop','power_residual','power_control_alignment','demand_present'),
 'power-backoff':('throughput_drop','configured_max_reduced','backoff_config_match','phr_limited','demand_present'),
 'power-sharing':('throughput_drop','concurrent_tx','per_leg_power_drop','phr_limited','demand_present'),
 'aggressive-mcs':('throughput_drop','mcs_high_for_context','format_loss_alignment','first_tx_bler_high','demand_present'),
 'conservative-mcs':('throughput_drop','mcs_low_for_context','payload_per_resource_low','rx_quality_stable','first_tx_bler_normal','demand_present'),
 'ul-slot-scarcity':('throughput_drop','symbol_opportunities_low','time_scarcity_align','demand_present'),
 'crosslink':('throughput_drop','crosslink_overlap','crosslink_pattern','rx_quality_low','demand_present'),
 'power-headroom-stale':('throughput_drop','phr_stale','phr_disagreement','demand_present'),
}
TARGETS={**prev.TARGETS,**{('nr.ul.'+slug,'symptom' if i==0 else 'e'+str(i)):op
          for slug,ops in BY_UNIT.items() for i,op in enumerate(ops)}}
OP_GROUP={
 'pathloss_elevated':'linkbudget','spatial_loss_reproducible':'spatial_loss',
 'power_residual':'power_residual','power_control_alignment':'power_alignment',
 'configured_max_reduced':'max_reduction','backoff_config_match':'backoff',
 'concurrent_tx':'concurrent','per_leg_power_drop':'leg','mcs_high_for_context':'mcs_high',
 'format_loss_alignment':'format_loss','mcs_low_for_context':'mcs_low','payload_per_resource_low':'payload_resource',
 'symbol_opportunities_low':'slots','time_scarcity_align':'time_scarcity','crosslink_overlap':'crosslink',
 'crosslink_pattern':'overlap_pattern','phr_stale':'stale_phr','phr_disagreement':'phr_pair',
}
REQUIRED={**prev.REQUIRED,**{op:{'ctx',*GROUPS[group]} for op,group in OP_GROUP.items()},
          'rx_quality_stable':{'ctx','rf'},'first_tx_bler_normal':{'ctx','harq'}}
METRICS={**prev.METRICS,**{op:'ul_'+op for op in REQUIRED if op not in prev.REQUIRED}}

def _group(b,group,fields,phases=PHASES):
    b.context(*phases,baseline_normal='baseline' in phases)
    codes=GROUPS[group]
    _paired_context(b,*[(c,group+'_context') for c in codes],phases=phases)
    seen=set()
    return [list(_joined_bins(b,p,codes,group,fields,seen)) for p in phases]

def _med(x):return prev._median(x)
def _vectors(b,*x):prev._vectors(b,*x)
def _delta(a,c):return [_q(x)-_q(y) for x,y in zip(a,c)]
def _m(v,u):return _metric(v,u)
def _limit(b,k):return _q(b.criteria[k])
def _shares(b,values,key):
    return prev._sustained(b,[v>=_limit(b,'joint_exposure_floor') for v in values],{key:[_m(v,'fraction') for v in values]})

def _pathloss(b):
    fields={'power':['linkbudget_tx_dbm'],'rf':['linkbudget_rx_dbm'],'spatial':['linkbudget_matched']}
    vals=[]
    for rows in _group(b,'linkbudget',fields):
        losses=[]
        for row in rows:
            tx,rx=row['power']['linkbudget_tx_dbm'],row['rf']['linkbudget_rx_dbm']
            _vectors(b,tx,rx);_require(row['spatial']['linkbudget_matched'],'link budget reference planes or matched propagation context unresolved')
            sample=_delta(tx,rx);_require(all(x>=0 for x in sample),'inconsistent corrected propagation loss')
            losses+=sample
        vals.append(_med(losses))
    return prev._change(b,*vals,'pathloss_increase_db','dB')

def _spatial_loss(b):
    fields={'power':['spatial_tx_dbm'],'rf':['spatial_rx_dbm'],'interf':['spatial_loss_interference_dbm'],
            'sched':['spatial_loss_prbs'],'spatial':['spatial_loss_matched']}
    phases=_group(b,'spatial_loss',fields);flags=[];details=[]
    for cur,ref in zip(*phases):
        vals=[]
        for row in (cur,ref):
            p,f,i,s,sp=(row[k] for k in ('power','rf','interf','sched','spatial'))
            x,y,z=p['spatial_tx_dbm'],f['spatial_rx_dbm'],i['spatial_loss_interference_dbm']
            _vectors(b,x,y,z);_require(sp['spatial_loss_matched'] and s['spatial_loss_prbs']>0,'matched spatial strata/allocation unresolved')
            vals.append((_med(x),_med(y),_med(z),s['spatial_loss_prbs']))
        (tx,rx,noise,n),(tx0,rx0,noise0,n0)=vals
        _require(n==n0 and abs(tx-tx0)<=_limit(b,'tx_stability_db') and abs(noise-noise0)<=_limit(b,'signal_stability_db'),
                 'spatial reference transmit power, interference or resource context differs')
        flags.append(rx0-rx>=_limit(b,'pathloss_increase_db'))
        details.append(_m(rx0-rx,'dB'))
    return prev._sustained(b,flags,{'spatial_desired_power_drop_per_bin':details})

def _residual(b):
    fields={'conf':['residual_expected_dbm','residual_expectation_approved'],'power':['residual_actual_dbm','residual_ceiling_dbm'],
            'sched':['residual_occasions']}
    rows,=_group(b,'power_residual',fields,('current',));shares=[]
    for row in rows:
        c,p,s=row['conf'],row['power'],row['sched'];x,y,z=p['residual_actual_dbm'],c['residual_expected_dbm'],p['residual_ceiling_dbm']
        _vectors(b,x,y,z)
        _require(c['residual_expectation_approved'] and len(x)==s['residual_occasions'] and
                 all(_q(a)<=_q(cap)+_limit(b,'power_tolerance_db') and _q(e)<=_q(cap) for a,e,cap in zip(x,y,z)),
                 'approved effective power, ceiling or independent occasion accounting unresolved')
        shares.append(_fraction_true([abs(v)>=_limit(b,'power_residual_db') for v in _delta(x,y)]))
    return _shares(b,shares,'material_residual_share')

def _power_alignment(b):
    fields={'power':['alignment_actual_dbm','alignment_expected_dbm'],'rf':['alignment_sinr_db','alignment_expected_sinr_db'],
            'interf':['alignment_interference_dbm','alignment_expected_interference_dbm'],'sched':['alignment_occasions']}
    rows,=_group(b,'power_alignment',fields,('current',));x=[];y=[]
    for row in rows:
        p,f,i,s=(row[k] for k in ('power','rf','interf','sched'))
        a,c=p['alignment_actual_dbm'],p['alignment_expected_dbm'];d,e=f['alignment_sinr_db'],f['alignment_expected_sinr_db']
        n,n0=i['alignment_interference_dbm'],i['alignment_expected_interference_dbm']
        _vectors(b,a,c,d,e,n,n0)
        _require(len(a)==s['alignment_occasions'] and all(abs(v)<=_limit(b,'signal_stability_db') for v in _delta(n,n0)),
                 'actual interference or independent occasion accounting not matched')
        x+=_delta(a,c);y+=_delta(d,e)
    material=_fraction_true([abs(a)>=_limit(b,'power_residual_db') and abs(c)>=_limit(b,'rx_quality_drop_db') for a,c in zip(x,y)])
    if material<_limit(b,'joint_exposure_floor'):
        return False,{'material_joint_share':_m(material,'fraction')}
    sign,r2=_correlation_stats(x,y,'power residual and receive-quality deviation')
    aligned=_fraction_true([a*c>0 for a,c in zip(x,y)])
    return sign>0 and r2>=_limit(b,'power_alignment_r2') and aligned>=_limit(b,'joint_exposure_floor'),{
        'material_joint_share':_m(material,'fraction'),'correlation_sign':sign,'r_squared':_m(r2,'fraction'),
        'same_direction_share':_m(aligned,'fraction')}

def _max_reduced(b):
    rows,=_group(b,'max_reduction',{'power':['max_nominal_dbm','max_effective_dbm','max_authorized']},('current',));shares=[]
    for row in rows:
        p=row['power'];a,c=p['max_nominal_dbm'],p['max_effective_dbm'];_vectors(b,a,c)
        gaps=_delta(a,c)
        _require(p['max_authorized'] and all(v>=-_limit(b,'power_tolerance_db') for v in gaps),'unqualified nominal/effective maximum comparison')
        shares.append(_fraction_true([v>=_limit(b,'max_reduction_db') for v in gaps]))
    return _shares(b,shares,'material_effective_reduction_share')

def _backoff(b):
    fields={'cap':['backoff_supported_profile'],'conf':['backoff_min_db','backoff_max_db','backoff_regime_applicable'],
            'power':['backoff_nominal_dbm','backoff_effective_dbm','backoff_other_limits_excluded']}
    rows,=_group(b,'backoff',fields,('current',));shares=[]
    for row in rows:
        p,c,k=row['power'],row['conf'],row['cap'];a,z,lo,hi=p['backoff_nominal_dbm'],p['backoff_effective_dbm'],c['backoff_min_db'],c['backoff_max_db']
        _vectors(b,a,z,lo,hi)
        _require(k['backoff_supported_profile'] and p['backoff_other_limits_excluded'] and all(0<=l<=h for l,h in zip(lo,hi)),
                 'applicable capability or independent exclusion of other limits not qualified')
        gaps=_delta(a,z)
        _require(all(g>=-_limit(b,'power_tolerance_db') for g in gaps),'invalid nominal/effective ceiling')
        shares.append(_fraction_true([c['backoff_regime_applicable'] and g>=_limit(b,'max_reduction_db') and _q(l)<=g<=_q(h)
                                      for g,l,h in zip(gaps,lo,hi)]))
    return _shares(b,shares,'documented_reduction_match_share')

def _concurrent(b):
    fields={c:['concurrent_eligible','concurrent_overlap'] for c in ('power','sched')}
    rows,=_group(b,'concurrent',fields,('current',));values=[]
    for row in rows:
        p,s=row['power'],row['sched'];n=p['concurrent_eligible'];k=p['concurrent_overlap']
        _require(p==s and n>=b.criteria['min_events_per_bin'],'independent actual overlap counts differ')
        values.append(_ratio(k,n,'actual eligible affected transmissions',bounded=True))
    return prev._sustained(b,[v>=_limit(b,'concurrent_share_floor') for v in values],{'actual_concurrent_share':[_m(v,'fraction') for v in values]})

def _leg_drop(b):
    fields={'paths':['leg_effective_matched'],'power':['leg_overlap_tx_dbm','leg_nonoverlap_tx_dbm','leg_overlap_actual'],
            'rate':['leg_overlap_bytes','leg_overlap_seconds','leg_nonoverlap_bytes','leg_nonoverlap_seconds']}
    rows,=_group(b,'leg',fields,('current',));flags=[];details=[]
    for row in rows:
        p,r=row['power'],row['rate'];a,c=p['leg_overlap_tx_dbm'],p['leg_nonoverlap_tx_dbm'];_vectors(b,a,c)
        _require(p['leg_overlap_actual'] and row['paths']['leg_effective_matched'],'actual overlapping/nonoverlapping same-leg populations unresolved')
        delta=_med(_delta(c,a))
        cur=_ratio(8*r['leg_overlap_bytes'],r['leg_overlap_seconds'],'overlap active seconds')
        ref=_ratio(8*r['leg_nonoverlap_bytes'],r['leg_nonoverlap_seconds'],'nonoverlap active seconds')
        drop=_ratio(ref-cur,ref,'positive nonoverlap rate')
        flags.append(delta>=_limit(b,'max_reduction_db') or drop>=_limit(b,'throughput_drop_fraction'))
        details.append({'paired_power_drop':_m(delta,'dB'),'relative_useful_rate_drop':_m(drop,'fraction')})
    return prev._sustained(b,flags,{'actual_overlap_leg_comparisons':details})

def _mcs(b,high):
    prefix='mcs_high' if high else 'mcs_low';limit='max' if high else 'min'
    fields={'conf':[prefix+'_table',prefix+'_'+limit+'_index',prefix+'_'+limit+'_efficiency'],
            'sched':[prefix+'_table',prefix+'_actual_index',prefix+'_tbs_bits',prefix+'_resource']}
    if high:fields['rf']=['mcs_high_quality_matched']
    else:fields['cap']=['mcs_low_supported']
    rows,=_group(b,prefix,fields,('current',));values=[]
    b.matched('conf',[prefix+'_table'],('current',));b.matched('sched',[prefix+'_table'],('current',))
    for row in rows:
        c,s=row['conf'],row['sched'];a,e,n,r,h=s[prefix+'_actual_index'],c[prefix+'_'+limit+'_index'],s[prefix+'_tbs_bits'],s[prefix+'_resource'],c[prefix+'_'+limit+'_efficiency']
        _vectors(b,a,e,n,r,h)
        _require(c[prefix+'_table']==s[prefix+'_table'] and all(0<=v<=31 for v in a+e) and all(v>0 for v in r+h+n)
                 and (row['rf']['mcs_high_quality_matched'] if high else row['cap']['mcs_low_supported']),
                 'applicable MCS table, comparator, eligible allocation, capability or quality unresolved')
        observed=[Fraction(bits,res) for bits,res in zip(n,r)]
        flags=[]
        for idx,bound,v,env in zip(a,e,observed,h):
            delta=(idx-bound) if high else (bound-idx)
            gap=(v-_q(env)) if high else (_q(env)-v)
            flags.append(delta>=b.criteria['mcs_index_margin'] and _ratio(gap,_q(env),'approved TBS density')>=_limit(b,'mcs_density_margin'))
        values.append(_fraction_true(flags))
    return _shares(b,values,'qualified_format_envelope_violation_share')

def _format_loss(b):
    fields={'sched':['format_high_first','format_alt_first','format_comparators_qualified'],'harq':['format_'+k+'_'+x for k in ('high','alt') for x in ('ok','fail','dtx','unresolved')]}
    rows,=_group(b,'format_loss',fields,('current',));flags=[];details=[]
    for row in rows:
        h,s=row['harq'],row['sched'];vals=[]
        _require(s['format_comparators_qualified'],'affected format and matched alternative populations unresolved')
        for k in ('high','alt'):
            ok,fail,dtx,u=(h['format_'+k+'_'+x] for x in ('ok','fail','dtx','unresolved'))
            _require(u==0 and ok+fail+dtx==s['format_'+k+'_first'] and ok+fail>=b.criteria['min_events_per_bin'],'actual first-attempt format outcomes unresolved')
            vals.append(_ratio(fail,ok+fail,'actual transmitted first attempts',bounded=True))
        delta=vals[0]-vals[1];flags.append(delta>=_limit(b,'bler_increase'));details.append(_m(delta,'fraction'))
    return prev._sustained(b,flags,{'format_first_tx_bler_excess':details})

def _efficiency(b):
    parts=('new','retx','repetition','other','unresolved')
    fields={'harq':['payload_resource_'+x for x in parts],'sched':['payload_resource_total'],'rate':['payload_resource_bytes']}
    phases=_group(b,'payload_resource',fields);flags=[];details=[]
    for cur,ref in zip(*phases):
        vals=[]
        for row in (cur,ref):
            h,s,r=row['harq'],row['sched'],row['rate'];n=s['payload_resource_total']
            a,t,c,o,u=(h['payload_resource_'+x] for x in parts)
            _require(n>0 and u==0 and a+t+c+o==n,'actual PUSCH resource partition inconsistent')
            vals.append((_ratio(r['payload_resource_bytes'],n,'total actual PUSCH resource'),
                         _ratio(t,n,'same resource',bounded=True),_ratio(c,n,'same resource',bounded=True)))
        (v,t,c),(v0,t0,c0)=vals
        _require(max(abs(t-t0),abs(c-c0))<=_limit(b,'retx_context_stability'),'retransmission/repetition context not matched')
        drop=_ratio(v0-v,v0,'positive baseline new payload/resource')
        flags.append(drop>=_limit(b,'payload_efficiency_drop'));details.append(_m(drop,'fraction'))
    return prev._sustained(b,flags,{'useful_payload_per_resource_drop':details})

def _rx_stable(b):
    cur,ref=prev._paired_medians(b,'receive','rf','rx_sinr_db')
    delta=abs(cur-ref)
    return delta<=_limit(b,'signal_stability_db'),{'current':_m(cur,'dB'),'baseline':_m(ref,'dB'),'absolute_change':_m(delta,'dB')}

def _bler_normal(b):
    _,details=prev._first_bler(b)
    def read(k):return Fraction(details[k]['numerator'],details[k]['denominator'])
    c,r=read('current'),read('baseline');delta=abs(c-r)
    return c<=_limit(b,'bler_normal_floor_max') and delta<=_limit(b,'bler_stability_max'),{**details,'absolute_change':_m(delta,'fraction')}

def _slots(b):
    fields={'conf':['slot_expected_symbols','slot_candidate_symbols'],'sched':['slot_actual_symbols','slot_candidate_symbols']}
    rows,=_group(b,'slots',fields,('current',));values=[]
    for row in rows:
        c,s=row['conf'],row['sched'];n=s['slot_candidate_symbols'];e=c['slot_expected_symbols'];a=s['slot_actual_symbols']
        _require(n==c['slot_candidate_symbols'] and 0<e<=n and a<=n,'candidate/actual/expected symbol exposure inconsistent')
        values.append(_ratio(e-a,e,'expected usable UL symbols'))
    return prev._sustained(b,[v>=_limit(b,'symbol_deficit') for v in values],{'usable_ul_symbol_deficit':[_m(v,'fraction') for v in values]})

def _time_scarcity(b):
    fields={'demand':['scarcity_seconds','scarcity_backlogged_seconds'],'rate':['scarcity_seconds','scarcity_bytes'],
            'rf':['scarcity_sinr_db'],'sched':['scarcity_symbols','scarcity_prbs']}
    phases=_group(b,'time_scarcity',fields);flags=[];details=[]
    for cur,ref in zip(*phases):
        vals=[]
        for row in (cur,ref):
            d,r,f,s=(row[k] for k in ('demand','rate','rf','sched'));seconds=r['scarcity_seconds'];symbols=s['scarcity_symbols']
            prev._support(b,f['scarcity_sinr_db'])
            _require(seconds==d['scarcity_seconds'] and s['scarcity_prbs']>0 and symbols>0 and
                     _ratio(d['scarcity_backlogged_seconds'],seconds,'eligible time',bounded=True)>=_limit(b,'backlog_time_fraction_floor'),
                     'independent backlog or actual symbol/rate exposure unresolved')
            vals.append((_ratio(symbols,seconds,'eligible time'),_ratio(r['scarcity_bytes'],seconds,'eligible time'),
                         _ratio(r['scarcity_bytes'],symbols,'actual usable UL symbols'),_med(f['scarcity_sinr_db']),s['scarcity_prbs']))
        (sym,rate,eff,sinr,n),(sym0,rate0,eff0,sinr0,n0)=vals
        _require(n==n0 and abs(sinr-sinr0)<=_limit(b,'signal_stability_db'),'frequency-resource width or actual receive quality not matched')
        sd=_ratio(sym0-sym,sym0,'reference opportunity rate');rd=_ratio(rate0-rate,rate0,'reference useful rate')
        residual=_ratio(abs(eff-eff0),eff0,'reference useful payload/symbol')
        flags.append(sd>=_limit(b,'symbol_deficit') and rd>=_limit(b,'throughput_drop_fraction') and residual<=_limit(b,'symbol_efficiency_stability'))
        details.append({'usable_symbol_rate_drop':_m(sd,'fraction'),'useful_rate_drop':_m(rd,'fraction'),'payload_per_symbol_relative_change':_m(residual,'fraction')})
    return prev._sustained(b,flags,{'matched_scarcity_bins':details})

def _crosslink(b):
    fields={'interf':['crosslink_victim_ul','crosslink_overlap'],'sched':['crosslink_victim_ul','crosslink_overlap'],
            'sync':['crosslink_clock_uncertainty_us','crosslink_alignment_verified'],'topo':['crosslink_coupling_plausible']}
    rows,=_group(b,'crosslink',fields,('current',));values=[]
    for row in rows:
        i,s,y,t=(row[k] for k in ('interf','sched','sync','topo'));n=i['crosslink_victim_ul'];k=i['crosslink_overlap']
        _require(n==s['crosslink_victim_ul'] and k==s['crosslink_overlap'] and n>=b.criteria['min_events_per_bin'] and
                 y['crosslink_alignment_verified'] and y['crosslink_clock_uncertainty_us']<=_limit(b,'crosslink_uncertainty_us'),
                 'actual direction/time-frequency overlap or clock uncertainty unresolved')
        share=_ratio(k,n,'actual victim UL resources',bounded=True)
        values.append(share if t['crosslink_coupling_plausible'] else Fraction(0))
    return prev._sustained(b,[v>=_limit(b,'crosslink_overlap_floor') for v in values],{'qualified_plausible_overlap_share':[_m(v,'fraction') for v in values]})

def _pattern(b):
    fields={'interf':['pattern_overlap_dbm','pattern_nonoverlap_dbm'],'sched':['pattern_overlap_count','pattern_nonoverlap_count']}
    rows,=_group(b,'overlap_pattern',fields,('current',));flags=[];details=[]
    for row in rows:
        i,s=row['interf'],row['sched'];a,c=i['pattern_overlap_dbm'],i['pattern_nonoverlap_dbm']
        # Disjoint strata need support, not equal lengths.
        prev._support(b,a);prev._support(b,c)
        _require(len(a)==s['pattern_overlap_count'] and len(c)==s['pattern_nonoverlap_count'],'distinct overlap/non-overlap support counts inconsistent')
        d=_med(a)-_med(c);flags.append(d>=_limit(b,'interference_rise_db'));details.append(_m(d,'dB'))
    return prev._sustained(b,flags,{'overlap_interference_excess':details})

def _phr_stale(b):
    fields={'power':['stale_phr_report_age_ms','stale_phr_context_applicable'],'sched':['stale_phr_change_age_ms','stale_phr_change_observed']}
    rows,=_group(b,'stale_phr',fields,('current',));shares=[]
    for row in rows:
        p,s=row['power'],row['sched'];a,c=p['stale_phr_report_age_ms'],s['stale_phr_change_age_ms'];_vectors(b,a,c)
        shares.append(_fraction_true([not p['stale_phr_context_applicable'] or (s['stale_phr_change_observed'] and
                    _q(x)-_q(y)>_limit(b,'phr_change_uncertainty_ms')) for x,y in zip(a,c)]))
    return _shares(b,shares,'known_superseded_or_inapplicable_phr_share')

def _phr_disagree(b):
    fields={'power':['phr_pair_old_db','phr_pair_new_db','phr_pair_old_age_ms','phr_pair_new_age_ms','phr_pair_valid']}
    rows,=_group(b,'phr_pair',fields,('current',));shares=[]
    for row in rows:
        p=row['power'];a,c,o,n=(p[k] for k in ('phr_pair_old_db','phr_pair_new_db','phr_pair_old_age_ms','phr_pair_new_age_ms'))
        _vectors(b,a,c,o,n)
        _require(p['phr_pair_valid'] and all(_q(x)-_q(y)>_limit(b,'phr_change_uncertainty_ms') and y<=b.criteria['phr_max_age_ms'] for x,y in zip(o,n)),
                 'comparable fresh actual superseding report unavailable')
        shares.append(_fraction_true([abs(v)>=_limit(b,'phr_disagreement_db') for v in _delta(a,c)]))
    return _shares(b,shares,'material_actual_phr_disagreement_share')

CALCULATORS={**prev.CALCULATORS,
 'pathloss_elevated':_pathloss,'spatial_loss_reproducible':_spatial_loss,'power_residual':_residual,'power_control_alignment':_power_alignment,
 'configured_max_reduced':_max_reduced,'backoff_config_match':_backoff,'concurrent_tx':_concurrent,'per_leg_power_drop':_leg_drop,
 'mcs_high_for_context':lambda b:_mcs(b,True),'format_loss_alignment':_format_loss,'mcs_low_for_context':lambda b:_mcs(b,False),
 'payload_per_resource_low':_efficiency,'rx_quality_stable':_rx_stable,'first_tx_bler_normal':_bler_normal,'symbol_opportunities_low':_slots,
 'time_scarcity_align':_time_scarcity,'crosslink_overlap':_crosslink,'crosslink_pattern':_pattern,'phr_stale':_phr_stale,'phr_disagreement':_phr_disagree,
}
FAMILY=dict(prev.FAMILY,definition_version='0.7.0',definition_schema='calculation-definition-v034',
            snapshot_schema='calculation-snapshot-v034',target_map=TARGETS,required_map=REQUIRED,
            metrics=METRICS,fields=FIELDS,calculators=CALCULATORS)

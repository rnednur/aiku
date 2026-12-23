"""Advanced UL sounding, spatial, temporal and connectivity calculations.

Only qualified synthetic observations. No raw joins, radio prediction or action.
"""
from fractions import Fraction
from . import calculation_v034 as prev
from . import calculation_v033 as ul
from .calculation import _require,_ratio,_q,_metric,_fraction_true,_paired_rate
from .calculation_v029 import _paired_context
from .calculation_v031 import _joined_bins

PHASES=prev.PHASES
CALC_PREFIX=prev.CALC_PREFIX
FIELDS={k:dict(v) for k,v in prev.FIELDS.items()}
GROUPS={
 'srs_expected':('conf','sound'),'srs_disparity':('rf','sched','sound'),
 'channel_variation':('rf','sound'),'estimate_age':('harq','rf','sched','sound'),
 'pathloss_reference':('conf','power','rf'),'reference_switch':('conf','demand','interf','power','rf'),
 'scheduled_layers':('cap','sched'),'spatial_viability':('beam','cap','rf','sound'),
 'repetition':('conf','harq','sched'),'repetition_cost':('harq','rate','sched'),
 'arrival_timing':('conf','ctrl','sync'),'timing_failure':('ctrl','harq','sched','sync'),
 'active_bwp':('cap','conf','sched'),'bwp_ceiling':('demand','power','rf','sched'),
 'carrier_state':('cap','conf','sched'),'carrier_contribution':('conf','demand','rate','sched'),
 'ca_capability':('cap',),'ca_reference':('cap','conf','rate'),
 'device_mismatch':('cap','conf'),'device_cohort':('cap','demand','rate','rf'),
}
# Explicit typed source fields, each scoped to its qualified observation group.
DEFS={
 'conf':{
 'srs_expected_occasions':('count','int','Independently decoded and eligible expected SRS occasions, excluding cancellations and unavailable opportunities.'),
 'srs_expected_applicable':('flag','bool','Actual effective SRS configuration and occasion eligibility independently resolved.'),
 'ref_selected_identity':('token','token','Actual effective selected pathloss reference identity and measurement definition.'),
 'ref_selection_authorized':('flag','bool','Authorized actual reference selection, mapping and matched serving-link observation.'),
 'ref_before_identity':('token','token','Actual selected reference in independently matched reference comparison stratum.'),
 'ref_after_identity':('token','token','Actual selected reference in affected comparison stratum.'),
 'ref_switch_qualified':('flag','bool','Actual disjoint reference selection strata, matched allocation, pathloss, UE, effective power expectation and scope.'),
 'rep_config_applicable':('flag','bool','Actual applicable PUSCH repetition configuration for qualified payload/occasion population.'),
 'rep_eligible_payloads':('count','int','Distinct eligible payload groups under resolved applicable repetition configuration.'),
 'timing_error_limit_us':('us','num','Independently approved applicable residual receiver timing error limit, matched timing grid; illustrative, not protocol timer.'),
 'timing_context_valid':('flag','bool','Actual applicable alignment state, receiver reference and observation timing qualified.'),
 'bwp_intended_prbs':('prb','integer_vector','Verified intended usable frequency width in PRBs per matched BWP occasion, same numerology and exclusions.'),
 'bwp_configured_active_prbs':('prb','integer_vector','Actual effective configured active UL BWP usable PRBs per affected occasion.'),
 'bwp_config_applicable':('flag','bool','Actual BWP identity, numerology, allocation limits and expected supported comparison independently resolved.'),
 'ca_expected_carrier':('token','token','Exact intended configured additional UL component carrier identity/combination.'),
 'ca_carrier_intended':('flag','bool','Actual supported intended additional UL carrier configuration applies to scoped demand.'),
 'contrib_expected_carrier':('token','token','Exact intended additional UL carrier identity for independent payload accounting.'),
 'contrib_intended':('flag','bool','Independent effective intended additional carrier configuration and approved expected contribution.'),
 'ca_reference_expected_combination':('token','token','Exact UL combination assumed by reference throughput expectation.'),
 'ca_reference_depends_on_combo':('flag','bool','Reference rate expectation explicitly depends on this effective combination.'),
 'device_feature_definition':('token','token','Ordered exact applicable reference feature vector: usable bandwidth PRBs, scheduled layers, modulation order and applicable feature flag.'),
 'device_reference_requirements':('integer','integer_vector','Reference required supported feature vector in declared order and identical combination/numerology.'),
 'device_reference_qualified':('flag','bool','Actual reference expectation and required capability envelope independently applicable.'),
 },
 'sound':{
 'srs_expected_occasions':('count','int','Independent distinct expected eligible SRS occasion count from reconciled capture.'),
 'srs_usable_occasions':('count','int','Observed distinct usable sounding occasions with applicable received quality.'),
 'srs_degraded_occasions':('count','int','Observed distinct sounding occasions with independently qualified insufficient received usefulness.'),
 'srs_confirmed_missing':('count','int','Confirmed missing expected occasion after complete follow-up, not absence of trace.'),
 'srs_unresolved_occasions':('count','int','Unresolved sounding occasion outcomes.'),
 'srs_predicted_pusch_sinr_db':('dB','rsrp','Independently calibrated actual SRS-derived PUSCH SINR prediction under matched resources, not raw SRS power.'),
 'srs_prediction_valid':('flag','bool','Actual sounding and matched PUSCH prediction relationship/calibration and timing independently qualified.'),
 'variation_similarity':('fraction','fraction_samples','Independently calibrated channel-estimate normalized magnitude similarity for distinct matched estimate pairs.'),
 'variation_lag_ms':('ms','num','Exact matched estimate-pair lag and effective observation duration.'),
 'age_early_ms':('ms','ms_samples','Estimate-to-PUSCH age for matched early observed selected estimate stratum.'),
 'age_late_ms':('ms','ms_samples','Estimate-to-PUSCH age for matched late observed selected estimate stratum.'),
 'age_early_pred_sinr_db':('dB','rsrp','Actual selected estimate prediction of PUSCH SINR on early stratum.'),
 'age_late_pred_sinr_db':('dB','rsrp','Actual selected estimate prediction of PUSCH SINR on late stratum.'),
 'age_applied_estimate_known':('flag','bool','Actual estimate selected/applied, clock alignment and qualified disjoint resource-matched age strata.'),
 'spatial_candidate_layers':('layer','integer_vector','Candidate additional-layer count of actual authorized calibrated UL sounding channel observations.'),
 'spatial_channel_qualified':('flag','bool','Actual UL spatial channel observation and independent candidate-layer assessment matched to affected resources.'),
 },
 'rf':{
 'srs_actual_pusch_sinr_db':('dB','rsrp','Actual calibrated PUSCH received SINR on the same prediction occasions.'),
 'variation_similarity':('fraction','fraction_samples','Independent reconciled normalized channel similarity on same estimate-pair observations.'),
 'variation_lag_ms':('ms','num','Independent same lag of calibrated channel pairs.'),
 'age_early_rx_sinr_db':('dB','rsrp','Actual calibrated received PUSCH SINR paired to early applied estimates.'),
 'age_late_rx_sinr_db':('dB','rsrp','Actual calibrated received PUSCH SINR paired to later applied estimates.'),
 'ref_serving_loss_change_db':('dB','rsrp','Calibrated observed relevant serving-link loss change per matched actual occasion.'),
 'ref_serving_link_qualified':('flag','bool','Serving UL link observation calibrated to comparable changes, not DL RSRP assumed interchangeable.'),
 'ref_before_sinr_db':('dB','rsrp','Actual matched received PUSCH SINR with reference selection before/alternative.'),
 'ref_after_sinr_db':('dB','rsrp','Actual matched received PUSCH SINR under affected selection.'),
 'spatial_min_layer_sinr_db':('dB','rsrp','Actual calibrated minimum receive-SINR across all candidate layers, including the additional layer(s), under qualified channel estimate.'),
 'spatial_current_layers':('layer','integer_vector','Independently verified current actually used PUSCH layers in the comparison.'),
 'bwp_ceiling_sinr_db':('dB','rsrp','Actual matched PUSCH receive quality on width-constrained occasions.'),
 'device_supported_sinr_db':('dB','rsrp','Actual matched supported capability cohort receive SINR samples.'),
 'device_lacking_sinr_db':('dB','rsrp','Actual matched affected lacking-capability cohort receive SINR samples.'),
 },
 'sched':{
 'srs_prediction_occasions':('count','int','Independent distinct paired actual PUSCH occasions with applicable sounding prediction.'),
 'age_early_first':('count','int','Distinct eligible first transmissions in early estimate stratum including resolved DTX.'),
 'age_late_first':('count','int','Distinct eligible first transmissions in late estimate stratum including resolved DTX.'),
 'age_resources_matched':('flag','bool','Actual compared age strata matched for allocation, format, layer, overhead, interference and cohort.'),
 'layers_actual':('layer','integer_vector','Actual scheduled PUSCH layers on distinct eligible affected occasions.'),
 'layers_viable':('layer','integer_vector','Independently approved verified viable matched layer comparator, not merely UE advertised maximum.'),
 'rep_eligible_payloads':('count','int','Independent same distinct eligible payload group count.'),
 'rep_repeated_payloads':('count','int','Distinct eligible payload groups with verified applicable repetitions.'),
 'rep_observed_occasions':('count','int','Distinct actual additional configured repetition occasions, excludes first attempt and HARQ retransmission.'),
 'rep_cost_total':('prb_symbol','int','Independent actual total allocated resource in repetition accounting.'),
 'timing_normal_issued':('count','int','Actual distinct issued relevant grants in known normal timing stratum.'),
 'timing_abnormal_issued':('count','int','Actual distinct issued relevant grants in independently verified abnormal timing stratum.'),
 'timing_grant_context_matched':('flag','bool','Actual grant presence, applicable timing exposure, resource/format and independent confounders matched; no grant absence inference.'),
 'bwp_actual_prbs':('prb','integer_vector','Actual active UL BWP usable PRBs on same affected occasion, not configured carrier width.'),
 'bwp_ceiling_available_prbs':('prb','integer_vector','Actual active usable BWP width restriction for paired grants.'),
 'bwp_ceiling_allocated_prbs':('prb','integer_vector','Actual grant PRBs within active BWP limit on matching occasions.'),
 'ca_state_carrier':('token','token','Actual intended additional UL carrier whose active/usable time is evaluated.'),
 'ca_state_eligible_seconds':('s','num','Affected matched eligible additional carrier observation exposure.'),
 'ca_state_unavailable_seconds':('s','num','Subset confirmed inactive or no actual usable UL opportunities despite intended supported config.'),
 'contrib_carrier':('token','token','Actual additional UL carrier under independent expected contribution comparison.'),
 'contrib_eligible_seconds':('s','num','Actual matched eligible carrier contribution observation time.'),
 },
 'harq':{
 'age_early_ok':('count','int','Confirmed transmitted first successes in early estimate stratum.'),
 'age_early_fail':('count','int','Actual failed first decodes in early estimate stratum.'),
 'age_early_dtx':('count','int','Separately resolved DTX in early stratum.'),
 'age_early_unresolved':('count','int','Unresolved first outcomes in early stratum.'),
 'age_late_ok':('count','int','Confirmed transmitted first successes in later estimate stratum.'),
 'age_late_fail':('count','int','Actual failed first decodes in later estimate stratum.'),
 'age_late_dtx':('count','int','Separately resolved DTX in later stratum.'),
 'age_late_unresolved':('count','int','Unresolved first outcomes in later stratum.'),
 'rep_repeated_payloads':('count','int','Independent count same distinct payloads with known actual configured repetitions.'),
 'rep_observed_occasions':('count','int','Independent distinct additional configured repetition occasions; no duplication or HARQ.'),
 'rep_unresolved_occasions':('count','int','Unresolved or ambiguously repeated occasions.'),
 'rep_cost_new':('prb_symbol','int','Actual first/new-data allocation resources.'),
 'rep_cost_retx':('prb_symbol','int','Actual HARQ retransmission allocation excluding configured repetition.'),
 'rep_cost_repetition':('prb_symbol','int','Actual additional configured repetition resource, same payload.'),
 'rep_cost_other':('prb_symbol','int','Other resolved resource allocation.'),
 'rep_cost_unresolved':('prb_symbol','int','Unresolved allocated resources.'),
 'timing_normal_ok':('count','int','Actual successful PUSCH on normal timing issued grant.'),
 'timing_normal_fail':('count','int','Actual failed-decoding transmitted PUSCH on normal timing grant.'),
 'timing_normal_missing':('count','int','Verified missing actual PUSCH with complete follow-up, normal timing issued grant.'),
 'timing_normal_unresolved':('count','int','Unresolved outcomes in normal timing stratum.'),
 'timing_abnormal_ok':('count','int','Actual successful PUSCH on verified abnormal timing issued grant.'),
 'timing_abnormal_fail':('count','int','Actual failed transmitted PUSCH decode on abnormal timing grant.'),
 'timing_abnormal_missing':('count','int','Verified missing actual PUSCH on abnormal timing issued grant after complete follow-up.'),
 'timing_abnormal_unresolved':('count','int','Unresolved outcomes in abnormal timing stratum.'),
 },
 'power':{
 'ref_selected_identity':('token','token','Independently observed actual selected pathloss reference identity.'),
 'ref_selected_loss_change_db':('dB','rsrp','Observed decoded selected pathloss reference loss change in same calibrated direction/convention as serving-link comparator.'),
 'ref_before_residual_db':('dB','rsrp','Actual minus independently approved effective expected TX power on alternate reference selection.'),
 'ref_after_residual_db':('dB','rsrp','Actual minus independently approved effective expected TX power on affected selected reference.'),
 'bwp_ceiling_margin_db':('dB','rsrp','Independent actual effective power headroom margin on same BWP-limited occasions, not stale PHR.'),
 },
 'demand':{
 'ref_before_backlog_fraction':('fraction','fraction_samples','Independently observed matched new-payload backlog fraction before/alternate selection.'),
 'ref_after_backlog_fraction':('fraction','fraction_samples','Independently observed matched new-payload backlog fraction in affected selection.'),
 'bwp_ceiling_backlogged':('flag','bool','Independent actual new UL payload backlog at each matched restricted-width opportunity.'),
 'contrib_eligible_seconds':('s','num','Independently observed matched eligible carrier contribution time.'),
 'contrib_backlogged_seconds':('s','num','Independent actual sustained new UL payload backlog during intended carrier exposure.'),
 'device_supported_backlog_seconds':('s','num','Independently matched supported cohort actual backlogged time.'),
 'device_supported_seconds':('s','num','Independent eligible supported-cohort active time.'),
 'device_lacking_backlog_seconds':('s','num','Independently matched affected lacking cohort backlogged time.'),
 'device_lacking_seconds':('s','num','Independent eligible lacking cohort active time.'),
 },
 'interf':{
 'ref_before_interference_dbm':('dBm','rsrp','Independent matched calibrated interference before/alternate reference selection.'),
 'ref_after_interference_dbm':('dBm','rsrp','Independent matched calibrated interference in affected selection.'),
 },
 'cap':{
 'layers_supported':('layer','integer_vector','Actual supported effective PUSCH layer ceiling for exact configuration and UE occasion.'),
 'spatial_supported_layers':('layer','integer_vector','Actual effective supported maximum layers on exact channel/resources.'),
 'bwp_supported_prbs':('prb','integer_vector','Actual supported usable width for intended matched bandwidth/numerology combination.'),
 'ca_state_carrier':('token','token','Exact additional UL carrier/combination in scoped capability evidence.'),
 'ca_state_supported':('flag','bool','Actual effective capability supports intended additional UL carrier.'),
 'ca_requested_combo':('token','token','Exact requested UL carrier combination or required UL feature identity.'),
 'ca_capability_known':('flag','bool','Actual complete decoded negotiated applicable capability, missing metadata is unknown.'),
 'ca_combination_supported':('flag','bool','Actual known support for exact requested combination/feature, false is explicit unsupported.'),
 'ca_ref_combo':('token','token','Exact effective reference combination supported by independently matched alternate cohort.'),
 'ca_ref_supported':('flag','bool','Actual reference cohort supports the effective additional UL combination, independently verified.'),
 'ca_ref_affected_supported':('flag','bool','Actual affected cohort support of same reference combination, explicitly known.'),
 'device_feature_definition':('token','token','Same ordered actual feature vector convention as reference requirements.'),
 'device_actual_features':('integer','integer_vector','Actual negotiated feature vector: usable bandwidth PRBs, scheduled layers, modulation order, binary applicable feature support.'),
 'device_capability_known':('flag','bool','Complete independently decoded actual UE effective feature support at exact combination.'),
 'device_cohort_feature_matched':('flag','bool','Independent supported/lacking distinction for identical reference feature; otherwise matched device/path/RF/demand strata.'),
 },
 'beam':{'spatial_beam_matched':('flag','bool','Actual effective UL beam/precoder receive context and comparable candidate channel observations independently matched.')},
 'ctrl':{
 'timing_expired':('binary','binary_vector','Resolved actual applicable time-alignment expiry state per paired affected occasion.'),
 'timing_state_qualified':('flag','bool','Actual applicable alignment state and independently paired receiver timing observation known.'),
 'timing_normal_issued':('count','int','Independent actual distinct issued grant count under qualified normal timing.'),
 'timing_abnormal_issued':('count','int','Independent actual distinct issued grant count under qualified abnormal timing.'),
 },
 'sync':{
 'timing_error_us':('us','bounded_numeric_vector','Absolute calibrated receiver arrival timing residual per paired PUSCH occasion.'),
 'timing_uncertainty_us':('us','num','Conservative receiver timing observation uncertainty bound.'),
 'timing_normal_issued':('count','int','Independent same qualified normal timing issued-grant count.'),
 'timing_abnormal_issued':('count','int','Independent same qualified abnormal timing/expiry issued-grant count.'),
 'timing_strata_qualified':('flag','bool','Actual abnormal/normal timing or expiry classification independently verified despite timing uncertainty.'),
 },
 'rate':{
 'rep_cost_useful_bytes':('bytes','int','Distinct successfully delivered new useful bytes in identical total repeat/resource accounting.'),
 'contrib_bytes':('bytes','int','Actual independently observed distinct useful new payload from additional carrier; known zero permitted only complete capture.'),
 'contrib_expected_bps':('bit/s','num','Independent approved positive expected new-payload contribution for matched intended carrier and demand.'),
 'contrib_eligible_seconds':('s','num','Same observed eligible contribution time at identical payload boundary.'),
 'ca_ref_extra_bytes':('bytes','int','Distinct new useful payload contributed by actually used additional reference carrier, not theoretical capability.'),
 'ca_ref_total_bytes':('bytes','int','Distinct total useful bytes in same reference exposure, includes extra payload without duplication.'),
 'ca_ref_seconds':('s','num','Actual eligible matched reference active seconds.'),
 'device_supported_bytes':('bytes','int','Independently matched supported-feature cohort distinct delivered useful bytes.'),
 'device_supported_seconds':('s','num','Matched supported cohort eligible active seconds.'),
 'device_lacking_bytes':('bytes','int','Affected lacking-feature cohort distinct delivered useful bytes on same boundary.'),
 'device_lacking_seconds':('s','num','Matched affected lacking cohort eligible active seconds.'),
 },
}
for code,fields in DEFS.items():
    FIELDS.setdefault(code,{}).update({k:v[:2] for k,v in fields.items()})
for name,codes in GROUPS.items():
    for code in codes:FIELDS[code].update({name+'_context':('token','token'),name+'_lineage':('token','token'),name+'_complete':('flag','bool')})

BY_UNIT={
 'srs-quality':('throughput_drop','srs_observation_poor','srs_pusch_disparity','demand_present'),
 'channel-aging':('throughput_drop','channel_variation_high','estimate_age_error','first_tx_bler_high','demand_present'),
 'pathloss-reference':('throughput_drop','pathloss_rs_mismatch','reference_switch_align','demand_present'),
 'ul-rank-low':('throughput_drop','layers_below_viable','spatial_channel_viable','demand_present'),
 'pusch-repetition':('throughput_drop','repetition_used','repetition_resource_cost','demand_present'),
 'timing-alignment':('throughput_drop','arrival_timing_anomaly','timing_failure_alignment','demand_present'),
 'narrow-ul-bwp':('throughput_drop','active_bwp_narrow','bwp_allocation_ceiling','actual_ue_backlog'),
 'ul-ca-inactive':('throughput_drop','expected_carrier_unavailable','missing_carrier_contribution','demand_present'),
 'ul-ca-unsupported':('throughput_drop','ca_capability_missing','ca_reference_supported','demand_present'),
 'device-capability':('throughput_drop','capability_mismatch','supported_cohort_gap','demand_present'),
}
TARGETS={**prev.TARGETS,**{('nr.ul.'+slug,'symptom' if i==0 else 'e'+str(i)):op
    for slug,ops in BY_UNIT.items() for i,op in enumerate(ops)}}
OP_GROUP={
 'srs_observation_poor':'srs_expected','srs_pusch_disparity':'srs_disparity','channel_variation_high':'channel_variation','estimate_age_error':'estimate_age',
 'pathloss_rs_mismatch':'pathloss_reference','reference_switch_align':'reference_switch','layers_below_viable':'scheduled_layers','spatial_channel_viable':'spatial_viability',
 'repetition_used':'repetition','repetition_resource_cost':'repetition_cost','arrival_timing_anomaly':'arrival_timing','timing_failure_alignment':'timing_failure',
 'active_bwp_narrow':'active_bwp','bwp_allocation_ceiling':'bwp_ceiling','expected_carrier_unavailable':'carrier_state','missing_carrier_contribution':'carrier_contribution',
 'ca_capability_missing':'ca_capability','ca_reference_supported':'ca_reference','capability_mismatch':'device_mismatch','supported_cohort_gap':'device_cohort',
}
REQUIRED={**prev.REQUIRED,**{op:{'ctx',*GROUPS[g]} for op,g in OP_GROUP.items()}}
METRICS={**prev.METRICS,**{op:'ul_'+op for op in OP_GROUP}}

def _group(b,name,fields,phases=PHASES):
    b.context(*phases,baseline_normal='baseline' in phases)
    codes=GROUPS[name]
    _paired_context(b,*[(c,name+'_context') for c in codes],phases=phases)
    seen=set()
    return [list(_joined_bins(b,p,codes,name,fields,seen)) for p in phases]

def _current(b,name,fields):return _group(b,name,fields,('current',))[0]
def _share(b,values,key):return prev._shares(b,values,key)
def _med(v):return prev._med(v)
def _m(v,u='fraction'):return _metric(v,u)
def _limit(b,k):return _q(b.criteria[k])
def _vec(b,*v):ul._vectors(b,*v)
def _delta(a,c):return prev._delta(a,c)
def _sustain(b,flags,detail,key):return ul._sustained(b,flags,{key:detail})
def _rel_drop(a,c,label):return _ratio(c-a,c,label)
def _support(b,v):ul._support(b,v)

def _srs_poor(b):
    fields={'conf':['srs_expected_occasions','srs_expected_applicable'],'sound':['srs_expected_occasions','srs_usable_occasions','srs_degraded_occasions','srs_confirmed_missing','srs_unresolved_occasions']}
    vals=[]
    for row in _current(b,'srs_expected',fields):
        c,s=row['conf'],row['sound'];n=s['srs_expected_occasions'];d=s['srs_degraded_occasions'];m=s['srs_confirmed_missing']
        _require(c['srs_expected_applicable'] and n==c['srs_expected_occasions']>=b.criteria['min_events_per_bin'] and
                 s['srs_unresolved_occasions']==0 and n==s['srs_usable_occasions']+d+m,'expected sounding eligibility or actual distinct outcomes unresolved')
        vals.append(_ratio(d+m,n,'actual expected eligible SRS',bounded=True))
    return _sustain(b,[v>=_limit(b,'srs_poor_floor') for v in vals],[_m(v) for v in vals],'poor_or_confirmed_missing_srs_share')

def _srs_disparity(b):
    fields={'rf':['srs_actual_pusch_sinr_db'],'sched':['srs_prediction_occasions'],'sound':['srs_predicted_pusch_sinr_db','srs_prediction_valid']}
    vals=[]
    for row in _current(b,'srs_disparity',fields):
        p=row['sound'];a,c=p['srs_predicted_pusch_sinr_db'],row['rf']['srs_actual_pusch_sinr_db'];_vec(b,a,c)
        _require(p['srs_prediction_valid'] and len(a)==row['sched']['srs_prediction_occasions'],'actual applied sounding comparator or paired PUSCH observations unresolved')
        vals.append(_fraction_true([abs(x)>=_limit(b,'srs_prediction_error_db') for x in _delta(a,c)]))
    return _share(b,vals,'material_sounding_prediction_error_share')

def _variation(b):
    fields={c:['variation_similarity','variation_lag_ms'] for c in ('rf','sound')};med=[];lags=set()
    for rows in _group(b,'channel_variation',fields):
        vals=[]
        for row in rows:
            f,s=row['rf'],row['sound'];a,c=f['variation_similarity'],s['variation_similarity'];_vec(b,a,c)
            _require(a==c and f['variation_lag_ms']==s['variation_lag_ms']>0,'channel pair similarity/lag does not reconcile')
            lags.add(f['variation_lag_ms']);vals.extend(1-_q(x) for x in a)
        med.append(_med(vals))
    _require(len(lags)==1,'channel estimate-pair time lag differs across phases')
    return ul._change(b,*med,'channel_variation_increase','fraction')

def _age(b):
    fields={'sound':['age_early_ms','age_late_ms','age_early_pred_sinr_db','age_late_pred_sinr_db','age_applied_estimate_known'],
            'rf':['age_early_rx_sinr_db','age_late_rx_sinr_db'],
            'sched':['age_early_first','age_late_first','age_resources_matched'],
            'harq':['age_'+k+'_'+p for k in ('early','late') for p in ('ok','fail','dtx','unresolved')]}
    flags=[];details=[]
    for row in _current(b,'estimate_age',fields):
        p,f,s,h=(row[k] for k in ('sound','rf','sched','harq'));vals=[]
        _require(p['age_applied_estimate_known'] and s['age_resources_matched'],'actual applied estimate or matched resource strata unresolved')
        for k in ('early','late'):
            a,x,y=p['age_'+k+'_ms'],p['age_'+k+'_pred_sinr_db'],f['age_'+k+'_rx_sinr_db'];_vec(b,a,x,y)
            ok,fail,dtx,u=(h['age_'+k+'_'+p] for p in ('ok','fail','dtx','unresolved'))
            _require(u==0 and ok+fail+dtx==s['age_'+k+'_first'] and len(a)==ok+fail>=b.criteria['min_events_per_bin'],
                     'first-transmission outcome strata unresolved')
            vals.append((_med(a),_med([abs(v) for v in _delta(x,y)]),_ratio(fail,ok+fail,'actual transmitted first attempts',bounded=True)))
        (age0,e0,bl0),(age,e,bl)=vals
        _require(age>age0,'late stratum is not older than early reference')
        flags.append(age-age0>=_limit(b,'estimate_age_gap_ms') and (e-e0>=_limit(b,'srs_prediction_error_db') or bl-bl0>=_limit(b,'bler_increase')))
        details.append({'age_difference':_m(age-age0,'ms'),'prediction_error_increase':_m(e-e0,'dB'),'first_bler_increase':_m(bl-bl0)})
    return _sustain(b,flags,details,'matched_age_strata')

def _ref_mismatch(b):
    fields={'conf':['ref_selected_identity','ref_selection_authorized'],'power':['ref_selected_identity','ref_selected_loss_change_db'],
            'rf':['ref_serving_loss_change_db','ref_serving_link_qualified']}
    vals=[]
    for row in _current(b,'pathloss_reference',fields):
        c,p,f=(row[k] for k in ('conf','power','rf'));a,z=p['ref_selected_loss_change_db'],f['ref_serving_loss_change_db'];_vec(b,a,z)
        _require(c['ref_selection_authorized'] and f['ref_serving_link_qualified'] and c['ref_selected_identity']==p['ref_selected_identity'],
                 'actual reference identity or relevant calibrated serving link unresolved')
        vals.append(_fraction_true([abs(v)>=_limit(b,'reference_disparity_db') for v in _delta(a,z)]))
    return _share(b,vals,'material_reference_serving_link_disparity_share')

def _ref_switch(b):
    fields={'conf':['ref_before_identity','ref_after_identity','ref_switch_qualified'],
            'demand':['ref_before_backlog_fraction','ref_after_backlog_fraction'],
            'interf':['ref_before_interference_dbm','ref_after_interference_dbm'],
            'power':['ref_before_residual_db','ref_after_residual_db'],'rf':['ref_before_sinr_db','ref_after_sinr_db']}
    vals=[]
    for row in _current(b,'reference_switch',fields):
        c,d,i,p,f=(row[k] for k in ('conf','demand','interf','power','rf'))
        a,z=p['ref_before_residual_db'],p['ref_after_residual_db'];x,y=f['ref_before_sinr_db'],f['ref_after_sinr_db']
        q,q1=d['ref_before_backlog_fraction'],d['ref_after_backlog_fraction'];n,n1=i['ref_before_interference_dbm'],i['ref_after_interference_dbm']
        _vec(b,a,z,x,y,q,q1,n,n1)
        _require(c['ref_switch_qualified'] and c['ref_before_identity']!=c['ref_after_identity'] and
                 all(abs(v)<=_limit(b,'signal_stability_db') for v in _delta(n,n1)) and
                 all(abs(v)<=_limit(b,'cohort_backlog_tolerance') for v in _delta(q,q1)),
                 'actual reference selection strata or independent demand/interference comparator unresolved')
        vals.append(_fraction_true([abs(_q(v))-abs(_q(u))>=_limit(b,'power_residual_db') or _q(w)-_q(t)>=_limit(b,'rx_quality_drop_db')
                                   for u,v,w,t in zip(a,z,x,y)]))
    return _share(b,vals,'reference_conditioned_impairment_share')

def _rank(b):
    vals=[]
    for row in _current(b,'scheduled_layers',{'cap':['layers_supported'],'sched':['layers_actual','layers_viable']}):
        a,v,m=row['sched']['layers_actual'],row['sched']['layers_viable'],row['cap']['layers_supported'];_vec(b,a,v,m)
        _require(all(1<=x<=z<=8 and 1<=y<=z for x,y,z in zip(a,v,m)),'actual, viable and supported layer ceilings inconsistent')
        vals.append(_fraction_true([y>x for x,y in zip(a,v)]))
    return _share(b,vals,'actual_layers_below_verified_viable_share')

def _spatial(b):
    fields={'beam':['spatial_beam_matched'],'cap':['spatial_supported_layers'],'rf':['spatial_min_layer_sinr_db','spatial_current_layers'],
            'sound':['spatial_candidate_layers','spatial_channel_qualified']}
    vals=[]
    for row in _current(b,'spatial_viability',fields):
        f,s,c=row['rf'],row['sound'],row['cap'];a,v,m,q=f['spatial_current_layers'],s['spatial_candidate_layers'],c['spatial_supported_layers'],f['spatial_min_layer_sinr_db'];_vec(b,a,v,m,q)
        _require(row['beam']['spatial_beam_matched'] and s['spatial_channel_qualified'] and all(1<=x<=z<=8 and 1<=y<=z for x,y,z in zip(a,v,m)),
                 'actual beam, candidate spatial channel or supported layer envelope unresolved')
        vals.append(_fraction_true([y>x and _q(s)>=_limit(b,'spatial_min_sinr_db') for x,y,s in zip(a,v,q)]))
    return _share(b,vals,'qualified_additional_layer_viability_share')

def _rep_used(b):
    fields={'conf':['rep_eligible_payloads','rep_config_applicable'],'sched':['rep_eligible_payloads','rep_repeated_payloads','rep_observed_occasions'],
            'harq':['rep_repeated_payloads','rep_observed_occasions','rep_unresolved_occasions']}
    vals=[]
    for row in _current(b,'repetition',fields):
        c,s,h=(row[k] for k in ('conf','sched','harq'));n=s['rep_eligible_payloads'];k=s['rep_repeated_payloads'];r=s['rep_observed_occasions']
        _require(n==c['rep_eligible_payloads']>=b.criteria['min_events_per_bin'] and k==h['rep_repeated_payloads']<=n and
                 r==h['rep_observed_occasions']>=k and h['rep_unresolved_occasions']==0 and (k>0 or r==0),
                 'distinct configured repetition groups or occasions do not reconcile')
        _require(c['rep_config_applicable'] or r==0,'actual configured repetition observed but applicable configuration unresolved')
        vals.append(_ratio(k,n,'eligible distinct payloads',bounded=True))
    return _sustain(b,[v>=_limit(b,'repetition_share_floor') for v in vals],[_m(v) for v in vals],'verified_repeated_payload_share')

def _rep_cost(b):
    fields={'harq':['rep_cost_'+k for k in ('new','retx','repetition','other','unresolved')],
            'rate':['rep_cost_useful_bytes'],'sched':['rep_cost_total']}
    flags=[];details=[]
    for cur,ref in zip(*_group(b,'repetition_cost',fields)):
        vals=[]
        for row in (cur,ref):
            h,s,r=(row[k] for k in ('harq','sched','rate'));n=s['rep_cost_total'];a,t,c,o,u=(h['rep_cost_'+k] for k in ('new','retx','repetition','other','unresolved'))
            _require(n>c and c+t+a+o==n and u==0,'resource partition or non-repetition denominator unresolved')
            vals.append((_ratio(c,n,'total repetition resource',bounded=True),_ratio(t,n-c,'nonrep resource',bounded=True),
                         _ratio(r['rep_cost_useful_bytes'],n,'total resource'),_ratio(r['rep_cost_useful_bytes'],n-c,'nonrep resource')))
        (share,retx,eff,other),(share0,retx0,eff0,other0)=vals
        _require(abs(retx-retx0)<=_limit(b,'retx_context_stability'),'HARQ share among nonrepetition resources not comparable')
        drop=_rel_drop(eff,eff0,'baseline useful efficiency');resid=_ratio(abs(other-other0),other0,'baseline nonrepetition efficiency')
        flags.append(share-share0>=_limit(b,'repetition_share_floor') and drop>=_limit(b,'payload_efficiency_drop') and resid<=_limit(b,'symbol_efficiency_stability'))
        details.append({'repetition_resource_share_increase':_m(share-share0),'total_payload_efficiency_drop':_m(drop),'nonrep_efficiency_residual':_m(resid)})
    return _sustain(b,flags,details,'repetition_resource_decomposition')

def _arrival(b):
    fields={'conf':['timing_error_limit_us','timing_context_valid'],'ctrl':['timing_expired','timing_state_qualified'],
            'sync':['timing_error_us','timing_uncertainty_us']}
    vals=[]
    for row in _current(b,'arrival_timing',fields):
        c,t,s=(row[k] for k in ('conf','ctrl','sync'));a,z=s['timing_error_us'],t['timing_expired'];_vec(b,a,z)
        lim=c['timing_error_limit_us'];unc=s['timing_uncertainty_us']
        _require(c['timing_context_valid'] and t['timing_state_qualified'] and lim>0 and unc<=_limit(b,'timing_uncertainty_max_us'),
                 'actual applicable timing observation or uncertainty unresolved')
        _require(all(exp or _q(error)-unc>lim or _q(error)+unc<=lim for error,exp in zip(a,z)),
                 'timing error straddles qualified boundary')
        vals.append(_fraction_true([bool(exp) or _q(error)-unc>lim for error,exp in zip(a,z)]))
    return _share(b,vals,'actual_abnormal_arrival_or_expiry_share')

def _timing_loss(b):
    fields={c:['timing_normal_issued','timing_abnormal_issued'] for c in ('ctrl','sched','sync')}
    fields['sched']+=['timing_grant_context_matched'];fields['sync']+=['timing_strata_qualified']
    fields['harq']=['timing_'+k+'_'+p for k in ('normal','abnormal') for p in ('ok','fail','missing','unresolved')]
    vals=[]
    for row in _current(b,'timing_failure',fields):
        c,s,y,h=(row[k] for k in ('ctrl','sched','sync','harq'));rates=[]
        _require(y['timing_strata_qualified'] and s['timing_grant_context_matched'],'actual timing strata or independently verified grant context unresolved')
        for k in ('normal','abnormal'):
            n=s['timing_'+k+'_issued'];a,f,m,u=(h['timing_'+k+'_'+p] for p in ('ok','fail','missing','unresolved'))
            _require(n==c['timing_'+k+'_issued']==y['timing_'+k+'_issued']>=b.criteria['min_events_per_bin'] and n==a+f+m and u==0,
                     'actual issued-grant outcome population does not reconcile')
            rates.append(_ratio(f+m,n,'verified issued grants',bounded=True))
        vals.append(rates[1]-rates[0])
    return _sustain(b,[v>=_limit(b,'timing_loss_excess') for v in vals],[_m(v) for v in vals],'abnormal_timing_failure_excess')

def _bwp(b):
    fields={'cap':['bwp_supported_prbs'],'conf':['bwp_intended_prbs','bwp_configured_active_prbs','bwp_config_applicable'],
            'sched':['bwp_actual_prbs']}
    vals=[]
    for row in _current(b,'active_bwp',fields):
        c,s,k=row['conf'],row['sched'],row['cap'];a,e,z,m=s['bwp_actual_prbs'],c['bwp_intended_prbs'],c['bwp_configured_active_prbs'],k['bwp_supported_prbs'];_vec(b,a,e,z,m)
        _require(c['bwp_config_applicable'] and a==z and all(0<x<=maxv and 0<y<=maxv for x,y,maxv in zip(a,e,m)),
                 'actual active BWP identity, intended supported width or active config mismatch')
        vals.append(_fraction_true([_rel_drop(x,y,'supported intended width')>=_limit(b,'bwp_width_deficit') for x,y in zip(a,e)]))
    return _share(b,vals,'material_active_bwp_resource_deficit_share')

def _bwp_ceiling(b):
    fields={'demand':['bwp_ceiling_backlogged'],'power':['bwp_ceiling_margin_db'],'rf':['bwp_ceiling_sinr_db'],
            'sched':['bwp_ceiling_available_prbs','bwp_ceiling_allocated_prbs']}
    vals=[]
    for row in _current(b,'bwp_ceiling',fields):
        d,p,f,s=(row[k] for k in ('demand','power','rf','sched'));a,z,pwr,q=s['bwp_ceiling_allocated_prbs'],s['bwp_ceiling_available_prbs'],p['bwp_ceiling_margin_db'],f['bwp_ceiling_sinr_db'];_vec(b,a,z,pwr,q)
        _require(d['bwp_ceiling_backlogged'],'independent actual backlog on width-constrained occasions not qualified')
        util=[_ratio(x,y,'actual active BWP bandwidth',bounded=True) for x,y in zip(a,z)]
        vals.append(_fraction_true([v>=_limit(b,'bwp_ceiling_fraction') and _q(m)>=_limit(b,'bwp_margin_min_db') and _q(q)>=_limit(b,'spatial_min_sinr_db') for v,m,q in zip(util,pwr,q)]))
    return _share(b,vals,'qualified_bwp_ceiling_with_rf_power_headroom_share')

def _carrier_state(b):
    fields={'cap':['ca_state_carrier','ca_state_supported'],'conf':['ca_expected_carrier','ca_carrier_intended'],
            'sched':['ca_state_carrier','ca_state_eligible_seconds','ca_state_unavailable_seconds']}
    vals=[]
    for row in _current(b,'carrier_state',fields):
        k,c,s=(row[x] for x in ('cap','conf','sched'))
        _require(k['ca_state_carrier']==c['ca_expected_carrier']==s['ca_state_carrier'],'additional UL carrier identity mismatch')
        share=_ratio(s['ca_state_unavailable_seconds'],s['ca_state_eligible_seconds'],'eligible additional carrier exposure',bounded=True)
        vals.append(share if k['ca_state_supported'] and c['ca_carrier_intended'] else Fraction(0))
    return _sustain(b,[v>=_limit(b,'carrier_unavailable_floor') for v in vals],[_m(v) for v in vals],'intended_supported_carrier_unavailability')

def _carrier_contrib(b):
    fields={'conf':['contrib_expected_carrier','contrib_intended'],'demand':['contrib_eligible_seconds','contrib_backlogged_seconds'],
            'rate':['contrib_bytes','contrib_expected_bps','contrib_eligible_seconds'],'sched':['contrib_carrier','contrib_eligible_seconds']}
    flags=[];details=[]
    for row in _current(b,'carrier_contribution',fields):
        c,d,r,s=(row[k] for k in ('conf','demand','rate','sched'));sec=r['contrib_eligible_seconds'];exp=r['contrib_expected_bps']
        _require(c['contrib_expected_carrier']==s['contrib_carrier'] and sec==d['contrib_eligible_seconds']==s['contrib_eligible_seconds']>0 and exp>0,
                 'exact carrier or independent expected/exposure accounting unresolved')
        backlog=_ratio(d['contrib_backlogged_seconds'],sec,'eligible backlogged time',bounded=True)
        ratio=_ratio(8*r['contrib_bytes']/sec,exp,'independent expected carrier contribution')
        flags.append(c['contrib_intended'] and backlog>=_limit(b,'backlog_time_fraction_floor') and ratio<=_limit(b,'carrier_contribution_ratio_max'))
        details.append(_m(ratio))
    return _sustain(b,flags,details,'actual_to_expected_additional_carrier_rate')

def _ca_missing(b):
    rows=_current(b,'ca_capability',{'cap':['ca_requested_combo','ca_capability_known','ca_combination_supported']})
    ident=set();flags=[]
    for row in rows:
        c=row['cap'];_require(c['ca_capability_known'],'actual complete decoded combination capability unavailable')
        ident.add(c['ca_requested_combo']);flags.append(not c['ca_combination_supported'])
    _require(len(ident)==1,'requested exact UL combination changes within comparison')
    return ul._sustained(b,flags,{'explicit_unsupported_bin_fraction':_m(_fraction_true(flags))})

def _ca_ref(b):
    fields={'cap':['ca_ref_combo','ca_ref_supported','ca_ref_affected_supported'],'conf':['ca_reference_expected_combination','ca_reference_depends_on_combo'],
            'rate':['ca_ref_extra_bytes','ca_ref_total_bytes','ca_ref_seconds']}
    flags=[];details=[]
    for row in _current(b,'ca_reference',fields):
        k,c,r=(row[x] for x in ('cap','conf','rate'))
        _require(k['ca_ref_combo']==c['ca_reference_expected_combination'] and r['ca_ref_seconds']>0,'reference combination or eligible rate exposure unresolved')
        share=_ratio(r['ca_ref_extra_bytes'],r['ca_ref_total_bytes'],'distinct reference payload',bounded=True)
        flags.append(k['ca_ref_supported'] and not k['ca_ref_affected_supported'] and c['ca_reference_depends_on_combo'] and share>=_limit(b,'reference_carrier_share_floor'))
        details.append({'reference_extra_payload_share':_m(share),'reference_rate':_m(8*r['ca_ref_total_bytes']/r['ca_ref_seconds'],'bit/s')})
    return _sustain(b,flags,details,'matched_reference_combination')

def _device_mismatch(b):
    fields={'cap':['device_feature_definition','device_actual_features','device_capability_known'],
            'conf':['device_feature_definition','device_reference_requirements','device_reference_qualified']}
    flags=[];details=[]
    for row in _current(b,'device_mismatch',fields):
        k,c=row['cap'],row['conf'];a,v=k['device_actual_features'],c['device_reference_requirements']
        _require(k['device_capability_known'] and c['device_reference_qualified'] and k['device_feature_definition']==c['device_feature_definition'] and
                 len(a)==len(v)==4 and all(1<=x[0]<=10000 and 1<=x[1]<=8 and x[2] in (2,4,6,8,10) and x[3] in (0,1) for x in (a,v)),
                 'actual negotiated feature or qualified reference requirement vector unresolved')
        gaps=[x<y for x,y in zip(a,v)];flags.append(any(gaps));details.append(gaps)
    return _sustain(b,flags,details,'missing_reference_feature_vector')

def _device_cohort(b):
    fields={'cap':['device_cohort_feature_matched'],'demand':['device_supported_seconds','device_supported_backlog_seconds','device_lacking_seconds','device_lacking_backlog_seconds'],
            'rate':['device_supported_seconds','device_lacking_seconds','device_supported_bytes','device_lacking_bytes'],
            'rf':['device_supported_sinr_db','device_lacking_sinr_db']}
    rows=_current(b,'device_cohort',fields);flags=[];details=[]
    b.context(*PHASES,baseline_normal=True);b.matched('rate',['payload_definition','time_definition'])
    cur,ref=(_paired_rate(b,p) for p in PHASES)
    affected_drop=ref-cur
    for row in rows:
        k,d,r,f=(row[x] for x in ('cap','demand','rate','rf'));a,c=f['device_supported_sinr_db'],f['device_lacking_sinr_db'];_support(b,a);_support(b,c)
        _require(k['device_cohort_feature_matched'] and abs(_med(a)-_med(c))<=_limit(b,'signal_stability_db'),
                 'feature-specific matched independent supported/lacking cohort RF comparison unresolved')
        rates=[];backlogs=[]
        for p in ('supported','lacking'):
            sec=r['device_'+p+'_seconds'];_require(sec==d['device_'+p+'_seconds']>0,'independent cohort exposure differs')
            backlogs.append(_ratio(d['device_'+p+'_backlog_seconds'],sec,'eligible cohort exposure',bounded=True))
            rates.append(_ratio(8*r['device_'+p+'_bytes'],sec,'eligible cohort exposure'))
        _require(min(backlogs)>=_limit(b,'backlog_time_fraction_floor') and abs(backlogs[0]-backlogs[1])<=_limit(b,'cohort_backlog_tolerance'),
                 'supported vs lacking cohort demand not comparable')
        gap=rates[0]-rates[1];relative=_ratio(gap,rates[0],'positive supported cohort reference')
        # The scoped lacking cohort must reproduce affected rate; descriptive
        # matched gap, not a causal counterfactual or extrapolated capability.
        _require(cur>0 and _ratio(abs(rates[1]-cur),cur,'affected scoped rate')<=_limit(b,'symbol_efficiency_stability'),
                 'affected rate and lacking-capability cohort do not reconcile')
        portion=_ratio(gap,affected_drop,'positive affected decline') if affected_drop>0 else Fraction(0)
        flags.append(affected_drop>0 and relative>=_limit(b,'throughput_drop_fraction') and portion>=_limit(b,'device_gap_portion_floor'))
        details.append({'supported_rate':_m(rates[0],'bit/s'),'lacking_rate':_m(rates[1],'bit/s'),'relative_cohort_gap':_m(relative),'gap_to_observed_decline':_m(portion)})
    return _sustain(b,flags,details,'matched_feature_cohort_gap')

CALCULATORS={**prev.CALCULATORS,
 'srs_observation_poor':_srs_poor,'srs_pusch_disparity':_srs_disparity,'channel_variation_high':_variation,'estimate_age_error':_age,
 'pathloss_rs_mismatch':_ref_mismatch,'reference_switch_align':_ref_switch,'layers_below_viable':_rank,'spatial_channel_viable':_spatial,
 'repetition_used':_rep_used,'repetition_resource_cost':_rep_cost,'arrival_timing_anomaly':_arrival,'timing_failure_alignment':_timing_loss,
 'active_bwp_narrow':_bwp,'bwp_allocation_ceiling':_bwp_ceiling,'expected_carrier_unavailable':_carrier_state,
 'missing_carrier_contribution':_carrier_contrib,'ca_capability_missing':_ca_missing,'ca_reference_supported':_ca_ref,
 'capability_mismatch':_device_mismatch,'supported_cohort_gap':_device_cohort,
}
FAMILY=dict(prev.FAMILY,definition_version='0.8.0',definition_schema='calculation-definition-v035',snapshot_schema='calculation-snapshot-v035',
            target_map=TARGETS,required_map=REQUIRED,metrics=METRICS,fields=FIELDS,calculators=CALCULATORS)

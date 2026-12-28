"""Complete HARQ: persistent/cohort differences, denominator/trace integrity and model residual."""
from .harq_calculation import *
from .calculation_v065 import R as PREVIOUS
R=Registry(66,PREVIOUS)

R.hypothesis('chronic-cluster',dict(eligible=10,failed=1,reference_eligible=10,reference_failed=1,
    expected_windows=10,observed_windows=10,adverse_windows=1,independent_windows=1,control_windows=10,control_adverse=1,
    cluster_scope_matched=1,config_history_complete=1,flow_scope_matched=1,cohort_matched=1,traffic_matched=1,
    capture_complete=1,selection_qualified=1),
    dict(failed=8,adverse_windows=8,independent_windows=8))
def chronic(x,c):return x.expected_windows>=c.min_events and x.observed_windows==x.expected_windows and x.adverse_windows<=x.observed_windows
def chronic_share(x,c):return x.adverse_windows/x.observed_windows
R.add('chronic-cluster',1,lambda x,c:increased(x,c) and chronic_share(x,c)>=c.sustained_bin_fraction,
    valid=lambda x,c:ledger(x,c) and chronic(x,c) and x.cluster_scope_matched,
    harq=RATE,hproc='expected_windows:n observed_windows:n adverse_windows:n cluster_scope_matched',
    metrics={'mean_adverse_window_share':('fraction',chronic_share)})
R.add('chronic-cluster',2,lambda x,c:x.independent_windows/x.observed_windows-x.control_adverse/x.control_windows>=c.deficit_increase
      and x.independent_windows==x.adverse_windows and chronic_share(x,c)>=c.sustained_bin_fraction,
    valid=lambda x,c:chronic(x,c) and x.independent_windows<=x.observed_windows and x.control_windows>=c.min_events and x.control_adverse<=x.control_windows
      and x.config_history_complete and x.flow_scope_matched and x.cluster_scope_matched,
    conf='config_history_complete',flow='flow_scope_matched',rf='expected_windows:n observed_windows:n adverse_windows:n independent_windows:n control_windows:n control_adverse:n cluster_scope_matched')
R.add('chronic-cluster',3,lambda x,c:x.cohort_matched and x.traffic_matched and x.selection_qualified,
    valid=lambda x,c:x.capture_complete,cap='cohort_matched',demand='traffic_matched',measurement='capture_complete',survey='selection_qualified')

R.hypothesis('qos-mix',dict(eligible=10,failed=1,reference_eligible=10,reference_failed=1,attributed=10,unknown_attribution=0,
    cohort_matched=1,independent_eligible=10,independent_failed=1,independent_ref_eligible=10,independent_ref_failed=1,
    active_traffic=1,format_context_verified=1,rf_context_verified=1,priority_context_verified=1,device_matched=1,
    packet_size_matched=1,history_complete=1,mixed_tb_unknown=0),
    dict(failed=8,independent_failed=8))
R.add('qos-mix',1,lambda x,c:abs(delta(x,c))>=c.deficit_increase,
    valid=lambda x,c:ledger(x,c) and x.cohort_matched and x.attributed==x.eligible and x.unknown_attribution==0,
    hproc=RATE+' attributed:n unknown_attribution:n',qos='cohort_matched',
    metrics={'mean_qos_failure_rate_difference':('fraction',delta)})
def qos_ind(x,c):return paired_counts(x.independent_eligible,x.independent_failed,x.independent_ref_eligible,x.independent_ref_failed,c)
def qos_delta(x,c):return x.independent_failed/x.independent_eligible-x.independent_ref_failed/x.independent_ref_eligible
R.add('qos-mix',2,lambda x,c:abs(qos_delta(x,c))>=c.deficit_increase,
    valid=lambda x,c:qos_ind(x,c) and x.active_traffic and x.format_context_verified and x.rf_context_verified and x.priority_context_verified,
    demand='active_traffic',qos='priority_context_verified',rf='rf_context_verified',sched='format_context_verified independent_eligible:n independent_failed:n independent_ref_eligible:n independent_ref_failed:n',
    metrics={'mean_independent_qos_difference':('fraction',qos_delta)})
R.add('qos-mix',3,lambda x,c:x.device_matched and x.packet_size_matched and not x.mixed_tb_unknown,
    valid=lambda x,c:x.history_complete and x.unknown_attribution==0 and x.attributed==x.eligible,
    cap='device_matched',hproc='eligible:n attributed:n unknown_attribution:n',measurement='history_complete packet_size_matched',qos='mixed_tb_unknown')

R.hypothesis('mix-normalization',dict(first_total=10,first_bad=1,second_total=10,second_bad=7,ref_first_total=10,ref_first_bad=1,ref_second_total=10,ref_second_bad=7,
    strata_matched=1,complete_inventory=1,device_scope_matched=1,traffic_scope_matched=1),
    dict(first_total=10,first_bad=1,second_total=90,second_bad=63,ref_first_total=90,ref_first_bad=9))
R.add('mix-normalization',1,lambda x,c:abs(raw_mix(x,c))>=c.deficit_increase and mix_shift(x,c)>=c.deficit_increase,
    valid=lambda x,c:qualified_mix(x,c) and x.strata_matched and x.device_scope_matched and x.traffic_scope_matched,
    cap='device_scope_matched',demand='traffic_scope_matched',harq=MIX,measurement='strata_matched',
    metrics={'mean_raw_rate_shift':('fraction',raw_mix),'mean_first_stratum_weight_shift':('fraction',mix_shift)})
R.add('mix-normalization',2,lambda x,c:abs(raw_mix(x,c))>=c.deficit_increase and abs(standardized_mix(x,c))<c.deficit_increase,
    valid=lambda x,c:qualified_mix(x,c) and x.strata_matched and x.complete_inventory,
    harq=MIX,measurement='strata_matched complete_inventory',
    metrics={'mean_standardized_rate_shift':('fraction',standardized_mix)})
R.add('mix-normalization',3,lambda x,c:abs(x.first_bad/x.first_total-x.ref_first_bad/x.ref_first_total)<c.deficit_increase and abs(x.second_bad/x.second_total-x.ref_second_bad/x.ref_second_total)<c.deficit_increase,
    valid=lambda x,c:qualified_mix(x,c) and x.strata_matched and x.complete_inventory,
    harq=MIX,measurement='strata_matched complete_inventory')

# Bounded ledger: reported first-attempt denominator may include repeats and
# ambiguous events; the corrected rate uses only confirmed observed initial CRC.
FIRST='first_total:n first_ok:n first_failed:n first_unknown:n'
REPORTED='reported_total:n reported_failed:n included_repeats:n repeat_failed:n included_unknown:n assumed_failed:n other_ambiguous:n'
def first_ledger(x,c):return x.first_total==x.first_ok+x.first_failed+x.first_unknown and x.first_ok+x.first_failed>=c.min_events
def reported_ledger(x,c):
    return first_ledger(x,c) and x.repeat_failed<=x.included_repeats and x.included_unknown<=x.first_unknown+x.other_ambiguous and x.assumed_failed<=x.included_unknown and x.reported_total==x.first_ok+x.first_failed+x.included_repeats+x.included_unknown and x.reported_failed==x.first_failed+x.repeat_failed+x.assumed_failed
def qualified_rate(x,c):return x.first_failed/(x.first_ok+x.first_failed)
def rate_distortion(x,c):return x.reported_failed/x.reported_total-qualified_rate(x,c)
R.hypothesis('initial-rate-denominator',dict(first_total=10,first_ok=9,first_failed=1,first_unknown=0,reported_total=10,reported_failed=1,included_repeats=0,repeat_failed=0,included_unknown=0,assumed_failed=0,other_ambiguous=0,
    independent_ok=9,independent_failed=1,independent_unknown=0,reference_eligible=10,reference_failed=1,scope_matched=1,inventory_complete=1),
    dict(first_total=12,first_unknown=2,reported_total=22,reported_failed=12,included_repeats=10,repeat_failed=9,included_unknown=2,assumed_failed=2,independent_unknown=2))
R.add('initial-rate-denominator',1,lambda x,c:abs(rate_distortion(x,c))>=c.deficit_increase and x.included_repeats+x.included_unknown>0,
    valid=reported_ledger,hproc=FIRST,measurement=REPORTED,
    metrics={'mean_reported_minus_qualified_rate':('fraction',rate_distortion),'mean_first_unknown_share':('fraction',lambda x,c:x.first_unknown/x.first_total)})
R.add('initial-rate-denominator',2,lambda x,c:abs(rate_distortion(x,c))>=c.deficit_increase,
    valid=lambda x,c:reported_ledger(x,c) and x.scope_matched and x.independent_ok==x.first_ok and x.independent_failed==x.first_failed and x.independent_unknown==x.first_unknown,
    hproc=FIRST,measurement=REPORTED+' independent_ok:n independent_failed:n independent_unknown:n scope_matched',
    metrics={'mean_reconstructed_initial_failure':('fraction',qualified_rate)})
R.add('initial-rate-denominator',3,lambda x,c:abs(qualified_rate(x,c)-x.reference_failed/x.reference_eligible)<c.deficit_increase,
    valid=lambda x,c:first_ledger(x,c) and x.reference_eligible>=c.min_events and x.reference_failed<=x.reference_eligible and x.inventory_complete,
    harq='reference_eligible:n reference_failed:n',measurement=FIRST+' inventory_complete')

R.hypothesis('trace-process-alignment',dict(expected_events=10,captured_events=10,missing_events=0,joined_events=10,unjoined_events=0,apparent_failed=1,
    observed_failed=1,independent_missing=0,clock_offset_ms=0,clock_checked=1,identity_checked=1,coverage_matched=1,
    reconciled_joined=10,qualified_eligible=10,qualified_failed=1,reference_eligible=10,reference_failed=1,
    independent_complete=1,authorized_scope=1),
    dict(captured_events=8,missing_events=2,joined_events=4,unjoined_events=4,apparent_failed=7,independent_missing=2,clock_offset_ms=10,reconciled_joined=8))
TRACE='expected_events:n captured_events:n missing_events:n joined_events:n unjoined_events:n'
def trace_ledger(x,c):return x.expected_events>=c.min_events and x.expected_events==x.captured_events+x.missing_events and x.captured_events==x.joined_events+x.unjoined_events
R.add('trace-process-alignment',1,lambda x,c:(x.missing_events+x.unjoined_events)/x.expected_events>=c.deficit_increase and x.apparent_failed>x.observed_failed,
    valid=lambda x,c:trace_ledger(x,c) and x.observed_failed<=x.joined_events and x.apparent_failed<=x.expected_events,
    hproc='apparent_failed:n observed_failed:n',measurement=TRACE,sync='clock_offset_ms:ms',
    metrics={'mean_unobserved_or_unjoined_share':('fraction',lambda x,c:(x.missing_events+x.unjoined_events)/x.expected_events)})
R.add('trace-process-alignment',2,lambda x,c:x.independent_missing>0 or (x.clock_offset_ms>c.timing_tolerance_ms and x.reconciled_joined>x.joined_events),
    valid=lambda x,c:trace_ledger(x,c) and x.independent_missing==x.missing_events and x.joined_events<=x.reconciled_joined<=x.captured_events and x.clock_checked and x.identity_checked and x.coverage_matched,
    hproc='reconciled_joined:n',measurement=TRACE+' independent_missing:n coverage_matched',sync='clock_offset_ms:ms clock_checked identity_checked')
R.add('trace-process-alignment',3,lambda x,c:abs(x.qualified_failed/x.qualified_eligible-x.reference_failed/x.reference_eligible)<c.deficit_increase,
    valid=lambda x,c:paired_counts(x.qualified_eligible,x.qualified_failed,x.reference_eligible,x.reference_failed,c) and x.independent_complete and x.authorized_scope,
    hproc='qualified_eligible:n qualified_failed:n reference_eligible:n reference_failed:n',measurement='independent_complete authorized_scope')

# Forecast is a supplied, calibrated, held-out prediction envelope, not a model fit.
R.hypothesis('predicted-rf-residual',dict(eligible=10,failed=1,predicted_rate=.1,lower=.05,upper=.25,calibration_verified=1,scope_matched=1,
    heldout=1,format_matched=1,beam_matched=1,resource_matched=1,extrapolation=0,selection_bias=0,capture_complete=1,traffic_matched=1,reference_data_matched=1),
    dict(failed=8))
PRED='predicted_rate:f lower:f upper:f'
def forecast_valid(x,c):return x.eligible>=c.min_events and x.failed<=x.eligible and 0<=x.lower<=x.predicted_rate<=x.upper<=1 and x.calibration_verified
def residual(x,c):return x.failed/x.eligible-x.predicted_rate
def outside(x,c):return (x.failed/x.eligible<x.lower or x.failed/x.eligible>x.upper) and abs(residual(x,c))>=c.deficit_increase
R.add('predicted-rf-residual',1,outside,valid=lambda x,c:forecast_valid(x,c) and x.scope_matched,
    hproc='eligible:n failed:n',measurement='scope_matched',model=PRED+' calibration_verified',
    metrics={'mean_prediction_residual':('fraction',residual)})
R.add('predicted-rf-residual',2,outside,valid=lambda x,c:forecast_valid(x,c) and x.heldout and x.format_matched and x.beam_matched and x.resource_matched,
    beam='beam_matched',hproc='eligible:n failed:n',model=PRED+' calibration_verified heldout',sched='format_matched resource_matched')
R.add('predicted-rf-residual',3,lambda x,c:not(x.extrapolation or x.selection_bias) and x.traffic_matched and x.reference_data_matched,
    valid=lambda x,c:x.capture_complete,demand='traffic_matched',measurement='capture_complete reference_data_matched',model='extrapolation',survey='selection_bias')
FAMILY=R.family

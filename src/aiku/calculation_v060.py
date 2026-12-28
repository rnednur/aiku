"""Change-associated reliability regression and observation-censoring evidence.

The change contrast is descriptive, not a causal estimator without further
assumptions. Censoring is a property of observation, not a service outcome.
"""
from .reliability_calculation import *
from .calculation_v059 import R as PREVIOUS

R=Registry(60,PREVIOUS)

def four_rates(x,c):
    return (min(x.pre_eligible,x.post_eligible,x.control_pre_eligible,x.control_post_eligible)>=c.min_events
        and x.pre_failed<=x.pre_eligible and x.post_failed<=x.post_eligible
        and x.control_pre_failed<=x.control_pre_eligible and x.control_post_failed<=x.control_post_eligible)
def treated_delta(x,c):return x.post_failed/x.post_eligible-x.pre_failed/x.pre_eligible
def control_delta(x,c):return x.control_post_failed/x.control_post_eligible-x.control_pre_failed/x.control_pre_eligible
def contrast(x,c):return treated_delta(x,c)-control_delta(x,c)
def ordered_change(x,c):
    return (0<=x.pre_start_ms<x.pre_end_ms<=x.effective_ms<x.post_start_ms<x.post_end_ms<=x.comparison_end_ms
        and x.pre_end_ms-x.pre_start_ms==x.post_end_ms-x.post_start_ms
        and x.comparison_end_ms<=c.bin_seconds*1000)
def scoped_change(x,c):
    return x.change_record_verified and x.effective_scope_matched and x.control_unchanged and x.control_scope_matched
rate_fields='pre_eligible:n pre_failed:n post_eligible:n post_failed:n control_pre_eligible:n control_pre_failed:n control_post_eligible:n control_post_failed:n'
change_fields='change_record_verified effective_scope_matched control_unchanged control_scope_matched'
time_fields='pre_start_ms:ms pre_end_ms:ms effective_ms:ms post_start_ms:ms post_end_ms:ms comparison_end_ms:ms'
R.hypothesis('regression-change',
    dict(pre_eligible=10,pre_failed=1,post_eligible=10,post_failed=1,control_pre_eligible=10,control_pre_failed=1,control_post_eligible=10,control_post_failed=1,
        change_record_verified=1,effective_scope_matched=1,control_unchanged=1,control_scope_matched=1,
        pre_start_ms=100,pre_end_ms=200,effective_ms=250,post_start_ms=300,post_end_ms=400,comparison_end_ms=500,
        mechanism_matched=1,affected_pre_eligible=10,affected_pre_failed=1,affected_post_eligible=10,affected_post_failed=1,
        control_proc_pre_eligible=10,control_proc_pre_failed=1,control_proc_post_eligible=10,control_proc_post_failed=1,
        changed_resource_exposed=1,control_resource_exposed=0,mechanism_scope_matched=1,
        concurrent_outage=0,competing_change=0,planned_work=0,exposure_matched=1,season_matched=1,definition_matched=1,
        pretrend_compatible=1,history_complete=1),
    dict(post_failed=8,control_post_failed=2,affected_post_failed=7,control_proc_post_failed=2))
R.add('regression-change',1,lambda x,c:treated_delta(x,c)>=c.deficit_increase and contrast(x,c)>=c.deficit_increase,
    valid=lambda x,c:four_rates(x,c) and ordered_change(x,c) and scoped_change(x,c),
    availability='control_unchanged control_scope_matched',conf='change_record_verified effective_scope_matched '+time_fields,
    service=rate_fields,
    metrics={'mean_treated_failure_increase':('fraction',treated_delta),'mean_control_failure_increase':('fraction',control_delta),
        'mean_control_adjusted_failure_increase':('fraction',contrast)})
def procedure_ledger(x,c):
    return (min(x.affected_pre_eligible,x.affected_post_eligible,x.control_proc_pre_eligible,x.control_proc_post_eligible)>=c.min_events
        and x.affected_pre_failed<=x.affected_pre_eligible and x.affected_post_failed<=x.affected_post_eligible
        and x.control_proc_pre_failed<=x.control_proc_pre_eligible and x.control_proc_post_failed<=x.control_proc_post_eligible)
def procedure_delta(x,c):return x.affected_post_failed/x.affected_post_eligible-x.affected_pre_failed/x.affected_pre_eligible
def procedure_contrast(x,c):
    return procedure_delta(x,c)-(x.control_proc_post_failed/x.control_proc_post_eligible-x.control_proc_pre_failed/x.control_proc_pre_eligible)
R.add('regression-change',2,lambda x,c:x.mechanism_matched and x.changed_resource_exposed and not x.control_resource_exposed
      and procedure_delta(x,c)>=c.deficit_increase and procedure_contrast(x,c)>=c.deficit_increase,
    valid=lambda x,c:procedure_ledger(x,c) and x.mechanism_scope_matched and x.change_record_verified and x.effective_scope_matched,
    budget='changed_resource_exposed control_resource_exposed mechanism_scope_matched',
    conf='change_record_verified effective_scope_matched mechanism_matched',
    proc='affected_pre_eligible:n affected_pre_failed:n affected_post_eligible:n affected_post_failed:n control_proc_pre_eligible:n control_proc_pre_failed:n control_proc_post_eligible:n control_proc_post_failed:n',
    metrics={'mean_control_adjusted_procedure_failure_increase':('fraction',procedure_contrast)})
R.add('regression-change',3,lambda x,c:not(x.concurrent_outage or x.competing_change or x.planned_work)
      and x.exposure_matched and x.season_matched and x.definition_matched and x.pretrend_compatible,
    valid=lambda x,c:x.history_complete and x.change_record_verified and x.control_unchanged,
    availability='concurrent_outage control_unchanged',conf='change_record_verified competing_change planned_work',
    demand='exposure_matched',measurement='season_matched definition_matched pretrend_compatible history_complete')

# Explicitly reconciled outcomes in each primary stratum, plus a complete
# comparator. Missing endpoints are never counted as observed failures.
def endpoint_ledger(x,c):
    return (min(x.eligible,x.reference_eligible)>=c.min_events and x.observed==x.succeeded+x.failed
        and x.eligible==x.observed+x.missing and x.missing_as_failure<=x.missing
        and x.apparent_failed==x.failed+x.missing_as_failure
        and x.reference_eligible==x.reference_succeeded+x.reference_failed)
def apparent_excess(x,c):return x.apparent_failed/x.eligible-x.reference_failed/x.reference_eligible
def missing_share(x,c):return x.missing/x.eligible
def observed_failure_share(x,c):return x.failed/x.eligible
def independent_ledger(x,c):
    return (min(x.independent_eligible,x.independent_reference_eligible)>=c.min_events
        and x.independent_eligible==x.eligible and x.independent_reference_eligible==x.reference_eligible
        and x.independent_succeeded+x.independent_failed==x.independent_eligible
        and x.independent_reference_succeeded+x.independent_reference_failed==x.independent_reference_eligible)
def independent_delta(x,c):
    return x.independent_failed/x.independent_eligible-x.independent_reference_failed/x.independent_reference_eligible
R.hypothesis('trace-censoring',
    dict(eligible=10,observed=10,succeeded=9,failed=1,missing=0,missing_as_failure=0,apparent_failed=1,
        reference_eligible=10,reference_succeeded=9,reference_failed=1,cohort_matched=1,reference_complete=1,
        expected_endpoints=10,captured_endpoints=10,dropped_endpoints=0,joined_endpoints=10,unjoined_endpoints=0,
        independent_missing=0,scope_matched=1,inventory_complete=1,clock_offset_ms=0,clock_checked=1,join_checked=1,
        independent_eligible=10,independent_succeeded=9,independent_failed=1,
        independent_reference_eligible=10,independent_reference_succeeded=9,independent_reference_failed=1,
        independent_scope_matched=1,independent_complete=1,active_demand=1,actual_service_loss=0),
    dict(observed=4,succeeded=3,missing=6,missing_as_failure=6,apparent_failed=7,
        captured_endpoints=6,dropped_endpoints=4,joined_endpoints=4,unjoined_endpoints=2,independent_missing=6,clock_offset_ms=10))
R.add('trace-censoring',1,lambda x,c:missing_share(x,c)>=c.deficit_increase and apparent_excess(x,c)>=c.deficit_increase
      and x.missing_as_failure>0,
    valid=lambda x,c:endpoint_ledger(x,c) and x.cohort_matched and x.reference_complete,
    measurement='eligible:n observed:n missing:n missing_as_failure:n cohort_matched reference_complete',
    service='succeeded:n failed:n apparent_failed:n reference_eligible:n reference_succeeded:n reference_failed:n',
    metrics={'mean_missing_endpoint_share':('fraction',missing_share),'mean_apparent_failure_excess':('fraction',apparent_excess),
        'mean_observed_failure_lower_bound':('fraction',observed_failure_share)})
def capture_ledger(x,c):
    return (x.expected_endpoints>=c.min_events and x.expected_endpoints==x.captured_endpoints+x.dropped_endpoints
        and x.captured_endpoints==x.joined_endpoints+x.unjoined_endpoints
        and x.eligible==x.expected_endpoints and x.observed==x.joined_endpoints and x.missing==x.independent_missing
        and x.independent_missing==x.dropped_endpoints+x.unjoined_endpoints)
R.add('trace-censoring',2,lambda x,c:missing_share(x,c)>=c.deficit_increase and
      (x.dropped_endpoints>0 or x.unjoined_endpoints>0 or x.clock_offset_ms>c.timing_tolerance_ms),
    valid=lambda x,c:capture_ledger(x,c) and x.scope_matched and x.inventory_complete and x.clock_checked and x.join_checked,
    measurement='eligible:n observed:n missing:n expected_endpoints:n captured_endpoints:n dropped_endpoints:n joined_endpoints:n unjoined_endpoints:n independent_missing:n scope_matched inventory_complete',
    sync='clock_offset_ms:ms clock_checked join_checked',
    metrics={'mean_unobserved_endpoint_share':('fraction',missing_share)})
R.add('trace-censoring',3,lambda x,c:missing_share(x,c)>=c.deficit_increase and x.active_demand and not x.actual_service_loss
      and independent_delta(x,c)<c.deficit_increase,
    valid=lambda x,c:independent_ledger(x,c) and x.independent_complete and x.independent_scope_matched and x.missing<=x.eligible,
    measurement='eligible:n missing:n independent_scope_matched independent_complete',
    service='reference_eligible:n independent_eligible:n independent_succeeded:n independent_failed:n independent_reference_eligible:n independent_reference_succeeded:n independent_reference_failed:n active_demand actual_service_loss',
    metrics={'mean_independent_failure_increase':('fraction',independent_delta)})
FAMILY=R.family

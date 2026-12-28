"""Mobility trajectory, load steering, model residual and evidence-quality calculations."""
from .mobility_calculation import *
from .calculation_v052 import R as PREVIOUS
R=Registry(53,PREVIOUS)
def paired(x,c):return min(x.attempts,x.ref_attempts)>=c.min_events and x.failures<=x.attempts and x.ref_failures<=x.ref_attempts
def delta(x,c):return x.failures/x.attempts-x.ref_failures/x.ref_attempts
def speedvalid(x,c):return 0<x.elapsed_ms<=c.bin_seconds*1000 and x.distance>=0 and x.speed_floor>0
def speed(x,c):return 1000*x.distance/x.elapsed_ms
def segment(x,c):return 0<=x.enter_ms<x.exit_ms<=c.bin_seconds*1000
def ledger(x,c):return x.attempts>=c.min_events and x.success+x.failures+x.unresolved==x.attempts and x.unresolved==0
def loadvalid(x,c):return min(x.before_capacity,x.after_capacity)>0 and x.before_load<=x.before_capacity and x.after_load<=x.after_capacity
def relief(x,c):return x.before_load/x.before_capacity-x.after_load/x.after_capacity
def modelvalid(x,c):return x.observed_attempts>=c.min_events and x.observed_failures<=x.observed_attempts and 0<=x.predicted_share<=1
def residual(x,c):return x.observed_failures/x.observed_attempts-x.predicted_share
def capture(x,c):return x.expected>=c.min_events and x.observed+x.missing==x.expected

R.hypothesis('fast-mobility',dict(distance=10,elapsed_ms=1000,speed_floor=20,attempts=10,failures=1,ref_attempts=10,ref_failures=1,matched_path=1,enter_ms=100,exit_ms=500,stage_ms=150,
    location_error=2,error_limit=5,capability_matched=1,offered=10,ref_offered=10,load=5,capacity=10,quality=10,ref_quality=10),
    dict(distance=35,failures=8,exit_ms=200))
R.add('fast-mobility',1,lambda x,c:x.matched_path and speed(x,c)>=x.speed_floor and delta(x,c)>=c.deficit_increase,
    valid=combined(speedvalid,paired),mob='attempts:n failures:n ref_attempts:n ref_failures:n',spatial='distance:m elapsed_ms:ms speed_floor:n matched_path',
    metrics={'mean_speed':('m/s',speed),'mean_failure_share_increase':('fraction',delta)})
R.add('fast-mobility',2,lambda x,c:x.matched_path and x.stage_ms>x.exit_ms-x.enter_ms,
    valid=lambda x,c:segment(x,c) and 0<x.stage_ms<=c.bin_seconds*1000,
    mob='matched_path',proc='stage_ms:ms',rf='enter_ms:ms exit_ms:ms',spatial='enter_ms:ms exit_ms:ms',
    metrics={'mean_stage_overrun':('ms',lambda x,c:max(0,x.stage_ms-(x.exit_ms-x.enter_ms)))})
R.add('fast-mobility',3,lambda x,c:x.capability_matched and x.location_error<=x.error_limit and speed(x,c)>=x.speed_floor and x.offered==x.ref_offered and x.load/x.capacity<c.admission_pressure and within(x.quality,x.ref_quality,c.replay_tolerance_db),
    valid=lambda x,c:speedvalid(x,c) and x.capacity>0 and x.load<=x.capacity and min(x.offered,x.ref_offered)>0,
    budget='load:n capacity:n',cap='capability_matched',demand='offered:n ref_offered:n',rf='quality:db ref_quality:db',spatial='distance:m elapsed_ms:ms speed_floor:n location_error:m error_limit:m')

R.hypothesis('corner-transition',dict(near_corner=1,matched_track=1,source_before=12,source_after=10,quality_floor=5,failed=0,enter_ms=100,exit_ms=300,location_error=2,error_limit=5,filter_delay_ms=20,stage_ms=100,target_access_ok=1,eligible=1),
    dict(source_after=0,failed=1,exit_ms=120))
R.add('corner-transition',1,lambda x,c:x.near_corner and x.matched_track and x.failed and x.source_before>=x.quality_floor and x.source_after<x.quality_floor and x.source_before-x.source_after>=c.quality_margin_db,
    mob='failed',rf='source_before:db source_after:db quality_floor:db',spatial='near_corner matched_track')
R.add('corner-transition',2,lambda x,c:x.eligible and x.near_corner and x.matched_track and x.exit_ms-x.enter_ms<c.min_overlap_ms,
    valid=segment,rf='enter_ms:ms exit_ms:ms',spatial='near_corner matched_track',topo='eligible',
    metrics={'mean_overlap_duration':('ms',lambda x,c:x.exit_ms-x.enter_ms)})
R.add('corner-transition',3,lambda x,c:x.near_corner and x.location_error<=x.error_limit and x.target_access_ok and x.stage_ms>x.exit_ms-x.enter_ms and x.filter_delay_ms<=x.stage_ms,
    valid=lambda x,c:segment(x,c) and 0<x.stage_ms<=c.bin_seconds*1000,
    mevent='filter_delay_ms:ms',proc='stage_ms:ms',rach='target_access_ok',spatial='near_corner location_error:m error_limit:m enter_ms:ms exit_ms:ms')

R.hypothesis('corridor-transition',dict(attempts=10,failures=1,ref_attempts=10,ref_failures=1,corridor='corridor-a',direction_matched=1,repeated_passes=4,eligible=1,stage_failures=1,source_available=1,target_available=1,unique=1,independent_passes=4,route_mix_matched=1),
    dict(failures=8,stage_failures=7))
R.add('corridor-transition',1,lambda x,c:x.eligible and x.direction_matched and x.repeated_passes>=c.min_crossings and delta(x,c)>=c.deficit_increase,
    valid=paired,mob='attempts:n failures:n ref_attempts:n ref_failures:n',spatial='corridor:t direction_matched repeated_passes:n',topo='eligible',
    metrics={'mean_corridor_failure_increase':('fraction',delta)})
R.add('corridor-transition',2,lambda x,c:x.direction_matched and x.failures/x.attempts>=c.adverse_floor and x.stage_failures/x.failures>=c.adverse_floor,
    valid=lambda x,c:0<x.attempts and 0<x.failures<=x.attempts and x.stage_failures<=x.failures,
    mob='attempts:n failures:n',proc='stage_failures:n',spatial='corridor:t direction_matched')
R.add('corridor-transition',3,lambda x,c:x.source_available and x.target_available and x.unique and x.route_mix_matched and x.direction_matched and x.independent_passes>=c.min_crossings and delta(x,c)>=c.deficit_increase,
    valid=lambda x,c:paired(x,c) and x.independent_passes<=x.attempts,
    availability='source_available target_available',measurement='unique attempts:n failures:n ref_attempts:n ref_failures:n',spatial='corridor:t direction_matched route_mix_matched',survey='independent_passes:n')

R.hypothesis('load-steering-rejected',dict(attempts=10,success=10,failures=0,unresolved=0,rejected=0,target_load=5,target_capacity=10,target_quality=12,target_floor=5,access_failure=0,steering_intent=1,coverage_trigger=0,policy_refusal=0,load_age_ms=20,load_valid_ms=100),
    dict(success=2,failures=8,rejected=8,target_load=10))
R.add('load-steering-rejected',1,lambda x,c:x.failures/x.attempts>=c.adverse_floor and x.rejected/x.attempts>=c.adverse_floor,
    valid=lambda x,c:ledger(x,c) and x.rejected<=x.failures,
    admission='rejected:n',mob='attempts:n',proc='success:n failures:n unresolved:n')
R.add('load-steering-rejected',2,lambda x,c:x.target_quality>=x.target_floor and x.target_load/x.target_capacity>=c.admission_pressure and x.rejected/x.attempts>=c.adverse_floor and not x.access_failure,
    valid=lambda x,c:x.attempts>=c.min_events and x.rejected<=x.attempts and 0<x.target_capacity and x.target_load<=x.target_capacity,
    admission='rejected:n target_load:n target_capacity:n',proc='attempts:n',rach='access_failure',rf='target_quality:db target_floor:db',
    metrics={'mean_target_occupancy':('fraction',lambda x,c:x.target_load/x.target_capacity)})
R.add('load-steering-rejected',3,lambda x,c:x.steering_intent and not(x.coverage_trigger or x.policy_refusal) and x.load_age_ms<=x.load_valid_ms and x.rejected/x.attempts>=c.adverse_floor,
    valid=lambda x,c:x.load_valid_ms>0 and x.attempts>=c.min_events and x.rejected<=x.attempts,
    budget='load_age_ms:ms',conf='policy_refusal load_valid_ms:ms',measurement='steering_intent coverage_trigger',mob='attempts:n rejected:n')

R.hypothesis('load-steering-ineffective',dict(before_load=9,after_load=5,before_capacity=10,after_capacity=10,expected_relief=.3,offered=10,ref_offered=10,steered=8,retained=8,transfer_expected=8,transfer_delivered=8,mean_residence_ms=400,residence_required_ms=200,accounting_matched=1,target_offered=10,target_delivered=10),
    dict(after_load=9,retained=1,transfer_delivered=1,mean_residence_ms=50))
R.add('load-steering-ineffective',1,lambda x,c:x.steered>=c.min_events and x.offered==x.ref_offered and relief(x,c)<x.expected_relief,
    valid=lambda x,c:loadvalid(x,c) and x.expected_relief>0 and min(x.offered,x.ref_offered)>0,
    budget='before_load:n after_load:n before_capacity:n after_capacity:n expected_relief:f',demand='offered:n ref_offered:n',mob='steered:n',
    metrics={'mean_source_load_relief':('fraction',relief)})
R.add('load-steering-ineffective',2,lambda x,c:x.retained/x.steered<c.adverse_floor and x.transfer_delivered/x.transfer_expected<c.adverse_floor and x.mean_residence_ms<x.residence_required_ms,
    valid=lambda x,c:x.steered>=c.min_events and x.retained<=x.steered and 0<x.transfer_expected and x.transfer_delivered<=x.transfer_expected and x.residence_required_ms>0,
    demand='transfer_expected:n',flow='transfer_delivered:n',mob='steered:n retained:n mean_residence_ms:ms residence_required_ms:ms')
R.add('load-steering-ineffective',3,lambda x,c:x.accounting_matched and x.offered==x.ref_offered and x.target_delivered==x.target_offered and relief(x,c)<x.expected_relief,
    valid=lambda x,c:loadvalid(x,c) and x.expected_relief>0 and min(x.offered,x.ref_offered,x.target_offered)>0 and x.target_delivered<=x.target_offered,
    budget='before_load:n after_load:n before_capacity:n after_capacity:n expected_relief:f',demand='offered:n ref_offered:n',measurement='accounting_matched',service='target_offered:n target_delivered:n')

R.hypothesis('boundary-residual',dict(observed_attempts=10,observed_failures=1,predicted_share=.1,matched_region=1,eligibility_matched=1,event_valid=1,qualified_stage_failures=1,calibrated=1,policy_matched=1,offered=10,ref_offered=10,location_error=2,error_limit=5),
    dict(observed_failures=8,qualified_stage_failures=7))
R.add('boundary-residual',1,lambda x,c:x.matched_region and residual(x,c)>=c.deficit_increase,
    valid=modelvalid,mob='observed_attempts:n observed_failures:n',model='predicted_share:f',spatial='matched_region',
    metrics={'mean_signed_boundary_residual':('fraction',residual)})
R.add('boundary-residual',2,lambda x,c:x.eligibility_matched and x.event_valid and residual(x,c)>=c.deficit_increase and x.qualified_stage_failures/x.observed_attempts>=residual(x,c),
    valid=lambda x,c:modelvalid(x,c) and x.qualified_stage_failures<=x.observed_failures,
    mevent='eligibility_matched event_valid',mob='observed_attempts:n observed_failures:n qualified_stage_failures:n',model='predicted_share:f')
R.add('boundary-residual',3,lambda x,c:x.calibrated and x.policy_matched and x.offered==x.ref_offered and x.location_error<=x.error_limit and residual(x,c)>=c.deficit_increase,
    valid=lambda x,c:modelvalid(x,c) and min(x.offered,x.ref_offered)>0,
    conf='policy_matched',demand='offered:n ref_offered:n',model='calibrated predicted_share:f observed_attempts:n observed_failures:n',spatial='location_error:m error_limit:m')

R.hypothesis('denominator-mismatch',dict(eligible_attempts=10,reported_denominator=10,unique_attempts=10,success=9,failures=1,unresolved=0,raw_counts_complete=1,cohort_matched=1),
    dict(reported_denominator=5))
def denominator(x,c):return x.eligible_attempts>=c.min_events and x.unique_attempts==x.eligible_attempts and x.success+x.failures+x.unresolved==x.unique_attempts and x.unresolved==0 and x.raw_counts_complete
R.add('denominator-mismatch',1,lambda x,c:x.cohort_matched and x.reported_denominator!=x.eligible_attempts,
    valid=lambda x,c:x.eligible_attempts>=c.min_events and x.raw_counts_complete,
    measurement='cohort_matched raw_counts_complete',mob='reported_denominator:n',proc='eligible_attempts:n')
R.add('denominator-mismatch',2,lambda x,c:x.reported_denominator!=x.unique_attempts,
    valid=denominator,measurement='raw_counts_complete unique_attempts:n reported_denominator:n',proc='eligible_attempts:n success:n failures:n unresolved:n',
    metrics={'mean_denominator_difference':('count',lambda x,c:x.unique_attempts-x.reported_denominator)})
R.add('denominator-mismatch',3,lambda x,c:x.reported_denominator!=x.unique_attempts,
    valid=denominator,measurement='raw_counts_complete reported_denominator:n',proc='eligible_attempts:n unique_attempts:n success:n failures:n unresolved:n')

R.hypothesis('trace-censoring',dict(expected=10,observed=10,missing=0,upstream_seen=10,inventory_complete=1,independent_gaps=0,clock_uncertainty_ms=2,correlation_verified=1,service_expected=10,service_observed=10),
    dict(observed=3,missing=7,independent_gaps=7,service_observed=3))
R.add('trace-censoring',1,lambda x,c:x.upstream_seen==x.expected and x.missing/x.expected>=c.deficit_increase,
    valid=lambda x,c:capture(x,c) and x.inventory_complete and x.upstream_seen<=x.expected,
    measurement='expected:n observed:n missing:n inventory_complete',proc='upstream_seen:n',
    metrics={'mean_missing_outcome_share':('fraction',lambda x,c:x.missing/x.expected)})
R.add('trace-censoring',2,lambda x,c:x.correlation_verified and x.clock_uncertainty_ms<=c.clock_uncertainty_ms and x.independent_gaps==x.missing and x.missing/x.expected>=c.deficit_increase,
    valid=lambda x,c:capture(x,c) and x.inventory_complete and x.independent_gaps<=x.expected,
    measurement='expected:n observed:n missing:n inventory_complete independent_gaps:n correlation_verified',sync='clock_uncertainty_ms:ms')
R.add('trace-censoring',3,lambda x,c:x.missing/x.expected>=c.deficit_increase and x.service_expected-x.service_observed==x.missing,
    valid=lambda x,c:capture(x,c) and x.inventory_complete and x.service_expected==x.expected and x.service_observed<=x.service_expected,
    measurement='expected:n observed:n missing:n inventory_complete',service='service_expected:n service_observed:n')

R.hypothesis('pair-concentration',dict(attempts=10,failures=1,ref_attempts=10,ref_failures=1,stage_failures=1,ref_stage_failures=1,matched_window=1,pair_identity_verified=1,unique=1,target_available=1,other_sources_matched=1),
    dict(failures=8,stage_failures=7))
R.add('pair-concentration',1,lambda x,c:x.pair_identity_verified and x.matched_window and delta(x,c)>=c.deficit_increase,
    valid=paired,measurement='matched_window',mob='attempts:n failures:n ref_attempts:n ref_failures:n',topo='pair_identity_verified',
    metrics={'mean_pair_excess_failure_share':('fraction',delta)})
R.add('pair-concentration',2,lambda x,c:x.matched_window and delta(x,c)>=c.deficit_increase and x.stage_failures/x.attempts-x.ref_stage_failures/x.ref_attempts>=c.deficit_increase,
    valid=lambda x,c:paired(x,c) and x.stage_failures<=x.failures and x.ref_stage_failures<=x.ref_failures,
    measurement='matched_window',mob='attempts:n failures:n ref_attempts:n ref_failures:n',proc='stage_failures:n ref_stage_failures:n')
R.add('pair-concentration',3,lambda x,c:x.unique and x.target_available and x.other_sources_matched and x.pair_identity_verified and delta(x,c)>=c.deficit_increase,
    valid=paired,availability='target_available',measurement='unique attempts:n failures:n ref_attempts:n ref_failures:n',topo='other_sources_matched pair_identity_verified')

R.hypothesis('mobility-regression',dict(attempts=10,failures=1,ref_attempts=10,ref_failures=1,control_attempts=10,control_failures=1,control_ref_attempts=10,control_ref_failures=1,change_ms=200,before_end_ms=100,after_start_ms=300,config_changed=1,stage_failures=1,ref_stage_failures=1,available=1,capability_matched=1,offered=10,ref_offered=10,reporting_matched=1,season_matched=1),
    dict(failures=8,stage_failures=7))
def regression(x,c):return paired(x,c) and min(x.control_attempts,x.control_ref_attempts)>=c.min_events and x.control_failures<=x.control_attempts and x.control_ref_failures<=x.control_ref_attempts
def adjusted(x,c):return delta(x,c)-(x.control_failures/x.control_attempts-x.control_ref_failures/x.control_ref_attempts)
R.add('mobility-regression',1,lambda x,c:x.config_changed and delta(x,c)>=c.deficit_increase,
    valid=lambda x,c:paired(x,c) and x.before_end_ms<x.change_ms<x.after_start_ms<=c.bin_seconds*1000,
    conf='config_changed change_ms:ms',mob='attempts:n failures:n ref_attempts:n ref_failures:n',proc='before_end_ms:ms after_start_ms:ms')
R.add('mobility-regression',2,lambda x,c:x.config_changed and adjusted(x,c)>=c.deficit_increase and x.stage_failures/x.attempts-x.ref_stage_failures/x.ref_attempts>=c.deficit_increase,
    valid=lambda x,c:regression(x,c) and x.stage_failures<=x.failures and x.ref_stage_failures<=x.ref_failures,
    conf='config_changed',mob='attempts:n failures:n ref_attempts:n ref_failures:n control_attempts:n control_failures:n control_ref_attempts:n control_ref_failures:n',proc='stage_failures:n ref_stage_failures:n',
    metrics={'mean_adjusted_failure_regression':('fraction',adjusted)})
R.add('mobility-regression',3,lambda x,c:x.available and x.capability_matched and x.offered==x.ref_offered and x.reporting_matched and x.season_matched and adjusted(x,c)>=c.deficit_increase,
    valid=lambda x,c:regression(x,c) and min(x.offered,x.ref_offered)>0,
    availability='available',cap='capability_matched',demand='offered:n ref_offered:n',measurement='reporting_matched season_matched attempts:n failures:n ref_attempts:n ref_failures:n control_attempts:n control_failures:n control_ref_attempts:n control_ref_failures:n')
FAMILY=R.family

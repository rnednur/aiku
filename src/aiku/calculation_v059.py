"""Qualified chronic faults, actual versus apparent alarm recurrence and service recovery."""
from .reliability_calculation import *
from .calculation_v058 import R as PREVIOUS
R=Registry(59,PREVIOUS)

def rate_ledger(x,c):return min(x.eligible,x.reference_eligible)>=c.min_events and x.failed<=x.eligible and x.reference_failed<=x.reference_eligible
def deterioration(x,c):return x.failed/x.eligible-x.reference_failed/x.reference_eligible
def service_adverse(x,c):return deterioration(x,c)>=c.deficit_increase
def resource_ledger(x,c):return x.expected_resources>0 and x.available_resources+x.unavailable_resources==x.expected_resources
def partial_site(x,c):return x.available_resources>0 and x.unavailable_resources>0
def exposure(x,c):return min(x.exposure,x.control_exposure)>=c.min_events and x.affected<=x.exposure and x.control_affected<=x.control_exposure
def excess(x,c):return x.affected/x.exposure-x.control_affected/x.control_exposure

R.hypothesis('cell-service-loss',dict(cell_available=1,expected_active=1,eligible=10,failed=1,reference_eligible=10,reference_failed=1,ue_eligible=10,ue_failed=1,neighbor_eligible=10,neighbor_failed=1,identity_matched=1,planned_inactive=0,active_demand=1,inventory_complete=1),
    dict(cell_available=0,failed=10,ue_failed=10))
R.add('cell-service-loss',1,lambda x,c:not x.cell_available and service_adverse(x,c),valid=rate_ledger,
    availability='cell_available',service='eligible:n failed:n reference_eligible:n reference_failed:n',
    metrics={'mean_service_failure_increase':('fraction',deterioration)})
R.add('cell-service-loss',2,lambda x,c:not x.cell_available and x.identity_matched and x.ue_failed/x.ue_eligible-x.neighbor_failed/x.neighbor_eligible>=c.deficit_increase,
    valid=lambda x,c:min(x.ue_eligible,x.neighbor_eligible)>=c.min_events and x.ue_failed<=x.ue_eligible and x.neighbor_failed<=x.neighbor_eligible,
    availability='cell_available',service='ue_eligible:n ue_failed:n neighbor_eligible:n neighbor_failed:n',topo='identity_matched')
R.add('cell-service-loss',3,lambda x,c:x.expected_active and x.active_demand and x.identity_matched and not x.planned_inactive and not x.cell_available,
    valid=lambda x,c:x.inventory_complete,conf='expected_active planned_inactive',demand='active_demand',measurement='inventory_complete cell_available',topo='identity_matched')

R.hypothesis('partial-site-loss',dict(expected_resources=4,available_resources=4,unavailable_resources=0,topology_matched=1,offered=10,migrated=0,delivered=10,planned_deactivation=0,planned_work=0,supported=1,rf_quality=10,rf_floor=5,inventory_complete=1),
    dict(available_resources=2,unavailable_resources=2,migrated=6,delivered=4))
R.add('partial-site-loss',1,lambda x,c:x.topology_matched and partial_site(x,c),valid=resource_ledger,
    availability='expected_resources:n available_resources:n unavailable_resources:n',topo='topology_matched',
    metrics={'mean_unavailable_resource_share':('fraction',lambda x,c:x.unavailable_resources/x.expected_resources)})
R.add('partial-site-loss',2,lambda x,c:partial_site(x,c) and x.migrated>0 and x.delivered<x.offered,
    valid=lambda x,c:resource_ledger(x,c) and x.offered>0 and x.migrated+x.delivered<=x.offered,
    availability='expected_resources:n available_resources:n unavailable_resources:n',demand='offered:n',mob='migrated:n',service='delivered:n')
R.add('partial-site-loss',3,lambda x,c:x.supported and not(x.planned_deactivation or x.planned_work) and x.rf_quality>=x.rf_floor and partial_site(x,c),
    valid=lambda x,c:resource_ledger(x,c) and x.inventory_complete,cap='supported',conf='planned_deactivation planned_work',measurement='inventory_complete expected_resources:n available_resources:n unavailable_resources:n',rf='rf_quality:db rf_floor:db')

R.hypothesis('shared-dependency-failure',dict(exposure=10,affected=1,control_exposure=10,control_affected=1,dependency_matched=1,dependency_impaired=0,dependent_affected=1,state_impaired=0,planned=0,load_matched=1,rf_quality=10,rf_floor=5,inventory_complete=1),
    dict(affected=8,dependency_impaired=1,dependent_affected=8,state_impaired=1))
R.add('shared-dependency-failure',1,lambda x,c:x.dependency_matched and excess(x,c)>=c.deficit_increase,
    valid=exposure,dep='dependency_matched',service='exposure:n affected:n control_exposure:n control_affected:n',
    metrics={'mean_dependent_excess_impairment':('fraction',excess)})
R.add('shared-dependency-failure',2,lambda x,c:x.state_impaired and x.dependency_impaired and x.dependency_matched and x.dependent_affected==x.affected and excess(x,c)>=c.deficit_increase,
    valid=lambda x,c:exposure(x,c) and x.dependent_affected<=x.affected,availability='state_impaired',dep='dependency_matched dependency_impaired dependent_affected:n',service='exposure:n affected:n control_exposure:n control_affected:n')
R.add('shared-dependency-failure',3,lambda x,c:x.dependency_impaired and not x.planned and x.load_matched and x.rf_quality>=x.rf_floor,
    valid=lambda x,c:x.inventory_complete,conf='planned',demand='load_matched',measurement='dependency_impaired inventory_complete',rf='rf_quality:db rf_floor:db')

R.hypothesis('alarm-heavy-service',dict(episodes=1,reference_episodes=1,exposure=10,reference_exposure=10,notifications=1,duplicates=0,matched_episodes=1,topology_matched=1,eligible=10,failed=1,reference_eligible=10,reference_failed=1,planned_work=0,cascade_only=0,unrelated_alarm=0,inventory_complete=1),
    dict(episodes=5,notifications=7,duplicates=2,matched_episodes=4,failed=8))
def alarm_counts(x,c):return min(x.exposure,x.reference_exposure)>=c.min_events and x.episodes<=x.exposure and x.reference_episodes<=x.reference_exposure and x.notifications==x.episodes+x.duplicates
def episode_change(x,c):return x.episodes/x.exposure-x.reference_episodes/x.reference_exposure
R.add('alarm-heavy-service',1,lambda x,c:x.topology_matched and episode_change(x,c)>=c.deficit_increase,valid=alarm_counts,
    alarms='episodes:n reference_episodes:n exposure:n reference_exposure:n notifications:n duplicates:n',topo='topology_matched',
    metrics={'mean_distinct_alarm_episode_increase':('fraction',episode_change)})
R.add('alarm-heavy-service',2,lambda x,c:x.matched_episodes>0 and episode_change(x,c)>=c.deficit_increase and service_adverse(x,c),
    valid=lambda x,c:alarm_counts(x,c) and rate_ledger(x,c) and x.inventory_complete and x.matched_episodes<=x.episodes,
    alarms='episodes:n reference_episodes:n exposure:n reference_exposure:n notifications:n duplicates:n matched_episodes:n',measurement='inventory_complete',service='eligible:n failed:n reference_eligible:n reference_failed:n')
R.add('alarm-heavy-service',3,lambda x,c:x.matched_episodes>0 and not(x.planned_work or x.cascade_only or x.unrelated_alarm) and episode_change(x,c)>=c.deficit_increase,
    valid=lambda x,c:alarm_counts(x,c) and x.matched_episodes<=x.episodes,alarms='episodes:n reference_episodes:n exposure:n reference_exposure:n notifications:n duplicates:n matched_episodes:n unrelated_alarm',conf='planned_work',dep='cascade_only')

R.hypothesis('alarm-flapping',dict(initial_active=0,final_active=0,raises=1,clears=1,notifications=2,duplicates=0,ack_updates=0,replayed=0,ordered_alternation=1,independent_transitions=2,aligned_transitions=2,eligible=10,failed=1,reference_eligible=10,reference_failed=1,inventory_complete=1),
    dict(raises=3,clears=3,notifications=8,duplicates=2,independent_transitions=6,aligned_transitions=6,failed=8))
def lifecycle(x,c):
    return x.initial_active+x.raises==x.final_active+x.clears and x.notifications==x.raises+x.clears+x.duplicates+x.ack_updates+x.replayed and x.ordered_alternation
def genuine_cycles(x,c):return min(x.raises,x.clears)
lifecycle_fields='initial_active final_active raises:n clears:n notifications:n duplicates:n ack_updates:n replayed:n ordered_alternation'
R.add('alarm-flapping',1,lambda x,c:genuine_cycles(x,c)>=2,valid=lifecycle,
    alarms=lifecycle_fields,metrics={'mean_genuine_raise_clear_cycles':('count',genuine_cycles)})
R.add('alarm-flapping',2,lambda x,c:genuine_cycles(x,c)>=2 and x.aligned_transitions==x.raises+x.clears and service_adverse(x,c),
    valid=lambda x,c:lifecycle(x,c) and rate_ledger(x,c) and x.aligned_transitions<=min(x.independent_transitions,x.raises+x.clears),
    alarms=lifecycle_fields,availability='independent_transitions:n aligned_transitions:n',service='eligible:n failed:n reference_eligible:n reference_failed:n')
R.add('alarm-flapping',3,lambda x,c:genuine_cycles(x,c)>=2,
    valid=lambda x,c:lifecycle(x,c) and x.inventory_complete,alarms=lifecycle_fields,measurement='inventory_complete')

R.hypothesis('alarm-artifact',dict(initial_active=0,final_active=0,raises=0,clears=0,notifications=0,duplicates=0,ack_updates=0,replayed=0,ordered_alternation=1,apparent_changes=0,independent_transitions=0,inventory_complete=1),
    dict(notifications=6,duplicates=2,ack_updates=2,replayed=2,apparent_changes=6))
def apparent(x,c):return lifecycle(x,c) and x.apparent_changes<=x.notifications
R.add('alarm-artifact',1,lambda x,c:x.apparent_changes>=4,valid=apparent,
    alarms=lifecycle_fields+' apparent_changes:n')
R.add('alarm-artifact',2,lambda x,c:x.apparent_changes>=4 and x.raises+x.clears==0 and x.duplicates+x.ack_updates+x.replayed==x.apparent_changes,
    valid=lambda x,c:apparent(x,c) and x.inventory_complete,alarms=lifecycle_fields+' apparent_changes:n',measurement='inventory_complete',
    metrics={'mean_nontransition_notifications':('count',lambda x,c:x.duplicates+x.ack_updates+x.replayed)})
R.add('alarm-artifact',3,lambda x,c:x.apparent_changes>=4 and x.raises+x.clears==0 and x.independent_transitions==0,
    valid=lambda x,c:apparent(x,c) and x.inventory_complete,alarms=lifecycle_fields+' apparent_changes:n',availability='independent_transitions:n',measurement='inventory_complete')

R.hypothesis('silent-degradation',dict(eligible=10,failed=1,reference_eligible=10,reference_failed=1,independent_eligible=10,independent_failed=1,independent_reference_eligible=10,independent_reference_failed=1,matched_actionable_alarms=0,feed_scope_matched=1,feed_complete=1,denominator_matched=1,season_matched=1,demand_matched=1,planned_change=0),
    dict(failed=8,independent_failed=8))
def independent_service(x,c):return min(x.independent_eligible,x.independent_reference_eligible)>=c.min_events and x.independent_failed<=x.independent_eligible and x.independent_reference_failed<=x.independent_reference_eligible
def independent_delta(x,c):return x.independent_failed/x.independent_eligible-x.independent_reference_failed/x.independent_reference_eligible
R.add('silent-degradation',1,lambda x,c:service_adverse(x,c) and x.matched_actionable_alarms==0,
    valid=lambda x,c:rate_ledger(x,c) and x.feed_complete and x.feed_scope_matched,
    alarms='matched_actionable_alarms:n feed_complete feed_scope_matched',service='eligible:n failed:n reference_eligible:n reference_failed:n',
    metrics={'mean_service_failure_increase':('fraction',deterioration)})
R.add('silent-degradation',2,lambda x,c:service_adverse(x,c) and independent_delta(x,c)>=c.deficit_increase and x.matched_actionable_alarms==0 and x.denominator_matched,
    valid=lambda x,c:rate_ledger(x,c) and independent_service(x,c) and x.feed_complete and x.feed_scope_matched,
    alarms='matched_actionable_alarms:n feed_complete feed_scope_matched',measurement='denominator_matched independent_eligible:n independent_failed:n independent_reference_eligible:n independent_reference_failed:n',service='eligible:n failed:n reference_eligible:n reference_failed:n',
    metrics={'mean_independent_failure_increase':('fraction',independent_delta)})
R.add('silent-degradation',3,lambda x,c:x.matched_actionable_alarms==0 and x.denominator_matched and x.season_matched and x.demand_matched and not x.planned_change and service_adverse(x,c),
    valid=lambda x,c:rate_ledger(x,c) and x.feed_complete and x.feed_scope_matched,
    alarms='matched_actionable_alarms:n feed_complete feed_scope_matched',conf='planned_change',demand='demand_matched',
    measurement='denominator_matched season_matched eligible:n failed:n reference_eligible:n reference_failed:n')

R.hypothesis('chronic-degradation',dict(eligible=10,failed=1,reference_eligible=10,reference_failed=1,expected_windows=6,observed_windows=6,adverse_windows=1,independent_adverse_windows=1,cohort_matched=1,season_matched=1,demand_matched=1,one_off_outage=0,inventory_complete=1),
    dict(failed=8,adverse_windows=5,independent_adverse_windows=5))
def chronic_ledger(x,c):return x.expected_windows>=c.min_events and x.observed_windows==x.expected_windows and x.adverse_windows<=x.observed_windows
def chronic_fraction(x,c):return x.adverse_windows/x.observed_windows
R.add('chronic-degradation',1,lambda x,c:service_adverse(x,c) and chronic_fraction(x,c)>=c.sustained_bin_fraction,
    valid=lambda x,c:rate_ledger(x,c) and chronic_ledger(x,c),
    service='eligible:n failed:n reference_eligible:n reference_failed:n expected_windows:n observed_windows:n adverse_windows:n',
    metrics={'mean_historical_adverse_window_share':('fraction',chronic_fraction)})
R.add('chronic-degradation',2,lambda x,c:x.cohort_matched and service_adverse(x,c) and chronic_fraction(x,c)>=c.sustained_bin_fraction and x.independent_adverse_windows==x.adverse_windows,
    valid=lambda x,c:rate_ledger(x,c) and chronic_ledger(x,c) and x.independent_adverse_windows<=x.observed_windows,
    availability='independent_adverse_windows:n',measurement='cohort_matched',service='eligible:n failed:n reference_eligible:n reference_failed:n expected_windows:n observed_windows:n adverse_windows:n')
R.add('chronic-degradation',3,lambda x,c:x.cohort_matched and x.season_matched and x.demand_matched and not x.one_off_outage and chronic_fraction(x,c)>=c.sustained_bin_fraction,
    valid=lambda x,c:chronic_ledger(x,c) and x.inventory_complete,availability='one_off_outage',demand='demand_matched',measurement='cohort_matched season_matched inventory_complete expected_windows:n observed_windows:n adverse_windows:n')

R.hypothesis('intermittent-fault',dict(episode_count=1,recoveries=1,first_start_ms=100,first_end_ms=150,second_start_ms=0,second_end_ms=0,capture_end_ms=500,independent_episodes=1,active_demand=1,offered=10,delivered=10,replayed=0,aggregation_aliased=0,planned=0,inventory_complete=1),
    dict(episode_count=2,recoveries=2,second_start_ms=250,second_end_ms=300,independent_episodes=2,delivered=4))
def intermittent(x,c):
    return x.episode_count in (1,2) and x.recoveries==x.episode_count and 0<=x.first_start_ms<x.first_end_ms<x.capture_end_ms<=c.bin_seconds*1000 and ((x.episode_count==1 and x.second_start_ms==x.second_end_ms==0) or (x.episode_count==2 and x.first_end_ms<x.second_start_ms<x.second_end_ms<x.capture_end_ms))
episode_fields='episode_count:n recoveries:n first_start_ms:ms first_end_ms:ms second_start_ms:ms second_end_ms:ms capture_end_ms:ms'
R.add('intermittent-fault',1,lambda x,c:x.episode_count==2 and x.delivered<x.offered,valid=lambda x,c:intermittent(x,c) and x.offered>0 and x.delivered<=x.offered,
    availability=episode_fields,service='offered:n delivered:n',
    metrics={'mean_observed_episode_count':('count',lambda x,c:x.episode_count)})
R.add('intermittent-fault',2,lambda x,c:x.active_demand and x.episode_count==2 and x.independent_episodes==x.episode_count and x.delivered<x.offered,
    valid=lambda x,c:intermittent(x,c) and x.independent_episodes<=x.episode_count and x.offered>0 and x.delivered<=x.offered,
    availability=episode_fields,demand='active_demand offered:n',proc='independent_episodes:n',service='delivered:n')
R.add('intermittent-fault',3,lambda x,c:x.active_demand and x.episode_count==2 and not(x.replayed or x.aggregation_aliased or x.planned),
    valid=lambda x,c:intermittent(x,c) and x.inventory_complete,alarms='replayed',conf='planned',demand='active_demand',measurement=episode_fields+' inventory_complete aggregation_aliased')

R.hypothesis('recovery-not-restored',dict(alarm_cleared=1,state_restored=1,restore_ms=100,recovery_deadline_ms=200,probe_ms=300,capture_end_ms=500,eligible=10,failed=1,reference_eligible=10,reference_failed=1,access_attempts=10,access_success=10,session_attempts=10,session_success=10,offered=10,delivered=10,demand_matched=1,measurement_lag_ms=5,lag_limit_ms=20,intended_restriction=0,unrelated_fault=0,inventory_complete=1),
    dict(failed=8,access_success=3,session_success=2,delivered=2))
def restoration(x,c):return 0<=x.restore_ms<x.recovery_deadline_ms<=x.probe_ms<x.capture_end_ms<=c.bin_seconds*1000
R.add('recovery-not-restored',1,lambda x,c:x.alarm_cleared and x.state_restored and service_adverse(x,c),
    valid=lambda x,c:restoration(x,c) and rate_ledger(x,c),alarms='alarm_cleared restore_ms:ms',availability='state_restored',service='recovery_deadline_ms:ms probe_ms:ms capture_end_ms:ms eligible:n failed:n reference_eligible:n reference_failed:n',
    metrics={'mean_post_restore_failure_increase':('fraction',deterioration)})
R.add('recovery-not-restored',2,lambda x,c:x.access_success<x.access_attempts and x.session_success<x.session_attempts and x.delivered<x.offered and service_adverse(x,c),
    valid=lambda x,c:rate_ledger(x,c) and min(x.access_attempts,x.session_attempts,x.offered)>0 and x.access_success<=x.access_attempts and x.session_success<=x.session_attempts and x.delivered<=x.offered,
    access='access_attempts:n access_success:n',core='session_attempts:n session_success:n',demand='offered:n',service='delivered:n eligible:n failed:n reference_eligible:n reference_failed:n')
R.add('recovery-not-restored',3,lambda x,c:x.demand_matched and x.measurement_lag_ms<=x.lag_limit_ms and not(x.intended_restriction or x.unrelated_fault) and service_adverse(x,c),
    valid=lambda x,c:rate_ledger(x,c) and x.inventory_complete and x.lag_limit_ms>0,conf='intended_restriction',demand='demand_matched',measurement='inventory_complete measurement_lag_ms:ms lag_limit_ms:ms unrelated_fault eligible:n failed:n reference_eligible:n reference_failed:n')
FAMILY=R.family

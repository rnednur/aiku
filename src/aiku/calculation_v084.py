"""Versioned synthetic transport/core normalized mechanism ledgers."""
from .path_calculation import Registry,register
from .calculation_v083 import R as previous
R=Registry(84,previous)
register(R,'slice-selection-gap','unexpected_effective_slice_selection','nas_policy_resource_selection_gap','intended_fallback unsupported_slice allowed_rejection unknown_profile','core,slice','admission,core,slice','core,measurement,slice')
register(R,'slice-session-gap','unsuccessful_slice_service','control_resource_delivery_stage_gap','unknown_selection demand_change intended_release partial_success unrelated_service','core,service,slice','admission,core,flow','core,demand,measurement,slice')
register(R,'slice-shared-pressure','slice_service_shared_pressure','shared_resource_delivery_defect','isolated_policy independent_failure traffic_mix unsupported_isolation','budget,service,slice','budget,flow,slice','demand,dep,qclass,slice')
register(R,'slice-policy-limit','observed_policy_bound_outcome','policy_enforcement_service_outcome','shared_exhaustion incorrect_mapping unrelated_qos unknown_limit','demand,slice','qclass,service,slice','budget,measurement,qclass,slice')
register(R,'slice-mapping-artifact','reported_effective_slice_conflict','session_resource_population_mismatch','valid_mapped_slice real_service_change unresolved_session','measurement,slice','core,measurement,slice','paths,service,slice')
register(R,'ran-service-limitation','radio_defect_nonradio_intact','grant_radio_boundary_defect','transport_core_limit idle_demand ambiguous_mapping simultaneous_fault unobserved_boundary','flow,paths,rf','flow,hproc,paths,sched','core,demand,measurement,paths,transport')
register(R,'multi-domain-overlap','overlapping_distinct_service_defects','localized_distinct_or_unresolved_overlap','duplicate_same_event shared_upstream clock_error correlation_only','paths,service','flow,measurement,paths,pkt','dep,measurement,sync')
register(R,'alarm-without-impact','alarm_intact_mapped_service','topology_fault_service_intact','missing_demand invisible_cohort short_window unknown_path incomplete_telemetry','alarms,paths,service','alarms,dep,service,topo','demand,measurement,paths')
register(R,'outcome-denominator','headline_unique_population_conflict','definition_boundary_overlap_denominator','valid_unique_reduction true_service_shift exposure_change missing_identity','measurement,pkt,service','flow,measurement,pkt','measurement,paths,service')
register(R,'recovery-not-restored','recovered_state_residual_impairment','boundary_service_not_restored','intentional_no_demand planned_transition valid_changed_path insufficient_coverage independent_restoration','availability,service','flow,pkt,service','demand,measurement,paths')
FAMILY=R.family

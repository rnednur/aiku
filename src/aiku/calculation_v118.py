"""Capacity, coverage value and resilience."""
from .site_energy_calculation import *
from .calculation_v117 import R as previous
R=Registry(118,previous)
R.hypothesis('low-utilization',{},{})
R.hypothesis('coverage-obligation',{},{})
R.hypothesis('sector-band-imbalance',{},{})
register(R,'capacity-pressure',
 (Q('demand:qualified_backlog'),Pressure('budget:used','budget:usable'),High('service:failed_tests','service:eligible_tests'),),
 (Q('demand:qualified_backlog'),Q('sched:allocation_context_matched'),Pressure('budget:used','budget:usable'),Drop('flow:actual_bps','flow:reference_bps','fwa_rate'),),
 (X('measurement:denominator_or_event_mix'),X('paths:alternate_path_limit'),X('qclass:rate_limit'),X('rf:radio_inefficiency'),))
register(R,'coverage-value-gap',
 (Q('investment:approved_obligation_context'),Q('service:eligible_service_matched'),High('exposure:unique_coverage_tests','exposure:eligible_tests'),),
 (Q('access:actual_availability_verified'),Q('geoqual:observed_footprint_matched'),High('investment:unique_coverage_tests','investment:eligible_tests'),),
 (X('cap:incompatible_alternatives'),X('exposure:inferred_individual_value'),X('measurement:modeled_only_or_inadequate_sampling'),))
register(R,'neighbor-headroom-gap',
 (Headroom('investment','budget'),),
 (Q('exposure:nonadditive_demand_reconciled'),Q('topo:actual_candidate_relation'),Headroom('demand','budget'),),
 (X('cap:incompatible_candidate_devices'),X('investment:scenario_extrapolation'),X('measurement:mere_adjacency'),X('rf:unmatched_coverage'),))
register(R,'legacy-resource-idle',
 (Q('powerstate:effective_resource_active'),Q('energy:measured_associated_power'),Low('demand:occupied_resource','demand:eligible_resource','prb'),),
 (Q('asset:exact_resource_meter'),Q('cap:compatibility_inventory_matched'),Q('energy:measured_associated_power'),Low('exposure:qualified_demand','exposure:eligible_demand'),),
 (X('availability:outage_or_denied_access'),X('demand:essential_voice_or_coverage'),X('measurement:missing_telemetry'),))
register(R,'temperature-constraint',
 (Q('powerstate:thermal_constraint_verified'),Above('powerstate:temperature_c','powerstate:matched_limit_c','celsius',25,45,35),High('service:failed_tests','service:eligible_tests'),),
 (Q('asset:hardware_sensor_scope_matched'),Q('demand:qualified_load'),Q('powerstate:thermal_constraint_verified'),Low('budget:available','budget:configured','prb'),),
 (X('measurement:sensor_bias_or_equipment_fault'),X('rf:interference_or_congestion'),))
register(R,'coverage-regression',
 (Q('powerstate:effective_state_interval'),Q('geoqual:matched_observed_footprint'),High('service:failed_tests','service:eligible_tests'),),
 (Q('availability:actual_accessibility_matched'),Q('mob:serving_neighbor_context_matched'),Q('rf:measured_reach_matched'),High('exposure:lost_service_tests','exposure:eligible_tests'),),
 (X('demand:changed_mix'),X('geoqual:sample_selection'),X('measurement:planned_work_or_coincident_fault'),))
register(R,'site-redundancy-gap',
 (Q('dep:shared_failure_domain_verified'),Q('investment:alternative_scenario_matched'),High('exposure:at_risk_tests','exposure:eligible_tests'),),
 (Q('dep:shared_failure_domain_verified'),Headroom('service','budget'),),
 (X('geoqual:modeled_only_overlap'),X('investment:missing_contingency_demand'),X('measurement:individual_tracking_or_incomplete_failover'),))
FAMILY=R.family

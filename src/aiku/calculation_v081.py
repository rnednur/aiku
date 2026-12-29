"""Versioned synthetic transport/core normalized mechanism ledgers."""
from .path_calculation import Registry,register
from .calculation_v080 import R as previous
R=Registry(81,previous)
register(R,'ecmp-member-skew','member_load_service_skew','member_local_queue_pressure','unequal_capacity_weights topology_change sample_bias downstream_bottleneck','demand,route,service','flow,queue,route','budget,measurement,route')
register(R,'path-failover-gap','transition_delivery_gap','route_transition_boundary_gap','idle_traffic unrelated_path collector_blackout normal_mobility overlapping_events','pkt,route','flow,paths,route','demand,measurement,mob,route')
register(R,'asymmetric-route','directional_path_outcome_difference','topology_directional_boundary_defect','rtt_only unequal_class_demand clock_error stale_routes','pkt,route','pkt,route,topo,transport','demand,pkt,qclass,route,sync')
register(R,'path-mtu-mismatch','large_failure_small_success','mtu_size_outcome_error','class_treatment demand_difference application_size_limit unknown_headers unrelated_loss','pkt,route','iface,pkt,route','app,measurement,qclass,tunnel')
register(R,'bfd-connectivity-gap','bfd_down_forwarding_gap','path_state_delivery_defect','bfd_control_only wrong_session admin_change unrelated_service incomplete_telemetry','iface,route','flow,iface,route','conf,iface,measurement,service')
register(R,'ethernet-oam-gap','mapped_oam_defect','maintenance_path_delivery_defect','misconfigured_oam admin_state probe_only unrelated_segment','iface,route','flow,iface,route','conf,iface,measurement,route')
register(R,'probe-scope-mismatch','incompatible_probe_service_scope','route_class_measurement_difference','validated_representative_probe unverified_route_guess','measurement,route,transport','measurement,qclass,route','measurement,route,sync')
register(R,'measurement-clock-gap','delay_offset_order_conflict','clock_quality_timing_conflict','valid_reordering corrected_offset unrelated_packets missing_timestamp_basis','pkt,sync','pkt,sync','measurement,pkt,sync')
register(R,'counter-discontinuity','rate_spike_progression_conflict','interface_collection_discontinuity','real_traffic_burst valid_wrap independent_loss stale_snapshot','iface,measurement','iface,measurement','demand,flow,measurement')
register(R,'path-map-stale','effective_mapping_mismatch','applied_forwarding_inventory_mismatch','valid_parallel_path expected_multipath intended_transition unresolved_linkage','measurement,paths,route','paths,route,tunnel','measurement,paths,route')
FAMILY=R.family

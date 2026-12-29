"""Versioned synthetic transport/core normalized mechanism ledgers."""
from .path_calculation import Registry,register
from .calculation_v081 import R as previous
R=Registry(82,previous)
register(R,'gtpu-context-mismatch','tunnel_association_inconsistent','control_endpoint_context_unavailable','legitimate_teid_reuse changed_path delayed_old_packets unlinked_capture','flow,paths,tunnel','flow,proc,tunnel','measurement,paths,tunnel')
register(R,'gtpu-error-indication','linked_error_indication','receiver_context_missing','delayed_released_traffic stale_identifier unrelated_peer unsupported_interpretation missing_event_coverage','flow,tunnel','proc,tunnel','measurement,paths,tunnel')
register(R,'gtpu-peer-path-gap','peer_data_path_disagreement','mapped_peer_delivery_defect','unsupported_echo different_class peer_processing unobserved_demand capture_absence','iface,paths,tunnel','flow,route,tunnel','demand,measurement,qclass,tunnel')
register(R,'gtpu-path-switch-gap','switch_unique_delivery_gap','old_new_tunnel_recovery_gap','expected_no_demand duplicate_forwarding unrelated_rf missing_followup','flow,paths,pkt,tunnel','flow,proc,tunnel','demand,measurement,pdcp,rf')
register(R,'gtpu-end-marker-gap','marker_sequence_outcome_gap','old_new_path_marker_defect','marker_not_applicable valid_late_reorder duplicate missing_capture','flow,mob,tunnel','flow,paths,proc,tunnel','measurement,pkt,tunnel')
register(R,'gtpu-duplicate-delivery','reported_unique_repeated_packets','boundary_replication_double_count','distinct_packets true_endpoint_duplicate unresolved_identity','measurement,pkt,tunnel','flow,pkt,tunnel','measurement,pkt')
register(R,'gtpu-release-stale','stale_context_after_release','control_active_path_lifecycle_gap','valid_retained_forwarding ongoing_handover clock_uncertainty unknown_release','proc,tunnel','flow,proc,tunnel','measurement,mob,sync,tunnel')
register(R,'gtpu-encapsulation-gap','encapsulation_delivery_gap','receiver_profile_handling_mismatch','mtu_constraint wrong_tunnel policy_discard missing_header_metadata','pkt,tunnel','flow,iface,tunnel','measurement,qclass,route,tunnel')
register(R,'n3-n9-segment-gap','verified_n3_n9_delivery_gap','synchronized_tunnel_segment_defect','assumed_n9 changed_anchor_branch radio_failure unknown_direction missing_boundary','paths,pkt,tunnel','paths,pkt,sync,tunnel','measurement,paths,rf,tunnel')
register(R,'s1u-s5s8-segment-gap','verified_s1u_s5s8_delivery_gap','scoped_bearer_segment_defect','non_gtp_variant changed_gateway radio_failure unknown_roaming_path missing_data','paths,pkt,tunnel','paths,pkt,tunnel','measurement,rf,route,tunnel')
FAMILY=R.family

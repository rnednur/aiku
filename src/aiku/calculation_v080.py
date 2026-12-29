"""Versioned synthetic transport/core normalized mechanism ledgers."""
from .path_calculation import Registry,register
from .calculation_v079 import R as previous
R=Registry(80,previous)
register(R,'link-utilization-saturation','capacity_queue_pressure','ingress_egress_service_deficit','ambiguous_nominal_rate idle_averaging shaping member_imbalance missing_counters','flow,iface,queue','flow,iface,queue','iface,measurement,qclass,route')
register(R,'transport-queue-delay','delay_with_queue_buildup','boundary_timing_queue_service_defect','clock_error class_mismatch unrelated_queue downstream_delay utilization_only','pkt,queue','flow,pkt,queue','measurement,qclass,queue,route,sync')
register(R,'transport-boundary-loss','confirmed_segment_loss','','','paths,pkt','','')
register(R,'transport-queue-drop','known_eligible_queue_discard','matched_queue_boundary_loss','physical_error policing planned_block overlapping_counters unknown_class','pkt,queue','flow,pkt,queue','iface,measurement,qclass')
register(R,'transport-policer','enforced_mark_or_discard','meter_policy_boundary_disposition','queue_congestion physical_corruption invalid_policy burst_basis_mismatch','qclass,queue','flow,qclass,queue','iface,measurement,qclass,queue')
register(R,'transport-shaper','qualified_shaping_delay_or_rate','shaping_queue_delayed_service','policing_drop unrelated_bottleneck inactive_demand window_mismatch unknown_policy','demand,qos,queue,rate','flow,queue','demand,measurement,qclass,route')
register(R,'class-marking-mismatch','unexpected_mark_or_class','applied_treatment_mismatch','intended_remark encapsulation_policy unrelated_path unsupported_dscp_mapping','iface,qclass','iface,qclass,queue','measurement,qclass,route,tunnel')
register(R,'transport-jitter','delay_variation_increased','boundary_timing_service_variation','rtt_oneway_conflation rtp_jitter_equivalence mixed_paths clock_drift sampling_change','pkt','pkt,service,transport','measurement,media,pkt,route,sync')
register(R,'transport-error-discard-mix','unreconciled_reported_loss','overlap_incompatible_exposure','validated_disjoint_counts discontinuity missing_samples','iface,measurement,pkt','iface,measurement,pkt','iface,measurement')
register(R,'microburst-pressure','burst_queue_pressure','short_egress_queue_deficit','sampling_artifact intended_policing sustained_saturation unobserved_burst','demand,queue','flow,queue','measurement,qclass,queue')
FAMILY=R.family

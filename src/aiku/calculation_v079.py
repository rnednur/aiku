"""Versioned synthetic transport/core normalized mechanism ledgers."""
from .path_calculation import Registry,register
R=Registry(79)
register(R,'fronthaul-window','outside_reception_window','radio_processing_discard','incompatible_split clock_offset planned_condition missing_capture independent_rf_impairment','timing,fronthaul','fronthaul,rf,sync','fronthaul,measurement,rf,sync')
register(R,'fronthaul-sequence-gap','confirmed_sequence_gap','send_receive_processing_gap','legitimate_absent_section stream_reset sequence_wrap duplicate late_arrival','fronthaul','flow,fronthaul','fronthaul,measurement,sync')
register(R,'fronthaul-capacity','demand_queue_pressure','constrained_boundary_service','timing_window_mismatch compression_variation physical_error unknown_capacity_basis','demand,fronthaul,queue','budget,flow,fronthaul,queue','fronthaul,iface,measurement,sync')
register(R,'fronthaul-physical-error','physical_error_or_link_defect','adjacent_service_delivery_defect','admin_shutdown collector_reset remote_maintenance unrelated_link counter_overlap','fronthaul,iface','dep,iface,service','alarms,conf,iface,measurement')
register(R,'ptp-phase-gap','receiver_phase_outside_tolerance','dependent_service_timing_defect','clock_artifact intended_source_switch nondependent_feature frequency_only missing_receiver_state','timing','route,service,timing','conf,measurement,sync,timing')
register(R,'timing-holdover','holdover_quality_degraded','reference_loss_dependent_service_defect','harmless_switch misleading_status measurement_clock_artifact unrelated_rf','timing','service,timing','measurement,rf,sync,timing')
register(R,'f1-delivery-gap','unique_f1_transfer_overdue','cu_du_radio_boundary_gap','wrong_cu_du_pair intended_flow_control release_change duplication incomplete_sequence_capture','flow,paths,pkt','flow,paths,rlc','flow,measurement,paths,pdcp')
register(R,'f1-flow-control','eligible_backlog_slow_forwarding','feedback_radio_service_shortage','idle_demand transport_loss unrelated_bearer missing_status intended_transient','demand,flow,paths','flow,rlc,sched','demand,measurement,paths,transport')
register(R,'link-flap','repeated_transition_delivery_gap','peer_confirmed_service_interruption','duplicate_alarm administrative_maintenance standby_link stale_state','flow,iface','iface,route,service','alarms,conf,measurement,route')
register(R,'shared-link-dependency','shared_dependency_delivery_defect','link_defect_nonshared_control_intact','common_rf common_core demand_composition topology_stale unrelated_alarm','dep,flow,route','dep,iface,service','alarms,core,demand,rf,topo')
FAMILY=R.family

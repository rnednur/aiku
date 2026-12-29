"""Versioned synthetic transport/core normalized mechanism ledgers."""
from .path_calculation import Registry,register
from .calculation_v084 import R as previous
R=Registry(85,previous)
register(R,'dns-timeout','request_response_overdue','client_resolver_boundary_gap','cache_hit retry_success explicit_negative collection_gap unrelated_transport','dns,pkt','dns,paths,pkt,transport','dns,measurement,route')
register(R,'dns-negative-response','unexpected_final_negative_response','resolver_client_negative_scope','intended_nxdomain negative_cache valid_alias later_success missing_final','dns','dns','dns,measurement')
register(R,'dns-delay-cohort','matched_resolution_latency_increase','resolver_stage_client_timing_gap','cache_mix repeat_query_bias unrelated_app_delay incompatible_clocks','dns,pkt','dns,pkt,sync','app,dns,measurement,sync')
register(R,'application-gateway-gap','gateway_error_upstream_overdue','intermediary_upstream_boundary_gap','client_cancel policy_denial unrelated_transaction dns_failure missing_observation','appgw,pkt','appgw,flow','appgw,dns,measurement,qclass')
register(R,'amf-smf-stage-gap','required_final_stage_gap','amf_smf_session_state_gap','valid_async_pending later_success intended_cancel unsupported_operation incomplete_collection','core,proc','core,paths,proc','core,measurement,proc')
register(R,'upf-scoped-delay','upf_local_delay_increase','processing_queue_timing_pair_gap','external_delay unmatched_packet clock_uncertainty intended_buffer_enforcement incomparable_percentiles','pkt,upf','pkt,queue,upf','measurement,pkt,qclass,route,sync')
FAMILY=R.family

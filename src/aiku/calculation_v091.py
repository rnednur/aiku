"""SA selection, registration, session and matched SA/NSA population mix."""
from .mc_calculation import *
from .calculation_v090 import R as previous
R=Registry(91,previous)
register(R,'sa-selection-gap',
 (Q('rf:nr_observable'),Q('mclink:sa_eligibility_verified'),F('access:sa_access_confirmed',1,0)),
 (Q('core:core_context_known'),Q('mevent:selection_opportunity_matched'),F('rrc:sa_stage_completed',1,0)),
 (X('conf:nsa_only_deployment'),X('core:subscriber_ineligible'),X('mclink:intended_prior_rat_selection'),X('measurement:missing_ue_reports')))
register(R,'sa-registration-gap',
 (Q('mclink:sa_context'),Q('rrc:rrc_established'),F('core:registration_accept_confirmed',1,0)),
 (F('core:registration_accept_confirmed',1,0),Q('proc:nas_stage_outcome_known')),
 (X('conf:intended_deferral'),X('core:already_registered'),X('measurement:collection_gap')))
register(R,'sa-session-gap',
 (Q('core:registration_confirmed'),Q('mclink:sa_context'),F('service:requested_session_available',1,0)),
 (Q('core:registration_confirmed'),F('proc:required_session_stage_completed',1,0),Q('rrc:bearer_result_known')),
 (X('core:permitted_reject'),X('demand:absent_request_or_zero_demand'),X('rrc:normal_idle')))
register(R,'sa-nsa-cohort-mix',
 (Q('mclink:mode_population_weights_known'),Q('pkt:comparable_latency_scope'),Q('rate:comparable_throughput_scope'),CohortMix()),
 (Q('cap:matched_device_band'),Q('demand:matched_demand'),Q('mclink:actual_mode_known'),CohortMix(True),Q('spatial:matched_geography')),
 (X('app:nonradio_service_mix'),X('mclink:mode_mislabel_or_availability'),X('measurement:unmatched_population'),X('survey:selection_bias')))
FAMILY=R.family

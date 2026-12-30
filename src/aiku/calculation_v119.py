"""Energy-state review, rebound and scenario validation."""
from .site_energy_calculation import *
from .calculation_v118 import R as previous
R=Registry(119,previous)
R.hypothesis('sleep-opportunity',{},{})
R.hypothesis('cluster-energy-comparison',{},{})
R.hypothesis('post-saving-service-gap',{},{})
register(R,'sleep-state-mismatch',
 (Q('powerstate:configured_state_inactive'),Above('energy:observed_kwh','energy:expected_state_bound','kwh'),),
 (Q('asset:resource_meter_context_matched'),Q('powerstate:configured_state_inactive'),Above('energy:observed_kwh','energy:expected_state_bound','kwh'),),
 (X('availability:stale_state'),X('measurement:shared_auxiliary_charge_or_boundary'),))
register(R,'wakeup-delay',
 (Q('demand:actual_qualified_demand_start'),Q('powerstate:restoration_event_verified'),Lag('powerstate','service'),),
 (Q('access:actual_access_outcomes'),Q('demand:actual_qualified_demand_start'),Q('powerstate:restoration_event_verified'),Lag('powerstate','sync'),),
 (X('availability:unrelated_fault'),X('demand:no_actual_demand'),X('measurement:clock_or_planned_maintenance'),))
register(R,'neighbor-energy-rebound',
 (Q('demand:actual_demand_redistribution'),Q('mclink:serving_shift_matched'),Rebound('energy'),),
 (Q('demand:actual_demand_redistribution'),Q('mclink:serving_shift_matched'),Q('energy:nonoverlapping_cluster_meters'),Rebound('energy'),),
 (X('energy:weather_or_simultaneous_change'),X('exposure:external_workload_or_unequal_service'),X('measurement:missing_cluster_member'),))
register(R,'energy-model-residual',
 (ModelResidual('energy','model'),),
 (Q('measurement:heldout_meter_scope'),ModelResidual('energy','model'),),
 (X('measurement:missing_or_timestamp_mismatch'),X('model:leakage_or_out_of_domain'),X('powerstate:changed_meter_boundary'),))
register(R,'saving-estimate-gap',
 (Q('investment:matched_scenario_horizon'),Gap('model:projected_saving','energy:observed_saving','kwh'),),
 (Q('powerstate:effective_state_duration'),Q('service:equivalent_service_observed'),Gap('model:projected_saving','energy:observed_saving','kwh'),),
 (X('investment:neighbor_rebound_or_leakage'),X('measurement:unavailable_or_extrapolated_measurement'),))
register(R,'regional-comparator-bias',
 (Q('exposure:peer_context_verified'),F('energy:raw_rank_changes_after_matching'),),
 (Q('asset:comparable_equipment_scope'),Q('demand:matched_demand_strata'),F('exposure:peer_context_changes_rank'),),
 (X('energy:faulty_meter'),X('exposure:insufficient_support'),X('measurement:traffic_denominator_change'),))
register(R,'demand-forecast-gap',
 (Q('model:prespecified_forecast_origin'),Q('investment:deployment_horizon_known'),ForecastHorizon('model','investment'),Q('demand:eligible_demand_definition'),),
 (Q('model:prespecified_forecast_origin'),Q('demand:eligible_demand_definition'),ForecastHorizon('model','investment'),),
 (X('model:leakage_or_unqualified_extrapolation'),X('measurement:obsolete_forecast_or_duplicate_offload'),))
FAMILY=R.family

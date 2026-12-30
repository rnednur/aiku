"""Energy intensity, equipment efficiency and auxiliary consumption."""
from .site_energy_calculation import *
from .calculation_v116 import R as previous
R=Registry(117,previous)
R.hypothesis('energy-per-gb',{},{})
R.hypothesis('energy-per-active-user',{},{})
R.hypothesis('idle-baseload',{},{})
R.hypothesis('cooling-overhead',{},{})
register(R,'rectifier-loss',
 (ConversionLoss('energy'),),
 (Q('asset:direct_ac_dc_meter_pair'),Q('powerstate:active_module_load_matched'),ConversionLoss('energy'),),
 (X('energy:unmetered_auxiliary_or_battery'),X('measurement:meter_drift'),X('powerstate:load_difference'),))
register(R,'battery-charging-load',
 (ChargingContribution('energy','powerstate'),),
 (Q('powerstate:independent_storage_recharge_verified'),ChargingContribution('energy','powerstate'),),
 (X('energy:missing_output_metering'),X('measurement:simultaneous_radio_demand'),X('powerstate:hvac_or_generator_transition'),))
register(R,'hardware-efficiency-gap',
 (Q('asset:matched_equipment_revision'),Q('service:equivalent_service_load'),Intensity('energy','service'),),
 (Q('asset:calibrated_equipment_metering'),Q('powerstate:effective_state_matched'),Intensity('energy','energy'),),
 (X('demand:capacity_or_service_mix'),X('measurement:shared_allocation_or_thermal_difference'),))
register(R,'load-energy-slope',
 (Slope('energy','demand'),),
 (Q('powerstate:comparable_active_resources'),Slope('energy','demand'),),
 (X('energy:weather_or_hardware_change'),X('measurement:extrapolation_or_hidden_demand'),))
register(R,'rf-efficiency-loss',
 (Q('rf:qualified_radio_context'),Q('hproc:observed_retransmission_increase'),Intensity('energy','energy'),),
 (Q('hproc:matched_attempt_definition'),Q('pdcp:unique_delivery_matched'),Low('flow:unique_delivery_units','flow:eligible_delivery_units'),),
 (X('demand:load_or_coverage_mix'),X('energy:equipment_state_or_power_envelope'),X('measurement:external_path_or_incompatible_boundary'),))
register(R,'downlink-uplink-mix',
 (MixAdjusted('energy','rate'),),
 (Q('demand:matched_direction_eligible_load'),Q('flow:unique_direction_accounting'),MixAdjusted('measurement','flow'),),
 (X('energy:hardware_state_or_rf_quality_difference'),X('measurement:path_duplicates_or_device_battery_attribution'),))
FAMILY=R.family

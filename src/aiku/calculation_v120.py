"""Investment comparability, constraints and outcome verification."""
from .site_energy_calculation import *
from .calculation_v119 import R as previous
R=Registry(120,previous)
R.hypothesis('investment-priority-gap',{},{})
register(R,'asset-comparison-gap',
 (Q('asset:actual_candidate_inventory'),F('investment:rank_changes_under_aligned_horizon'),),
 (Q('asset:actual_candidate_inventory'),Q('demand:qualified_demand'),Q('service:comparable_service_assumptions'),F('investment:rank_changes_under_aligned_horizon'),),
 (X('dep:omitted_dependency_or_already_committed'),X('investment:sunk_cost_or_double_count'),X('measurement:unbounded_forecast'),))
register(R,'benefit-double-count-gap',
 (BenefitOverlap('investment'),),
 (Q('dep:shared_scope_verified'),Q('exposure:benefit_population_matched'),BenefitOverlap('investment'),),
 (X('investment:independent_compatible_benefits'),X('measurement:unit_or_horizon_mismatch'),))
register(R,'capacity-upgrade-mismatch',
 (Q('investment:candidate_resource_target_matched'),F('budget:target_not_limiting'),),
 (Q('demand:actual_active_demand'),Q('dep:confirmed_boundary_dependency'),Q('paths:actual_path_limit'),Q('rf:qualified_radio_delivery'),F('budget:target_not_limiting'),),
 (X('investment:simultaneous_limit_or_future_need'),X('measurement:changed_resource_eligibility'),))
register(R,'cost-boundary-gap',
 (Q('energy:comparable_energy_and_time'),F('investment:abstract_cost_basis_differs'),),
 (Q('energy:comparable_energy_and_time'),Q('investment:approved_abstract_policy_version'),F('investment:abstract_cost_basis_differs'),),
 (X('investment:unmodeled_cost_category_or_private_contract'),X('measurement:unsupported_extrapolation'),))
register(R,'deployment-constraint-gap',
 (Q('asset:effective_inventory_verified'),High('investment:infeasible_assumptions','investment:eligible_assumptions'),),
 (Q('asset:effective_inventory_verified'),Q('dep:service_path_dependencies_matched'),High('investment:infeasible_assumptions','investment:eligible_assumptions'),),
 (X('conf:outdated_inventory'),X('investment:speculative_dates_or_permits'),X('measurement:unauthorized_change_assumed'),))
register(R,'post-investment-validation-gap',
 (Q('investment:scenario_outcome_target_matched'),Q('energy:comparable_meter_boundary'),FractionGap('service:observed_success','investment:promised_success'),),
 (Q('conf:effective_deployment_history'),Q('energy:comparable_meter_boundary'),FractionGap('service:observed_success','investment:promised_success'),),
 (X('investment:incomplete_deployment_or_spillover'),X('measurement:regression_to_mean_or_censoring'),))
register(R,'resilience-investment-gap',
 (Q('dep:verified_failure_domain'),Q('investment:comparable_normal_demand'),FractionGap('investment:scenario_a_protected_share','investment:scenario_b_protected_share'),),
 (Q('dep:verified_failure_domain'),Q('exposure:matched_protected_population'),FractionGap('investment:scenario_a_protected_share','investment:scenario_b_protected_share'),),
 (X('availability:assumed_physical_diversity'),X('investment:unvalidated_failure_rates_or_financial_value'),X('measurement:double_count'),))
FAMILY=R.family

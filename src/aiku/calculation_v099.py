"""FWA cohort denominator and seasonal composition integrity."""
from .fwa_calculation import *
from .calculation_v098 import R as previous
R=Registry(99,previous)
register(R,'cohort-denominator-gap',
 (Q('fwa:cohort_identity_matched'),RatioMismatch('measurement:reported_success','measurement:reported_population','fwa:unique_success','fwa:unique_population')),
 (Q('exposure:coverage_verified'),RatioMismatch('measurement:reported_success','measurement:reported_population','fwa:unique_success','fwa:unique_population'),Q('fwa:cohort_identity_matched')),
 (X('fwa:genuine_within_cohort_deterioration'),X('measurement:valid_new_metric_or_unresolved_identity'),X('qclass:policy_change')))
register(R,'seasonal-cohort-shift',
 (Q('fwa:verified_seasonal_cohort'),CohortMix('exposure','service')),
 (Q('measurement:common_support_matched'),CohortMix('exposure','rf',True)),
 (X('conf:actual_network_change'),X('measurement:different_metric_or_inadequate_common_support'),X('model:unsupported_environment_or_model_change')))
FAMILY=R.family

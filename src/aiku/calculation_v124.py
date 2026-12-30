"""Feedback provenance, validation and version integrity."""
from .investigation_calculation import *
from .calculation_v123 import R as previous
R=Registry(124,previous)
R.hypothesis('feedback-trace-gap',{},{})
register(R,'feedback-label-gap',
 (Q('trace:versioned_verdict_record'),Low('feedback:matured_outcome_labels','feedback:eligible_verdicts'),),
 (Q('trace:versioned_verdict_record'),Q('temporal:outcome_observation_window_matched'),Low('feedback:matured_outcome_labels','feedback:eligible_verdicts'),),
 (X('comparison:training_leakage'),X('feedback:self_grading_or_closure_success'),X('measurement:unsupported_label'),))
register(R,'feedback-outcome-gap',
 (Q('change:actual_intervention_lineage'),Q('service:actual_outcome_boundary'),F('feedback:claimed_success_without_valid_comparator'),),
 (Q('change:actual_intervention_lineage'),Q('comparison:comparator_scope_verified'),F('service:claimed_success_not_independently_supported'),),
 (X('change:unexecuted_recommendation'),X('comparison:before_after_causal_shortcut'),X('dep:shared_dependency'),))
register(R,'feedback-promotion-gap',
 (Q('trace:immutable_revision_proposal'),Q('policy:approved_review_requirements'),Low('feedback:completed_independent_reviews','feedback:required_reviews'),),
 (Q('trace:immutable_revision_proposal'),Q('policy:approved_review_requirements'),Q('evidence:heldout_validation_requirement'),Low('feedback:completed_independent_reviews','feedback:required_reviews'),),
 (X('feedback:private_findings_copied_or_causal_claim'),X('policy:automatic_promotion'),))
register(R,'feedback-selection-bias',
 (Q('case:eligible_trigger_population_matched'),RatioMismatch('feedback:reported_reviewed','feedback:reported_population','exposure:unique_reviewed','exposure:eligible_population'),),
 (Q('case:eligible_trigger_population_matched'),Q('policy:selection_policy_versioned'),RatioMismatch('feedback:reported_reviewed','feedback:reported_population','exposure:unique_reviewed','exposure:eligible_population'),),
 (X('comparison:unsupported_causal_generalization'),X('exposure:policy_population_change'),X('feedback:unknown_label'),))
register(R,'feedback-version-drift',
 (Q('trace:original_revision_immutable'),Q('feedback:reused_label_identified'),F('evidence:effective_contract_version_mismatch'),),
 (Q('trace:original_revision_immutable'),F('evidence:effective_contract_version_mismatch'),),
 (X('feedback:silent_rewrite'),X('policy:unapproved_new_mapping'),X('trace:prior_trace_unavailable'),))
FAMILY=R.family

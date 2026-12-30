"""Planning constraints, stopping and independent review."""
from .investigation_calculation import *
from .calculation_v122 import R as previous
R=Registry(123,previous)
R.hypothesis('budget-exhaustion',{},{})
R.hypothesis('priority-uncertainty',{},{})
R.hypothesis('protected-scope',{},{})
R.hypothesis('review-escalation',{},{})
R.hypothesis('stop-premature',{},{})
register(R,'wait-for-evidence',
 (Q('case:pending_observation_matched'),Before('temporal:now_s','evidence:ready_after_s'),),
 (Q('policy:approved_readiness_bound'),Before('temporal:now_s','evidence:ready_after_s'),),
 (X('case:deadline_or_critical_impact'),X('evidence:known_refutation_or_unavailable_mapping'),X('policy:deferral_treated_as_closure'),))
register(R,'deadline-conflict',
 (Q('case:eligible_candidate_matched'),Q('temporal:common_time_anchor'),Before('policy:review_deadline_s','case:next_eligible_s'),),
 (Q('evidence:expiry_context_matched'),Before('policy:review_deadline_s','case:next_eligible_s'),),
 (X('policy:unapproved_deadline'),X('sync:clock_mismatch'),X('trace:guaranteed_completion_assumed'),))
register(R,'starvation-risk',
 (Q('temporal:ordered_independent_queue_snapshots'),QueueAge('case','policy'),),
 (Q('trace:queue_eligibility_lineage'),QueueAge('case','policy'),),
 (X('case:protected_active_or_duplicate_work'),X('evidence:unavailable_source_mapping'),X('policy:approved_eligibility_exclusion'),))
register(R,'stop-all-refuted',
 (Q('hypothesis:complete_applicable_candidate_universe'),CandidateLedger('hypothesis','evidence',True),),
 (Q('hypothesis:complete_applicable_candidate_universe'),Q('evidence:all_refutations_independently_qualified'),CandidateLedger('hypothesis','evidence',True),),
 (X('evidence:stale_or_incompatible_units'),X('hypothesis:unlisted_fault_absence_inferred'),X('measurement:incomplete_candidate_universe'),))
register(R,'stop-recovery-gap',
 (Q('case:trigger_cleared'),Q('service:followup_boundary_matched'),Low('feedback:observed_followup','feedback:eligible_followup'),),
 (Q('exposure:original_affected_strata'),Q('service:followup_boundary_matched'),Q('temporal:closure_window_matched'),Low('feedback:observed_followup','feedback:eligible_followup'),),
 (X('exposure:shifted_traffic'),X('feedback:unverified_effect_or_missing_label'),X('trigger:recurrent_episode'),))
FAMILY=R.family

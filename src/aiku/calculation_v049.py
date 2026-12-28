"""Directed neighbor, signaling preparation and admission evidence."""
from .mobility_calculation import *
from .calculation_v048 import R as PREVIOUS
R=Registry(49,PREVIOUS)
def observed_opps(x,c):return x.reports>0 and 0<=x.selected<=x.reports
def relation_valid(x,c):return x.relation_usable<=x.relation_present
def outcome_valid(x,c):return partition(x,c) and x.attempts==1
def rejected(x,c):return x.reject==1 and x.explicit_reject and x.stage=='synthetic-preparation'

R.hypothesis('neighbor-missing',dict(reports=3,selected=3,viable=1,eligible=1,relation_present=1,relation_usable=1,policy_permits=1,target_available=1,identity_verified=1),dict(selected=0,relation_present=0,relation_usable=0))
R.add('neighbor-missing',1,lambda x,c:x.viable and x.eligible and x.reports>=c.min_crossings and x.selected==0,
    valid=observed_opps,mevent='reports:n viable',mob='selected:n',topo='eligible')
R.add('neighbor-missing',2,lambda x,c:not x.relation_usable and x.selected==0,
    valid=relation_valid,proc='selected:n',topo='relation_present relation_usable')
R.add('neighbor-missing',3,lambda x,c:x.policy_permits and x.target_available and x.identity_verified,
    availability='target_available',conf='policy_permits',topo='identity_verified')

R.hypothesis('neighbor-excluded',dict(reports=3,selected=3,viable=1,relation_present=1,actual_excluded=0,intended_permits=1,band_supported=1,target_available=1),dict(selected=0,actual_excluded=1))
R.add('neighbor-excluded',1,lambda x,c:x.viable and x.relation_present and x.reports>=c.min_crossings and x.selected==0,
    valid=observed_opps,mevent='reports:n viable',mob='selected:n',topo='relation_present')
R.add('neighbor-excluded',2,lambda x,c:x.relation_present and x.actual_excluded,
    conf='actual_excluded',topo='relation_present actual_excluded')
R.add('neighbor-excluded',3,lambda x,c:x.intended_permits and x.band_supported and x.target_available,
    availability='target_available',cap='band_supported',conf='intended_permits')

R.hypothesis('identity-ambiguity',dict(reported_identity='cell-b',selected_identity='cell-b',resolved_identity='cell-b',cofreq_candidates=1,assessed_candidates=1,cofreq_observable=1,association_verified=1,same_carrier=1),dict(selected_identity='cell-c',cofreq_candidates=2,assessed_candidates=2,cofreq_observable=2))
R.add('identity-ambiguity',1,lambda x,c:x.selected_identity!=x.resolved_identity or x.reported_identity!=x.resolved_identity,
    mevent='reported_identity:t',proc='selected_identity:t',topo='resolved_identity:t')
R.add('identity-ambiguity',2,lambda x,c:x.same_carrier and x.cofreq_observable>=2,
    valid=lambda x,c:0<x.cofreq_candidates and x.assessed_candidates==x.cofreq_candidates and x.cofreq_observable<=x.assessed_candidates,
    rf='cofreq_observable:n',spatial='same_carrier',topo='cofreq_candidates:n assessed_candidates:n')
R.add('identity-ambiguity',3,lambda x,c:x.association_verified and x.selected_identity!=x.resolved_identity,
    measurement='association_verified',proc='selected_identity:t',topo='resolved_identity:t')

R.hypothesis('xn-unavailable',dict(expected=1,attempted=1,prepared=1,failed=0,not_attempted=0,xn_association_up=1,transport_reachable=1,ng_available=1,policy_permits_ng=1,target_viable=1),dict(prepared=0,failed=1,xn_association_up=0,transport_reachable=0))
xn_ledger=lambda x,c:x.expected>0 and x.attempted+x.not_attempted==x.expected and x.prepared+x.failed==x.attempted
R.add('xn-unavailable',1,lambda x,c:x.failed+x.not_attempted>0,
    valid=xn_ledger,proc='attempted:n prepared:n failed:n not_attempted:n',topo='expected:n')
R.add('xn-unavailable',2,lambda x,c:not x.xn_association_up and not x.transport_reachable and x.failed+x.not_attempted>0,
    valid=xn_ledger,proc='attempted:n prepared:n failed:n not_attempted:n',topo='expected:n xn_association_up',transport='transport_reachable')
R.add('xn-unavailable',3,lambda x,c:x.ng_available and x.policy_permits_ng and x.target_viable and x.prepared==0,
    conf='policy_permits_ng',core='ng_available',proc='prepared:n',rf='target_viable')

# Each normalized slot is a distinct qualified applicable transaction. An
# explicit failure code is not a timeout or collector-truncated outcome.
def prep_sample(interface):
    return dict(interface=interface,attempts=1,success=1,reject=0,timeout=0,unresolved=0,explicit_reject=0,stage='preparation',
                command_count=1,access_count=1,path_switch_count=1,cause_confirmed=1,core_request_seen=1,core_response_seen=1)
reject_change=dict(success=0,reject=1,explicit_reject=1,command_count=0,access_count=0,path_switch_count=0)
R.hypothesis('xn-prep-reject',prep_sample('xn'),reject_change)
R.add('xn-prep-reject',1,lambda x,c:rejected(x,c) and x.interface=='synthetic-xn',
    valid=outcome_valid,proc='interface:t attempts:n success:n reject:n timeout:n unresolved:n explicit_reject stage:t')
R.add('xn-prep-reject',2,lambda x,c:rejected(x,c) and x.cause_confirmed,
    valid=outcome_valid,admission='cause_confirmed explicit_reject',proc='attempts:n success:n reject:n timeout:n unresolved:n explicit_reject stage:t')
R.add('xn-prep-reject',3,lambda x,c:x.reject==1 and x.command_count==x.access_count==0,
    valid=lambda x,c:outcome_valid(x,c) and x.access_count<=x.command_count<=x.success,
    proc='attempts:n success:n reject:n timeout:n unresolved:n command_count:n',rach='access_count:n')

R.hypothesis('ng-prep-reject',prep_sample('ng'),reject_change)
R.add('ng-prep-reject',1,lambda x,c:rejected(x,c) and x.interface=='synthetic-ng',
    valid=outcome_valid,admission='explicit_reject',proc='interface:t attempts:n success:n reject:n timeout:n unresolved:n explicit_reject stage:t')
R.add('ng-prep-reject',2,lambda x,c:rejected(x,c) and x.cause_confirmed and x.core_request_seen and x.core_response_seen and x.command_count==0,
    valid=lambda x,c:outcome_valid(x,c) and x.command_count<=x.success,
    admission='cause_confirmed explicit_reject',core='core_request_seen core_response_seen',proc='attempts:n success:n reject:n timeout:n unresolved:n explicit_reject stage:t command_count:n')
R.add('ng-prep-reject',3,lambda x,c:x.reject==1 and x.core_request_seen and x.core_response_seen and x.path_switch_count==0,
    valid=lambda x,c:outcome_valid(x,c) and x.path_switch_count<=x.success,
    core='core_request_seen core_response_seen',paths='path_switch_count:n',proc='attempts:n success:n reject:n timeout:n unresolved:n')

admission_normal=dict(attempts=10,success=9,reject=1,timeout=0,unresolved=0,reference_attempts=10,reference_reject=1,
    explicit_resource_reject=0,target_utilization=.5,target_viable=1,protocol_compatible=1,path_available=1)
R.hypothesis('target-admission',admission_normal,dict(success=3,reject=7,explicit_resource_reject=1,target_utilization=.95))
def candidate_excess(x,c):return x.reject/x.attempts-x.reference_reject/x.reference_attempts
R.add('target-admission',1,lambda x,c:candidate_excess(x,c)>=c.deficit_increase,
    valid=lambda x,c:partition(x,c) and x.reference_attempts>=c.min_events and x.reference_reject<=x.reference_attempts and x.attempts>=c.min_events,
    admission='reference_attempts:n reference_reject:n',proc='attempts:n success:n reject:n timeout:n unresolved:n',
    metrics={'mean_rejection_share_increase':('fraction',candidate_excess)})
R.add('target-admission',2,lambda x,c:x.reject>0 and x.explicit_resource_reject and x.target_utilization>=c.admission_pressure,
    valid=partition,admission='explicit_resource_reject',budget='target_utilization:f',proc='attempts:n success:n reject:n timeout:n unresolved:n')
R.add('target-admission',3,lambda x,c:x.target_viable and x.protocol_compatible and x.path_available and x.reject>0,
    valid=partition,cap='protocol_compatible',paths='path_available',proc='attempts:n success:n reject:n timeout:n unresolved:n',rf='target_viable')

R.hypothesis('context-incompatibility',dict(affected_attempts=10,affected_reject=1,compatible_attempts=10,compatible_reject=1,compatible_success=9,
    required_feature='feature-a',actual_feature='feature-a',cause_unsupported=0,explicit_reject=0,target_utilization=.5,path_available=1,bearer_matched=1),
    dict(affected_reject=7,actual_feature='feature-b',cause_unsupported=1,explicit_reject=1))
context_delta=lambda x,c:x.affected_reject/x.affected_attempts-x.compatible_reject/x.compatible_attempts
context_valid=lambda x,c:min(x.affected_attempts,x.compatible_attempts)>=c.min_events and x.affected_reject<=x.affected_attempts and x.compatible_reject<=x.compatible_attempts
R.add('context-incompatibility',1,lambda x,c:x.bearer_matched and context_delta(x,c)>=c.deficit_increase,
    valid=context_valid,admission='affected_reject:n compatible_reject:n',cap='affected_attempts:n compatible_attempts:n',proc='affected_attempts:n affected_reject:n compatible_attempts:n compatible_reject:n',qos='bearer_matched',
    metrics={'mean_capability_cohort_excess':('fraction',context_delta)})
R.add('context-incompatibility',2,lambda x,c:x.cause_unsupported and x.explicit_reject and x.required_feature!=x.actual_feature,
    admission='cause_unsupported',conf='required_feature:t actual_feature:t',proc='explicit_reject')
R.add('context-incompatibility',3,lambda x,c:x.compatible_success/x.compatible_attempts>=c.adverse_floor and x.target_utilization<c.admission_pressure and x.path_available,
    valid=lambda x,c:x.compatible_attempts>=c.min_events and x.compatible_success+x.compatible_reject==x.compatible_attempts,
    admission='compatible_success:n compatible_reject:n',budget='target_utilization:f',cap='compatible_attempts:n',paths='path_available')

R.hypothesis('preparation-timeout',dict(prep_ms=100,deadline_ms=300,response_ms=180,response_received=1,capture_end_ms=500,abort_ms=400,
    target_request_ms=120,target_response_ms=160,target_request_seen=1,target_response_seen=1,explicit_reject=0,transaction_complete=1,clock_uncertainty_ms=1),
    dict(response_ms=350,target_response_ms=330,abort_ms=310))
timeout_valid=lambda x,c:0<=x.prep_ms<x.deadline_ms<x.capture_end_ms<=c.bin_seconds*1000 and x.prep_ms<=x.abort_ms<=x.capture_end_ms and ((x.response_received and x.prep_ms<=x.response_ms<=x.capture_end_ms) or (not x.response_received and x.response_ms==0))
timeout=lambda x,c:(not x.response_received or x.response_ms>x.deadline_ms) and x.abort_ms>=x.deadline_ms
R.add('preparation-timeout',1,timeout,valid=timeout_valid,
    mob='abort_ms:ms',proc='prep_ms:ms deadline_ms:ms response_ms:ms response_received capture_end_ms:ms')
R.add('preparation-timeout',2,lambda x,c:x.target_request_seen and x.target_response_seen and x.target_response_ms>x.deadline_ms and x.response_received and x.response_ms>x.deadline_ms,
    valid=lambda x,c:timeout_valid(x,c) and 0<=x.prep_ms<=x.target_request_ms<=x.target_response_ms<=x.response_ms and x.target_request_seen and x.target_response_seen,
    proc='prep_ms:ms deadline_ms:ms response_ms:ms response_received capture_end_ms:ms abort_ms:ms',
    transport='target_request_ms:ms target_response_ms:ms target_request_seen target_response_seen',
    metrics={'mean_target_processing_duration':('ms',lambda x,c:x.target_response_ms-x.target_request_ms)})
R.add('preparation-timeout',3,lambda x,c:not x.explicit_reject and timeout(x,c),
    valid=lambda x,c:timeout_valid(x,c) and x.transaction_complete and x.clock_uncertainty_ms<=c.clock_uncertainty_ms,
    measurement='transaction_complete',proc='prep_ms:ms deadline_ms:ms response_ms:ms response_received capture_end_ms:ms abort_ms:ms explicit_reject',sync='clock_uncertainty_ms:ms')

R.hypothesis('relation-asymmetry',dict(forward_attempts=10,forward_failures=1,reverse_attempts=10,reverse_failures=1,forward_relation_usable=1,reverse_relation_usable=1,
    forward_offset=0,reverse_offset=0,forward_load=.4,reverse_load=.4,forward_slope=3,reverse_slope=3,matched_travel=1,identity_verified=1),
    dict(forward_failures=7,forward_relation_usable=0,forward_offset=8))
asymmetry=lambda x,c:x.forward_failures/x.forward_attempts-x.reverse_failures/x.reverse_attempts
R.add('relation-asymmetry',1,lambda x,c:x.identity_verified and asymmetry(x,c)>=c.deficit_increase,
    valid=lambda x,c:min(x.forward_attempts,x.reverse_attempts)>=c.min_events and x.forward_failures<=x.forward_attempts and x.reverse_failures<=x.reverse_attempts,
    measurement='forward_attempts:n reverse_attempts:n',mob='forward_attempts:n reverse_attempts:n forward_failures:n reverse_failures:n',topo='identity_verified',
    metrics={'mean_directed_failure_share_excess':('fraction',asymmetry)})
R.add('relation-asymmetry',2,lambda x,c:x.reverse_relation_usable and (not x.forward_relation_usable or abs(x.forward_offset-x.reverse_offset)>=c.quality_margin_db),
    conf='forward_offset:db reverse_offset:db',topo='forward_relation_usable reverse_relation_usable')
R.add('relation-asymmetry',3,lambda x,c:x.matched_travel and within(x.forward_load,x.reverse_load,c.loss_fraction) and within(x.forward_slope,x.reverse_slope,c.replay_tolerance_db),
    budget='forward_load:f reverse_load:f',rf='forward_slope:db reverse_slope:db',spatial='matched_travel')
FAMILY=R.family

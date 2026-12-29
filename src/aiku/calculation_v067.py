"""QoS identity, effective profile, bearer mapping and admission."""
from .qos_calculation import *
R=Registry(67)

R.hypothesis('class-label-mix',dict(total=10,matched=10,mismatched=0,unresolved=0,profile_verified=1,policy_verified=1,resource_matched=1,version_matched=1,exception=0,transition=0,cohort_matched=1,inventory_complete=1),dict(matched=3,mismatched=7))
R.add('class-label-mix',1,lambda x,c:mismatch_share(x,c)>=c.deficit_increase,valid=complete_class,measurement='total:n',qclass='matched:n mismatched:n unresolved:n',metrics={'mean_class_mismatch_share':('fraction',mismatch_share)})
R.add('class-label-mix',2,lambda x,c:mismatch_share(x,c)>=c.deficit_increase,valid=lambda x,c:complete_class(x,c) and x.profile_verified and x.policy_verified and x.resource_matched and x.version_matched,conf='policy_verified version_matched',core='resource_matched',qclass=CLASS+' profile_verified')
R.add('class-label-mix',3,lambda x,c:mismatch_share(x,c)>=c.deficit_increase and not(x.exception or x.transition) and x.cohort_matched,valid=lambda x,c:complete_class(x,c) and x.inventory_complete,measurement='inventory_complete',mob='transition',qclass=CLASS+' exception cohort_matched')

R.hypothesis('custom-5qi-profile',dict(reported_profile=1,actual_profile=1,reported_known=1,actual_known=1,policy_verified=1,resource_type_match=1,actual_pdb_ms=100,reported_pdb_ms=100,actual_per=.001,reported_per=.001,override=0,profile_local=1,inventory_complete=1),dict(reported_profile=2,reported_pdb_ms=200,reported_per=.01))
def profile_difference(x,c):return not x.reported_known or x.reported_profile!=x.actual_profile or x.actual_pdb_ms!=x.reported_pdb_ms or x.actual_per!=x.reported_per
PROFILE='reported_profile:n actual_profile:n reported_known actual_known actual_pdb_ms:ms reported_pdb_ms:ms actual_per:f reported_per:f'
def profile_valid(x,c):return x.actual_known and x.actual_profile>0 and x.actual_pdb_ms>0 and (not x.reported_known or x.reported_profile>0 and x.reported_pdb_ms>0)
R.add('custom-5qi-profile',1,profile_difference,valid=profile_valid,measurement='reported_known',qclass=PROFILE)
R.add('custom-5qi-profile',2,profile_difference,valid=lambda x,c:profile_valid(x,c) and x.policy_verified and x.resource_type_match,conf='policy_verified',core='resource_type_match',qclass=PROFILE,metrics={'mean_reported_budget_difference':('ms',lambda x,c:abs(x.actual_pdb_ms-x.reported_pdb_ms))})
R.add('custom-5qi-profile',3,lambda x,c:profile_difference(x,c) and x.profile_local and not x.override,valid=lambda x,c:profile_valid(x,c) and x.inventory_complete,conf='override',measurement='inventory_complete',qclass=PROFILE+' profile_local')

R.hypothesis('qfi-scope',dict(first_qfi=7,second_qfi=7,first_session=1,second_session=2,first_profile=1,second_profile=1,reported_combined=0,identity_matched=1,transition=0,field_identified=1,inventory_complete=1),dict(second_profile=2,reported_combined=1))
QFI='first_qfi:n second_qfi:n first_profile:n second_profile:n reported_combined'
SESS='first_session:n second_session:n identity_matched'
def qfi_valid(x,c):return x.identity_matched and 0<=x.first_qfi<=63 and 0<=x.second_qfi<=63 and min(x.first_session,x.second_session,x.first_profile,x.second_profile)>0
def qfi_mixed(x,c):return x.first_qfi==x.second_qfi and x.first_session!=x.second_session and x.first_profile!=x.second_profile and x.reported_combined
R.add('qfi-scope',1,qfi_mixed,valid=qfi_valid,measurement='reported_combined',paths=SESS,qclass=QFI)
R.add('qfi-scope',2,qfi_mixed,valid=qfi_valid,paths=SESS,qclass=QFI)
R.add('qfi-scope',3,lambda x,c:x.reported_combined and not x.transition and x.field_identified,valid=lambda x,c:x.inventory_complete and x.identity_matched,core='transition identity_matched',measurement='inventory_complete field_identified',qclass='reported_combined')

R.hypothesis('sdap-mapping-gap',dict(expected_drb=1,actual_drb=1,received_drb=1,flow_matched=1,mapping_verified=1,eligible=10,failed=1,reference_eligible=10,reference_failed=1,reflective_valid=0,default_valid=0,reconfig=0,shared_unknown=0,capture_complete=1),dict(actual_drb=2,received_drb=2,failed=8))
R.add('sdap-mapping-gap',1,lambda x,c:x.expected_drb!=x.actual_drb and increased(x,c),valid=lambda x,c:ledger(x,c) and x.flow_matched and min(x.expected_drb,x.actual_drb)>0,flow=RATE,paths='actual_drb:n flow_matched',qclass='expected_drb:n')
R.add('sdap-mapping-gap',2,lambda x,c:x.expected_drb!=x.actual_drb and x.received_drb==x.actual_drb,valid=lambda x,c:x.mapping_verified and x.flow_matched and min(x.expected_drb,x.actual_drb,x.received_drb)>0,flow='received_drb:n flow_matched',qclass='expected_drb:n',rrc='actual_drb:n mapping_verified')
R.add('sdap-mapping-gap',3,lambda x,c:not(x.reflective_valid or x.default_valid or x.reconfig or x.shared_unknown),valid=lambda x,c:x.capture_complete and x.flow_matched,measurement='capture_complete',paths='flow_matched shared_unknown',qclass='reflective_valid default_valid reconfig')

R.hypothesis('drb-aggregation',dict(shared_flows=1,total_tb=10,attributed_tb=10,unattributed_tb=0,reported_class_tb=10,mapping_matched=1,independent_class_metric=1,coverage_complete=1,granularity_verified=1),dict(shared_flows=3,attributed_tb=3,unattributed_tb=7,independent_class_metric=0))
def tb_ledger(x,c):return x.total_tb>=c.min_events and x.total_tb==x.attributed_tb+x.unattributed_tb and x.reported_class_tb<=x.total_tb
def unjustified(x,c):return x.shared_flows>1 and x.reported_class_tb>x.attributed_tb
TB='total_tb:n attributed_tb:n unattributed_tb:n reported_class_tb:n'
R.add('drb-aggregation',1,unjustified,valid=tb_ledger,measurement='reported_class_tb:n',paths='shared_flows:n',qclass='total_tb:n attributed_tb:n unattributed_tb:n',metrics={'mean_unattributed_tb_share':('fraction',lambda x,c:x.unattributed_tb/x.total_tb)})
R.add('drb-aggregation',2,unjustified,valid=lambda x,c:tb_ledger(x,c) and x.mapping_matched and x.granularity_verified,hproc=TB+' granularity_verified',paths='shared_flows:n mapping_matched',qclass='reported_class_tb:n')
R.add('drb-aggregation',3,lambda x,c:unjustified(x,c) and not x.independent_class_metric,valid=lambda x,c:tb_ledger(x,c) and x.coverage_complete,flow='independent_class_metric',measurement='coverage_complete',paths='shared_flows:n',qclass=TB)

R.hypothesis('eps-default-bearer',dict(actual_bearer=1,reported_bearer=1,actual_role=1,reported_role=1,service_flow_matched=1,nas_verified=1,inventory_complete=1,policy_variant=0,bearer_change=0,classification_verified=1),dict(reported_bearer=2,reported_role=2))
def bearer_diff(x,c):return x.actual_bearer!=x.reported_bearer or x.actual_role!=x.reported_role
BEAR='actual_bearer:n reported_bearer:n actual_role:code reported_role:code'
R.add('eps-default-bearer',1,bearer_diff,valid=lambda x,c:x.service_flow_matched and min(x.actual_bearer,x.reported_bearer)>0,paths='actual_bearer:n service_flow_matched',qclass='reported_bearer:n actual_role:code reported_role:code')
R.add('eps-default-bearer',2,bearer_diff,valid=lambda x,c:x.nas_verified and x.inventory_complete and x.service_flow_matched and min(x.actual_bearer,x.reported_bearer)>0,core='nas_verified inventory_complete',paths='actual_bearer:n service_flow_matched',qclass='reported_bearer:n actual_role:code reported_role:code')
R.add('eps-default-bearer',3,lambda x,c:bearer_diff(x,c) and not(x.policy_variant or x.bearer_change),valid=lambda x,c:x.classification_verified,core='policy_variant bearer_change',measurement='classification_verified',qclass=BEAR)

R.hypothesis('qos-rule-mismatch',dict(expected_flow=1,actual_flow=1,expected_rule=1,applied_rule=1,policy_verified=1,precedence_verified=1,traffic_matched=1,fallback=0,precedence_changed=0,shared_unknown=0,capture_complete=1),dict(actual_flow=2,applied_rule=2))
R.add('qos-rule-mismatch',1,lambda x,c:x.actual_flow!=x.expected_flow,valid=lambda x,c:x.traffic_matched and min(x.expected_flow,x.actual_flow)>0,paths='actual_flow:n traffic_matched',qclass='expected_flow:n')
R.add('qos-rule-mismatch',2,lambda x,c:x.actual_flow!=x.expected_flow and x.applied_rule!=x.expected_rule,valid=lambda x,c:x.traffic_matched and x.policy_verified and x.precedence_verified and min(x.expected_rule,x.applied_rule,x.expected_flow,x.actual_flow)>0,core='policy_verified precedence_verified applied_rule:n',paths='actual_flow:n traffic_matched',qclass='expected_rule:n expected_flow:n')
R.add('qos-rule-mismatch',3,lambda x,c:not(x.fallback or x.precedence_changed or x.shared_unknown),valid=lambda x,c:x.capture_complete and x.traffic_matched,measurement='capture_complete',paths='traffic_matched shared_unknown',qclass='fallback precedence_changed')

R.hypothesis('interworking-class-map',dict(transition=1,source_profile=1,target_profile=1,source_treatment=1,target_treatment=1,policy_verified=1,session_linked=1,actual_mapping=1,display_only=0,new_session=0,demand_changed=0,capture_complete=1),dict(target_profile=2,target_treatment=2))
MAP='source_profile:n target_profile:n source_treatment:n target_treatment:n'
def transition_diff(x,c):return x.source_profile!=x.target_profile and x.source_treatment!=x.target_treatment
R.add('interworking-class-map',1,lambda x,c:x.transition and transition_diff(x,c),valid=lambda x,c:min(x.source_profile,x.target_profile,x.source_treatment,x.target_treatment)>0,mob='transition',qclass=MAP)
R.add('interworking-class-map',2,transition_diff,valid=lambda x,c:x.policy_verified and x.session_linked and x.actual_mapping and min(x.source_profile,x.target_profile,x.source_treatment,x.target_treatment)>0,core='policy_verified',paths='session_linked actual_mapping',qclass=MAP)
R.add('interworking-class-map',3,lambda x,c:x.transition and not(x.display_only or x.new_session or x.demand_changed),valid=lambda x,c:x.capture_complete and x.session_linked,app='demand_changed',measurement='capture_complete',mob='transition new_session session_linked',qclass='display_only')

R.hypothesis('class-treatment-mismatch',dict(expected_treatment=1,actual_treatment=1,profile_verified=1,policy_verified=1,eligible=10,failed=1,reference_eligible=10,reference_failed=1,override=0,active_demand=1,class_attributed=1,inventory_complete=1),dict(actual_treatment=2,failed=8))
R.add('class-treatment-mismatch',1,lambda x,c:x.expected_treatment!=x.actual_treatment,valid=lambda x,c:x.profile_verified and min(x.expected_treatment,x.actual_treatment)>0,conf='actual_treatment:n',qclass='expected_treatment:n profile_verified')
R.add('class-treatment-mismatch',2,lambda x,c:x.expected_treatment!=x.actual_treatment and increased(x,c),valid=lambda x,c:ledger(x,c) and x.profile_verified and x.policy_verified,conf='actual_treatment:n policy_verified',qclass='expected_treatment:n profile_verified',service=RATE)
R.add('class-treatment-mismatch',3,lambda x,c:not x.override and x.active_demand and x.class_attributed,valid=lambda x,c:x.inventory_complete,demand='active_demand',measurement='inventory_complete',qclass='override class_attributed')

R.hypothesis('gbr-admission-reject',dict(attempted=10,completed=10,rejected=0,timed_out=0,unresolved=0,eligible_profile=1,explicit_cause=1,context_verified=1,already_established=0,cancelled=0,profile_valid=1,history_complete=1),dict(completed=3,rejected=7))
ADM='attempted:n completed:n rejected:n timed_out:n unresolved:n'
R.add('gbr-admission-reject',1,lambda x,c:x.rejected/x.attempted>=c.deficit_increase,valid=lambda x,c:partition(x,c) and x.eligible_profile,admission=ADM,qclass='eligible_profile',metrics={'mean_explicit_rejection_share':('fraction',lambda x,c:x.rejected/x.attempted)})
R.add('gbr-admission-reject',2,lambda x,c:x.rejected>0 and x.explicit_cause,valid=lambda x,c:partition(x,c) and x.context_verified and x.eligible_profile,admission=ADM+' explicit_cause',proc='context_verified',qclass='eligible_profile')
R.add('gbr-admission-reject',3,lambda x,c:not(x.already_established or x.cancelled) and x.profile_valid,valid=lambda x,c:x.history_complete,core='already_established cancelled',measurement='history_complete',qclass='profile_valid')
FAMILY=R.family

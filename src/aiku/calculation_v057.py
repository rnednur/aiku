"""Qualified session, QoS, bearer and user-plane establishment evidence."""
from .reliability_calculation import *
from .calculation_v056 import R as PREVIOUS
R=Registry(57,PREVIOUS)
def cohort(x,c):return min(x.attempts,x.reference_attempts)>=c.min_events and x.rejects<=x.attempts and x.reference_rejects<=x.reference_attempts
def excess(x,c):return x.rejects/x.attempts-x.reference_rejects/x.reference_attempts
def request_outcome(x,c):return x.request_received and x.accept_received+x.reject_received<=x.request_received

R.hypothesis('session-eligibility',dict(attempts=10,rejects=1,reference_attempts=10,reference_rejects=1,requested_service_matched=1,eligible_metadata=1,restricted_rejects=0,policy_restricted=0,device_matched=1,admitted=1,smf_delay_ms=20,smf_deadline_ms=100),
    dict(rejects=8,restricted_rejects=8,policy_restricted=1))
R.add('session-eligibility',1,lambda x,c:x.requested_service_matched and excess(x,c)>=c.deficit_increase,
    valid=cohort,core='attempts:n rejects:n reference_attempts:n reference_rejects:n',paths='requested_service_matched',
    metrics={'mean_excess_reject_share':('fraction',excess)})
R.add('session-eligibility',2,lambda x,c:x.eligible_metadata and x.policy_restricted and x.restricted_rejects/x.attempts>=c.adverse_floor,
    valid=lambda x,c:x.attempts>=c.min_events and x.restricted_rejects<=x.rejects<=x.attempts,
    conf='eligible_metadata policy_restricted',core='attempts:n rejects:n restricted_rejects:n')
R.add('session-eligibility',3,lambda x,c:x.admitted and x.device_matched and x.smf_delay_ms<=x.smf_deadline_ms and excess(x,c)>=c.deficit_increase,
    valid=lambda x,c:cohort(x,c) and x.smf_deadline_ms>0,admission='admitted',cap='device_matched',core='attempts:n rejects:n reference_attempts:n reference_rejects:n smf_delay_ms:ms smf_deadline_ms:ms')

R.hypothesis('pdu-session-reject',dict(procedure='pdu-establishment',request_received=1,accept_received=1,reject_received=0,cause_observed=0,reason_matched=0,policy_intentional=0,resource_started=1),
    dict(accept_received=0,reject_received=1,cause_observed=1,reason_matched=1,resource_started=0))
def pdu(x,c):return x.procedure=='synthetic-pdu-establishment' and request_outcome(x,c)
R.add('pdu-session-reject',1,lambda x,c:x.reject_received,valid=pdu,core='procedure:t request_received accept_received reject_received')
R.add('pdu-session-reject',2,lambda x,c:x.reject_received and x.cause_observed and x.reason_matched,valid=lambda x,c:pdu(x,c) and x.reason_matched<=x.cause_observed<=x.reject_received,
    conf='reason_matched',core='procedure:t request_received accept_received reject_received cause_observed')
R.add('pdu-session-reject',3,lambda x,c:x.reject_received and not(x.policy_intentional or x.resource_started),valid=lambda x,c:pdu(x,c) and x.resource_started<=x.request_received,
    core='procedure:t request_received accept_received reject_received policy_intentional',proc='resource_started')

R.hypothesis('pdu-response-missing',dict(procedure='pdu-establishment',request_received=1,processing_started=1,response_sent=1,completed=1,start_ms=100,deadline_ms=300,finish_ms=220,capture_end_ms=500,reject_received=0,duplicate=0,inventory_complete=1),
    dict(response_sent=0,completed=0,finish_ms=0))
def pending_pdu(x,c):return x.procedure=='synthetic-pdu-establishment' and deadline(x,c) and x.completed+x.reject_received<=x.request_received
R.add('pdu-response-missing',1,lambda x,c:x.request_received and delayed(x,c) and not x.reject_received,valid=pending_pdu,
    core='procedure:t request_received completed reject_received',proc='start_ms:ms deadline_ms:ms finish_ms:ms capture_end_ms:ms')
R.add('pdu-response-missing',2,lambda x,c:x.processing_started and not x.response_sent and delayed(x,c) and not x.reject_received,
    valid=lambda x,c:pending_pdu(x,c) and x.completed<=x.response_sent<=x.processing_started<=x.request_received,
    core='procedure:t request_received completed reject_received',proc='processing_started response_sent start_ms:ms deadline_ms:ms finish_ms:ms capture_end_ms:ms')
R.add('pdu-response-missing',3,lambda x,c:x.request_received and delayed(x,c) and not(x.reject_received or x.duplicate),
    valid=lambda x,c:pending_pdu(x,c) and x.inventory_complete,
    core='procedure:t request_received completed reject_received start_ms:ms deadline_ms:ms finish_ms:ms capture_end_ms:ms',measurement='inventory_complete duplicate')

R.hypothesis('core-transaction-delay',dict(request_received=1,completed=1,start_ms=100,deadline_ms=200,finish_ms=150,capture_end_ms=600,dependency_matched=1,dep_start_ms=110,dep_end_ms=130,offered=10,delivered=10,policy_reject=0,auth_failed=0,transport_ms=10,transport_budget_ms=50,clock_error_ms=2,load_matched=1),
    dict(finish_ms=350,dep_end_ms=330,delivered=2))
def core_delay(x,c):return x.request_received and deadline(x,c)
R.add('core-transaction-delay',1,lambda x,c:delayed(x,c),valid=core_delay,core='request_received completed',proc='start_ms:ms deadline_ms:ms finish_ms:ms capture_end_ms:ms',
    metrics={'mean_completion_delay':('ms',lambda x,c:(x.finish_ms if x.completed else x.capture_end_ms)-x.start_ms)})
R.add('core-transaction-delay',2,lambda x,c:x.dependency_matched and delayed(x,c) and x.dep_end_ms-x.dep_start_ms>x.deadline_ms-x.start_ms and x.delivered<x.offered,
    valid=lambda x,c:core_delay(x,c) and x.start_ms<=x.dep_start_ms<=x.dep_end_ms<=(x.finish_ms if x.completed else x.capture_end_ms) and x.offered>0 and x.delivered<=x.offered,
    core='request_received completed',dep='dependency_matched dep_start_ms:ms dep_end_ms:ms',proc='start_ms:ms deadline_ms:ms finish_ms:ms capture_end_ms:ms',service='offered:n delivered:n')
R.add('core-transaction-delay',3,lambda x,c:delayed(x,c) and x.load_matched and not(x.policy_reject or x.auth_failed) and x.transport_ms<=x.transport_budget_ms,
    valid=lambda x,c:core_delay(x,c) and x.transport_budget_ms>0 and x.clock_error_ms<=c.timing_tolerance_ms,
    conf='policy_reject',core='request_received completed start_ms:ms deadline_ms:ms finish_ms:ms capture_end_ms:ms auth_failed',demand='load_matched',sync='clock_error_ms:ms',transport='transport_ms:ms transport_budget_ms:ms')

R.hypothesis('initial-context-failure',dict(procedure='ng-initial-context',request_received=1,context_success=1,context_failed=0,ran_received=1,security_completed=1,nas_delivered=1,f1_failure=0,session_partial=0,inventory_complete=1),
    dict(context_success=0,context_failed=1,security_completed=0))
def initial_context(x,c):return x.procedure=='synthetic-ng-initial-context' and x.context_success+x.context_failed<=x.request_received
R.add('initial-context-failure',1,lambda x,c:x.context_failed,valid=initial_context,core='procedure:t request_received',proc='context_success context_failed')
R.add('initial-context-failure',2,lambda x,c:x.context_failed and x.ran_received and not x.security_completed,
    valid=lambda x,c:initial_context(x,c) and x.context_success<=x.security_completed<=x.ran_received<=x.request_received,
    core='procedure:t request_received',proc='context_success context_failed ran_received',rrc='security_completed')
R.add('initial-context-failure',3,lambda x,c:x.nas_delivered and x.context_failed and not(x.f1_failure or x.session_partial),
    valid=lambda x,c:initial_context(x,c) and x.inventory_complete,core='procedure:t request_received nas_delivered',measurement='inventory_complete',paths='session_partial',proc='context_success context_failed f1_failure')

R.hypothesis('pdu-resource-failure',dict(requested=4,success=4,failed=0,nas_accepted=1,session_identity_matched=1,ran_rejected=0,up_established=4,resource_load=5,resource_capacity=10,partial_flow_only=0,inventory_complete=1),
    dict(success=1,failed=3,ran_rejected=3,up_established=1,resource_load=10))
def session_ledger(x,c):return x.requested>0 and x.success+x.failed==x.requested
R.add('pdu-resource-failure',1,lambda x,c:x.failed>0,valid=session_ledger,core='requested:n failed:n',paths='success:n',
    metrics={'mean_resource_failure_share':('fraction',lambda x,c:x.failed/x.requested)})
R.add('pdu-resource-failure',2,lambda x,c:x.failed>0 and x.ran_rejected==x.failed and x.up_established==x.success and x.resource_load/x.resource_capacity>=c.admission_pressure,
    valid=lambda x,c:session_ledger(x,c) and x.ran_rejected<=x.failed and x.up_established<=x.success and x.resource_capacity>0 and x.resource_load<=x.resource_capacity,
    admission='resource_load:n resource_capacity:n',core='requested:n failed:n',paths='success:n up_established:n',proc='ran_rejected:n')
R.add('pdu-resource-failure',3,lambda x,c:x.nas_accepted and x.session_identity_matched and not x.partial_flow_only and x.failed>0,
    valid=lambda x,c:session_ledger(x,c) and x.inventory_complete,
    core='requested:n failed:n nas_accepted',measurement='inventory_complete',paths='success:n session_identity_matched partial_flow_only')

R.hypothesis('qos-partial-failure',dict(session_success=1,requested_flows=4,success_flows=4,failed_flows=0,resource_rejects=0,qos_profile_matched=1,capacity=10,used=5,intentional_change=0,unique_flows=4,inventory_complete=1),
    dict(success_flows=2,failed_flows=2,resource_rejects=2,used=10))
def flows(x,c):return x.requested_flows>0 and x.success_flows+x.failed_flows==x.requested_flows
R.add('qos-partial-failure',1,lambda x,c:x.session_success and x.success_flows>0 and x.failed_flows>0,
    valid=flows,core='session_success',paths='requested_flows:n',qos='success_flows:n failed_flows:n',
    metrics={'mean_failed_flow_share':('fraction',lambda x,c:x.failed_flows/x.requested_flows)})
R.add('qos-partial-failure',2,lambda x,c:x.session_success and x.success_flows>0 and x.failed_flows>0 and x.resource_rejects==x.failed_flows and x.qos_profile_matched and x.used/x.capacity>=c.admission_pressure,
    valid=lambda x,c:flows(x,c) and x.resource_rejects<=x.failed_flows and x.capacity>0 and x.used<=x.capacity,
    admission='resource_rejects:n',budget='capacity:n used:n',core='session_success',qos='requested_flows:n success_flows:n failed_flows:n qos_profile_matched')
R.add('qos-partial-failure',3,lambda x,c:x.session_success and x.success_flows>0 and x.failed_flows>0 and not x.intentional_change,
    valid=lambda x,c:flows(x,c) and x.unique_flows==x.requested_flows and x.inventory_complete,
    core='session_success',measurement='unique_flows:n inventory_complete',qos='requested_flows:n success_flows:n failed_flows:n intentional_change')

R.hypothesis('e1-bearer-failure',dict(procedure='e1-bearer-setup',request_received=1,completed=1,explicit_failure=0,endpoint_matched=1,bearer_matched=1,session_accepted=1,split=1,ng_reject=0,drb_failed=0,inventory_complete=1),
    dict(completed=0,explicit_failure=1))
def e1setup(x,c):return x.procedure=='synthetic-e1-bearer-setup' and x.completed+x.explicit_failure<=x.request_received
R.add('e1-bearer-failure',1,lambda x,c:x.explicit_failure,valid=e1setup,paths='bearer_matched',proc='procedure:t request_received completed explicit_failure')
R.add('e1-bearer-failure',2,lambda x,c:x.explicit_failure and x.endpoint_matched and x.bearer_matched and x.session_accepted,valid=e1setup,
    core='session_accepted',paths='bearer_matched',proc='procedure:t request_received completed explicit_failure endpoint_matched')
R.add('e1-bearer-failure',3,lambda x,c:x.split and x.explicit_failure and not(x.ng_reject or x.drb_failed),
    valid=lambda x,c:e1setup(x,c) and x.inventory_complete,core='ng_reject procedure:t request_received completed explicit_failure',measurement='inventory_complete',rrc='drb_failed',topo='split')

R.hypothesis('drb-config-failure',dict(requested=2,sent=2,received=2,applied=2,completed=2,session_accepted=1,release_intentional=0,drb_matched=1),
    dict(applied=0,completed=0))
def drb(x,c):return x.requested>0 and x.completed<=x.applied<=x.received<=x.sent<=x.requested
R.add('drb-config-failure',1,lambda x,c:x.completed<x.requested,valid=drb,paths='requested:n',rrc='sent:n received:n applied:n completed:n')
R.add('drb-config-failure',2,lambda x,c:x.received==x.sent and x.applied<x.received and x.completed<x.requested,valid=drb,
    proc='requested:n sent:n',rrc='received:n applied:n completed:n',
    metrics={'mean_application_deficit':('fraction',lambda x,c:1-x.applied/x.requested)})
R.add('drb-config-failure',3,lambda x,c:x.session_accepted and x.drb_matched and not x.release_intentional and x.completed<x.requested,valid=drb,
    core='session_accepted',paths='requested:n drb_matched',rrc='sent:n received:n applied:n completed:n release_intentional')

R.hypothesis('userplane-unreachable',dict(signaling_success=1,ul_offered=10,dl_offered=10,ul_delivered=10,dl_delivered=10,ul_boundary=10,dl_boundary=10,tunnel_active=1,transport_reachable=1,service_usable=1,app_demand=1,app_limited=0,policy_filter=0,test_supported=1),
    dict(ul_delivered=0,dl_delivered=0,ul_boundary=0,dl_boundary=0,tunnel_active=0,service_usable=0))
def packets(x,c):return min(x.ul_offered,x.dl_offered)>0 and x.ul_delivered<=x.ul_offered and x.dl_delivered<=x.dl_offered
def both_lost(x,c):return x.ul_delivered==0 and x.dl_delivered==0
R.add('userplane-unreachable',1,lambda x,c:x.signaling_success and both_lost(x,c) and not x.service_usable,valid=packets,
    demand='ul_offered:n dl_offered:n',flow='ul_delivered:n dl_delivered:n',proc='signaling_success',service='service_usable')
R.add('userplane-unreachable',2,lambda x,c:x.transport_reachable and not x.tunnel_active and x.ul_boundary==x.dl_boundary==0 and both_lost(x,c),
    valid=lambda x,c:packets(x,c) and x.ul_delivered<=x.ul_boundary<=x.ul_offered and x.dl_delivered<=x.dl_boundary<=x.dl_offered,
    flow='ul_offered:n dl_offered:n ul_delivered:n dl_delivered:n ul_boundary:n dl_boundary:n',paths='tunnel_active',transport='transport_reachable')
R.add('userplane-unreachable',3,lambda x,c:x.app_demand and not(x.app_limited or x.policy_filter) and x.test_supported and both_lost(x,c),
    valid=packets,app='app_limited test_supported',demand='app_demand ul_offered:n dl_offered:n',qos='policy_filter ul_delivered:n dl_delivered:n')
FAMILY=R.family

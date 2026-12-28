"""5GS NAS delivery, registration, authentication and service-access evidence."""
from .reliability_calculation import *
from .calculation_v055 import R as PREVIOUS
R=Registry(56,PREVIOUS)

R.hypothesis('nas-delivery-gap',dict(procedure='initial-registration',rrc_complete=1,initial_nas_sent=1,ngap_sent=1,completed=1,start_ms=100,deadline_ms=200,finish_ms=150,capture_end_ms=500,nas_reject=0,inventory_complete=1),
    dict(completed=0,finish_ms=0))
def initial_nas(x,c):return x.procedure=='synthetic-initial-registration' and deadline(x,c) and x.completed<=x.initial_nas_sent<=x.rrc_complete
R.add('nas-delivery-gap',1,lambda x,c:x.rrc_complete and x.initial_nas_sent and delayed(x,c),
    valid=initial_nas,core='completed deadline_ms:ms finish_ms:ms capture_end_ms:ms',rrc='procedure:t rrc_complete initial_nas_sent start_ms:ms')
R.add('nas-delivery-gap',2,lambda x,c:x.rrc_complete and x.initial_nas_sent and x.ngap_sent and delayed(x,c),
    valid=lambda x,c:initial_nas(x,c) and x.completed<=x.ngap_sent<=x.initial_nas_sent,
    core='completed deadline_ms:ms finish_ms:ms capture_end_ms:ms',proc='ngap_sent',rrc='procedure:t rrc_complete initial_nas_sent start_ms:ms')
R.add('nas-delivery-gap',3,lambda x,c:x.initial_nas_sent and delayed(x,c) and not x.nas_reject,
    valid=lambda x,c:initial_nas(x,c) and x.inventory_complete and x.nas_reject<=x.completed,
    core='procedure:t rrc_complete initial_nas_sent completed start_ms:ms deadline_ms:ms finish_ms:ms capture_end_ms:ms nas_reject',measurement='inventory_complete')

R.hypothesis('identity-procedure-gap',dict(applicable=1,request_sent=1,request_received=1,response_sent=1,response_received=1,valid_outcome=1,auth_failed=0,inventory_complete=1),
    dict(response_sent=0,response_received=0,valid_outcome=0))
def identity(x,c):return x.applicable and x.valid_outcome<=x.response_received<=x.response_sent<=x.request_received<=x.request_sent
R.add('identity-procedure-gap',1,lambda x,c:x.request_sent and not x.valid_outcome,
    valid=identity,core='applicable request_sent request_received response_sent response_received valid_outcome')
R.add('identity-procedure-gap',2,lambda x,c:x.request_received and not x.response_sent and not x.valid_outcome,
    valid=identity,core='applicable request_sent response_received valid_outcome',proc='request_received response_sent')
R.add('identity-procedure-gap',3,lambda x,c:x.request_sent and not(x.valid_outcome or x.auth_failed),
    valid=lambda x,c:identity(x,c) and x.inventory_complete,core='applicable request_sent request_received response_sent response_received valid_outcome auth_failed',measurement='inventory_complete')

R.hypothesis('authentication-reject',dict(applicable=1,registration_intent=1,request_received=1,response_received=1,accepted=1,explicit_failure=0,cause_observed=0,context_matched=1,delivery_verified=1,security_started=1,inventory_complete=1),
    dict(accepted=0,explicit_failure=1,cause_observed=1,security_started=0))
def auth_outcome(x,c):return x.applicable and x.registration_intent and x.accepted+x.explicit_failure<=x.response_received<=x.request_received
R.add('authentication-reject',1,lambda x,c:x.explicit_failure,valid=auth_outcome,core='applicable registration_intent request_received response_received accepted explicit_failure')
R.add('authentication-reject',2,lambda x,c:x.explicit_failure and x.cause_observed and x.context_matched,valid=lambda x,c:auth_outcome(x,c) and x.cause_observed<=x.explicit_failure,
    core='applicable registration_intent request_received response_received accepted explicit_failure cause_observed',proc='context_matched')
R.add('authentication-reject',3,lambda x,c:x.explicit_failure and x.delivery_verified and not x.security_started,
    valid=lambda x,c:auth_outcome(x,c) and x.inventory_complete and x.security_started<=x.accepted,
    core='applicable registration_intent request_received response_received accepted explicit_failure',measurement='inventory_complete',proc='delivery_verified security_started')

R.hypothesis('authentication-timeout',dict(applicable=1,request_sent=1,request_received=1,response_sent=1,response_received=1,completed=1,start_ms=100,deadline_ms=300,finish_ms=200,capture_end_ms=500,explicit_failure=0,alternate_success=0,inventory_complete=1),
    dict(response_sent=0,response_received=0,completed=0,finish_ms=0))
def auth_pending(x,c):return x.applicable and deadline(x,c) and x.completed<=x.response_received<=x.response_sent<=x.request_received<=x.request_sent and x.completed+x.explicit_failure+x.alternate_success<=x.request_sent
R.add('authentication-timeout',1,lambda x,c:x.request_sent and delayed(x,c) and not(x.explicit_failure or x.alternate_success),valid=auth_pending,
    core='applicable request_sent request_received response_sent response_received completed start_ms:ms deadline_ms:ms finish_ms:ms capture_end_ms:ms explicit_failure alternate_success')
R.add('authentication-timeout',2,lambda x,c:x.request_received and not x.response_sent and delayed(x,c) and not(x.explicit_failure or x.alternate_success),valid=auth_pending,
    core='applicable request_sent completed start_ms:ms deadline_ms:ms finish_ms:ms capture_end_ms:ms explicit_failure alternate_success',proc='request_received response_sent response_received')
R.add('authentication-timeout',3,lambda x,c:x.request_sent and delayed(x,c) and not(x.explicit_failure or x.alternate_success),valid=lambda x,c:auth_pending(x,c) and x.inventory_complete,
    core='applicable request_sent request_received response_sent response_received completed start_ms:ms deadline_ms:ms finish_ms:ms capture_end_ms:ms explicit_failure alternate_success',measurement='inventory_complete')

R.hypothesis('nas-security-failure',dict(applicable=1,auth_completed=1,command_sent=1,command_received=1,completed=1,explicit_failure=0,endpoint_matched=1,as_failure=0,delivery_verified=1,inventory_complete=1),
    dict(completed=0,explicit_failure=1))
def security(x,c):return x.applicable and x.auth_completed and x.completed+x.explicit_failure<=x.command_received<=x.command_sent
R.add('nas-security-failure',1,lambda x,c:x.explicit_failure and not x.completed,valid=security,core='applicable auth_completed command_sent command_received completed explicit_failure')
R.add('nas-security-failure',2,lambda x,c:x.endpoint_matched and x.explicit_failure and x.command_received,valid=security,core='applicable auth_completed command_sent command_received completed explicit_failure',proc='endpoint_matched')
R.add('nas-security-failure',3,lambda x,c:x.explicit_failure and x.delivery_verified and not x.as_failure,valid=lambda x,c:security(x,c) and x.inventory_complete,
    core='applicable auth_completed command_sent command_received completed explicit_failure',measurement='inventory_complete',rrc='as_failure delivery_verified')

R.hypothesis('registration-reject',dict(procedure='registration',eligible=1,request_received=1,reject_received=0,accept_received=1,cause_observed=0,cause_policy_match=0,policy_applicable=1,other_service_opportunities=10,other_service_delivered=10),
    dict(reject_received=1,accept_received=0,cause_observed=1,cause_policy_match=1))
def reg_outcome(x,c):return x.procedure=='synthetic-registration' and x.eligible and x.reject_received+x.accept_received<=x.request_received
R.add('registration-reject',1,lambda x,c:x.reject_received,valid=reg_outcome,core='procedure:t eligible request_received reject_received accept_received')
R.add('registration-reject',2,lambda x,c:x.reject_received and x.cause_observed and x.cause_policy_match and x.policy_applicable,
    valid=lambda x,c:reg_outcome(x,c) and x.cause_observed<=x.reject_received and x.cause_policy_match<=x.cause_observed,
    conf='cause_policy_match policy_applicable',core='procedure:t eligible request_received reject_received accept_received cause_observed')
R.add('registration-reject',3,lambda x,c:x.reject_received and x.policy_applicable and x.other_service_delivered==x.other_service_opportunities,
    valid=lambda x,c:reg_outcome(x,c) and x.other_service_opportunities>0 and x.other_service_delivered<=x.other_service_opportunities,
    conf='policy_applicable',core='procedure:t eligible request_received reject_received accept_received',service='other_service_opportunities:n other_service_delivered:n')

R.hypothesis('registration-no-accept',dict(procedure='registration',eligible=1,request_received=1,processing_started=1,response_sent=1,completed=1,start_ms=100,deadline_ms=300,finish_ms=250,capture_end_ms=500,reject_received=0,alternate_success=0,inventory_complete=1),
    dict(response_sent=0,completed=0,finish_ms=0))
def reg_pending(x,c):return x.procedure=='synthetic-registration' and x.eligible and deadline(x,c) and x.completed+x.reject_received+x.alternate_success<=x.request_received
R.add('registration-no-accept',1,lambda x,c:x.request_received and delayed(x,c) and not(x.reject_received or x.alternate_success),
    valid=reg_pending,core='procedure:t eligible request_received completed start_ms:ms deadline_ms:ms finish_ms:ms capture_end_ms:ms reject_received alternate_success')
R.add('registration-no-accept',2,lambda x,c:x.processing_started and not x.response_sent and delayed(x,c) and not(x.reject_received or x.alternate_success),
    valid=lambda x,c:reg_pending(x,c) and x.completed<=x.response_sent<=x.processing_started<=x.request_received,
    core='procedure:t eligible request_received completed start_ms:ms deadline_ms:ms finish_ms:ms capture_end_ms:ms reject_received alternate_success',proc='processing_started response_sent')
R.add('registration-no-accept',3,lambda x,c:x.request_received and delayed(x,c) and not(x.reject_received or x.alternate_success),
    valid=lambda x,c:reg_pending(x,c) and x.inventory_complete,
    core='procedure:t eligible request_received completed start_ms:ms deadline_ms:ms finish_ms:ms capture_end_ms:ms reject_received alternate_success',measurement='inventory_complete')

R.hypothesis('registration-area-restriction',dict(attempts=10,failures=1,reference_attempts=10,reference_failures=1,area_matched=1,area_rejects=0,policy_restricted=0,roaming_intentional=0,radio_access_ok=1,resource_load=5,resource_capacity=10),
    dict(failures=8,area_rejects=8,policy_restricted=1))
def exposure(x,c):return min(x.attempts,x.reference_attempts)>=c.min_events and x.failures<=x.attempts and x.reference_failures<=x.reference_attempts
def difference(x,c):return x.failures/x.attempts-x.reference_failures/x.reference_attempts
R.add('registration-area-restriction',1,lambda x,c:x.area_matched and difference(x,c)>=c.deficit_increase,
    valid=exposure,core='attempts:n failures:n reference_attempts:n reference_failures:n',spatial='area_matched',
    metrics={'mean_area_failure_share_increase':('fraction',difference)})
R.add('registration-area-restriction',2,lambda x,c:x.policy_restricted and x.area_rejects/x.attempts>=c.adverse_floor,
    valid=lambda x,c:x.attempts>=c.min_events and x.area_rejects<=x.failures<=x.attempts,
    conf='policy_restricted',core='attempts:n failures:n area_rejects:n')
R.add('registration-area-restriction',3,lambda x,c:x.radio_access_ok and not x.roaming_intentional and x.resource_load/x.resource_capacity<c.admission_pressure and x.area_rejects/x.attempts>=c.adverse_floor,
    valid=lambda x,c:x.resource_capacity>0 and x.resource_load<=x.resource_capacity and x.attempts>=c.min_events and x.area_rejects<=x.attempts,
    access='radio_access_ok',budget='resource_load:n resource_capacity:n',core='roaming_intentional attempts:n area_rejects:n')

R.hypothesis('nas-backoff',dict(demand_active=1,intent=1,new_requests=1,prior_reject=1,timer_applicable=1,timer_active=0,reject_ms=100,timer_ms=300,check_ms=500,capture_end_ms=700,inventory_complete=1,uac_deferred=0,idle_inactive=0),
    dict(new_requests=0,timer_active=1,check_ms=200))
def backoff_counts(x,c):return x.intent>0 and x.new_requests<=x.intent
def backoff_time(x,c):return backoff_counts(x,c) and x.timer_ms>0 and 0<=x.reject_ms<=x.check_ms<=x.capture_end_ms<=c.bin_seconds*1000 and x.timer_active==(x.check_ms<x.reject_ms+x.timer_ms)
R.add('nas-backoff',1,lambda x,c:x.demand_active and x.prior_reject and x.new_requests<x.intent,
    valid=backoff_counts,core='prior_reject new_requests:n',demand='demand_active intent:n')
R.add('nas-backoff',2,lambda x,c:x.prior_reject and x.timer_applicable and x.timer_active and x.new_requests<x.intent,
    valid=backoff_time,conf='timer_applicable timer_ms:ms',core='prior_reject timer_active reject_ms:ms check_ms:ms capture_end_ms:ms intent:n new_requests:n',
    metrics={'mean_remaining_applicable_wait':('ms',lambda x,c:max(0,x.reject_ms+x.timer_ms-x.check_ms))})
R.add('nas-backoff',3,lambda x,c:x.timer_active and x.demand_active and not(x.uac_deferred or x.idle_inactive) and x.new_requests<x.intent,
    valid=lambda x,c:backoff_counts(x,c) and x.inventory_complete,access='uac_deferred',measurement='inventory_complete',rrc='timer_active demand_active idle_inactive intent:n new_requests:n')

R.hypothesis('service-request-reject',dict(procedure='service-request',registered=1,eligible=1,request_received=1,reject_received=0,completed=1,resource_load=5,resource_capacity=10,context_matched=1,registration_failure=0,paging_received=1,new_pdu_session=0),
    dict(reject_received=1,completed=0,resource_load=10))
def service_req(x,c):return x.procedure=='synthetic-service-request' and x.registered and x.eligible and x.completed+x.reject_received<=x.request_received
R.add('service-request-reject',1,lambda x,c:x.reject_received,valid=service_req,core='procedure:t registered eligible request_received reject_received completed')
R.add('service-request-reject',2,lambda x,c:x.reject_received and x.context_matched and x.resource_load/x.resource_capacity>=c.admission_pressure,
    valid=lambda x,c:service_req(x,c) and x.resource_capacity>0 and x.resource_load<=x.resource_capacity,
    admission='resource_load:n resource_capacity:n',core='procedure:t registered eligible request_received reject_received completed',proc='context_matched')
R.add('service-request-reject',3,lambda x,c:x.reject_received and not(x.registration_failure or x.new_pdu_session) and x.paging_received,
    valid=service_req,core='procedure:t registered eligible request_received reject_received completed registration_failure',paging='paging_received',paths='new_pdu_session')
FAMILY=R.family

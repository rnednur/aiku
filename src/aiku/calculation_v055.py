"""RRC context setup/resume, paging, AS security and F1 accessibility."""
from .reliability_calculation import *
from .calculation_v054 import R as PREVIOUS
# Preserve all previous reliability pins, typed fields, calculators and fixture definitions.
R=Registry(55,PREVIOUS)
def setup_valid(x,c):return x.procedure=='synthetic-setup' and x.setup_applied<=x.setup_received<=x.setup_sent<=x.request_received and x.reject_received+x.setup_received<=x.request_received
R.hypothesis('rrc-setup-undelivered',dict(procedure='setup',request_received=1,setup_sent=1,setup_received=1,setup_applied=1,reject_received=0,access_completed=1,complete_received=1,dl_sent=2,dl_decoded=2,quality=12,quality_floor=5),
    dict(setup_received=0,setup_applied=0,complete_received=0,dl_decoded=0,quality=0))
R.add('rrc-setup-undelivered',1,lambda x,c:x.setup_sent and not x.setup_received,valid=setup_valid,rrc='procedure:t request_received setup_sent setup_received setup_applied reject_received')
R.add('rrc-setup-undelivered',2,lambda x,c:x.setup_sent and not x.setup_received and x.dl_decoded<x.dl_sent and x.quality<x.quality_floor,
    valid=lambda x,c:setup_valid(x,c) and x.dl_sent>0 and x.dl_decoded<=x.dl_sent,ctrl='dl_sent:n dl_decoded:n',rf='quality:db quality_floor:db',rrc='procedure:t request_received setup_sent setup_received setup_applied reject_received',
    metrics={'mean_dl_delivery_deficit':('fraction',lambda x,c:1-x.dl_decoded/x.dl_sent)})
R.add('rrc-setup-undelivered',3,lambda x,c:x.access_completed and x.request_received and x.setup_sent and not(x.setup_received or x.reject_received or x.complete_received),
    valid=lambda x,c:setup_valid(x,c) and x.complete_received<=x.setup_applied,rach='access_completed',rrc='procedure:t request_received setup_sent setup_received setup_applied reject_received complete_received')

R.hypothesis('rrc-complete-missing',dict(setup_received=1,completed=1,start_ms=100,deadline_ms=200,finish_ms=150,capture_end_ms=500,complete_sent=1,ul_delivered=1,transport_delivered=1,inventory_complete=1,nas_started=0),
    dict(completed=0,finish_ms=0,ul_delivered=0,transport_delivered=0))
R.add('rrc-complete-missing',1,lambda x,c:x.setup_received and delayed(x,c),valid=lambda x,c:deadline(x,c) and x.completed<=x.setup_received,
    rrc='setup_received completed start_ms:ms deadline_ms:ms finish_ms:ms capture_end_ms:ms')
R.add('rrc-complete-missing',2,lambda x,c:x.setup_received and x.complete_sent and delayed(x,c) and (not x.ul_delivered or not x.transport_delivered),
    valid=lambda x,c:deadline(x,c) and x.completed<=x.transport_delivered<=x.ul_delivered<=x.complete_sent<=x.setup_received,
    ctrl='ul_delivered',rrc='setup_received complete_sent completed start_ms:ms deadline_ms:ms finish_ms:ms capture_end_ms:ms',transport='transport_delivered')
R.add('rrc-complete-missing',3,lambda x,c:x.setup_received and delayed(x,c) and not x.nas_started,
    valid=lambda x,c:deadline(x,c) and x.inventory_complete and x.completed<=x.setup_received,
    core='nas_started',measurement='inventory_complete',rrc='setup_received completed start_ms:ms deadline_ms:ms finish_ms:ms capture_end_ms:ms')

R.hypothesis('rrc-setup-timeout',dict(procedure='setup',timer='t300',timer_ms=200,start_ms=100,expiry_ms=0,capture_end_ms=500,expired=0,request_sent=1,request_received=1,setup_received=1,reject_received=0,access_completed=1,deferred=0,new_attempt=0),
    dict(expired=1,expiry_ms=300,setup_received=0))
def t300(x,c):return x.procedure=='synthetic-setup' and x.timer=='synthetic-t300' and timed_expiry(x,c) and x.request_received<=x.request_sent and x.setup_received+x.reject_received<=x.request_received and not(x.expired and (x.setup_received or x.reject_received))
R.add('rrc-setup-timeout',1,lambda x,c:x.request_sent and x.expired,valid=t300,rrc='procedure:t timer:t timer_ms:ms start_ms:ms expiry_ms:ms capture_end_ms:ms expired request_sent request_received setup_received reject_received',metrics={'mean_timer_duration':('ms',lambda x,c:x.timer_ms)})
R.add('rrc-setup-timeout',2,lambda x,c:x.access_completed and x.request_received and x.expired and not x.setup_received,valid=t300,rach='access_completed',rrc='procedure:t timer:t timer_ms:ms start_ms:ms expiry_ms:ms capture_end_ms:ms expired request_sent request_received setup_received reject_received')
R.add('rrc-setup-timeout',3,lambda x,c:x.expired and not(x.deferred or x.new_attempt),valid=t300,access='deferred',rrc='procedure:t timer:t timer_ms:ms start_ms:ms expiry_ms:ms capture_end_ms:ms expired request_sent request_received setup_received reject_received new_attempt')

R.hypothesis('resume-reject',dict(procedure='resume',inactive=1,request_received=1,reject_sent=0,reject_received=0,resume_received=1,fallback_setup=0,t319_expired=0,wait_ms=0,access_completed=1,context_matched=1,policy_allowed=1,resource_used=3,resource_available=10),
    dict(reject_sent=1,reject_received=1,resume_received=0,wait_ms=300,resource_used=10))
def resume_outcome(x,c):return x.procedure=='synthetic-resume' and x.inactive and x.reject_received<=x.reject_sent<=x.request_received and x.reject_received+x.resume_received+x.fallback_setup+x.t319_expired<=x.request_received
R.add('resume-reject',1,lambda x,c:x.reject_received,valid=resume_outcome,rrc='procedure:t inactive request_received reject_sent reject_received resume_received fallback_setup t319_expired')
R.add('resume-reject',2,lambda x,c:x.reject_received and x.context_matched and x.policy_allowed and x.resource_used/x.resource_available>=c.admission_pressure,valid=lambda x,c:resume_outcome(x,c) and 0<x.resource_available and x.resource_used<=x.resource_available,admission='resource_used:n resource_available:n',conf='policy_allowed context_matched',rrc='procedure:t inactive request_received reject_sent reject_received resume_received fallback_setup t319_expired')
R.add('resume-reject',3,lambda x,c:x.access_completed and x.reject_received and x.wait_ms>0,valid=resume_outcome,rach='access_completed',rrc='procedure:t inactive request_received reject_sent reject_received resume_received fallback_setup t319_expired wait_ms:ms')

R.hypothesis('resume-timeout',dict(procedure='resume',timer='t319',inactive=1,timer_ms=200,start_ms=100,expiry_ms=0,capture_end_ms=500,expired=0,request_sent=1,request_received=1,resume_received=1,reject_received=0,fallback_setup=0,context_retrieved=1,response_sent=1,inventory_complete=1),dict(expired=1,expiry_ms=300,resume_received=0,context_retrieved=0,response_sent=0))
def t319(x,c):return x.procedure=='synthetic-resume' and x.timer=='synthetic-t319' and x.inactive and timed_expiry(x,c) and x.request_received<=x.request_sent and x.resume_received+x.reject_received+x.fallback_setup<=x.request_received and not(x.expired and (x.resume_received or x.reject_received or x.fallback_setup))
R.add('resume-timeout',1,lambda x,c:x.request_sent and x.expired,valid=t319,rrc='procedure:t timer:t inactive timer_ms:ms start_ms:ms expiry_ms:ms capture_end_ms:ms expired request_sent request_received resume_received reject_received fallback_setup')
R.add('resume-timeout',2,lambda x,c:x.expired and x.request_received and not x.context_retrieved and not x.response_sent,
    valid=lambda x,c:t319(x,c) and x.context_retrieved<=x.request_received and x.resume_received<=x.response_sent<=x.request_received,
    proc='context_retrieved response_sent',rrc='procedure:t timer:t inactive timer_ms:ms start_ms:ms expiry_ms:ms capture_end_ms:ms expired request_sent request_received resume_received reject_received fallback_setup')
R.add('resume-timeout',3,lambda x,c:x.expired,valid=lambda x,c:t319(x,c) and x.inventory_complete,
    measurement='inventory_complete',rrc='procedure:t timer:t inactive timer_ms:ms start_ms:ms expiry_ms:ms capture_end_ms:ms expired request_sent request_received resume_received reject_received fallback_setup')

R.hypothesis('resume-fallback',dict(procedure='resume',inactive=1,request_received=1,resume_received=1,fallback_setup=0,context_retrieved=1,setup_completed=0,offered=10,delivered=10),
    dict(resume_received=0,fallback_setup=1,context_retrieved=0,delivered=0))
def fallback(x,c):return x.procedure=='synthetic-resume' and x.inactive and x.resume_received+x.fallback_setup<=x.request_received and x.setup_completed<=x.fallback_setup
R.add('resume-fallback',1,lambda x,c:x.fallback_setup and not x.resume_received,valid=fallback,rrc='procedure:t inactive request_received resume_received fallback_setup setup_completed')
R.add('resume-fallback',2,lambda x,c:x.fallback_setup and not x.context_retrieved,
    valid=lambda x,c:fallback(x,c) and x.context_retrieved<=x.request_received,proc='context_retrieved',rrc='procedure:t inactive request_received resume_received fallback_setup setup_completed')
R.add('resume-fallback',3,lambda x,c:x.fallback_setup and not x.setup_completed and x.delivered<x.offered,
    valid=lambda x,c:fallback(x,c) and x.offered>0 and x.delivered<=x.offered,rrc='procedure:t inactive request_received resume_received fallback_setup setup_completed',service='offered:n delivered:n',
    metrics={'mean_service_delivery_deficit':('fraction',lambda x,c:1-x.delivered/x.offered)})

R.hypothesis('idle-paging-gap',dict(state='idle',intent=2,ngap_paging=2,radio_paging=2,received=2,responded=2,scope_matched=1,quality=12,quality_floor=5,ue_departed=0,inventory_complete=1),dict(received=0,responded=0,quality=0))
def idle_page(x,c):return x.state=='synthetic-idle' and 0<x.intent and x.responded<=x.ngap_paging<=x.intent
R.add('idle-paging-gap',1,lambda x,c:x.ngap_paging>0 and x.responded<x.ngap_paging,valid=idle_page,core='ngap_paging:n',demand='intent:n',paging='state:t responded:n')
R.add('idle-paging-gap',2,lambda x,c:x.scope_matched and x.radio_paging==x.ngap_paging and x.received<x.radio_paging and x.quality<x.quality_floor,
    valid=lambda x,c:x.state=='synthetic-idle' and 0<x.ngap_paging and x.received<=x.radio_paging<=x.ngap_paging,
    paging='state:t radio_paging:n received:n',proc='ngap_paging:n scope_matched',rf='quality:db quality_floor:db')
R.add('idle-paging-gap',3,lambda x,c:x.scope_matched and not x.ue_departed and x.responded<x.ngap_paging,
    valid=lambda x,c:idle_page(x,c) and x.inventory_complete,measurement='inventory_complete',mob='ue_departed',paging='state:t scope_matched intent:n ngap_paging:n responded:n')

R.hypothesis('inactive-paging-gap',dict(state='inactive',ran_paging=2,eligible_resume=2,responded=2,monitoring_opportunities=2,monitored=2,context_owner_matched=1,scope_matched=1,core_idle_page=0,departed=0,other_resume=0,inventory_complete=1),
    dict(responded=0,monitored=0))
def inactive_page(x,c):return x.state=='synthetic-inactive' and 0<x.eligible_resume<=x.ran_paging and x.responded<=x.eligible_resume
R.add('inactive-paging-gap',1,lambda x,c:x.responded<x.eligible_resume,valid=inactive_page,paging='state:t ran_paging:n',rrc='eligible_resume:n responded:n')
R.add('inactive-paging-gap',2,lambda x,c:x.context_owner_matched and x.scope_matched and x.monitored<x.monitoring_opportunities and x.responded<x.eligible_resume,
    valid=lambda x,c:inactive_page(x,c) and x.monitoring_opportunities==x.ran_paging and x.monitored<=x.monitoring_opportunities,
    drx='monitoring_opportunities:n monitored:n',paging='state:t ran_paging:n scope_matched',rrc='context_owner_matched eligible_resume:n responded:n')
R.add('inactive-paging-gap',3,lambda x,c:x.scope_matched and x.responded<x.eligible_resume and not(x.core_idle_page or x.departed or x.other_resume),
    valid=lambda x,c:inactive_page(x,c) and x.inventory_complete,core='core_idle_page',measurement='inventory_complete',mob='departed other_resume',paging='state:t ran_paging:n scope_matched eligible_resume:n responded:n')

R.hypothesis('as-security-failure',dict(applicable=1,command_received=1,completed=1,explicit_failure=0,context_valid=1,required_features=2,supported_features=2,nas_security_failure=0,prior_context_failed=0,delivery_confirmed=1,inventory_complete=1),
    dict(completed=0,explicit_failure=1,supported_features=1))
def as_outcome(x,c):return x.applicable and x.completed+x.explicit_failure<=x.command_received
R.add('as-security-failure',1,lambda x,c:x.command_received and x.explicit_failure and not x.completed,valid=as_outcome,proc='applicable command_received',rrc='completed explicit_failure')
R.add('as-security-failure',2,lambda x,c:x.context_valid and x.command_received and x.explicit_failure and x.supported_features<x.required_features,
    valid=lambda x,c:as_outcome(x,c) and x.required_features>0 and x.supported_features<=x.required_features,
    cap='required_features:n supported_features:n',proc='applicable context_valid command_received',rrc='completed explicit_failure')
R.add('as-security-failure',3,lambda x,c:x.command_received and x.explicit_failure and not(x.nas_security_failure or x.prior_context_failed) and x.delivery_confirmed,
    valid=lambda x,c:as_outcome(x,c) and x.inventory_complete,core='nas_security_failure prior_context_failed',ctrl='delivery_confirmed',measurement='inventory_complete',rrc='applicable command_received completed explicit_failure')

R.hypothesis('f1-context-failure',dict(split=1,request_sent=1,request_received=1,completed=1,explicit_failure=0,resource_used=3,resource_available=10,compatible=1,du_cu_matched=1,ng_failure=0,inventory_complete=1),
    dict(completed=0,explicit_failure=1,resource_used=10))
def f1(x,c):return x.completed+x.explicit_failure<=x.request_received<=x.request_sent
R.add('f1-context-failure',1,lambda x,c:x.request_received and x.explicit_failure,valid=f1,proc='request_sent request_received explicit_failure',rrc='completed')
R.add('f1-context-failure',2,lambda x,c:x.du_cu_matched and x.compatible and x.explicit_failure and x.resource_used/x.resource_available>=c.admission_pressure,
    valid=lambda x,c:f1(x,c) and x.resource_available>0 and x.resource_used<=x.resource_available,
    admission='resource_used:n resource_available:n',cap='compatible',proc='request_sent request_received explicit_failure completed du_cu_matched')
R.add('f1-context-failure',3,lambda x,c:x.split and x.du_cu_matched and not x.ng_failure and x.explicit_failure,
    valid=lambda x,c:x.inventory_complete,core='ng_failure',measurement='inventory_complete explicit_failure',topo='split du_cu_matched')
FAMILY=R.family

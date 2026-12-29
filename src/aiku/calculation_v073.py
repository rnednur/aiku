"""IMS voice availability, registration, authentication and first signaling boundary."""
from .voice_calculation import *
R=Registry(73)
R.hypothesis('voice-mode-mismatch',dict(expected_mode=1,actual_mode=1,capability_verified=1,eligible_access=1,registered=1,path_verified=1,mode_verified=1,wifi_call=0,legacy_call=0,mode_ambiguous=0),dict(actual_mode=2))
R.add('voice-mode-mismatch',1,lambda x,c:x.expected_mode!=x.actual_mode,valid=lambda x,c:x.capability_verified and x.eligible_access and min(x.expected_mode,x.actual_mode)>0,cap='capability_verified expected_mode:n',ims='eligible_access',mclink='actual_mode:n')
R.add('voice-mode-mismatch',2,lambda x,c:x.expected_mode!=x.actual_mode,valid=lambda x,c:x.path_verified and x.mode_verified and x.registered and min(x.expected_mode,x.actual_mode)>0,core='registered',ims='expected_mode:n mode_verified',paths='actual_mode:n path_verified')
R.add('voice-mode-mismatch',3,lambda x,c:x.mode_verified and not(x.wifi_call or x.legacy_call or x.mode_ambiguous),valid=lambda x,c:x.path_verified,ims='mode_verified',mclink='mode_ambiguous',media='path_verified legacy_call',wifi='wifi_call')

R.hypothesis('ims-entitlement',dict(compatible=1,attempted=10,succeeded=10,rejected=0,timed_out=0,unresolved=0,entitlement_verified=1,allowed=1,policy_verified=1,access_failed=0,transport_failed=0,capture_complete=1),dict(succeeded=3,rejected=7,allowed=0))
R.add('ims-entitlement',1,failed,valid=lambda x,c:eligible_ledger(x,c) and x.compatible,cap='compatible',core='attempted:n',ims='succeeded:n rejected:n timed_out:n unresolved:n')
R.add('ims-entitlement',2,lambda x,c:not x.allowed,valid=lambda x,c:x.entitlement_verified and x.policy_verified,conf='policy_verified',core='entitlement_verified allowed',ims='allowed')
R.add('ims-entitlement',3,lambda x,c:x.compatible and not(x.access_failed or x.transport_failed),valid=lambda x,c:x.capture_complete,access='access_failed',cap='compatible',measurement='capture_complete',transport='transport_failed')

R.hypothesis('ims-access-bearer-gap',dict(attached=1,eligible=1,attempted=10,succeeded=10,rejected=0,timed_out=0,unresolved=0,reachable=1,path_verified=1,request_seen=1,already_usable=0,idle=0),dict(succeeded=3,rejected=7,reachable=0))
R.add('ims-access-bearer-gap',1,failed,valid=lambda x,c:eligible_ledger(x,c) and x.attached,core='attached attempted:n',ims='succeeded:n rejected:n timed_out:n unresolved:n',paths='attached')
R.add('ims-access-bearer-gap',2,lambda x,c:failed(x,c) and not x.reachable,valid=lambda x,c:eligible_ledger(x,c) and x.path_verified,core=LEDGER,paths='path_verified',transport='reachable')
R.add('ims-access-bearer-gap',3,lambda x,c:x.eligible and x.request_seen and not(x.already_usable or x.idle),cap='eligible',core='request_seen already_usable',demand='idle')

R.hypothesis('pcscf-discovery-gap',dict(attempted=10,succeeded=10,rejected=0,timed_out=0,unresolved=0,config_verified=1,discovered=1,reachable=1,alternate_valid=0,attempt_verified=1,capture_complete=1),dict(succeeded=3,timed_out=7,discovered=0,reachable=0))
R.add('pcscf-discovery-gap',1,failed,valid=eligible_ledger,core='attempted:n',ims='succeeded:n rejected:n timed_out:n unresolved:n')
R.add('pcscf-discovery-gap',2,lambda x,c:not x.discovered or not x.reachable,valid=lambda x,c:x.config_verified,conf='config_verified',ims='discovered',transport='reachable')
R.add('pcscf-discovery-gap',3,lambda x,c:x.attempt_verified and not x.alternate_valid,valid=lambda x,c:x.capture_complete,ims='attempt_verified alternate_valid',measurement='capture_complete')

R.hypothesis('ims-registration-gap',dict(attempted=10,succeeded=10,rejected=0,timed_out=0,unresolved=0,origin_requests=10,endpoint_requests=10,final_success=10,boundary_matched=1,challenge_success=0,reregistration=0,capture_complete=1),dict(succeeded=3,timed_out=7,endpoint_requests=3,final_success=3))
R.add('ims-registration-gap',1,failed,valid=eligible_ledger,ims=LEDGER)
R.add('ims-registration-gap',2,lambda x,c:x.final_success/x.origin_requests<=1-c.deficit_increase,valid=lambda x,c:x.origin_requests>=c.min_events and x.final_success<=x.endpoint_requests<=x.origin_requests and x.boundary_matched,ims='origin_requests:n final_success:n',proc='endpoint_requests:n boundary_matched')
R.add('ims-registration-gap',3,lambda x,c:not(x.challenge_success or x.reregistration),valid=lambda x,c:x.capture_complete,ims='challenge_success reregistration',measurement='capture_complete')

R.hypothesis('ims-auth-incomplete',dict(challenges=10,completed=10,failed_count=0,unknown=0,security_verified=1,procedure_matched=1,variant=0,transport_gap=0,capture_complete=1),dict(completed=3,failed_count=7))
def auth_valid(x,c):return x.challenges>=c.min_events and x.challenges==x.completed+x.failed_count+x.unknown and not x.unknown
def auth_failed(x,c):return x.failed_count/x.challenges>=c.deficit_increase
AUTH='challenges:n completed:n failed_count:n unknown:n'
R.add('ims-auth-incomplete',1,auth_failed,valid=auth_valid,ims=AUTH)
R.add('ims-auth-incomplete',2,auth_failed,valid=lambda x,c:auth_valid(x,c) and x.security_verified and x.procedure_matched,core='security_verified',ims=AUTH,proc='procedure_matched')
R.add('ims-auth-incomplete',3,lambda x,c:not(x.variant or x.transport_gap),valid=lambda x,c:x.capture_complete,ims='variant',measurement='capture_complete',transport='transport_gap')

R.hypothesis('ims-registration-reject',dict(attempted=10,succeeded=10,rejected=0,timed_out=0,unresolved=0,final_verified=1,reason_verified=1,matched=1,challenge_success=0,maintenance=0,unrelated=0,capture_complete=1),dict(succeeded=3,rejected=7))
R.add('ims-registration-reject',1,rejected,valid=lambda x,c:eligible_ledger(x,c) and x.final_verified,ims=LEDGER+' final_verified')
R.add('ims-registration-reject',2,rejected,valid=lambda x,c:eligible_ledger(x,c) and x.final_verified and x.reason_verified and x.matched,ims=LEDGER+' final_verified',proc='reason_verified matched')
R.add('ims-registration-reject',3,lambda x,c:not(x.challenge_success or x.maintenance or x.unrelated),valid=lambda x,c:x.capture_complete,conf='maintenance',ims='challenge_success unrelated',measurement='capture_complete')

R.hypothesis('ims-reregistration-loss',dict(previous_registered=1,attempted=10,succeeded=10,rejected=0,timed_out=0,unresolved=0,service_affected=0,access_linked=1,path_verified=1,deregistered=0,normal_refresh=0,alternate_contact=0,capture_complete=1),dict(succeeded=3,timed_out=7,service_affected=1))
R.add('ims-reregistration-loss',1,lambda x,c:failed(x,c) and x.service_affected,valid=lambda x,c:eligible_ledger(x,c) and x.previous_registered,ims=LEDGER+' previous_registered',service='service_affected')
R.add('ims-reregistration-loss',2,failed,valid=lambda x,c:eligible_ledger(x,c) and x.previous_registered and x.access_linked and x.path_verified,core='access_linked',ims=LEDGER+' previous_registered',paths='path_verified')
R.add('ims-reregistration-loss',3,lambda x,c:not(x.deregistered or x.normal_refresh or x.alternate_contact),valid=lambda x,c:x.capture_complete,conf='deregistered',ims='normal_refresh alternate_contact',measurement='capture_complete')

R.hypothesis('ims-signaling-transport',dict(current_ms=20,reference_ms=20,transaction_matched=1,origin_ms=10,boundary_ms=30,receive_ms=35,path_verified=1,transport_delay=0,expected_wait=0,duplicate=0,clock_verified=1,capture_complete=1,direction_matched=1),dict(current_ms=100,boundary_ms=100,receive_ms=105,transport_delay=1))
R.add('ims-signaling-transport',1,latency_gap,valid=lambda x,c:complete_timing(x,c) and x.transaction_matched,ims='current_ms:ms reference_ms:ms',proc='transaction_matched')
R.add('ims-signaling-transport',2,lambda x,c:x.boundary_ms-x.origin_ms>c.timing_tolerance_ms and x.transport_delay,valid=lambda x,c:x.path_verified and x.origin_ms<=x.boundary_ms<=x.receive_ms<=c.bin_seconds*1000,ims='origin_ms:ms receive_ms:ms',paths='path_verified',transport='boundary_ms:ms transport_delay')
R.add('ims-signaling-transport',3,lambda x,c:x.direction_matched and not(x.expected_wait or x.duplicate),valid=lambda x,c:x.clock_verified and x.capture_complete,ims='expected_wait duplicate direction_matched',measurement='capture_complete',sync='clock_verified')

R.hypothesis('invite-not-delivered',dict(origin=10,endpoint=10,missing=0,unknown=0,coverage_verified=1,identity_matched=1,transport_failed=0,duplicate=0,retransmission_only=0,topology_verified=1,capture_complete=1),dict(endpoint=3,missing=7,transport_failed=1))
def invite_valid(x,c):return x.origin>=c.min_events and x.origin==x.endpoint+x.missing+x.unknown and not x.unknown
IV='origin:n endpoint:n missing:n unknown:n'
def invite_missing(x,c):return x.missing/x.origin>=c.deficit_increase
R.add('invite-not-delivered',1,invite_missing,valid=lambda x,c:invite_valid(x,c) and x.coverage_verified,ims=IV,measurement='coverage_verified')
R.add('invite-not-delivered',2,lambda x,c:invite_missing(x,c) and x.transport_failed,valid=lambda x,c:invite_valid(x,c) and x.identity_matched,ims=IV,proc='identity_matched',transport='transport_failed')
R.add('invite-not-delivered',3,lambda x,c:not(x.duplicate or x.retransmission_only),valid=lambda x,c:x.topology_verified and x.capture_complete,ims='duplicate retransmission_only',measurement='capture_complete',topo='topology_verified')
FAMILY=R.family

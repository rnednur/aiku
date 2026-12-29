"""Shared radio service, control progress, recovery and resource lifecycle."""
from .qos_calculation import *
from .calculation_v068 import R as previous
R=Registry(69,previous)
R.hypothesis('shared-resource-pressure',dict(class_count=3,affected=0,queue_growth=0,delivery_rate=1000000,reference_rate=1000000,pool_matched=1,available=10,used=5,granted=5,offered=5,delivered=5,active_demand=1,policy_matched=1,transport_limited=0,separate_pools=0),dict(affected=3,queue_growth=1,delivery_rate=400000,used=10,granted=10,offered=20,delivered=10))
R.add('shared-resource-pressure',1,lambda x,c:x.affected>=2 and x.queue_growth and x.delivery_rate<x.reference_rate*(1-c.deficit_increase),valid=lambda x,c:x.pool_matched and x.class_count>=2 and x.affected<=x.class_count and x.reference_rate>0,budget='pool_matched',qclass='class_count:n affected:n',queue='queue_growth',rate='delivery_rate:bps reference_rate:bps')
R.add('shared-resource-pressure',2,lambda x,c:x.used/x.available>=1-c.deficit_increase and x.offered>x.granted,valid=lambda x,c:x.available>=c.min_events and x.delivered<=x.granted<=x.used<=x.available,budget='available:n used:n',flow='offered:n delivered:n',sched='granted:n')
R.add('shared-resource-pressure',3,lambda x,c:x.active_demand and x.policy_matched and not(x.transport_limited or x.separate_pools),budget='separate_pools',demand='active_demand',qclass='policy_matched',transport='transport_limited')

R.hypothesis('control-opportunity-gap',dict(eligible=10,progressed=10,no_progress=0,unknown=0,waiting_ms=2,reference_ms=2,actual_opportunities=10,grants=10,delivered=10,configured_skip=0,drx_skip=0,grant_required=1,capture_complete=1,rf_failure=0,direction_available=1),dict(progressed=3,no_progress=7,waiting_ms=30,grants=3,delivered=3))
CTRL='eligible:n progressed:n no_progress:n unknown:n'
def ctrl_valid(x,c):return x.eligible>=c.min_events and x.eligible==x.progressed+x.no_progress+x.unknown and not x.unknown
R.add('control-opportunity-gap',1,lambda x,c:x.no_progress/x.eligible>=c.deficit_increase and x.waiting_ms>x.reference_ms+c.timing_tolerance_ms,valid=ctrl_valid,ctrl='progressed:n no_progress:n unknown:n',demand='eligible:n waiting_ms:ms reference_ms:ms')
R.add('control-opportunity-gap',2,lambda x,c:x.actual_opportunities>x.grants,valid=lambda x,c:x.actual_opportunities>=c.min_events and x.delivered<=x.grants<=x.actual_opportunities,ctrl='actual_opportunities:n',flow='delivered:n',sched='grants:n')
R.add('control-opportunity-gap',3,lambda x,c:x.grant_required and x.direction_available and not(x.configured_skip or x.drx_skip or x.rf_failure),valid=lambda x,c:x.capture_complete,conf='configured_skip grant_required direction_available',drx='drx_skip',measurement='capture_complete',rf='rf_failure')

R.hypothesis('ul-demand-grant',dict(eligible=10,granted=10,wait_ms=2,reference_ms=2,actual_requests=10,receiver_success=10,configured_grant=0,configured_skip=0,power_limited=0,capture_complete=1,demand_qualified=1),dict(granted=3,wait_ms=30,receiver_success=3))
R.add('ul-demand-grant',1,lambda x,c:(x.eligible-x.granted)/x.eligible>=c.deficit_increase and x.wait_ms>x.reference_ms+c.timing_tolerance_ms,valid=lambda x,c:x.eligible>=c.min_events and x.granted<=x.eligible,demand='eligible:n wait_ms:ms reference_ms:ms',sched='granted:n')
R.add('ul-demand-grant',2,lambda x,c:x.actual_requests>x.granted,valid=lambda x,c:x.actual_requests>=c.min_events and x.receiver_success<=x.granted<=x.actual_requests,ctrl='actual_requests:n configured_grant',hproc='receiver_success:n',sched='granted:n')
R.add('ul-demand-grant',3,lambda x,c:x.demand_qualified and not(x.configured_skip or x.power_limited),valid=lambda x,c:x.capture_complete,conf='configured_skip',demand='demand_qualified',measurement='capture_complete',power='power_limited')

R.hypothesis('drx-first-packet',dict(first_ms=10,steady_ms=10,inactivity=1,state_verified=1,arrival_ms=10,restored_ms=12,grant_ms=15,received_ms=20,monitoring_verified=1,active_demand=1,permitted_only=0,core_delay=0,clock_aligned=1),dict(first_ms=50,restored_ms=49,grant_ms=55,received_ms=60))
R.add('drx-first-packet',1,lambda x,c:x.inactivity and x.first_ms>x.steady_ms+c.timing_tolerance_ms,valid=lambda x,c:x.state_verified,drx='inactivity state_verified',pkt='first_ms:ms steady_ms:ms')
R.add('drx-first-packet',2,lambda x,c:x.restored_ms-x.arrival_ms>c.timing_tolerance_ms,valid=lambda x,c:x.monitoring_verified and x.arrival_ms<=x.restored_ms<=x.grant_ms<=x.received_ms<=c.bin_seconds*1000,ctrl='monitoring_verified',drx='restored_ms:ms',pkt='arrival_ms:ms received_ms:ms',sched='grant_ms:ms')
R.add('drx-first-packet',3,lambda x,c:x.active_demand and not(x.permitted_only or x.core_delay),valid=lambda x,c:x.clock_aligned,conf='permitted_only',core='core_delay',demand='active_demand',sync='clock_aligned')

R.hypothesis('radio-recovery-delay',dict(attempts=1,recovery_events=0,rlc_retx=0,latency_ms=10,reference_ms=10,first_ms=0,radio_end_ms=4,rlc_end_ms=7,pdcp_end_ms=9,receive_ms=10,shared_unknown=0,repetitions=0,mode_valid=1,clock_aligned=1,transport_delay=0),dict(attempts=4,recovery_events=3,rlc_retx=2,latency_ms=50,radio_end_ms=35,rlc_end_ms=45,pdcp_end_ms=49,receive_ms=50))
R.add('radio-recovery-delay',1,lambda x,c:x.recovery_events+x.rlc_retx>0 and x.latency_ms>x.reference_ms+c.timing_tolerance_ms,valid=lambda x,c:x.attempts>0 and x.recovery_events<x.attempts,hproc='attempts:n recovery_events:n',pkt='latency_ms:ms reference_ms:ms',rlc='rlc_retx:n')
R.add('radio-recovery-delay',2,lambda x,c:x.rlc_end_ms-x.first_ms>x.receive_ms-x.rlc_end_ms and x.rlc_end_ms-x.first_ms>c.timing_tolerance_ms and x.recovery_events>0,valid=lambda x,c:x.first_ms<=x.radio_end_ms<=x.rlc_end_ms<=x.pdcp_end_ms<=x.receive_ms<=c.bin_seconds*1000,hproc='first_ms:ms radio_end_ms:ms recovery_events:n',pdcp='pdcp_end_ms:ms',pkt='receive_ms:ms',rlc='rlc_end_ms:ms')
R.add('radio-recovery-delay',3,lambda x,c:not(x.shared_unknown or x.repetitions or x.transport_delay) and x.mode_valid,valid=lambda x,c:x.clock_aligned,hproc='repetitions',measurement='clock_aligned',qclass='shared_unknown',rlc='mode_valid',transport='transport_delay')

R.hypothesis('scheduler-format-mix',dict(unique_bytes=1000,reference_bytes=1000,resource_units=10,reference_resources=10,format_matched=1,rf_matched=1,efficiency_eligible=1,active_demand=1,shared_unknown=0,profile_limited=0,capture_complete=1),dict(unique_bytes=400))
def eff_gap(x,c):return x.unique_bytes/x.resource_units < x.reference_bytes/x.reference_resources*(1-c.deficit_increase)
def eff_valid(x,c):return min(x.resource_units,x.reference_resources,x.reference_bytes)>0
R.add('scheduler-format-mix',1,eff_gap,valid=lambda x,c:eff_valid(x,c) and x.format_matched and x.rf_matched and x.efficiency_eligible,qclass='efficiency_eligible',rate='unique_bytes:n reference_bytes:n',rf='rf_matched',sched='resource_units:n reference_resources:n format_matched')
R.add('scheduler-format-mix',2,eff_gap,valid=eff_valid,budget='reference_resources:n',rate='unique_bytes:n reference_bytes:n',sched='resource_units:n')
R.add('scheduler-format-mix',3,lambda x,c:x.active_demand and not(x.shared_unknown or x.profile_limited),valid=lambda x,c:x.capture_complete,demand='active_demand',hproc='shared_unknown',measurement='capture_complete',qclass='profile_limited')

R.hypothesis('queue-discard',dict(start_queue=5,arrivals=20,departed=20,discarded=0,end_queue=5,reference_discarded=0,reference_arrivals=20,active_demand=1,independent_drop=0,independent_departed=20,retry_counted=0,policing=0,late_only=0,semantics_verified=1),dict(departed=10,discarded=10,independent_drop=10,independent_departed=10))
R.add('queue-discard',1,lambda x,c:x.discarded/(x.start_queue+x.arrivals)-x.reference_discarded/x.reference_arrivals>=c.deficit_increase,valid=lambda x,c:queue_ledger(x,c) and x.active_demand and x.start_queue+x.arrivals>0 and 0<x.reference_arrivals and x.reference_discarded<=x.reference_arrivals,demand='active_demand',queue=QUEUE+' reference_discarded:n reference_arrivals:n')
R.add('queue-discard',2,lambda x,c:x.discarded>0,valid=lambda x,c:queue_ledger(x,c) and x.discarded==x.independent_drop and x.departed==x.independent_departed,pkt='independent_drop:n independent_departed:n',queue=QUEUE)
R.add('queue-discard',3,lambda x,c:not(x.retry_counted or x.policing or x.late_only),valid=lambda x,c:x.semantics_verified,hproc='retry_counted',measurement='semantics_verified',pkt='late_only',qclass='policing')

R.hypothesis('resource-setup-gap',dict(attempted=10,completed=10,rejected=0,timed_out=0,unresolved=0,path_confirmed=10,requested=1,core_verified=1,radio_verified=1,correlation_verified=1,existing_valid=0,unrelated=0,late_success=0,followup_complete=1),dict(completed=3,rejected=7,path_confirmed=3))
SETUP='attempted:n completed:n rejected:n timed_out:n unresolved:n'
def setup_gap(x,c):return x.rejected>0 or x.path_confirmed<x.attempted
R.add('resource-setup-gap',1,setup_gap,valid=lambda x,c:partition(x,c) and x.requested and x.path_confirmed<=x.completed,core=SETUP+' requested',paths='path_confirmed:n')
R.add('resource-setup-gap',2,setup_gap,valid=lambda x,c:partition(x,c) and x.core_verified and x.radio_verified and x.correlation_verified and x.path_confirmed<=x.completed,core=SETUP+' core_verified',paths='path_confirmed:n',proc='correlation_verified',rrc='radio_verified')
R.add('resource-setup-gap',3,lambda x,c:x.requested and not(x.existing_valid or x.unrelated or x.late_success),valid=lambda x,c:x.followup_complete,core='requested existing_valid late_success',measurement='followup_complete',paths='unrelated')

R.hypothesis('qos-modification-gap',dict(requested_profile=2,applied_profile=2,original_profile=1,request_verified=1,failed=0,policy_verified=1,rrc_profile=2,permitted_partial=0,deferred=0,followup_complete=1),dict(applied_profile=1,rrc_profile=1,failed=1))
R.add('qos-modification-gap',1,lambda x,c:x.failed or x.requested_profile!=x.applied_profile,valid=lambda x,c:x.request_verified and min(x.requested_profile,x.applied_profile)>0,core='request_verified failed',qclass='requested_profile:n applied_profile:n')
R.add('qos-modification-gap',2,lambda x,c:x.requested_profile!=x.applied_profile and x.applied_profile==x.rrc_profile,valid=lambda x,c:x.policy_verified and min(x.requested_profile,x.applied_profile,x.rrc_profile)>0,proc='policy_verified',qclass='requested_profile:n applied_profile:n',rrc='rrc_profile:n')
R.add('qos-modification-gap',3,lambda x,c:x.requested_profile!=x.original_profile and not(x.permitted_partial or x.deferred),valid=lambda x,c:x.followup_complete,core='permitted_partial',measurement='followup_complete',qclass='requested_profile:n original_profile:n deferred')

R.hypothesis('resource-unexpected-release',dict(eligible=10,released=0,unusable=0,completed=10,unknown=0,core_verified=1,radio_release=0,delivery_failed=0,intentional=0,valid_transfer=0,idle=0,followup_complete=1),dict(released=7,unusable=7,completed=3,radio_release=7,delivery_failed=7))
R.add('resource-unexpected-release',1,lambda x,c:x.released>0 and x.unusable>0 and x.completed<x.eligible,valid=lambda x,c:x.eligible>=c.min_events and x.completed+x.unusable+x.unknown==x.eligible and x.released<=x.eligible and not x.unknown,core='released:n',paths='unusable:n',service='eligible:n completed:n unknown:n')
R.add('resource-unexpected-release',2,lambda x,c:x.released>0 and x.radio_release>0 and x.delivery_failed>0,valid=lambda x,c:x.core_verified and x.radio_release<=x.released and x.delivery_failed<=x.released,core='released:n core_verified',flow='delivery_failed:n',rrc='radio_release:n')
R.add('resource-unexpected-release',3,lambda x,c:not(x.intentional or x.valid_transfer or x.idle),valid=lambda x,c:x.followup_complete,core='intentional idle',measurement='followup_complete',mob='valid_transfer')
FAMILY=R.family

"""Qualified packet outcomes, mobility continuity and path-specific latency."""
from .qos_calculation import *
from .calculation_v069 import R as previous
R=Registry(70,previous)

R.hypothesis('qos-mobility-gap',dict(eligible=10,failed=1,reference_eligible=10,reference_failed=1,mobility_verified=1,profile_matched=1,source_delivered=10,target_delivered=10,path_confirmed=1,scope_matched=1,workload_changed=0,duplicate_forwarding=0,inactive=0,capture_complete=1),dict(failed=8,target_delivered=3))
R.add('qos-mobility-gap',1,increased,valid=lambda x,c:ledger(x,c) and x.mobility_verified and x.profile_matched,mob='mobility_verified',pkt=RATE,qclass='profile_matched')
R.add('qos-mobility-gap',2,lambda x,c:(x.source_delivered-x.target_delivered)/x.source_delivered>=c.deficit_increase,valid=lambda x,c:x.source_delivered>=c.min_events and x.scope_matched and x.path_confirmed and x.mobility_verified,flow='source_delivered:n target_delivered:n',mob='mobility_verified',paths='path_confirmed scope_matched')
R.add('qos-mobility-gap',3,lambda x,c:not(x.workload_changed or x.duplicate_forwarding or x.inactive) and x.profile_matched,valid=lambda x,c:x.capture_complete,demand='workload_changed inactive',measurement='capture_complete',pdcp='duplicate_forwarding',qclass='profile_matched')

R.hypothesis('radio-packet-loss',dict(eligible=10,timely=10,late=0,lost=0,unknown=0,mapped=1,discarded=0,unrecovered=0,lower_attempted=10,lower_delivered=10,upper_delivered=10,observation_complete=1,late_recovered=0,queue_discard=0,duplicate_count=0,scope_matched=1),dict(timely=3,lost=7,discarded=7,unrecovered=7,lower_delivered=3,upper_delivered=3))
R.add('radio-packet-loss',1,lambda x,c:x.lost/x.eligible>=c.deficit_increase and x.discarded==x.lost,valid=lambda x,c:observed_packets(x,c) and x.mapped,flow='mapped',pkt=PACKET,rlc='discarded:n')
R.add('radio-packet-loss',2,lambda x,c:x.unrecovered/x.lower_attempted>=c.deficit_increase,valid=lambda x,c:x.lower_attempted>=c.min_events and x.lower_attempted==x.lower_delivered+x.unrecovered and x.upper_delivered==x.lower_delivered,hproc='lower_attempted:n lower_delivered:n',pdcp='upper_delivered:n',rlc='unrecovered:n')
R.add('radio-packet-loss',3,lambda x,c:not(x.late_recovered or x.queue_discard or x.duplicate_count) and x.scope_matched,valid=lambda x,c:x.observation_complete,measurement='observation_complete scope_matched',pdcp='duplicate_count:n',pkt='late_recovered:n',queue='queue_discard:n')

R.hypothesis('late-delivery',dict(send_ms=10,receive_ms=30,deadline_ms=50,deadline_verified=1,delivered=1,profile_matched=1,endpoint_matched=1,app_criterion=0,clock_error_ms=1,scope_verified=1,reported_missing=0,definition_includes_late=0,capture_complete=1),dict(receive_ms=100))
def late_margin(x,c):return x.receive_ms-x.send_ms-x.deadline_ms
def late_valid(x,c):return x.delivered and x.deadline_verified and x.deadline_ms>0 and 0<=x.send_ms<=x.receive_ms<=c.bin_seconds*1000
LATE='send_ms:ms receive_ms:ms delivered'
R.add('late-delivery',1,lambda x,c:late_margin(x,c)>c.timing_tolerance_ms,valid=late_valid,pkt=LATE,qclass='deadline_ms:ms deadline_verified',metrics={'mean_deadline_margin':('ms',late_margin)})
R.add('late-delivery',2,lambda x,c:late_margin(x,c)>c.timing_tolerance_ms,valid=lambda x,c:late_valid(x,c) and x.endpoint_matched and (x.profile_matched or x.app_criterion),app='app_criterion endpoint_matched',pkt=LATE,qclass='deadline_ms:ms deadline_verified profile_matched')
R.add('late-delivery',3,lambda x,c:not x.reported_missing or x.definition_includes_late,valid=lambda x,c:x.capture_complete and x.scope_verified and x.clock_error_ms<=c.timing_tolerance_ms,measurement='capture_complete scope_verified definition_includes_late',pkt='reported_missing',sync='clock_error_ms:ms')

R.hypothesis('pdcp-reorder-delay',dict(lower_arrival_ms=10,ready_ms=10,delivery_ms=12,gap_verified=1,sequence_linked=1,rlc_end_ms=10,duplicate_only=0,clock_aligned=1,foreign_flow=0,capture_complete=1),dict(delivery_ms=50))
def reorder_wait(x,c):return x.delivery_ms-x.ready_ms
R.add('pdcp-reorder-delay',1,lambda x,c:reorder_wait(x,c)>c.timing_tolerance_ms,valid=lambda x,c:x.gap_verified and x.sequence_linked and 0<=x.ready_ms<=x.delivery_ms<=c.bin_seconds*1000,pdcp='ready_ms:ms gap_verified sequence_linked',pkt='delivery_ms:ms')
R.add('pdcp-reorder-delay',2,lambda x,c:reorder_wait(x,c)>c.timing_tolerance_ms and x.ready_ms==x.rlc_end_ms,valid=lambda x,c:x.sequence_linked and x.lower_arrival_ms<=x.rlc_end_ms<=x.ready_ms<=x.delivery_ms<=c.bin_seconds*1000,pdcp='ready_ms:ms sequence_linked',pkt='delivery_ms:ms',rlc='lower_arrival_ms:ms rlc_end_ms:ms')
R.add('pdcp-reorder-delay',3,lambda x,c:x.ready_ms==x.rlc_end_ms and not(x.duplicate_only or x.foreign_flow),valid=lambda x,c:x.capture_complete and x.clock_aligned,measurement='foreign_flow capture_complete',pdcp='ready_ms:ms duplicate_only',rlc='rlc_end_ms:ms',sync='clock_aligned')

R.hypothesis('duplication-overcount',dict(raw=10,unique=10,duplicate=0,unresolved=0,reported=10,identity_linked=1,definition_unique=1,distinct_paths=1,different_packets=0,unlinked_retry=0,reset=0,collector_error=0,capture_complete=1),dict(raw=17,duplicate=7,reported=17))
DUP='raw:n unique:n duplicate:n unresolved:n'
def dup_valid(x,c):return x.unique>=c.min_events and x.raw==x.unique+x.duplicate+x.unresolved and not x.unresolved and x.identity_linked
def dup_error(x,c):return x.reported>x.unique and x.duplicate>0 and x.reported<=x.raw
R.add('duplication-overcount',1,dup_error,valid=dup_valid,measurement='reported:n',pdcp='duplicate:n identity_linked',pkt='raw:n unique:n unresolved:n',metrics={'mean_overcount_share':('fraction',lambda x,c:(x.reported-x.unique)/x.unique)})
R.add('duplication-overcount',2,lambda x,c:dup_error(x,c) and x.definition_unique and x.distinct_paths,valid=dup_valid,measurement='reported:n definition_unique',paths='distinct_paths identity_linked',pkt=DUP)
R.add('duplication-overcount',3,lambda x,c:not(x.different_packets or x.unlinked_retry or x.reset or x.collector_error),valid=lambda x,c:x.capture_complete,hproc='unlinked_retry',measurement='reset collector_error capture_complete',pkt='different_packets')

R.hypothesis('first-packet-service-gap',dict(setup_ms=10,offered_ms=12,received_ms=20,deadline_ms=50,confirmed=1,setup_verified=1,eligible=10,access_confirmed=10,admitted=10,path_confirmed=10,forwarded=10,delivered=10,unresolved=0,active_demand=1,drx_valid=0,app_startup=0,stale=0,capture_complete=1),dict(received_ms=100,delivered=3))
R.add('first-packet-service-gap',1,lambda x,c:not x.confirmed or x.received_ms-x.offered_ms>x.deadline_ms,valid=lambda x,c:x.setup_verified and x.setup_ms<=x.offered_ms and (not x.confirmed or x.offered_ms<=x.received_ms<=c.bin_seconds*1000) and x.deadline_ms>0,core='setup_ms:ms setup_verified',pkt='offered_ms:ms received_ms:ms confirmed',service='deadline_ms:ms')
R.add('first-packet-service-gap',2,lambda x,c:x.delivered<x.eligible,valid=lambda x,c:x.eligible>=c.min_events and x.delivered<=x.forwarded<=x.path_confirmed<=x.admitted<=x.access_confirmed<=x.eligible and not x.unresolved,access='eligible:n access_confirmed:n',admission='admitted:n',flow='forwarded:n',paths='path_confirmed:n',pkt='delivered:n unresolved:n')
R.add('first-packet-service-gap',3,lambda x,c:x.active_demand and not(x.drx_valid or x.app_startup or x.stale),valid=lambda x,c:x.capture_complete,app='app_startup',demand='active_demand',drx='drx_valid',measurement='stale capture_complete')

R.hypothesis('pdb-scope',dict(reported_scope=1,profile_scope=1,reported_direction=1,profile_direction=1,reported_stat=1,profile_stat=1,reported_population=1,profile_population=1,boundaries_verified=1,profile_verified=1,first_packet_exception=0,operator_sla=0,offset_verified=1,definition_complete=1),dict(reported_scope=2,reported_stat=2))
REP='reported_scope:n reported_direction:code reported_stat:n reported_population:n'
PD='profile_scope:n profile_direction:code profile_stat:n profile_population:n'
def pdb_diff(x,c):return any(getattr(x,'reported_'+k)!=getattr(x,'profile_'+k) for k in ('scope','direction','stat','population'))
R.add('pdb-scope',1,pdb_diff,valid=lambda x,c:x.profile_verified and x.boundaries_verified,measurement='reported_stat:n reported_population:n',pkt='reported_scope:n reported_direction:code boundaries_verified',qclass=PD+' profile_verified')
R.add('pdb-scope',2,pdb_diff,valid=lambda x,c:x.profile_verified and x.boundaries_verified,pkt=REP+' boundaries_verified',qclass=PD+' profile_verified')
R.add('pdb-scope',3,lambda x,c:pdb_diff(x,c) and not(x.first_packet_exception or x.operator_sla),valid=lambda x,c:x.definition_complete and x.offset_verified,measurement='definition_complete offset_verified',pkt=REP,qclass=PD+' first_packet_exception operator_sla')

R.hypothesis('path-delay-split',dict(send_ms=10,radio_in_ms=12,radio_out_ms=20,receive_ms=30,reference_ms=20,reference_radio_ms=8,route_linked=1,resource_scope_verified=1,rf_matched=1,transport_verified=1,clock_error_ms=1,route_changed=0,rtt_inferred=0,capture_complete=1),dict(radio_out_ms=50,receive_ms=60))
def path_order(x,c):return 0<=x.send_ms<=x.radio_in_ms<=x.radio_out_ms<=x.receive_ms<=c.bin_seconds*1000
PATH='send_ms:ms radio_in_ms:ms radio_out_ms:ms receive_ms:ms'
R.add('path-delay-split',1,lambda x,c:x.receive_ms-x.send_ms>x.reference_ms+c.timing_tolerance_ms,valid=lambda x,c:path_order(x,c) and x.route_linked,paths='route_linked',pkt=PATH+' reference_ms:ms')
R.add('path-delay-split',2,lambda x,c:x.radio_out_ms-x.radio_in_ms>x.reference_radio_ms+c.timing_tolerance_ms,valid=lambda x,c:path_order(x,c) and x.resource_scope_verified and x.rf_matched and x.transport_verified,budget='resource_scope_verified',pkt=PATH+' reference_radio_ms:ms',rf='rf_matched',transport='transport_verified',metrics={'mean_radio_interval':('ms',lambda x,c:x.radio_out_ms-x.radio_in_ms)})
R.add('path-delay-split',3,lambda x,c:x.route_linked and not(x.route_changed or x.rtt_inferred),valid=lambda x,c:x.capture_complete and x.clock_error_ms<=c.timing_tolerance_ms,measurement='capture_complete',pkt='rtt_inferred',route='route_linked route_changed',sync='clock_error_ms:ms')

R.hypothesis('transport-class-treatment',dict(expected_mark=1,observed_mark=1,profile_verified=1,eligible=10,failed=1,reference_eligible=10,reference_failed=1,expected_treatment=1,actual_treatment=1,queue_ms=5,reference_ms=5,policy_verified=1,intended_remark=0,route_matched=1,tunnel_matched=1,capture_complete=1),dict(observed_mark=2,failed=8,actual_treatment=2,queue_ms=40))
R.add('transport-class-treatment',1,lambda x,c:x.expected_mark!=x.observed_mark and increased(x,c),valid=lambda x,c:ledger(x,c) and x.profile_verified,iface='observed_mark:n',pkt=RATE,qclass='expected_mark:n profile_verified')
R.add('transport-class-treatment',2,lambda x,c:x.actual_treatment!=x.expected_treatment and x.queue_ms>x.reference_ms+c.timing_tolerance_ms,valid=lambda x,c:x.policy_verified and min(x.actual_treatment,x.expected_treatment)>0,qclass='expected_treatment:n policy_verified',queue='queue_ms:ms reference_ms:ms',transport='actual_treatment:n')
R.add('transport-class-treatment',3,lambda x,c:not x.intended_remark and x.route_matched and x.tunnel_matched,valid=lambda x,c:x.capture_complete,measurement='capture_complete',qclass='intended_remark',route='route_matched',tunnel='tunnel_matched')

R.hypothesis('upf-rule-mismatch',dict(expected_rule=1,effective_rule=1,policy_verified=1,control_verified=1,procedure_linked=1,eligible=10,failed=1,reference_eligible=10,reference_failed=1,intentional_gate=0,policy_changed=0,session_matched=1,attribution_matched=1,capture_complete=1),dict(effective_rule=2,failed=8))
R.add('upf-rule-mismatch',1,lambda x,c:x.expected_rule!=x.effective_rule,valid=lambda x,c:x.policy_verified and min(x.expected_rule,x.effective_rule)>0,qclass='expected_rule:n policy_verified',upf='effective_rule:n')
R.add('upf-rule-mismatch',2,lambda x,c:x.expected_rule!=x.effective_rule and increased(x,c),valid=lambda x,c:ledger(x,c) and x.control_verified and x.procedure_linked and min(x.expected_rule,x.effective_rule)>0,core='expected_rule:n control_verified',flow=RATE,proc='procedure_linked',upf='effective_rule:n')
R.add('upf-rule-mismatch',3,lambda x,c:not(x.intentional_gate or x.policy_changed) and x.session_matched and x.attribution_matched,valid=lambda x,c:x.capture_complete,measurement='capture_complete attribution_matched',qclass='policy_changed session_matched',upf='intentional_gate')
FAMILY=R.family

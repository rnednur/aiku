"""Retainability, release semantics and shared signaling dependency evidence."""
from .reliability_calculation import *
from .calculation_v057 import R as PREVIOUS
R=Registry(58,PREVIOUS)

def counts(x,c):return min(x.exposure,x.reference_exposure)>=c.min_events and x.releases<=x.exposure and x.reference_releases<=x.reference_exposure
def increase(x,c):return x.releases/x.exposure-x.reference_releases/x.reference_exposure
def packets(x,c):return x.offered>0 and x.delivered<=x.offered
def group(x,c):return min(x.exposure,x.control_exposure)>=c.min_events and x.affected<=x.exposure and x.control_affected<=x.control_exposure
def group_delta(x,c):return x.affected/x.exposure-x.control_affected/x.control_exposure
def interval(x,c):return 0<=x.failure_ms<x.release_ms<=x.capture_end_ms<=c.bin_seconds*1000

R.hypothesis('intentional-release',dict(exposure=10,releases=1,reference_exposure=10,reference_releases=1,offered=10,delivered=10,intentional=1,inactive=1,restoration_intent=2,restored=2,abnormal=0,active_interruption=0,deregistered=0,scope_matched=1),
    dict(releases=8))
R.add('intentional-release',1,lambda x,c:increase(x,c)>=c.deficit_increase and x.offered==x.delivered,
    valid=lambda x,c:counts(x,c) and packets(x,c),core='exposure:n releases:n',rrc='reference_exposure:n reference_releases:n',service='offered:n delivered:n',
    metrics={'mean_release_share_increase':('fraction',increase)})
R.add('intentional-release',2,lambda x,c:x.intentional and x.inactive and x.restored==x.restoration_intent and increase(x,c)>=c.deficit_increase,
    valid=lambda x,c:counts(x,c) and x.restoration_intent>0 and x.restored<=x.restoration_intent,
    core='exposure:n releases:n intentional',demand='inactive restoration_intent:n',rrc='reference_exposure:n reference_releases:n',service='restored:n')
R.add('intentional-release',3,lambda x,c:x.scope_matched and not(x.abnormal or x.active_interruption or x.deregistered) and increase(x,c)>=c.deficit_increase,
    valid=counts,core='exposure:n releases:n deregistered',demand='active_interruption',measurement='scope_matched',rrc='reference_exposure:n reference_releases:n abnormal')

R.hypothesis('abnormal-ue-release',dict(context_released=0,abnormal_cause=0,active_demand=1,offered=10,delivered=10,ran_release=0,core_release=0,context_matched=1,normal_inactivity=0,planned_mobility=0,ue_requested=0,inventory_complete=1),
    dict(context_released=1,abnormal_cause=1,delivered=0,ran_release=1,core_release=1))
R.add('abnormal-ue-release',1,lambda x,c:x.context_released and x.abnormal_cause and x.delivered<x.offered,valid=packets,rrc='context_released abnormal_cause',service='offered:n delivered:n')
R.add('abnormal-ue-release',2,lambda x,c:x.active_demand and x.context_matched and x.ran_release and x.core_release and x.abnormal_cause,
    valid=lambda x,c:x.ran_release<=x.context_released and x.core_release<=x.context_released,
    core='core_release',demand='active_demand',proc='context_matched',rrc='context_released ran_release abnormal_cause')
R.add('abnormal-ue-release',3,lambda x,c:x.context_released and x.abnormal_cause and not(x.normal_inactivity or x.planned_mobility or x.ue_requested),
    valid=lambda x,c:x.inventory_complete,measurement='inventory_complete',mob='planned_mobility',rrc='context_released abnormal_cause normal_inactivity ue_requested')

R.hypothesis('abnormal-session-release',dict(session_active=1,session_released=0,abnormal_cause=0,requested_release=0,active_demand=1,offered=10,delivered=10,session_matched=1,ran_release_matched=1,planned_release=0,idle_transition=0,unrelated_flow_change=0),
    dict(session_released=1,abnormal_cause=1,delivered=0))
R.add('abnormal-session-release',1,lambda x,c:x.session_active and x.session_released and x.abnormal_cause and x.active_demand and x.delivered<x.offered,
    valid=packets,core='session_released abnormal_cause',demand='active_demand',paths='session_active',service='offered:n delivered:n')
R.add('abnormal-session-release',2,lambda x,c:x.session_released and x.abnormal_cause and x.session_matched and x.ran_release_matched and x.delivered<x.offered,
    valid=packets,core='session_released abnormal_cause',proc='session_matched',rrc='ran_release_matched',service='offered:n delivered:n')
R.add('abnormal-session-release',3,lambda x,c:x.session_released and x.abnormal_cause and x.session_matched and not(x.requested_release or x.planned_release or x.idle_transition or x.unrelated_flow_change),
    conf='planned_release',core='session_released abnormal_cause requested_release',paths='session_matched unrelated_flow_change',rrc='idle_transition')

R.hypothesis('radio-delivery-exhaustion',dict(rlc_mode='am',retransmissions=2,max_retx=4,exhaustion_indicated=0,connection_impaired=0,failure_ms=100,release_ms=200,capture_end_ms=500,offered=10,delivered=10,bearer_matched=1,harq_only=0,unrelated_rlf=0,intentional_release=0),
    dict(retransmissions=4,exhaustion_indicated=1,connection_impaired=1,delivered=1))
def rlc_valid(x,c):return x.rlc_mode=='synthetic-am' and x.max_retx>0 and (not x.exhaustion_indicated or x.retransmissions>=x.max_retx)
R.add('radio-delivery-exhaustion',1,lambda x,c:x.exhaustion_indicated and x.connection_impaired and x.delivered<x.offered,
    valid=lambda x,c:rlc_valid(x,c) and interval(x,c) and packets(x,c),
    rlc='rlc_mode:t retransmissions:n max_retx:n exhaustion_indicated failure_ms:ms',rrc='connection_impaired release_ms:ms capture_end_ms:ms',service='offered:n delivered:n')
R.add('radio-delivery-exhaustion',2,lambda x,c:x.exhaustion_indicated and x.connection_impaired and x.bearer_matched and not x.harq_only,
    valid=rlc_valid,hproc='harq_only',rlc='rlc_mode:t retransmissions:n max_retx:n exhaustion_indicated bearer_matched',rrc='connection_impaired')
R.add('radio-delivery-exhaustion',3,lambda x,c:x.exhaustion_indicated and x.connection_impaired and not(x.harq_only or x.unrelated_rlf or x.intentional_release),
    valid=rlc_valid,hproc='harq_only',rlc='rlc_mode:t retransmissions:n max_retx:n exhaustion_indicated',rlm='unrelated_rlf',rrc='connection_impaired intentional_release')

R.hypothesis('rrc-recovery-failure',dict(rlf=1,recovery_attempted=1,recovered=1,failure_ms=100,recovery_start_ms=120,deadline_ms=300,recovery_finish_ms=180,capture_end_ms=500,offered=10,delivered=10,access_ok=1,context_retrieved=1,admitted=1,intentional_transition=0,independent_session=0,inventory_complete=1),
    dict(recovered=0,recovery_finish_ms=0,delivered=0,context_retrieved=0))
def recovery(x,c):return x.recovered<=x.recovery_attempted<=x.rlf and 0<=x.failure_ms<x.recovery_start_ms<x.deadline_ms<x.capture_end_ms<=c.bin_seconds*1000 and ((x.recovered and x.recovery_start_ms<=x.recovery_finish_ms<=x.capture_end_ms) or (not x.recovered and x.recovery_finish_ms==0))
def recovery_gap(x,c):return not x.recovered or x.recovery_finish_ms>x.deadline_ms
R.add('rrc-recovery-failure',1,lambda x,c:x.rlf and x.recovery_attempted and recovery_gap(x,c) and x.delivered<x.offered,
    valid=lambda x,c:recovery(x,c) and packets(x,c),rlm='rlf failure_ms:ms',rrc='recovery_attempted recovered recovery_start_ms:ms deadline_ms:ms recovery_finish_ms:ms capture_end_ms:ms',service='offered:n delivered:n')
R.add('rrc-recovery-failure',2,lambda x,c:x.recovery_attempted and x.access_ok and x.admitted and not x.context_retrieved and not x.recovered,
    valid=lambda x,c:x.recovered<=x.context_retrieved<=x.access_ok<=x.recovery_attempted,
    admission='admitted',proc='context_retrieved',rach='access_ok',rrc='recovery_attempted recovered')
R.add('rrc-recovery-failure',3,lambda x,c:x.recovery_attempted and recovery_gap(x,c) and not(x.intentional_transition or x.independent_session),
    valid=lambda x,c:recovery(x,c) and x.inventory_complete,
    core='independent_session',measurement='inventory_complete',rrc='rlf failure_ms:ms recovery_attempted recovered recovery_start_ms:ms deadline_ms:ms recovery_finish_ms:ms capture_end_ms:ms intentional_transition')

R.hypothesis('ng-association-gap',dict(interface='ng',exposure=10,affected=1,control_exposure=10,control_affected=1,disrupted=0,endpoint_matched=1,reset_scope_matched=1,topology_matched=1,planned=0,rf_quality=10,rf_floor=5,inventory_complete=1),
    dict(affected=8,disrupted=1))
R.add('ng-association-gap',1,lambda x,c:x.interface=='synthetic-ng' and x.disrupted and group_delta(x,c)>=c.deficit_increase,
    valid=group,core='exposure:n control_exposure:n',dep='interface:t disrupted',proc='affected:n',service='control_affected:n',
    metrics={'mean_association_excess_impairment':('fraction',group_delta)})
R.add('ng-association-gap',2,lambda x,c:x.interface=='synthetic-ng' and x.disrupted and x.endpoint_matched and x.reset_scope_matched and x.topology_matched and group_delta(x,c)>=c.deficit_increase,
    valid=group,dep='interface:t disrupted endpoint_matched',proc='exposure:n affected:n control_exposure:n control_affected:n reset_scope_matched',topo='topology_matched')
R.add('ng-association-gap',3,lambda x,c:x.disrupted and x.reset_scope_matched and not x.planned and x.rf_quality>=x.rf_floor,
    valid=lambda x,c:x.inventory_complete,conf='planned',measurement='inventory_complete',proc='disrupted reset_scope_matched',rf='rf_quality:db rf_floor:db')

R.hypothesis('f1-association-loss',dict(interface='f1',exposure=10,affected=1,control_exposure=10,control_affected=1,disrupted=0,endpoint_matched=1,reset_scope_matched=1,topology_matched=1,split=1,power_event=0,rf_quality=10,rf_floor=5,inventory_complete=1),
    dict(affected=8,disrupted=1))
R.add('f1-association-loss',1,lambda x,c:x.interface=='synthetic-f1' and x.disrupted and group_delta(x,c)>=c.deficit_increase,valid=group,
    dep='interface:t disrupted',proc='exposure:n affected:n',service='control_exposure:n control_affected:n')
R.add('f1-association-loss',2,lambda x,c:x.interface=='synthetic-f1' and x.disrupted and x.endpoint_matched and x.reset_scope_matched and x.topology_matched and group_delta(x,c)>=c.deficit_increase,valid=group,
    dep='interface:t disrupted endpoint_matched',proc='exposure:n affected:n control_exposure:n control_affected:n reset_scope_matched',topo='topology_matched')
R.add('f1-association-loss',3,lambda x,c:x.split and x.disrupted and x.reset_scope_matched and not x.power_event and x.rf_quality>=x.rf_floor,
    valid=lambda x,c:x.inventory_complete,asset='power_event',measurement='inventory_complete',rf='rf_quality:db rf_floor:db',topo='split disrupted reset_scope_matched')

R.hypothesis('e1-association-loss',dict(interface='e1',exposure=10,affected=1,control_exposure=10,control_affected=1,disrupted=0,endpoint_matched=1,bearer_scope_matched=1,split=1,intentional_reset=0,ng_problem=0,independent_tunnel_loss=0),
    dict(affected=8,disrupted=1))
R.add('e1-association-loss',1,lambda x,c:x.interface=='synthetic-e1' and x.disrupted and group_delta(x,c)>=c.deficit_increase,valid=group,
    dep='interface:t disrupted',paths='exposure:n',proc='affected:n',service='control_exposure:n control_affected:n')
R.add('e1-association-loss',2,lambda x,c:x.interface=='synthetic-e1' and x.disrupted and x.endpoint_matched and x.bearer_scope_matched and group_delta(x,c)>=c.deficit_increase,valid=group,
    dep='interface:t disrupted endpoint_matched',paths='exposure:n bearer_scope_matched',proc='affected:n control_exposure:n control_affected:n')
R.add('e1-association-loss',3,lambda x,c:x.split and x.disrupted and x.bearer_scope_matched and not(x.intentional_reset or x.ng_problem or x.independent_tunnel_loss),
    conf='intentional_reset',core='ng_problem',paths='disrupted bearer_scope_matched independent_tunnel_loss',topo='split')

R.hypothesis('recurrent-bearer-recovery',dict(failures=1,restorations=1,distinct_cycles=1,offered=10,delivered=10,matched_bearer=1,signaling_confirmed=1,intentional_change=0,active_demand=1,unique_events=2,inventory_complete=1),
    dict(failures=3,restorations=3,distinct_cycles=3,delivered=4,unique_events=6))
def cycles(x,c):return x.distinct_cycles<=x.restorations<=x.failures
R.add('recurrent-bearer-recovery',1,lambda x,c:x.matched_bearer and x.distinct_cycles>=2 and x.delivered<x.offered,
    valid=lambda x,c:cycles(x,c) and packets(x,c),core='failures:n',paths='matched_bearer',rrc='restorations:n distinct_cycles:n',service='offered:n delivered:n')
R.add('recurrent-bearer-recovery',2,lambda x,c:x.signaling_confirmed and x.distinct_cycles>=2 and x.delivered<x.offered,
    valid=lambda x,c:cycles(x,c) and packets(x,c),flow='offered:n delivered:n',proc='signaling_confirmed failures:n',rrc='restorations:n distinct_cycles:n',
    metrics={'mean_distinct_recovery_cycles':('count',lambda x,c:x.distinct_cycles)})
R.add('recurrent-bearer-recovery',3,lambda x,c:x.matched_bearer and x.active_demand and not x.intentional_change and x.distinct_cycles>=2,
    valid=lambda x,c:cycles(x,c) and x.inventory_complete and x.unique_events==x.failures+x.restorations,
    conf='intentional_change',demand='active_demand',measurement='inventory_complete unique_events:n',paths='matched_bearer failures:n restorations:n distinct_cycles:n')

R.hypothesis('release-denominator',dict(eligible=10,abnormal=2,reported_denominator=10,reported_numerator=2,reference_eligible=10,reference_abnormal=2,unique_outcomes=10,scope_matched=1,inventory_complete=1,service_eligible=10,service_failed=1,reference_service_eligible=10,reference_service_failed=1),
    dict(reported_denominator=4))
def release_ledger(x,c):return min(x.eligible,x.reference_eligible)>=c.min_events and x.abnormal<=x.eligible and x.reference_abnormal<=x.reference_eligible and x.reported_denominator>0 and x.reported_numerator<=x.reported_denominator and x.unique_outcomes==x.eligible and x.inventory_complete
def discrepancy(x,c):return x.reported_numerator/x.reported_denominator-x.abnormal/x.eligible
R.add('release-denominator',1,lambda x,c:x.scope_matched and abs(discrepancy(x,c))>=c.deficit_increase,
    valid=release_ledger,core='eligible:n abnormal:n reference_eligible:n reference_abnormal:n',measurement='reported_denominator:n reported_numerator:n unique_outcomes:n scope_matched inventory_complete',rrc='abnormal:n')
R.add('release-denominator',2,lambda x,c:x.scope_matched and abs(discrepancy(x,c))>=c.deficit_increase and abs(x.abnormal/x.eligible-x.reference_abnormal/x.reference_eligible)<c.deficit_increase,
    valid=release_ledger,core='eligible:n abnormal:n reference_eligible:n reference_abnormal:n',measurement='reported_denominator:n reported_numerator:n unique_outcomes:n scope_matched inventory_complete',rrc='abnormal:n',
    metrics={'mean_reported_minus_recomputed_share':('fraction',discrepancy)})
R.add('release-denominator',3,lambda x,c:x.scope_matched and abs(discrepancy(x,c))>=c.deficit_increase and abs(x.service_failed/x.service_eligible-x.reference_service_failed/x.reference_service_eligible)<c.deficit_increase,
    valid=lambda x,c:release_ledger(x,c) and min(x.service_eligible,x.reference_service_eligible)>=c.min_events and x.service_failed<=x.service_eligible and x.reference_service_failed<=x.reference_service_eligible,
    measurement='eligible:n abnormal:n reference_eligible:n reference_abnormal:n reported_denominator:n reported_numerator:n unique_outcomes:n scope_matched inventory_complete',service='service_eligible:n service_failed:n reference_service_eligible:n reference_service_failed:n')
FAMILY=R.family

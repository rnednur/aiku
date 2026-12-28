"""Idle, inter-frequency, inter-RAT, conditional and secondary-leg mobility."""
from .mobility_calculation import *
from .calculation_v051 import R as PREVIOUS
R=Registry(52,PREVIOUS)
def opportunity(x,c):return x.opportunities>=c.min_events and x.observed<=x.opportunities
def interval(x,c):return 0<=x.condition_start_ms<=x.condition_end_ms<=x.capture_end_ms<=c.bin_seconds*1000 and x.required_ms>0
def dwell(x,c):return x.condition_end_ms-x.condition_start_ms
def attempt(x,c):return x.attempted>0 and x.completed<=x.attempted
def candidates(x,c):return x.stored<=x.prepared and x.executed<=x.stored and x.removed+x.executed<=x.stored
def packet(x,c):return x.offered>0 and x.delivered<=x.offered

R.hypothesis('idle-reselection',dict(idle=1,source_quality=8,target_quality=12,target_floor=5,eligible=1,reselected=1,rank_margin=2,condition_start_ms=100,condition_end_ms=400,required_ms=200,capture_end_ms=600,allowed=1,capable=1,priority_eligible=1),
    dict(reselected=0))
R.add('idle-reselection',1,lambda x,c:x.idle and x.eligible and not x.reselected and x.target_quality>=x.target_floor and x.target_quality>x.source_quality,
    mevent='reselected',rf='source_quality:db target_quality:db target_floor:db',rrc='idle',topo='eligible')
R.add('idle-reselection',2,lambda x,c:not x.reselected and x.target_quality-x.source_quality>=x.rank_margin and dwell(x,c)>=x.required_ms,
    valid=interval,conf='rank_margin:db required_ms:ms',mevent='reselected condition_start_ms:ms condition_end_ms:ms capture_end_ms:ms',rf='source_quality:db target_quality:db',
    metrics={'mean_qualified_dwell':('ms',dwell)})
R.add('idle-reselection',3,lambda x,c:x.idle and x.allowed and x.capable and x.priority_eligible and not x.reselected,
    access='allowed',cap='capable',conf='priority_eligible',rrc='idle reselected')

R.hypothesis('idle-interfreq',dict(idle=1,source_frequency='freq-a',target_frequency='freq-b',eligible=1,target_quality=12,target_floor=5,reselected=1,search_required=1,opportunities=10,observed=10,capable=1,connected_gap=0,priority_eligible=1),
    dict(reselected=0,observed=1))
R.add('idle-interfreq',1,lambda x,c:x.idle and x.eligible and x.source_frequency!=x.target_frequency and x.target_quality>=x.target_floor and not x.reselected,
    mevent='reselected',rf='target_quality:db target_floor:db',rrc='idle',topo='source_frequency:t target_frequency:t eligible')
R.add('idle-interfreq',2,lambda x,c:x.search_required and x.priority_eligible and (x.opportunities-x.observed)/x.opportunities>=c.deficit_increase,
    valid=opportunity,conf='search_required priority_eligible',mevent='opportunities:n observed:n',
    metrics={'mean_search_deficit':('fraction',lambda x,c:1-x.observed/x.opportunities)})
R.add('idle-interfreq',3,lambda x,c:x.idle and x.capable and not x.connected_gap and x.target_quality>=x.target_floor and not x.reselected,
    cap='capable',mevent='reselected',rf='target_quality:db target_floor:db',rrc='idle connected_gap')

R.hypothesis('interfreq-execution',dict(source_frequency='freq-a',target_frequency='freq-b',command_received=1,attempted=1,completed=1,acquired=1,access_ok=1,target_quality=12,target_floor=5,admitted=1,capable=1,report_received=1),
    dict(completed=0,acquired=0,access_ok=0,target_quality=0))
R.add('interfreq-execution',1,lambda x,c:x.source_frequency!=x.target_frequency and x.command_received and x.completed<x.attempted,
    valid=attempt,mob='source_frequency:t target_frequency:t',proc='attempted:n completed:n',rrc='command_received')
R.add('interfreq-execution',2,lambda x,c:x.completed<x.attempted and x.acquired<x.attempted and x.target_quality<x.target_floor,
    valid=lambda x,c:attempt(x,c) and x.completed<=x.access_ok<=x.acquired<=x.attempted,
    proc='attempted:n completed:n',rach='access_ok:n',rf='target_quality:db target_floor:db',sync='acquired:n',
    metrics={'mean_acquisition_deficit':('fraction',lambda x,c:1-x.acquired/x.attempted)})
R.add('interfreq-execution',3,lambda x,c:x.admitted and x.capable and x.report_received and x.completed<x.attempted,
    valid=attempt,admission='admitted attempted:n completed:n',cap='capable',mevent='report_received')

R.hypothesis('interrat-measurement',dict(source_rat='nr',target_rat='eutra',eligible=1,target_quality=12,target_floor=5,opportunities=10,observed=10,report_required=1,policy_allowed=1,target_available=1,capable=1),
    dict(observed=1))
R.add('interrat-measurement',1,lambda x,c:x.source_rat=='synthetic-nr' and x.target_rat=='synthetic-eutra' and x.eligible and x.target_quality>=x.target_floor and (x.opportunities-x.observed)/x.opportunities>=c.deficit_increase,
    valid=opportunity,mevent='opportunities:n observed:n',rf='target_quality:db target_floor:db',topo='source_rat:t target_rat:t eligible')
R.add('interrat-measurement',2,lambda x,c:x.report_required and (x.opportunities-x.observed)/x.opportunities>=c.deficit_increase,
    valid=opportunity,conf='report_required',mevent='opportunities:n observed:n',
    metrics={'mean_timely_report_deficit':('fraction',lambda x,c:1-x.observed/x.opportunities)})
R.add('interrat-measurement',3,lambda x,c:x.policy_allowed and x.target_available and x.capable and (x.opportunities-x.observed)/x.opportunities>=c.deficit_increase,
    valid=opportunity,availability='target_available',cap='capable',conf='policy_allowed opportunities:n observed:n')

R.hypothesis('interrat-procedure',dict(source_rat='nr',target_rat='eutra',eligible=1,attempted=1,completed=1,offered=10,delivered=10,core_response=1,core_reject=0,command_received=1,procedure_type='handover',classified=1,ho_count=1,redirect_count=0,fallback_count=0,reselection_count=0),
    dict(completed=0,delivered=0,core_reject=1))
R.add('interrat-procedure',1,lambda x,c:x.source_rat=='synthetic-nr' and x.target_rat=='synthetic-eutra' and x.eligible and x.completed<x.attempted and x.delivered<x.offered,
    valid=combined(attempt,packet),mob='source_rat:t target_rat:t eligible',proc='attempted:n completed:n',service='offered:n delivered:n')
R.add('interrat-procedure',2,lambda x,c:x.command_received and x.core_response and x.core_reject and x.completed<x.attempted,
    valid=lambda x,c:attempt(x,c) and x.core_reject<=x.core_response and not(x.core_reject and x.completed),
    core='core_response core_reject',proc='attempted:n completed:n',rrc='command_received')
R.add('interrat-procedure',3,lambda x,c:x.procedure_type=='synthetic-handover' and x.ho_count==x.attempted and x.completed<x.attempted,
    valid=lambda x,c:attempt(x,c) and x.classified and x.ho_count+x.redirect_count+x.fallback_count+x.reselection_count==x.attempted,
    measurement='classified',proc='attempted:n completed:n ho_count:n redirect_count:n fallback_count:n reselection_count:n',rrc='procedure_type:t')

R.hypothesis('capability-mismatch',dict(cohort_attempts=10,cohort_completed=9,peer_attempts=10,peer_completed=9,decoded=1,required_features=2,supported_features=2,matched_cohort=1,offered=10,peer_offered=10,quality=10,peer_quality=10),
    dict(cohort_completed=2,supported_features=1))
def cohort(x,c):return min(x.cohort_attempts,x.peer_attempts)>=c.min_events and x.cohort_completed<=x.cohort_attempts and x.peer_completed<=x.peer_attempts
def deficit(x,c):return x.peer_completed/x.peer_attempts-x.cohort_completed/x.cohort_attempts
R.add('capability-mismatch',1,lambda x,c:x.decoded and deficit(x,c)>=c.deficit_increase,
    valid=cohort,cap='decoded',mob='cohort_attempts:n cohort_completed:n peer_attempts:n peer_completed:n',
    metrics={'mean_cohort_completion_deficit':('fraction',deficit)})
R.add('capability-mismatch',2,lambda x,c:x.decoded and x.supported_features<x.required_features,
    valid=lambda x,c:x.required_features>0 and x.supported_features<=x.required_features,
    cap='decoded supported_features:n',conf='required_features:n',topo='required_features:n')
R.add('capability-mismatch',3,lambda x,c:x.matched_cohort and within(x.quality,x.peer_quality,c.replay_tolerance_db) and x.offered==x.peer_offered and deficit(x,c)>=c.deficit_increase,
    valid=lambda x,c:cohort(x,c) and min(x.offered,x.peer_offered)>0,
    cap='matched_cohort',demand='offered:n peer_offered:n',mob='cohort_attempts:n cohort_completed:n peer_attempts:n peer_completed:n',rf='quality:db peer_quality:db')

R.hypothesis('conditional-no-execution',dict(prepared=1,stored=1,executed=1,removed=0,condition_start_ms=100,condition_end_ms=400,required_ms=200,capture_end_ms=600,expiry_ms=500,source_impaired=1,offered=10,delivered=10,condition_met=1),
    dict(executed=0,delivered=0))
R.add('conditional-no-execution',1,lambda x,c:x.stored and not x.executed and x.source_impaired and x.delivered<x.offered,
    valid=lambda x,c:packet(x,c) and x.executed<=x.stored,
    mevent='source_impaired',mob='executed',rrc='stored',service='offered:n delivered:n')
R.add('conditional-no-execution',2,lambda x,c:x.condition_met and dwell(x,c)>=x.required_ms and x.condition_end_ms<x.expiry_ms and not x.removed and not x.executed,
    valid=lambda x,c:interval(x,c) and x.expiry_ms<=x.capture_end_ms and x.condition_met==(dwell(x,c)>=x.required_ms),
    conf='required_ms:ms expiry_ms:ms',mevent='condition_start_ms:ms condition_end_ms:ms capture_end_ms:ms condition_met removed executed',
    metrics={'mean_condition_dwell':('ms',dwell)})
R.add('conditional-no-execution',3,lambda x,c:x.prepared and x.stored and x.condition_met and not(x.executed or x.removed),
    valid=candidates,mevent='condition_met',proc='prepared executed',rrc='stored removed')

R.hypothesis('conditional-execution-failure',dict(prepared=1,stored=1,executed=1,removed=0,condition_met=1,completed=1,execute_ms=100,access_deadline_ms=300,capture_end_ms=500,access_ok=1,source_unrelated_failure=0,candidate_valid=1),
    dict(completed=0,access_ok=0))
R.add('conditional-execution-failure',1,lambda x,c:x.stored and x.condition_met and x.executed and not x.completed,
    valid=lambda x,c:x.completed<=x.executed<=x.stored,
    mevent='condition_met',mob='executed completed',rrc='stored')
R.add('conditional-execution-failure',2,lambda x,c:x.executed and not x.access_ok and not x.completed,
    valid=lambda x,c:0<=x.execute_ms<x.access_deadline_ms<x.capture_end_ms<=c.bin_seconds*1000 and x.completed<=x.access_ok<=x.executed,
    mob='executed completed execute_ms:ms',proc='access_deadline_ms:ms capture_end_ms:ms',rach='access_ok')
R.add('conditional-execution-failure',3,lambda x,c:x.prepared and x.stored and x.executed and x.candidate_valid and not(x.source_unrelated_failure or x.completed or x.removed),
    valid=lambda x,c:candidates(x,c) and x.completed<=x.executed,
    mevent='candidate_valid',proc='prepared executed completed',rrc='stored removed source_unrelated_failure')

R.hypothesis('scg-change-failure',dict(attempted=1,completed=1,secondary_leg='secondary-leg',master_leg='master-leg',master_stable=1,scg_failure=0,scg_access_ok=1,primary_ho_failure=0,intentional_release=0),
    dict(completed=0,scg_failure=1,scg_access_ok=0))
R.add('scg-change-failure',1,lambda x,c:x.secondary_leg!=x.master_leg and x.scg_failure and x.completed<x.attempted,
    valid=attempt,mob='attempted:n',paths='secondary_leg:t master_leg:t',proc='completed:n',rrc='scg_failure')
R.add('scg-change-failure',2,lambda x,c:x.master_stable and x.secondary_leg!=x.master_leg and x.scg_failure and x.scg_access_ok<x.attempted and x.completed<x.attempted,
    valid=lambda x,c:attempt(x,c) and x.completed<=x.scg_access_ok<=x.attempted,
    paths='secondary_leg:t master_leg:t master_stable',proc='attempted:n completed:n',rach='scg_access_ok:n',rrc='scg_failure')
R.add('scg-change-failure',3,lambda x,c:not(x.primary_ho_failure or x.intentional_release) and x.scg_failure,
    conf='intentional_release',mob='primary_ho_failure',rrc='scg_failure')

R.hypothesis('scg-recovery',dict(failures=3,recovery_attempts=3,recovered=3,offered=10,delivered=10,master_delivered=5,secondary_delivered=5,master_stable=1,energy_release=0,load_release=0,active_demand=1,master_ho_failure=0),
    dict(recovered=0,secondary_delivered=0,delivered=5))
def recovery(x,c):return 0<x.failures and x.recovered<=x.recovery_attempts<=x.failures
R.add('scg-recovery',1,lambda x,c:x.failures>=c.min_crossings and x.recovered<x.recovery_attempts and (x.offered-x.delivered)/x.offered>=c.loss_fraction,
    valid=combined(recovery,packet),paths='failures:n recovery_attempts:n',rrc='recovered:n',service='offered:n delivered:n')
R.add('scg-recovery',2,lambda x,c:x.master_stable and x.master_delivered>0 and x.secondary_delivered==0 and x.delivered<x.offered,
    valid=lambda x,c:packet(x,c) and x.master_delivered+x.secondary_delivered==x.delivered,
    flow='master_delivered:n secondary_delivered:n',paths='master_stable',service='offered:n delivered:n',
    metrics={'mean_secondary_delivery_share':('fraction',lambda x,c:x.secondary_delivered/x.offered)})
R.add('scg-recovery',3,lambda x,c:not(x.energy_release or x.load_release or x.master_ho_failure) and x.active_demand and x.recovered<x.recovery_attempts,
    valid=lambda x,c:0<x.recovery_attempts and x.recovered<=x.recovery_attempts,
    conf='energy_release load_release',demand='active_demand',mob='master_ho_failure recovery_attempts:n recovered:n')
FAMILY=R.family

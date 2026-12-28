"""UL scheduling, actual transmission/recovery and matched format selection."""
from .harq_calculation import *
from .calculation_v061 import R as PREVIOUS,REC,LIFE,RES
R=Registry(62,PREVIOUS)
R.hypothesis('ul-no-transmission',dict(expected=10,detected=10,no_confirmed=0,grant_acquired=1,resource_eligible=1,ue_sent=10,skipped=0,active_data=1,configured_skip=0,capture_complete=1),dict(detected=2,no_confirmed=8,ue_sent=2))
def opportunities(x,c):return x.expected>=c.min_events and x.expected==x.detected+x.no_confirmed
R.add('ul-no-transmission',1,lambda x,c:x.no_confirmed/x.expected>=c.deficit_increase,valid=opportunities,hproc='detected:n no_confirmed:n',sched='expected:n',metrics={'mean_unconfirmed_opportunity_share':('fraction',lambda x,c:x.no_confirmed/x.expected)})
R.add('ul-no-transmission',2,lambda x,c:x.grant_acquired and x.resource_eligible and x.ue_sent<x.expected and x.ue_sent==x.detected,valid=lambda x,c:opportunities(x,c) and x.ue_sent<=x.expected,ctrl='grant_acquired',hproc='ue_sent:n detected:n no_confirmed:n',sched='expected:n resource_eligible')
R.add('ul-no-transmission',3,lambda x,c:x.active_data and not x.configured_skip,valid=lambda x,c:x.capture_complete,conf='configured_skip',demand='active_data',measurement='capture_complete')

R.hypothesis('ul-power-clipping',dict(eligible=10,failed=1,reference_eligible=10,reference_failed=1,requested_dbm=20,used_dbm=20,available_dbm=23,quality=10,quality_floor=5,allocation_matched=1,interference_burst=0,receiver_fault=0,mcs_matched=1,power_verified=1),dict(failed=8,requested_dbm=26,used_dbm=23,quality=2))
def clipping(x,c):return x.requested_dbm>x.available_dbm and x.used_dbm==x.available_dbm
def power_valid(x,c):return x.used_dbm<=x.available_dbm and x.power_verified
R.add('ul-power-clipping',1,lambda x,c:clipping(x,c) and increased(x,c),valid=lambda x,c:ledger(x,c) and power_valid(x,c),hproc=RATE,power='requested_dbm:p used_dbm:p available_dbm:p power_verified',sched='allocation_matched')
R.add('ul-power-clipping',2,lambda x,c:clipping(x,c) and x.quality<x.quality_floor,valid=lambda x,c:power_valid(x,c) and x.allocation_matched,power='requested_dbm:p used_dbm:p available_dbm:p power_verified',rf='quality:db quality_floor:db',sched='allocation_matched',metrics={'mean_requested_power_excess':('dB',lambda x,c:max(0,x.requested_dbm-x.available_dbm))})
R.add('ul-power-clipping',3,lambda x,c:clipping(x,c) and not(x.interference_burst or x.receiver_fault) and x.mcs_matched,valid=power_valid,asset='receiver_fault',interf='interference_burst',power='requested_dbm:p used_dbm:p available_dbm:p power_verified',sched='mcs_matched')

R.hypothesis('ul-interference',dict(eligible=10,failed=1,reference_eligible=10,reference_failed=1,noise=-110,reference_noise=-110,signal=-90,reference_signal=-90,used_dbm=20,reference_power=20,margin=10,margin_floor=5,receiver_fault=0,allocation_matched=1,clock_matched=1),dict(failed=8,noise=-100))
R.add('ul-interference',1,lambda x,c:increased(x,c) and x.noise>x.reference_noise,valid=ledger,hproc=RATE,interf='noise:p reference_noise:p',metrics={'mean_interference_increase':('dB',lambda x,c:x.noise-x.reference_noise)})
R.add('ul-interference',2,lambda x,c:increased(x,c) and x.noise>x.reference_noise and x.signal==x.reference_signal and x.used_dbm==x.reference_power,valid=ledger,hproc=RATE,interf='noise:p reference_noise:p',power='used_dbm:p reference_power:p',rf='signal:p reference_signal:p')
R.add('ul-interference',3,lambda x,c:not x.receiver_fault and x.margin>=x.margin_floor and x.allocation_matched,valid=lambda x,c:x.clock_matched,asset='receiver_fault',rf='margin:db margin_floor:db',sched='allocation_matched',sync='clock_matched')

R.hypothesis('ul-rv-recovery',dict(repeat_eligible=10,recovered=8,reference_repeat_eligible=10,reference_recovered=8,same_block=1,rv_verified=1,quality=10,reference_quality=10,configured_repeat=0,missing_rx=0,reset=0,cohort_censored=0),dict(recovered=1,quality=2))
R.add('ul-rv-recovery',1,lambda x,c:recovery_deficit(x,c)>=c.deficit_increase,valid=conditional,hproc=REC,metrics={'mean_conditional_recovery_deficit':('fraction',recovery_deficit)})
R.add('ul-rv-recovery',2,lambda x,c:recovery_deficit(x,c)>=c.deficit_increase and x.quality<x.reference_quality,valid=lambda x,c:conditional(x,c) and x.same_block and x.rv_verified,hproc=REC+' same_block rv_verified',rf='quality:db reference_quality:db')
R.add('ul-rv-recovery',3,lambda x,c:recovery_deficit(x,c)>=c.deficit_increase and not(x.configured_repeat or x.reset),valid=lambda x,c:conditional(x,c) and not(x.missing_rx or x.cohort_censored),conf='configured_repeat',hproc=REC+' reset',measurement='missing_rx cohort_censored')

R.hypothesis('ul-process-reuse',dict(apparent_repeat=1,process_same=1,ndi_boundary=0,reset_boundary=0,first_tb=10,second_tb=10,grant_history_complete=1,ndi_rule_verified=1,configured_repetition=0),dict(ndi_boundary=1,second_tb=11))
R.add('ul-process-reuse',1,lambda x,c:x.apparent_repeat and x.process_same and (x.ndi_boundary or x.reset_boundary),hproc='apparent_repeat process_same ndi_boundary reset_boundary')
R.add('ul-process-reuse',2,lambda x,c:x.first_tb!=x.second_tb and x.process_same,valid=lambda x,c:min(x.first_tb,x.second_tb)>0 and x.grant_history_complete,hproc='first_tb:n second_tb:n process_same',sched='grant_history_complete')
R.add('ul-process-reuse',3,lambda x,c:x.first_tb!=x.second_tb and not x.configured_repetition,valid=lambda x,c:x.ndi_rule_verified,conf='ndi_rule_verified configured_repetition',hproc='first_tb:n second_tb:n')

R.hypothesis('ul-grant-repeat',dict(configured=4,actual=4,skipped=0,same_tb=1,configured_grant=1,feedback_driven=4,apparent_repeat=4,active_data=1,new_tb=0),dict(feedback_driven=0))
def configured_ledger(x,c):return x.configured>0 and x.configured==x.actual+x.skipped and x.feedback_driven<=x.actual and x.apparent_repeat<=x.actual
R.add('ul-grant-repeat',1,lambda x,c:x.configured_grant and x.apparent_repeat>x.feedback_driven and x.same_tb,valid=configured_ledger,conf='configured:n configured_grant',hproc='actual:n feedback_driven:n apparent_repeat:n same_tb',sched='skipped:n')
R.add('ul-grant-repeat',2,lambda x,c:x.configured_grant and x.same_tb and x.feedback_driven==0 and x.actual>0,valid=configured_ledger,conf='configured:n configured_grant',hproc='actual:n feedback_driven:n apparent_repeat:n same_tb',sched='skipped:n',metrics={'mean_nonfeedback_repeat_share':('fraction',lambda x,c:(x.actual-x.feedback_driven)/x.configured)})
R.add('ul-grant-repeat',3,lambda x,c:x.active_data and x.apparent_repeat>x.feedback_driven and not x.new_tb,valid=lambda x,c:x.feedback_driven<=x.apparent_repeat,demand='active_data',hproc='apparent_repeat:n feedback_driven:n new_tb')

R.hypothesis('ul-repeat-overhead',dict(total_prbs=100,new_prbs=80,repeat_prbs=10,other_prbs=10,reference_repeat_share=.1,same_block=1,available_prbs=100,reference_prbs=100,unique_bytes=800,reference_bytes=800,active_demand=1,quality_matched=1,configured_repeat=0,power_limited=0,rlc_repeat=0,unique_dedup=1),dict(new_prbs=30,repeat_prbs=60,unique_bytes=300))
R.add('ul-repeat-overhead',1,lambda x,c:repeat_share(x,c)-x.reference_repeat_share>=c.deficit_increase,valid=lambda x,c:resource_ledger(x,c) and x.same_block,budget=RES+' reference_repeat_share:f',hproc='same_block',metrics={'mean_repeat_resource_share':('fraction',repeat_share)})
R.add('ul-repeat-overhead',2,lambda x,c:x.active_demand and x.unique_bytes/x.available_prbs<x.reference_bytes/x.reference_prbs,valid=lambda x,c:min(x.available_prbs,x.reference_prbs)>0 and x.quality_matched,budget='available_prbs:prbs reference_prbs:prbs',demand='active_demand',rate='unique_bytes:bytes reference_bytes:bytes',rf='quality_matched')
R.add('ul-repeat-overhead',3,lambda x,c:not(x.configured_repeat or x.power_limited or x.rlc_repeat),valid=lambda x,c:x.unique_dedup,hproc='configured_repeat unique_dedup',power='power_limited',rlc='rlc_repeat')

R.hypothesis('ul-residual-failure',dict(attempts=2,failed_attempts=1,success_attempts=1,unknown_attempts=0,delivered=1,terminated=1,upper_recovery=0,last_ms=100,followup_ms=200,capture_end_ms=300,reset=0,moved=0,truncated=0),dict(failed_attempts=2,success_attempts=0,delivered=0,upper_recovery=1))
R.add('ul-residual-failure',1,lambda x,c:not(x.success_attempts or x.delivered) and x.failed_attempts>1,valid=lifetime,hproc=LIFE+' delivered')
R.add('ul-residual-failure',2,lambda x,c:not x.success_attempts and not x.delivered and (x.terminated or x.upper_recovery),valid=lambda x,c:lifetime(x,c) and 0<=x.last_ms<x.followup_ms<=x.capture_end_ms<=c.bin_seconds*1000,flow='delivered',hproc=LIFE+' terminated last_ms:ms followup_ms:ms capture_end_ms:ms',rlc='upper_recovery')
R.add('ul-residual-failure',3,lambda x,c:not(x.success_attempts or x.delivered or x.reset or x.moved),valid=lambda x,c:lifetime(x,c) and not x.truncated,hproc=LIFE+' delivered reset',measurement='truncated',mob='moved')

R.hypothesis('mcs-aggressive',dict(eligible=10,failed=1,reference_eligible=10,reference_failed=1,mcs=10,reference_mcs=8,quality_matched=1,validated_comparator=1,format_matched=1,stale_quality=0,interference_burst=0,rank_matched=1,resource_matched=1),dict(failed=8,mcs=18))
R.add('mcs-aggressive',1,lambda x,c:increased(x,c) and x.mcs>x.reference_mcs,valid=lambda x,c:ledger(x,c) and x.quality_matched,hproc=RATE,rf='quality_matched',sched='mcs:n reference_mcs:n',metrics={'mean_format_failure_excess':('fraction',delta)})
R.add('mcs-aggressive',2,lambda x,c:increased(x,c) and x.mcs>x.reference_mcs,valid=lambda x,c:ledger(x,c) and x.quality_matched and x.validated_comparator and x.format_matched,hproc=RATE,model='validated_comparator',rf='quality_matched',sched='mcs:n reference_mcs:n format_matched')
R.add('mcs-aggressive',3,lambda x,c:not(x.stale_quality or x.interference_burst) and x.rank_matched and x.resource_matched,interf='interference_burst',sched='rank_matched resource_matched',sound='stale_quality')

R.hypothesis('mcs-conservative',dict(eligible=10,failed=1,reference_eligible=10,reference_failed=1,resource=100,reference_resource=100,unique_bytes=800,reference_bytes=800,mcs=12,reference_mcs=12,channel_matched=1,capable=1,critical_qos=0,control_matched=1,resource_constrained=0,stale_quality=0),dict(failed=0,unique_bytes=300,mcs=5))
def efficiency(x,c):return x.reference_bytes/x.reference_resource-x.unique_bytes/x.resource
R.add('mcs-conservative',1,lambda x,c:x.failed/x.eligible<c.deficit_increase and x.mcs<x.reference_mcs and efficiency(x,c)>0,valid=lambda x,c:ledger(x,c) and min(x.resource,x.reference_resource)>0,budget='resource:prbs reference_resource:prbs',hproc=RATE,rate='unique_bytes:bytes reference_bytes:bytes',sched='mcs:n reference_mcs:n',metrics={'mean_efficiency_deficit':('bytes/prb_symbol',efficiency)})
R.add('mcs-conservative',2,lambda x,c:x.mcs<x.reference_mcs and x.capable,valid=lambda x,c:x.channel_matched,cap='capable',rf='channel_matched',sched='mcs:n reference_mcs:n')
R.add('mcs-conservative',3,lambda x,c:not(x.critical_qos or x.resource_constrained or x.stale_quality) and x.control_matched,budget='resource_constrained',ctrl='control_matched',qos='critical_qos',sound='stale_quality')
FAMILY=R.family

"""DL HARQ delivery and feedback; first-attempt UL CRC."""
from .harq_calculation import *
R=Registry(61)
INIT='new_blocks:n crc_ok:n crc_fail:n unknown_outcome:n'
R.hypothesis('dl-initial-failure',dict(new_blocks=10,crc_ok=9,crc_fail=1,unknown_outcome=0,eligible=10,failed=1,reference_eligible=10,reference_failed=1,scheduled_new=10,matched_new=10,repeat_misclassified=0,explicit_nack=1,missing_feedback=0,unscheduled=0,denominator_matched=1),dict(crc_ok=2,crc_fail=8,failed=8,explicit_nack=8))
R.add('dl-initial-failure',1,lambda x,c:increased(x,c),valid=lambda x,c:observed_initial(x,c) and ledger(x,c) and x.eligible==x.new_blocks and x.failed==x.crc_fail,harq='reference_eligible:n reference_failed:n',hproc=INIT+' eligible:n failed:n',metrics={'mean_initial_failure_increase':('fraction',delta)})
R.add('dl-initial-failure',2,lambda x,c:adverse_share(x,c)>=c.adverse_floor,valid=lambda x,c:observed_initial(x,c) and x.scheduled_new==x.matched_new==x.new_blocks and not x.repeat_misclassified,hproc=INIT+' matched_new:n repeat_misclassified',sched='scheduled_new:n')
R.add('dl-initial-failure',3,lambda x,c:x.denominator_matched and x.explicit_nack==x.crc_fail and adverse_share(x,c)>=c.adverse_floor,valid=lambda x,c:observed_initial(x,c) and x.explicit_nack+x.missing_feedback<=x.new_blocks,hfb='explicit_nack:n missing_feedback:n',hproc=INIT,measurement='denominator_matched unscheduled:n')

LIFE='attempts:n failed_attempts:n success_attempts:n unknown_attempts:n'
R.hypothesis('dl-residual-failure',dict(attempts=2,failed_attempts=1,success_attempts=1,unknown_attempts=0,ack=1,delivered=1,terminated=1,upper_recovery=0,last_ms=100,followup_ms=200,capture_end_ms=300,reset=0,moved=0,truncated=0,late_ack=0,scope_matched=1),dict(failed_attempts=2,success_attempts=0,ack=0,delivered=0,upper_recovery=1))
R.add('dl-residual-failure',1,lambda x,c:not(x.success_attempts or x.ack or x.delivered),valid=lifetime,hfb='ack',hproc=LIFE+' delivered')
R.add('dl-residual-failure',2,lambda x,c:not x.success_attempts and not x.delivered and (x.terminated or x.upper_recovery),valid=lambda x,c:lifetime(x,c) and 0<=x.last_ms<x.followup_ms<=x.capture_end_ms<=c.bin_seconds*1000,flow='delivered',hproc=LIFE+' terminated last_ms:ms followup_ms:ms capture_end_ms:ms',rlc='upper_recovery')
R.add('dl-residual-failure',3,lambda x,c:not(x.success_attempts or x.ack or x.delivered or x.reset or x.moved or x.truncated or x.late_ack),valid=lambda x,c:lifetime(x,c) and x.scope_matched,flow='delivered',hfb='ack late_ack',hproc=LIFE+' reset',measurement='scope_matched truncated',mob='moved')

R.hypothesis('dl-feedback-loss',dict(decoded=1,expected=1,received=1,transmitted=1,occasion_matched=1,uci_applicable=1,feedback_mapping=1,ambiguous=0,legitimate_absence=0,capture_complete=1),dict(received=0))
R.add('dl-feedback-loss',1,lambda x,c:x.decoded and x.expected and not x.received,hfb='expected received',hproc='decoded')
R.add('dl-feedback-loss',2,lambda x,c:x.transmitted and x.expected and not x.received,valid=lambda x,c:x.occasion_matched and x.uci_applicable,ctrl='transmitted uci_applicable',hfb='expected received occasion_matched')
R.add('dl-feedback-loss',3,lambda x,c:x.expected and not x.received and not(x.ambiguous or x.legitimate_absence),valid=lambda x,c:x.feedback_mapping and x.capture_complete,hfb='expected received feedback_mapping ambiguous legitimate_absence',measurement='capture_complete')

R.hypothesis('dl-feedback-map',dict(assignments=10,bits=10,assumed_mismatch=0,reconstructed_mismatch=0,matched_assignments=10,codebook_verified=1,uci_decoded=1,unscheduled=0,inventory_complete=1),dict(assumed_mismatch=7))
def mapping(x,c):return min(x.assignments,x.bits)>=c.min_events and x.assumed_mismatch<=min(x.assignments,x.bits)
R.add('dl-feedback-map',1,lambda x,c:x.assumed_mismatch/x.assignments>=c.deficit_increase,valid=mapping,hfb='bits:n assumed_mismatch:n',hproc='assignments:n')
R.add('dl-feedback-map',2,lambda x,c:x.assumed_mismatch>x.reconstructed_mismatch and x.reconstructed_mismatch==0,valid=lambda x,c:mapping(x,c) and x.reconstructed_mismatch<=x.bits and x.matched_assignments==x.assignments==x.bits and x.codebook_verified,conf='codebook_verified',hfb='bits:n assumed_mismatch:n reconstructed_mismatch:n',hproc='assignments:n matched_assignments:n',metrics={'mean_mapping_reconciliation_share':('fraction',lambda x,c:(x.assumed_mismatch-x.reconstructed_mismatch)/x.assignments)})
R.add('dl-feedback-map',3,lambda x,c:x.uci_decoded and x.assumed_mismatch>0 and x.unscheduled==0,valid=lambda x,c:x.inventory_complete,ctrl='uci_decoded',hfb='assumed_mismatch:n unscheduled:n',measurement='inventory_complete')

R.hypothesis('dl-dci-miss',dict(assignment=1,monitor_eligible=1,acquired=1,control_decoded=1,control_quality=10,quality_floor=5,searchspace_matched=1,drx_active=1,pdsch_attempted=1,capture_complete=1),dict(acquired=0,control_decoded=0,control_quality=2,pdsch_attempted=0))
R.add('dl-dci-miss',1,lambda x,c:x.assignment and x.monitor_eligible and not x.acquired,ctrl='acquired',drx='monitor_eligible',sched='assignment')
R.add('dl-dci-miss',2,lambda x,c:not x.acquired and not x.control_decoded and x.control_quality<x.quality_floor,ctrl='acquired control_decoded',rf='control_quality:db quality_floor:db')
R.add('dl-dci-miss',3,lambda x,c:x.searchspace_matched and x.drx_active and not x.pdsch_attempted,valid=lambda x,c:x.capture_complete,conf='searchspace_matched',drx='drx_active',hproc='pdsch_attempted',measurement='capture_complete')

R.hypothesis('dl-codeword-asymmetry',dict(eligible=10,failed=1,reference_eligible=10,reference_failed=1,dual_codeword=1,layer_matched=1,margin=10,reference_margin=10,format_matched=1,tbs_matched=1,bit_map_verified=1),dict(failed=8,margin=3))
R.add('dl-codeword-asymmetry',1,increased,valid=lambda x,c:ledger(x,c) and x.dual_codeword,hproc=RATE,sched='dual_codeword',metrics={'mean_codeword_failure_excess':('fraction',delta)})
R.add('dl-codeword-asymmetry',2,lambda x,c:increased(x,c) and x.margin<x.reference_margin,valid=lambda x,c:ledger(x,c) and x.layer_matched,hproc=RATE,rf='margin:db reference_margin:db',sched='layer_matched')
R.add('dl-codeword-asymmetry',3,lambda x,c:increased(x,c) and x.dual_codeword and x.format_matched and x.tbs_matched,valid=lambda x,c:ledger(x,c) and x.bit_map_verified,hfb='bit_map_verified',hproc=RATE,sched='dual_codeword format_matched tbs_matched')

REC='repeat_eligible:n recovered:n reference_repeat_eligible:n reference_recovered:n'
R.hypothesis('dl-soft-combining',dict(repeat_eligible=10,recovered=8,reference_repeat_eligible=10,reference_recovered=8,same_block=1,rv_verified=1,quality=10,reference_quality=10,reset=0,reuse=0,censoring=0,outcomes_complete=1),dict(recovered=1,quality=3))
R.add('dl-soft-combining',1,lambda x,c:recovery_deficit(x,c)>=c.deficit_increase,valid=conditional,hproc=REC,metrics={'mean_conditional_recovery_deficit':('fraction',recovery_deficit)})
R.add('dl-soft-combining',2,lambda x,c:recovery_deficit(x,c)>=c.deficit_increase and x.quality<x.reference_quality,valid=lambda x,c:conditional(x,c) and x.same_block and x.rv_verified,hproc=REC+' same_block rv_verified',rf='quality:db reference_quality:db')
R.add('dl-soft-combining',3,lambda x,c:recovery_deficit(x,c)>=c.deficit_increase and not(x.reset or x.reuse or x.censoring),valid=lambda x,c:conditional(x,c) and x.outcomes_complete,hproc=REC+' reset reuse',measurement='censoring outcomes_complete')

R.hypothesis('dl-process-reuse',dict(process_same=1,ndi_boundary=0,reset_boundary=0,apparent_repeat=1,first_tb=10,second_tb=10,history_complete=1,ndi_rule_verified=1,special_case_matched=1),dict(ndi_boundary=1,second_tb=11))
R.add('dl-process-reuse',1,lambda x,c:x.process_same and x.apparent_repeat and (x.ndi_boundary or x.reset_boundary),hproc='process_same apparent_repeat ndi_boundary reset_boundary')
R.add('dl-process-reuse',2,lambda x,c:x.process_same and x.first_tb!=x.second_tb and (x.ndi_boundary or x.reset_boundary),valid=lambda x,c:min(x.first_tb,x.second_tb)>0,hproc='process_same first_tb:n second_tb:n ndi_boundary reset_boundary')
R.add('dl-process-reuse',3,lambda x,c:x.apparent_repeat and x.first_tb!=x.second_tb,valid=lambda x,c:x.history_complete and x.ndi_rule_verified and x.special_case_matched,conf='ndi_rule_verified special_case_matched',hproc='apparent_repeat first_tb:n second_tb:n',measurement='history_complete')

RES='total_prbs:prbs new_prbs:prbs repeat_prbs:prbs other_prbs:prbs'
R.hypothesis('dl-repeat-overhead',dict(total_prbs=100,new_prbs=80,repeat_prbs=10,other_prbs=10,reference_repeat_share=.1,same_block=1,available_prbs=100,reference_prbs=100,unique_bytes=800,reference_bytes=800,backlog_matched=1,proactive_repeat=0,control_matched=1,mcs_matched=1,demand_matched=1,unique_dedup=1),dict(new_prbs=30,repeat_prbs=60,unique_bytes=300))
R.add('dl-repeat-overhead',1,lambda x,c:repeat_share(x,c)-x.reference_repeat_share>=c.deficit_increase,valid=lambda x,c:resource_ledger(x,c) and x.same_block,budget=RES+' reference_repeat_share:f',hproc='same_block',metrics={'mean_repeat_resource_share':('fraction',repeat_share)})
R.add('dl-repeat-overhead',2,lambda x,c:x.backlog_matched and x.unique_bytes/x.available_prbs<x.reference_bytes/x.reference_prbs,valid=lambda x,c:min(x.available_prbs,x.reference_prbs)>0,budget='available_prbs:prbs reference_prbs:prbs',demand='backlog_matched',rate='unique_bytes:bytes reference_bytes:bytes',metrics={'mean_unique_bytes_per_prb_symbol':('bytes/prb_symbol',lambda x,c:x.unique_bytes/x.available_prbs)})
R.add('dl-repeat-overhead',3,lambda x,c:not x.proactive_repeat and x.control_matched and x.mcs_matched and x.demand_matched,valid=lambda x,c:x.unique_dedup,ctrl='control_matched',demand='demand_matched',hproc='proactive_repeat unique_dedup',sched='mcs_matched')

R.hypothesis('ul-initial-crc',dict(new_blocks=10,crc_ok=9,crc_fail=1,unknown_outcome=0,eligible=10,failed=1,reference_eligible=10,reference_failed=1,detected=10,granted=10,transmitted=10,rx_quality=10,power_confirmed=1,prior_attempt=0,configured_repeat=0,dtx=0,capture_complete=1),dict(crc_ok=2,crc_fail=8,failed=8))
R.add('ul-initial-crc',1,increased,valid=lambda x,c:observed_initial(x,c) and ledger(x,c) and x.detected==x.eligible==x.new_blocks and x.failed==x.crc_fail,harq='reference_eligible:n reference_failed:n',hproc=INIT+' eligible:n failed:n',rf='detected:n',metrics={'mean_initial_crc_failure_increase':('fraction',delta)})
R.add('ul-initial-crc',2,lambda x,c:adverse_share(x,c)>=c.adverse_floor,valid=lambda x,c:observed_initial(x,c) and x.granted==x.transmitted==x.detected==x.new_blocks and x.power_confirmed,hproc=INIT,power='transmitted:n power_confirmed',rf='detected:n rx_quality:db',sched='granted:n')
R.add('ul-initial-crc',3,lambda x,c:adverse_share(x,c)>=c.adverse_floor and not(x.prior_attempt or x.configured_repeat or x.dtx),valid=lambda x,c:observed_initial(x,c) and x.capture_complete,hproc=INIT+' prior_attempt configured_repeat dtx',measurement='capture_complete')
FAMILY=R.family

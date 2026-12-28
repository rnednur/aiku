"""RLC/PDCP delivery, radio-link and beam recovery, mobility and device cohort."""
from .harq_calculation import *
from .calculation_v064 import R as PREVIOUS
R=Registry(65,PREVIOUS)
R.hypothesis('rlc-max-retx',dict(am_mode=1,retx_count=1,configured_max=4,max_indication=0,bearer_matched=1,rrc_recovery=0,delivery_gap=0,path_matched=1,harq_only=0,normal_release=0,history_complete=1,rrc_event_matched=1),dict(retx_count=4,max_indication=1,rrc_recovery=1,delivery_gap=1))
R.add('rlc-max-retx',1,lambda x,c:x.am_mode and x.max_indication and x.retx_count>=x.configured_max,valid=lambda x,c:x.configured_max>0,rlc='am_mode retx_count:n configured_max:n max_indication',metrics={'mean_rlc_retransmission_count':('count',lambda x,c:x.retx_count)})
R.add('rlc-max-retx',2,lambda x,c:x.max_indication and x.rrc_recovery and x.delivery_gap,valid=lambda x,c:x.bearer_matched and x.path_matched,flow='delivery_gap',paths='path_matched',rlc='max_indication bearer_matched',rrc='rrc_recovery')
R.add('rlc-max-retx',3,lambda x,c:not(x.harq_only or x.normal_release),valid=lambda x,c:x.history_complete and x.rrc_event_matched,hproc='harq_only',measurement='history_complete',rrc='normal_release rrc_event_matched')

R.hypothesis('rlc-um-loss',dict(um_mode=1,expected=10,delivered=10,discarded=0,pending=0,receive_complete=1,reassembly_gap=0,alternate_delivery=0,pdcp_duplicate_delivery=0,history_complete=1,later_recovery=0),dict(delivered=3,discarded=7,reassembly_gap=1))
def sdu_ledger(x,c):return x.expected>=c.min_events and x.expected==x.delivered+x.discarded+x.pending
SDU='expected:n delivered:n discarded:n pending:n'
R.add('rlc-um-loss',1,lambda x,c:x.um_mode and x.discarded/x.expected>=c.deficit_increase,valid=lambda x,c:sdu_ledger(x,c) and x.receive_complete and x.pending==0,rlc=SDU+' um_mode receive_complete',metrics={'mean_qualified_um_loss_share':('fraction',lambda x,c:x.discarded/x.expected)})
R.add('rlc-um-loss',2,lambda x,c:x.um_mode and x.reassembly_gap and x.discarded>0,valid=lambda x,c:sdu_ledger(x,c) and x.receive_complete and x.pending==0,rlc=SDU+' um_mode receive_complete reassembly_gap')
R.add('rlc-um-loss',3,lambda x,c:x.um_mode and not(x.alternate_delivery or x.pdcp_duplicate_delivery or x.later_recovery),valid=lambda x,c:x.history_complete,measurement='history_complete',paths='alternate_delivery',pdcp='pdcp_duplicate_delivery',rlc='um_mode later_recovery')

R.hypothesis('rlc-repeat-overhead',dict(total_bytes=1000,unique_bytes=800,repeat_bytes=100,other_bytes=100,reference_repeat_share=.1,active_demand=1,radio_prbs=100,reference_prbs=100,reference_unique_bytes=800,mac_overlap_accounted=1,padding_separated=1,pdcp_duplication_separated=1,inventory_complete=1),dict(unique_bytes=300,repeat_bytes=600))
BYTES='total_bytes:bytes unique_bytes:bytes repeat_bytes:bytes other_bytes:bytes'
R.add('rlc-repeat-overhead',1,lambda x,c:x.active_demand and x.repeat_bytes/x.total_bytes-x.reference_repeat_share>=c.deficit_increase,valid=byte_ledger,demand='active_demand',rlc=BYTES+' reference_repeat_share:f',metrics={'mean_repeat_byte_share':('fraction',lambda x,c:x.repeat_bytes/x.total_bytes)})
R.add('rlc-repeat-overhead',2,lambda x,c:x.unique_bytes/x.radio_prbs<x.reference_unique_bytes/x.reference_prbs,valid=lambda x,c:byte_ledger(x,c) and min(x.radio_prbs,x.reference_prbs)>0,budget='radio_prbs:prbs reference_prbs:prbs',flow='reference_unique_bytes:bytes',rlc=BYTES)
R.add('rlc-repeat-overhead',3,lambda x,c:x.mac_overlap_accounted and x.padding_separated and x.pdcp_duplication_separated,valid=lambda x,c:x.inventory_complete,hproc='mac_overlap_accounted',measurement='inventory_complete',pdcp='pdcp_duplication_separated',rlc='padding_separated')

R.hypothesis('pdcp-reorder',dict(expected_sn=10,received_sn=10,missing_seq=0,start_ms=100,end_ms=110,capture_end_ms=500,wait_limit_ms=50,delivered=1,gap_resolved=1,rlc_wait=0,duplicate_arrival=0,path_matched=1,bearer_matched=1),dict(received_sn=12,missing_seq=2,end_ms=250))
def reorder_valid(x,c):return x.received_sn>=x.expected_sn and x.received_sn-x.expected_sn==x.missing_seq and timed(x,c) and x.wait_limit_ms>0
R.add('pdcp-reorder',1,lambda x,c:x.missing_seq>0 and x.end_ms-x.start_ms>x.wait_limit_ms,valid=reorder_valid,pdcp='expected_sn:n received_sn:n missing_seq:n start_ms:ms end_ms:ms capture_end_ms:ms wait_limit_ms:ms',metrics={'mean_pdcp_wait':('ms',lambda x,c:x.end_ms-x.start_ms)})
R.add('pdcp-reorder',2,lambda x,c:x.missing_seq>0 and x.end_ms-x.start_ms>x.wait_limit_ms and x.gap_resolved and x.delivered,valid=reorder_valid,flow='delivered',pdcp='expected_sn:n received_sn:n missing_seq:n start_ms:ms end_ms:ms capture_end_ms:ms wait_limit_ms:ms gap_resolved')
R.add('pdcp-reorder',3,lambda x,c:not(x.rlc_wait or x.duplicate_arrival),valid=lambda x,c:x.path_matched and x.bearer_matched,paths='path_matched',pdcp='duplicate_arrival bearer_matched',rlc='rlc_wait')

R.hypothesis('pdcp-duplication',dict(dup_enabled=1,first_leg=10,second_leg=0,unique_packets=10,duplicate_packets=0,independent_delivered=10,same_sdu_matched=1,legs_matched=1,mac_repeat=0,rlc_repeat=0,sequence_reuse=0),dict(second_leg=8,duplicate_packets=8))
def dup_ledger(x,c):return x.unique_packets>0 and x.first_leg+x.second_leg==x.unique_packets+x.duplicate_packets and x.duplicate_packets<=min(x.first_leg,x.second_leg)
DUP='first_leg:n second_leg:n unique_packets:n duplicate_packets:n'
R.add('pdcp-duplication',1,lambda x,c:x.dup_enabled and x.duplicate_packets>0,valid=lambda x,c:dup_ledger(x,c) and x.same_sdu_matched,paths='dup_enabled legs_matched',pdcp=DUP+' same_sdu_matched')
R.add('pdcp-duplication',2,lambda x,c:x.duplicate_packets>0 and x.independent_delivered==x.unique_packets,valid=lambda x,c:dup_ledger(x,c) and x.legs_matched and x.same_sdu_matched and x.independent_delivered<=x.unique_packets,flow='independent_delivered:n',paths='legs_matched',pdcp=DUP+' same_sdu_matched',metrics={'mean_duplicate_transmission_share':('fraction',lambda x,c:x.duplicate_packets/(x.first_leg+x.second_leg))})
R.add('pdcp-duplication',3,lambda x,c:x.duplicate_packets>0 and not(x.mac_repeat or x.rlc_repeat or x.sequence_reuse),valid=lambda x,c:x.same_sdu_matched,hproc='mac_repeat',pdcp='duplicate_packets:n same_sdu_matched sequence_reuse',rlc='rlc_repeat')

R.hypothesis('rlf-t310',dict(oos_count=1,n310=2,timer_ms=100,start_ms=100,expiry_ms=0,capture_end_ms=500,expired=0,insync_recovered=0,applicable=1,rrc_failure=0,service_gap=0,group_matched=1,other_trigger=0,mobility=0,history_complete=1),dict(oos_count=2,expiry_ms=200,expired=1,rrc_failure=1,service_gap=1))
def t310_ledger(x,c):return x.n310>0 and x.timer_ms>0 and 0<=x.start_ms<x.start_ms+x.timer_ms<=x.capture_end_ms<=c.bin_seconds*1000 and ((not x.expired and x.expiry_ms==0) or (x.expired and x.oos_count>=x.n310 and abs(x.expiry_ms-x.start_ms-x.timer_ms)<=c.timing_tolerance_ms and not x.insync_recovered))
T310='oos_count:n n310:n timer_ms:ms start_ms:ms expiry_ms:ms capture_end_ms:ms expired insync_recovered applicable'
R.add('rlf-t310',1,lambda x,c:x.expired and x.rrc_failure,valid=lambda x,c:t310_ledger(x,c) and x.applicable,rlm=T310,rrc='rrc_failure')
R.add('rlf-t310',2,lambda x,c:x.expired and x.rrc_failure and x.service_gap,valid=lambda x,c:t310_ledger(x,c) and x.applicable and x.group_matched,rlm=T310,rrc='rrc_failure group_matched',service='service_gap')
R.add('rlf-t310',3,lambda x,c:x.expired and not(x.insync_recovered or x.other_trigger or x.mobility),valid=lambda x,c:t310_ledger(x,c) and x.applicable and x.history_complete,measurement='history_complete',mob='mobility',rlm=T310,rrc='other_trigger')

R.hypothesis('rlm-recovered',dict(oos_count=0,n310=2,insync_count=0,n311=2,start_ms=100,recover_ms=0,deadline_ms=250,capture_end_ms=500,recovered=0,applicable=1,rrc_connected=1,service_delivered=1,other_rlf=0,history_complete=1),dict(oos_count=2,insync_count=2,recover_ms=200,recovered=1))
RLM='oos_count:n n310:n insync_count:n n311:n start_ms:ms recover_ms:ms deadline_ms:ms capture_end_ms:ms recovered applicable'
def rlm_ledger(x,c):return min(x.n310,x.n311)>0 and 0<=x.start_ms<x.deadline_ms<=x.capture_end_ms<=c.bin_seconds*1000 and ((not x.recovered and x.recover_ms==0) or (x.recovered and x.oos_count>=x.n310 and x.insync_count>=x.n311 and x.start_ms<x.recover_ms<x.deadline_ms))
R.add('rlm-recovered',1,lambda x,c:x.recovered,valid=lambda x,c:rlm_ledger(x,c) and x.applicable,rlm=RLM)
R.add('rlm-recovered',2,lambda x,c:x.rrc_connected and x.service_delivered,rrc='rrc_connected',service='service_delivered')
R.add('rlm-recovered',3,lambda x,c:x.recovered and not x.other_rlf and x.service_delivered,valid=lambda x,c:rlm_ledger(x,c) and x.applicable and x.history_complete,measurement='history_complete',rlm=RLM+' other_rlf',service='service_delivered')

R.hypothesis('beam-failure-recovery',dict(eligible=10,failed=1,reference_eligible=10,reference_failed=1,bfr_declared=0,beam_matched=1,error_ms=120,bfr_start_ms=100,bfr_end_ms=200,post_delivery=1,ctrl_matched=1,block_matched=1,interference=0,mobility=0,rlf=0),dict(failed=8,bfr_declared=1))
R.add('beam-failure-recovery',1,lambda x,c:x.bfr_declared and increased(x,c) and x.bfr_start_ms<=x.error_ms<=x.bfr_end_ms,valid=lambda x,c:ledger(x,c) and x.beam_matched and 0<=x.bfr_start_ms<x.bfr_end_ms<=c.bin_seconds*1000,beam='bfr_declared beam_matched bfr_start_ms:ms bfr_end_ms:ms',harq=RATE+' error_ms:ms')
R.add('beam-failure-recovery',2,lambda x,c:x.bfr_declared and x.post_delivery and x.ctrl_matched and x.block_matched,valid=lambda x,c:x.beam_matched,beam='bfr_declared beam_matched',ctrl='ctrl_matched',flow='post_delivery',hproc='block_matched')
R.add('beam-failure-recovery',3,lambda x,c:x.bfr_declared and not(x.interference or x.mobility or x.rlf),beam='bfr_declared',interf='interference',mob='mobility',rlm='rlf')

R.hypothesis('mobility-harq',dict(eligible=10,failed=1,reference_eligible=10,reference_failed=1,event_verified=1,event_ms=150,error_ms=300,association_window_ms=50,stage_matched=1,context_reset=0,control_matched=1,beam_matched=1,demand_matched=1,rf_matched=1,capture_complete=1),dict(failed=8,error_ms=160,context_reset=1))
R.add('mobility-harq',1,lambda x,c:increased(x,c) and abs(x.event_ms-x.error_ms)<=x.association_window_ms,valid=lambda x,c:ledger(x,c) and x.event_verified and x.association_window_ms>0 and max(x.event_ms,x.error_ms)<=c.bin_seconds*1000,hproc=RATE+' error_ms:ms',mob='event_verified event_ms:ms association_window_ms:ms')
R.add('mobility-harq',2,lambda x,c:increased(x,c) and x.context_reset,valid=lambda x,c:ledger(x,c) and x.event_verified and x.stage_matched and x.control_matched,hproc=RATE+' context_reset',mob='event_verified control_matched',proc='stage_matched')
R.add('mobility-harq',3,lambda x,c:x.beam_matched and x.demand_matched and x.rf_matched,valid=lambda x,c:x.capture_complete,beam='beam_matched',demand='demand_matched',measurement='capture_complete',rf='rf_matched')

R.hypothesis('device-cohort',dict(eligible=10,failed=1,reference_eligible=10,reference_failed=1,cohort_verified=1,independent_eligible=10,independent_failed=1,control_eligible=10,control_failed=1,cell_band_matched=1,rf_matched=1,format_matched=1,demand_matched=1,capability_matched=1,route_matched=1,selection_qualified=1,sample_complete=1),dict(failed=8,independent_failed=8))
R.add('device-cohort',1,increased,valid=lambda x,c:ledger(x,c) and x.cohort_verified,cap='cohort_verified',harq='reference_eligible:n reference_failed:n',hproc='eligible:n failed:n')
def ind_valid(x,c):return paired_counts(x.independent_eligible,x.independent_failed,x.control_eligible,x.control_failed,c)
def ind_excess(x,c):return x.independent_failed/x.independent_eligible-x.control_failed/x.control_eligible
R.add('device-cohort',2,lambda x,c:ind_excess(x,c)>=c.deficit_increase,valid=lambda x,c:ind_valid(x,c) and x.cell_band_matched and x.rf_matched and x.format_matched and x.demand_matched and x.capability_matched,cap='capability_matched',demand='demand_matched',rf='rf_matched independent_eligible:n independent_failed:n',sched='format_matched control_eligible:n control_failed:n',topo='cell_band_matched')
R.add('device-cohort',3,lambda x,c:x.capability_matched and x.format_matched and x.route_matched and x.selection_qualified,valid=lambda x,c:x.sample_complete,cap='capability_matched',sched='format_matched',spatial='route_matched',survey='selection_qualified sample_complete')
FAMILY=R.family

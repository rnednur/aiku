"""NR mobility execution stages, user-plane transition and continuity."""
from .mobility_calculation import *
from .calculation_v049 import R as PREVIOUS
R=Registry(50,PREVIOUS)
def cmd_valid(x,c):return received_times(x,c) and x.command_received<=x.command_sent<=x.prepared
def access_valid(x,c):return x.sync_acquired and 0<x.access_attempts and x.access_completed<=x.access_attempts
def four_step(x,c):return x.access_attempts>0 and x.preamble_count<=x.access_attempts and 0<=x.resolution_count<=x.message3_count<=x.response_count<=x.preamble_count and x.access_completed==x.resolution_count
def seq_valid(x,c):return x.expected_packets>0 and x.delivered_packets+x.lost_packets==x.expected_packets and x.reordered_packets<=x.delivered_packets
def complete_valid(x,c):return 0<=x.access_ms<=x.complete_deadline_ms<x.capture_end_ms<=c.bin_seconds*1000 and x.complete_received<=x.complete_sent and ((x.complete_received and x.access_ms<=x.complete_ms<=x.capture_end_ms) or (not x.complete_received and x.complete_ms==0))
def complete_late(x,c):return not x.complete_received or x.complete_ms>x.complete_deadline_ms
def overlap(a,b,u,v):return max(0,min(b,v)-max(a,u))

R.hypothesis('source-command-loss',dict(prepared=1,command_sent=1,command_received=1,command_ms=100,receipt_ms=130,deadline_ms=220,capture_end_ms=500,delivery_attempts=2,delivery_success=2,source_quality=12,quality_floor=5,transaction_complete=1),dict(command_received=0,receipt_ms=0,delivery_success=0,source_quality=0))
R.add('source-command-loss',1,lambda x,c:x.prepared and cmd_late(x,c),valid=cmd_valid,
    proc='prepared command_sent command_ms:ms deadline_ms:ms capture_end_ms:ms',rrc='command_received receipt_ms:ms')
R.add('source-command-loss',2,lambda x,c:x.command_sent and x.delivery_success<x.delivery_attempts and x.source_quality<x.quality_floor,
    valid=lambda x,c:x.delivery_attempts>0 and x.delivery_success<=x.delivery_attempts,
    ctrl='delivery_attempts:n delivery_success:n',rf='source_quality:db quality_floor:db',rrc='command_sent')
R.add('source-command-loss',3,lambda x,c:x.transaction_complete and x.prepared and cmd_late(x,c),
    valid=lambda x,c:x.transaction_complete and cmd_valid(x,c),
    measurement='transaction_complete',proc='prepared command_sent command_ms:ms deadline_ms:ms capture_end_ms:ms',rrc='command_received receipt_ms:ms')

R.hypothesis('target-sync-failure',dict(command_received=1,sync_attempts=1,sync_acquired=1,sync_deadline_ms=200,capture_end_ms=400,
    target_quality=12,target_floor=5,target_identity_verified=1,access_attempts=1),dict(sync_acquired=0,target_quality=0,access_attempts=0))
sync_valid=lambda x,c:x.sync_attempts>0 and x.sync_acquired<=x.sync_attempts and 0<x.sync_deadline_ms<x.capture_end_ms<=c.bin_seconds*1000
R.add('target-sync-failure',1,lambda x,c:x.command_received and x.sync_acquired<x.sync_attempts,
    valid=sync_valid,rrc='command_received',sync='sync_attempts:n sync_acquired:n sync_deadline_ms:ms capture_end_ms:ms')
R.add('target-sync-failure',2,lambda x,c:x.target_identity_verified and x.sync_acquired<x.sync_attempts and x.target_quality<x.target_floor,
    valid=sync_valid,rf='target_quality:db target_floor:db',sync='sync_attempts:n sync_acquired:n sync_deadline_ms:ms capture_end_ms:ms',topo='target_identity_verified')
R.add('target-sync-failure',3,lambda x,c:x.target_identity_verified and x.sync_acquired==0 and x.access_attempts==0,
    valid=lambda x,c:sync_valid(x,c) and x.access_attempts<=x.sync_acquired,
    rach='access_attempts:n',sync='sync_attempts:n sync_acquired:n sync_deadline_ms:ms capture_end_ms:ms',topo='target_identity_verified')

R.hypothesis('target-rach-failure',dict(sync_acquired=1,access_attempts=1,access_completed=1,preamble_count=1,response_count=1,message3_count=1,resolution_count=1,resource_valid=1,complete_received=1,access_mode='four-step-contention'),dict(access_completed=0,response_count=0,message3_count=0,resolution_count=0,complete_received=0))
R.add('target-rach-failure',1,lambda x,c:x.sync_acquired and x.access_completed<x.access_attempts,
    valid=access_valid,rach='access_attempts:n access_completed:n',sync='sync_acquired')
R.add('target-rach-failure',2,lambda x,c:x.access_mode=='synthetic-four-step-contention' and x.access_completed<x.access_attempts,
    valid=lambda x,c:four_step(x,c) and x.access_mode=='synthetic-four-step-contention',rach='access_mode:t access_attempts:n access_completed:n preamble_count:n response_count:n message3_count:n resolution_count:n',
    metrics={'mean_preamble_gap':('count',lambda x,c:x.access_attempts-x.preamble_count),'mean_response_gap':('count',lambda x,c:x.preamble_count-x.response_count),
             'mean_message3_gap':('count',lambda x,c:x.response_count-x.message3_count),'mean_resolution_gap':('count',lambda x,c:x.message3_count-x.resolution_count)})
R.add('target-rach-failure',3,lambda x,c:x.sync_acquired and x.resource_valid and x.access_completed<x.access_attempts and not x.complete_received,
    valid=lambda x,c:access_valid(x,c) and x.complete_received<=x.access_completed,
    rach='resource_valid access_attempts:n access_completed:n',rrc='complete_received',sync='sync_acquired')

R.hypothesis('rach-contention',dict(access_attempts=10,access_completed=9,reference_attempts=10,reference_completed=9,resource_available=10,resource_used=5,
    collision_count=0,retry_count=1,response_count=10,ul_quality=10,ul_floor=5,access_mode='four-step-contention',same_measurement=1),
    dict(access_completed=3,resource_used=10,collision_count=7,retry_count=7))
R.add('rach-contention',1,lambda x,c:(1-x.access_completed/x.access_attempts)-(1-x.reference_completed/x.reference_attempts)>=c.deficit_increase and x.resource_used/x.resource_available>=c.admission_pressure,
    valid=lambda x,c:min(x.access_attempts,x.reference_attempts)>=c.min_events and x.access_completed<=x.access_attempts and x.reference_completed<=x.reference_attempts and 0<x.resource_available and x.resource_used<=x.resource_available,
    budget='resource_available:n resource_used:n',rach='access_attempts:n access_completed:n reference_attempts:n reference_completed:n')
R.add('rach-contention',2,lambda x,c:x.access_mode=='synthetic-four-step-contention' and x.collision_count/x.access_attempts>=c.deficit_increase and x.retry_count>0,
    valid=lambda x,c:x.access_mode=='synthetic-four-step-contention' and x.access_attempts>0 and x.access_completed<=x.access_attempts and x.collision_count<=x.access_attempts-x.access_completed and x.retry_count<=x.access_attempts,
    rach='access_mode:t access_attempts:n access_completed:n collision_count:n retry_count:n')
R.add('rach-contention',3,lambda x,c:x.same_measurement and x.access_mode=='synthetic-four-step-contention' and x.ul_quality>=x.ul_floor and x.response_count==x.access_attempts,
    valid=lambda x,c:x.access_mode=='synthetic-four-step-contention' and x.access_attempts>0 and x.response_count<=x.access_attempts,
    measurement='same_measurement',rach='access_mode:t response_count:n access_attempts:n',rf='ul_quality:db ul_floor:db')

R.hypothesis('target-ul-limited',dict(sync_acquired=1,access_attempts=1,access_completed=1,dl_quality=12,dl_floor=5,ul_quality=12,ul_floor=5,
    tx_power=10,tx_limit=23,phr=10,resource_valid=1,interference_reference=-100,interference_observed=-100),dict(access_completed=0,ul_quality=0,tx_power=23,phr=0))
R.add('target-ul-limited',1,lambda x,c:x.dl_quality>=x.dl_floor and x.access_completed<x.access_attempts,
    valid=access_valid,rach='access_attempts:n access_completed:n',rf='dl_quality:db dl_floor:db',sync='sync_acquired')
R.add('target-ul-limited',2,lambda x,c:x.access_completed<x.access_attempts and x.ul_quality<x.ul_floor and x.tx_limit-x.tx_power<=c.ul_margin_db and x.phr<=c.ul_margin_db,
    valid=lambda x,c:x.access_attempts>0 and x.access_completed<=x.access_attempts and x.tx_power<=x.tx_limit,
    power='tx_power:p tx_limit:p phr:db',rach='access_attempts:n access_completed:n',rf='ul_quality:db ul_floor:db',
    metrics={'mean_ue_power_margin':('dB',lambda x,c:x.tx_limit-x.tx_power)})
R.add('target-ul-limited',3,lambda x,c:x.resource_valid and x.ul_quality<x.ul_floor and within(x.interference_reference,x.interference_observed,c.replay_tolerance_db),
    interf='interference_reference:p interference_observed:p',rach='resource_valid',rf='ul_quality:db ul_floor:db')

R.hypothesis('t304-expiry',dict(t304_expired=0,command_received=1,command_ms=100,timer_ms=200,expiry_ms=0,capture_end_ms=500,complete_received=1,complete_ms=240,
    sync_acquired=1,access_attempts=1,access_completed=1,ctrl_delivered=1),dict(t304_expired=1,expiry_ms=300,complete_received=0,complete_ms=0,access_completed=0))
timer_valid=lambda x,c:0<=x.command_ms<=x.capture_end_ms<=c.bin_seconds*1000 and x.timer_ms>0 and x.command_ms+x.timer_ms<=x.capture_end_ms and ((x.t304_expired and within(x.expiry_ms,x.command_ms+x.timer_ms,c.timing_tolerance_ms)) or (not x.t304_expired and x.expiry_ms==0)) and ((x.complete_received and x.command_ms<=x.complete_ms<=x.capture_end_ms) or (not x.complete_received and x.complete_ms==0))
R.add('t304-expiry',1,lambda x,c:x.t304_expired and x.command_received, mob='t304_expired',rrc='command_received')
R.add('t304-expiry',2,lambda x,c:x.command_received and x.t304_expired and (not x.complete_received or x.complete_ms>x.command_ms+x.timer_ms),
    valid=timer_valid,conf='timer_ms:ms',mob='t304_expired expiry_ms:ms',proc='capture_end_ms:ms',rrc='command_received command_ms:ms complete_received complete_ms:ms',
    metrics={'mean_timer_configuration':('ms',lambda x,c:x.timer_ms)})
R.add('t304-expiry',3,lambda x,c:x.command_received and x.ctrl_delivered and x.sync_acquired and x.access_completed<x.access_attempts and not x.complete_received,
    valid=lambda x,c:x.access_attempts>0 and x.access_completed<=x.access_attempts and x.complete_received<=x.access_completed and x.access_attempts<=x.sync_acquired,
    ctrl='ctrl_delivered',rach='access_attempts:n access_completed:n',rrc='command_received complete_received',sync='sync_acquired')

R.hypothesis('completion-loss',dict(access_completed=1,access_ms=100,complete_sent=1,complete_received=1,complete_ms=130,complete_deadline_ms=250,capture_end_ms=500,transaction_complete=1,path_switch_reached=1,target_context_reject=0),
    dict(complete_received=0,complete_ms=0,path_switch_reached=0))
R.add('completion-loss',1,lambda x,c:x.access_completed and complete_late(x,c),
    valid=complete_valid,proc='complete_deadline_ms:ms capture_end_ms:ms',rach='access_completed access_ms:ms',rrc='complete_sent complete_received complete_ms:ms')
R.add('completion-loss',2,lambda x,c:x.complete_sent and not x.target_context_reject and complete_late(x,c),
    valid=complete_valid,proc='access_ms:ms complete_deadline_ms:ms capture_end_ms:ms target_context_reject',rrc='complete_sent complete_received complete_ms:ms')
R.add('completion-loss',3,lambda x,c:x.transaction_complete and not x.complete_received and not x.path_switch_reached,
    valid=lambda x,c:x.transaction_complete and x.path_switch_reached<=x.complete_received,
    measurement='transaction_complete',paths='path_switch_reached',proc='complete_received')

R.hypothesis('path-switch-failure',dict(radio_completed=1,expected_packets=10,delivered_packets=10,path_required=1,path_attempted=1,path_established=1,core_response_seen=1,core_reject=0,demand_active=1,transport_delay_ms=10),
    dict(delivered_packets=1,path_established=0,core_reject=1))
R.add('path-switch-failure',1,lambda x,c:x.radio_completed and x.path_required and (x.expected_packets-x.delivered_packets)/x.expected_packets>=c.loss_fraction,
    valid=lambda x,c:x.expected_packets>0 and x.delivered_packets<=x.expected_packets,
    flow='expected_packets:n delivered_packets:n',paths='path_required',proc='radio_completed')
R.add('path-switch-failure',2,lambda x,c:x.radio_completed and x.path_required and x.path_attempted and not x.path_established and x.core_response_seen and x.core_reject and x.delivered_packets<x.expected_packets,
    valid=lambda x,c:x.expected_packets>0 and x.delivered_packets<=x.expected_packets and x.path_established<=x.path_attempted<=x.path_required and x.core_reject<=x.core_response_seen<=x.path_attempted and not(x.core_reject and x.path_established),
    core='core_response_seen core_reject',flow='expected_packets:n delivered_packets:n',paths='path_required path_attempted path_established',proc='radio_completed')
R.add('path-switch-failure',3,lambda x,c:x.demand_active and x.path_required and not x.path_established and x.transport_delay_ms<c.stage_delay_ms,
    demand='demand_active',paths='path_required path_established',transport='transport_delay_ms:ms')

R.hypothesis('forwarding-gap',dict(radio_completed=1,expected_packets=10,delivered_packets=10,lost_packets=0,reordered_packets=0,
    forwarding_applicable=1,forwarding_expected=10,forwarded_count=10,buffered_gap=0,demand_active=1,radio_stable=1,rlc_loss=0,late_reordering=0),
    dict(delivered_packets=6,lost_packets=4,reordered_packets=2,forwarded_count=6,buffered_gap=4,late_reordering=1))
R.add('forwarding-gap',1,lambda x,c:x.radio_completed and (x.lost_packets+x.reordered_packets)/x.expected_packets>=c.loss_fraction,
    valid=seq_valid,flow='expected_packets:n delivered_packets:n lost_packets:n',mob='radio_completed',pdcp='expected_packets:n delivered_packets:n lost_packets:n reordered_packets:n',
    metrics={'mean_packet_loss_share':('fraction',lambda x,c:x.lost_packets/x.expected_packets),'mean_reordering_share':('fraction',lambda x,c:x.reordered_packets/x.expected_packets)})
R.add('forwarding-gap',2,lambda x,c:x.forwarding_applicable and x.buffered_gap>0 and x.lost_packets>0,
    valid=lambda x,c:seq_valid(x,c) and 0<x.forwarding_expected<=x.expected_packets and x.forwarded_count+x.buffered_gap==x.forwarding_expected and x.buffered_gap<=x.lost_packets,
    flow='expected_packets:n delivered_packets:n lost_packets:n',paths='forwarding_applicable forwarding_expected:n forwarded_count:n buffered_gap:n',pdcp='expected_packets:n delivered_packets:n lost_packets:n reordered_packets:n')
R.add('forwarding-gap',3,lambda x,c:x.demand_active and x.forwarding_applicable and x.radio_stable and not x.rlc_loss and (x.lost_packets>0 or x.late_reordering),
    demand='demand_active',paths='forwarding_applicable',pdcp='lost_packets:n late_reordering',rf='radio_stable',rlc='rlc_loss')

R.hypothesis('interruption-radio',dict(radio_completed=1,last_packet_ms=100,first_packet_ms=150,radio_start_ms=110,radio_end_ms=140,
    demand_active=1,offered_packets=10,forwarding_ready=1,path_delay_ms=10,transport_delay_ms=10),dict(first_packet_ms=350,radio_end_ms=340))
gapvalid=lambda x,c:0<=x.last_packet_ms<x.first_packet_ms<=c.bin_seconds*1000 and x.offered_packets>0
R.add('interruption-radio',1,lambda x,c:x.radio_completed and x.first_packet_ms-x.last_packet_ms>=c.interruption_ms,
    valid=gapvalid,flow='last_packet_ms:ms first_packet_ms:ms',mob='radio_completed',service='offered_packets:n',
    metrics={'mean_user_plane_gap':('ms',lambda x,c:x.first_packet_ms-x.last_packet_ms)})
R.add('interruption-radio',2,lambda x,c:x.radio_completed and x.first_packet_ms-x.last_packet_ms>=c.interruption_ms and overlap(x.last_packet_ms,x.first_packet_ms,x.radio_start_ms,x.radio_end_ms)/(x.first_packet_ms-x.last_packet_ms)>=c.adverse_floor,
    valid=lambda x,c:gapvalid(x,c) and 0<=x.radio_start_ms<=x.radio_end_ms<=c.bin_seconds*1000,
    flow='last_packet_ms:ms first_packet_ms:ms offered_packets:n',mob='radio_completed',proc='radio_start_ms:ms radio_end_ms:ms',
    metrics={'mean_radio_gap_overlap_share':('fraction',lambda x,c:overlap(x.last_packet_ms,x.first_packet_ms,x.radio_start_ms,x.radio_end_ms)/(x.first_packet_ms-x.last_packet_ms))})
R.add('interruption-radio',3,lambda x,c:x.demand_active and x.forwarding_ready and x.path_delay_ms+x.transport_delay_ms<=c.adverse_floor*(x.first_packet_ms-x.last_packet_ms) and x.first_packet_ms-x.last_packet_ms>=c.interruption_ms,
    valid=gapvalid,demand='demand_active offered_packets:n',flow='last_packet_ms:ms first_packet_ms:ms',paths='forwarding_ready path_delay_ms:ms',transport='transport_delay_ms:ms')
FAMILY=R.family

"""RTP quality, receiver discard, codec context, RF and mobility continuity."""
from .voice_calculation import *
from .calculation_v075 import R as previous
R=Registry(76,previous)
R.hypothesis('rtp-loss-burst',dict(expected=10,received=10,lost=0,late_discard=0,unknown=0,largest_run=0,independent_run=0,stream_matched=1,duplicate=0,out_of_order=0,generation_changed=0,capture_complete=1),dict(received=4,lost=4,late_discard=2,largest_run=6,independent_run=6))
def rtp_valid(x,c):return x.expected>=c.min_events and x.expected==x.received+x.lost+x.late_discard+x.unknown and not x.unknown and x.largest_run<=x.lost+x.late_discard
def burst(x,c):return x.largest_run/x.expected>=c.deficit_increase
RTP='expected:n received:n lost:n late_discard:n unknown:n largest_run:n'
R.add('rtp-loss-burst',1,burst,valid=rtp_valid,media='expected:n received:n lost:n late_discard:n unknown:n',voicequal='largest_run:n')
R.add('rtp-loss-burst',2,burst,valid=lambda x,c:rtp_valid(x,c) and x.stream_matched and x.largest_run==x.independent_run,pkt='expected:n received:n lost:n late_discard:n unknown:n independent_run:n stream_matched',voicequal='largest_run:n')
R.add('rtp-loss-burst',3,binary_exclusions('duplicate','out_of_order','generation_changed'),valid=lambda x,c:x.capture_complete,measurement='capture_complete',media='generation_changed',pkt='duplicate out_of_order')

R.hypothesis('rtp-jitter-rise',dict(current_ms=5,reference_ms=5,receiver_verified=1,independent_ms=5,clock_rate_verified=1,stream_changed=0,dtx=0,metric_verified=1,capture_complete=1),dict(current_ms=50,independent_ms=50))
R.add('rtp-jitter-rise',1,latency_gap,valid=lambda x,c:complete_timing(x,c) and x.receiver_verified,media='receiver_verified',voicequal='current_ms:ms reference_ms:ms')
R.add('rtp-jitter-rise',2,latency_gap,valid=lambda x,c:complete_timing(x,c) and abs(x.current_ms-x.independent_ms)<=c.timing_tolerance_ms,pkt='independent_ms:ms',voicequal='current_ms:ms reference_ms:ms')
R.add('rtp-jitter-rise',3,lambda x,c:x.metric_verified and not(x.stream_changed or x.dtx),valid=lambda x,c:x.clock_rate_verified and x.capture_complete,measurement='capture_complete',media='stream_changed dtx',sync='clock_rate_verified',voicequal='metric_verified')

R.hypothesis('jitter-buffer-discard',dict(received=10,played=10,late_discard=0,invalid=0,unknown=0,arrival_ms=20,playout_ms=30,receiver_verified=1,network_missing=0,duplicate=0,silence=0,model_verified=1,capture_complete=1),dict(played=3,late_discard=7,arrival_ms=50))
def discard_valid(x,c):return x.received>=c.min_events and x.received==x.played+x.late_discard+x.invalid+x.unknown and not x.unknown
BUF='received:n played:n late_discard:n invalid:n unknown:n'
R.add('jitter-buffer-discard',1,lambda x,c:x.late_discard/x.received>=c.deficit_increase,valid=discard_valid,media='received:n',voicequal='played:n late_discard:n invalid:n unknown:n')
R.add('jitter-buffer-discard',2,lambda x,c:x.arrival_ms>x.playout_ms and x.late_discard/x.received>=c.deficit_increase,valid=lambda x,c:discard_valid(x,c) and x.receiver_verified,pkt='arrival_ms:ms playout_ms:ms received:n',voicequal='played:n late_discard:n invalid:n unknown:n receiver_verified')
R.add('jitter-buffer-discard',3,binary_exclusions('network_missing','duplicate','silence'),valid=lambda x,c:x.capture_complete and x.model_verified,measurement='capture_complete',pkt='network_missing duplicate',voicequal='silence model_verified')

R.hypothesis('codec-downgrade',dict(reference_mode=1,actual_mode=1,total=10,success=10,reference_total=10,reference_success=10,negotiation_verified=1,path_matched=1,rf_matched=1,intended=0,interworking=0,device_matched=1,model_matched=1,capture_complete=1),dict(actual_mode=2,success=3))
def codec_change(x,c):return x.actual_mode!=x.reference_mode
R.add('codec-downgrade',1,lambda x,c:codec_change(x,c) and ratio_gap(x,c)>=c.deficit_increase,valid=lambda x,c:matched_rates(x,c) and min(x.reference_mode,x.actual_mode)>0,media=COHORT,voicequal='reference_mode:n actual_mode:n')
R.add('codec-downgrade',2,codec_change,valid=lambda x,c:x.negotiation_verified and x.path_matched and x.rf_matched and min(x.reference_mode,x.actual_mode)>0,ims='negotiation_verified',paths='path_matched',rf='rf_matched',voicequal='reference_mode:n actual_mode:n')
R.add('codec-downgrade',3,lambda x,c:x.device_matched and x.model_matched and not(x.intended or x.interworking),valid=lambda x,c:x.capture_complete,cap='device_matched',mclink='interworking',measurement='capture_complete model_matched',voicequal='intended')

R.hypothesis('transcoding-impact',dict(total=10,success=10,reference_total=10,reference_success=10,conversion_verified=1,source_mode=1,target_mode=2,entry_ms=10,exit_ms=15,reference_ms=5,path_matched=1,radio_loss=0,cohort_matched=1,gateway_verified=1,signaling_delay=0,capture_complete=1),dict(success=3,exit_ms=60))
R.add('transcoding-impact',1,lambda x,c:ratio_gap(x,c)>=c.deficit_increase,valid=lambda x,c:matched_rates(x,c) and x.conversion_verified,media=COHORT,voicequal='conversion_verified')
R.add('transcoding-impact',2,lambda x,c:x.source_mode!=x.target_mode and x.exit_ms-x.entry_ms>x.reference_ms+c.timing_tolerance_ms,valid=lambda x,c:x.path_matched and x.conversion_verified and x.entry_ms<=x.exit_ms<=c.bin_seconds*1000 and min(x.source_mode,x.target_mode)>0,paths='path_matched',pkt='entry_ms:ms exit_ms:ms reference_ms:ms',voicequal='conversion_verified source_mode:n target_mode:n')
R.add('transcoding-impact',3,lambda x,c:x.cohort_matched and x.gateway_verified and not(x.radio_loss or x.signaling_delay),valid=lambda x,c:x.capture_complete,cap='cohort_matched',ims='signaling_delay gateway_verified',measurement='capture_complete',rf='radio_loss')

R.hypothesis('rtp-counter-artifact',dict(reported_lost=2,reported_total=10,actual_lost=2,actual_total=10,independent_lost=2,independent_total=10,definition_verified=1,scope_matched=1,real_loss_change=0,late_discard_change=0,stream_restart=0,capture_complete=1),dict(reported_lost=8))
def counter_valid(x,c):return min(x.reported_total,x.actual_total)>=c.min_events and x.reported_lost<=x.reported_total and x.actual_lost<=x.actual_total and x.definition_verified and x.scope_matched
def counter_gap(x,c):return abs(x.reported_lost/x.reported_total-x.actual_lost/x.actual_total)>=c.deficit_increase
R.add('rtp-counter-artifact',1,counter_gap,valid=counter_valid,measurement='definition_verified',media='actual_lost:n actual_total:n scope_matched',voicequal='reported_lost:n reported_total:n')
R.add('rtp-counter-artifact',2,counter_gap,valid=lambda x,c:counter_valid(x,c) and x.independent_lost==x.actual_lost and x.independent_total==x.actual_total,measurement='definition_verified scope_matched',pkt='actual_lost:n actual_total:n independent_lost:n independent_total:n',voicequal='reported_lost:n reported_total:n')
R.add('rtp-counter-artifact',3,binary_exclusions('real_loss_change','late_discard_change','stream_restart'),valid=lambda x,c:x.capture_complete,measurement='capture_complete',pkt='real_loss_change stream_restart',voicequal='late_discard_change')

R.hypothesis('voice-radio-rf',dict(total=10,success=10,reference_total=10,reference_success=10,radio_db=-80,reference_db=-80,eligible=10,retries=0,grants=10,rf_matched=1,device_matched=1,codec_matched=1,path_matched=1,nonradio_loss=0,capture_complete=1),dict(success=3,radio_db=-105,retries=7))
R.add('voice-radio-rf',1,lambda x,c:ratio_gap(x,c)>=c.deficit_increase and x.reference_db-x.radio_db>5,valid=lambda x,c:matched_rates(x,c) and x.rf_matched,media=COHORT,rf='radio_db:p reference_db:p rf_matched')
R.add('voice-radio-rf',2,lambda x,c:x.retries/x.eligible>=c.deficit_increase and x.reference_db-x.radio_db>5,valid=lambda x,c:x.eligible>=c.min_events and x.retries<=x.grants<=x.eligible and x.rf_matched,hproc='retries:n',rf='radio_db:p reference_db:p rf_matched',sched='eligible:n grants:n')
R.add('voice-radio-rf',3,lambda x,c:x.device_matched and x.codec_matched and x.path_matched and not x.nonradio_loss,valid=lambda x,c:x.capture_complete,cap='device_matched',paths='path_matched',pkt='nonradio_loss',voicequal='codec_matched capture_complete')

R.hypothesis('voice-rlf-drop',dict(rlf_verified=0,rlf_ms=0,interruption_ms=0,interrupted=0,recovery_confirmed=1,dialog_affected=0,radio_matched=1,normal_end=0,nonradio=0,unrelated=0,capture_complete=1),dict(rlf_verified=1,rlf_ms=10,interruption_ms=20,interrupted=1,recovery_confirmed=0,dialog_affected=1))
R.add('voice-rlf-drop',1,lambda x,c:x.rlf_verified and x.interrupted and x.rlf_ms<=x.interruption_ms,valid=lambda x,c:x.interruption_ms<=c.bin_seconds*1000 and x.radio_matched,media='interrupted interruption_ms:ms',rlm='rlf_verified rlf_ms:ms radio_matched')
R.add('voice-rlf-drop',2,lambda x,c:x.interrupted and x.dialog_affected and not x.recovery_confirmed,valid=lambda x,c:x.radio_matched,ims='dialog_affected',media='interrupted',rrc='recovery_confirmed radio_matched')
R.add('voice-rlf-drop',3,lambda x,c:not(x.normal_end or x.nonradio or x.unrelated or x.recovery_confirmed),valid=lambda x,c:x.capture_complete,ims='normal_end nonradio',mclink='unrelated',rlm='recovery_confirmed capture_complete')

R.hypothesis('voice-ho-interruption',dict(eligible=10,timely=10,late=0,lost=0,unknown=0,ho_verified=1,media_matched=1,last_ms=10,first_ms=20,reference_ms=10,path_matched=1,clock_verified=1,silence=0,renegotiation=0,nonradio=0,capture_complete=1),dict(timely=3,late=4,lost=3,first_ms=80))
R.add('voice-ho-interruption',1,lambda x,c:violation(x,c)>=c.deficit_increase,valid=lambda x,c:observed_packets(x,c) and x.ho_verified and x.media_matched,media='media_matched',mob='ho_verified',pkt=PACKET)
R.add('voice-ho-interruption',2,lambda x,c:x.first_ms-x.last_ms>x.reference_ms+c.timing_tolerance_ms,valid=lambda x,c:x.ho_verified and x.path_matched and x.last_ms<=x.first_ms<=c.bin_seconds*1000,mob='ho_verified',paths='path_matched',pkt='last_ms:ms first_ms:ms reference_ms:ms')
R.add('voice-ho-interruption',3,binary_exclusions('silence','renegotiation','nonradio'),valid=lambda x,c:x.capture_complete and x.clock_verified,measurement='capture_complete',sync='clock_verified',voicequal='silence renegotiation nonradio')

R.hypothesis('voice-path-switch-gap',dict(expected_after=10,delivered_after=10,ho_success=1,path_verified=1,flow_verified=1,hold=0,forwarding=0,recovery_pending=0,expected_media=1,capture_complete=1),dict(delivered_after=3))
def continuity_gap(x,c):return (x.expected_after-x.delivered_after)/x.expected_after>=c.deficit_increase
def continuity_valid(x,c):return x.expected_after>=c.min_events and x.delivered_after<=x.expected_after
R.add('voice-path-switch-gap',1,continuity_gap,valid=lambda x,c:continuity_valid(x,c) and x.ho_success,media='expected_after:n delivered_after:n',mob='ho_success')
R.add('voice-path-switch-gap',2,continuity_gap,valid=lambda x,c:continuity_valid(x,c) and x.ho_success and x.path_verified and x.flow_verified,flow='expected_after:n delivered_after:n flow_verified',mob='ho_success',paths='path_verified')
R.add('voice-path-switch-gap',3,lambda x,c:x.expected_media and not(x.hold or x.forwarding or x.recovery_pending),valid=lambda x,c:x.capture_complete,ims='hold',media='expected_media capture_complete',pdcp='forwarding',rlc='recovery_pending')
FAMILY=R.family

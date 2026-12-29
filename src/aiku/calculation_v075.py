"""Voice QoS mapping, resource pressure, release, policy and media direction."""
from .voice_calculation import *
from .calculation_v074 import R as previous
R=Registry(75,previous)
R.hypothesis('voice-qos-mapping',dict(expected_flow=1,actual_flow=1,mapping_verified=1,filter_verified=1,media_verified=1,label_only=0,policy_variant=0,capture_complete=1),dict(actual_flow=2))
def flow_mismatch(x,c):return x.expected_flow!=x.actual_flow
R.add('voice-qos-mapping',1,flow_mismatch,valid=lambda x,c:x.mapping_verified and x.media_verified and min(x.expected_flow,x.actual_flow)>0,media='media_verified',paths='actual_flow:n mapping_verified',qclass='expected_flow:n')
R.add('voice-qos-mapping',2,flow_mismatch,valid=lambda x,c:x.mapping_verified and x.filter_verified and min(x.expected_flow,x.actual_flow)>0,paths='actual_flow:n mapping_verified',qclass='expected_flow:n filter_verified')
R.add('voice-qos-mapping',3,binary_exclusions('label_only','policy_variant'),valid=lambda x,c:x.capture_complete and x.media_verified,ims='media_verified',measurement='capture_complete',qclass='label_only policy_variant')

R.hypothesis('voice-admission-limit',dict(attempted=10,succeeded=10,rejected=0,timed_out=0,unresolved=0,profile_verified=1,request_verified=1,cause_verified=1,resource_verified=1,eligible=1,unrelated=0,capture_complete=1),dict(succeeded=3,rejected=7))
R.add('voice-admission-limit',1,rejected,valid=lambda x,c:eligible_ledger(x,c) and x.profile_verified and x.request_verified,admission=LEDGER,ims='request_verified',qclass='profile_verified')
R.add('voice-admission-limit',2,rejected,valid=lambda x,c:eligible_ledger(x,c) and x.cause_verified and x.resource_verified and x.profile_verified,admission=LEDGER+' cause_verified',proc='resource_verified',qclass='profile_verified')
R.add('voice-admission-limit',3,lambda x,c:x.eligible and x.request_verified and not x.unrelated,valid=lambda x,c:x.capture_complete,core='eligible',ims='request_verified unrelated',measurement='capture_complete')

R.hypothesis('voice-scheduler-delay',dict(current_ms=10,reference_ms=10,active=1,start_queue=5,arrivals=20,departed=20,discarded=0,end_queue=5,opportunities=20,grants=20,rf_matched=1,control_matched=1,silence=0,drx_skip=0,path_matched=1,nonradio=0,priority_verified=1,capture_complete=1),dict(current_ms=50,departed=5,end_queue=20,grants=5))
R.add('voice-scheduler-delay',1,lambda x,c:latency_gap(x,c) and x.end_queue>x.start_queue,valid=lambda x,c:complete_timing(x,c) and x.active and queue_ledger(x,c),media='active',queue=QUEUE+' current_ms:ms reference_ms:ms',sched='active')
R.add('voice-scheduler-delay',2,lambda x,c:x.end_queue>x.start_queue and (x.opportunities-x.grants)/x.opportunities>=c.deficit_increase,valid=lambda x,c:queue_ledger(x,c) and x.opportunities>=c.min_events and x.grants<=x.opportunities and x.rf_matched and x.control_matched,ctrl='control_matched',queue=QUEUE,rf='rf_matched',sched='opportunities:n grants:n')
R.add('voice-scheduler-delay',3,lambda x,c:x.path_matched and x.priority_verified and not(x.silence or x.drx_skip or x.nonradio),valid=lambda x,c:x.capture_complete,drx='drx_skip',measurement='capture_complete',paths='path_matched nonradio',voicequal='silence priority_verified')

R.hypothesis('voice-repeat-delay',dict(retry_count=0,first_ms=10,delivery_ms=20,reference_ms=10,media_matched=1,recovery_ms=15,rlc_mode_verified=1,identity_matched=1,shared_tb=0,nonradio=0,duplicate=0,capture_complete=1),dict(retry_count=3,delivery_ms=80,recovery_ms=70))
def repeat_gap(x,c):return x.retry_count>0 and x.delivery_ms-x.first_ms>x.reference_ms+c.timing_tolerance_ms
def repeat_valid(x,c):return 0<=x.first_ms<=x.delivery_ms<=c.bin_seconds*1000
R.add('voice-repeat-delay',1,repeat_gap,valid=lambda x,c:repeat_valid(x,c) and x.media_matched,hproc='retry_count:n first_ms:ms',media='media_matched',pkt='delivery_ms:ms reference_ms:ms')
R.add('voice-repeat-delay',2,repeat_gap,valid=lambda x,c:repeat_valid(x,c) and x.identity_matched and x.first_ms<=x.recovery_ms<=x.delivery_ms and x.rlc_mode_verified,hproc='retry_count:n first_ms:ms recovery_ms:ms',pkt='delivery_ms:ms reference_ms:ms identity_matched',rlc='rlc_mode_verified')
R.add('voice-repeat-delay',3,binary_exclusions('shared_tb','nonradio','duplicate'),valid=lambda x,c:x.capture_complete and x.rlc_mode_verified,hproc='shared_tb',measurement='capture_complete duplicate',queue='nonradio',rlc='rlc_mode_verified')

R.hypothesis('volte-bearer-release',dict(established=1,intended_end_ms=100,release_ms=100,delivered_after=10,expected_after=10,media_matched=1,stage_verified=1,radio_verified=1,normal_end=0,modification=0,transfer=0,capture_complete=1),dict(release_ms=50,delivered_after=3))
R.add('volte-bearer-release',1,lambda x,c:x.release_ms<x.intended_end_ms,valid=lambda x,c:x.established and x.media_matched and 0<x.release_ms<=c.bin_seconds*1000 and x.intended_end_ms<=c.bin_seconds*1000,core='release_ms:ms',media='intended_end_ms:ms media_matched',qclass='established')
R.add('volte-bearer-release',2,lambda x,c:(x.expected_after-x.delivered_after)/x.expected_after>=c.deficit_increase,valid=lambda x,c:x.expected_after>=c.min_events and x.delivered_after<=x.expected_after and x.stage_verified and x.radio_verified,core='release_ms:ms',media='expected_after:n delivered_after:n',proc='stage_verified',rrc='radio_verified')
R.add('volte-bearer-release',3,binary_exclusions('normal_end','modification','transfer'),valid=lambda x,c:x.capture_complete,ims='normal_end modification',measurement='capture_complete',mob='transfer')

R.hypothesis('vonr-flow-release',dict(established=1,expected_after=10,delivered_after=10,path_verified=1,media_matched=1,stage_verified=1,radio_verified=1,normal_end=0,reconfig=0,transfer=0,capture_complete=1),dict(delivered_after=3))
def continuity_gap(x,c):return (x.expected_after-x.delivered_after)/x.expected_after>=c.deficit_increase
def continuity_valid(x,c):return x.expected_after>=c.min_events and x.delivered_after<=x.expected_after
R.add('vonr-flow-release',1,continuity_gap,valid=lambda x,c:continuity_valid(x,c) and x.established and x.path_verified and x.media_matched,media='expected_after:n delivered_after:n media_matched',paths='path_verified',qclass='established')
R.add('vonr-flow-release',2,continuity_gap,valid=lambda x,c:continuity_valid(x,c) and x.stage_verified and x.radio_verified and x.established,core='established',media='expected_after:n delivered_after:n',proc='stage_verified',rrc='radio_verified')
R.add('vonr-flow-release',3,binary_exclusions('normal_end','reconfig','transfer'),valid=lambda x,c:x.capture_complete,core='normal_end reconfig',measurement='capture_complete',mob='transfer')

R.hypothesis('voice-policy-profile',dict(expected_profile=1,actual_profile=1,profile_verified=1,media_matched=1,path_verified=1,policy_verified=1,roaming_variant=0,label_only=0,release_scope=1,capture_complete=1),dict(actual_profile=2))
def profile_mismatch(x,c):return x.expected_profile!=x.actual_profile
R.add('voice-policy-profile',1,profile_mismatch,valid=lambda x,c:x.profile_verified and x.media_matched and min(x.expected_profile,x.actual_profile)>0,media='media_matched',qclass='expected_profile:n actual_profile:n profile_verified')
R.add('voice-policy-profile',2,profile_mismatch,valid=lambda x,c:x.policy_verified and x.path_verified and x.media_matched and min(x.expected_profile,x.actual_profile)>0,core='policy_verified',media='media_matched',paths='path_verified',qclass='expected_profile:n actual_profile:n')
R.add('voice-policy-profile',3,lambda x,c:x.release_scope and not(x.roaming_variant or x.label_only),valid=lambda x,c:x.capture_complete,measurement='capture_complete release_scope',qclass='roaming_variant label_only')

R.hypothesis('media-no-flow',dict(expected=10,generated=10,received=10,unknown=0,active=1,boundary_verified=1,hold=0,mute=0,dtx=0,early_media=0,capture_complete=1),dict(generated=0,received=0))
def media_valid(x,c):return x.expected>=c.min_events and x.received<=x.generated<=x.expected and not x.unknown and x.active
def no_flow(x,c):return x.received==0
MEDIA='expected:n generated:n received:n unknown:n active'
R.add('media-no-flow',1,no_flow,valid=media_valid,flow='generated:n received:n',media='expected:n unknown:n active')
R.add('media-no-flow',2,no_flow,valid=lambda x,c:media_valid(x,c) and x.boundary_verified,flow='generated:n received:n',media='expected:n unknown:n active',paths='boundary_verified')
R.add('media-no-flow',3,binary_exclusions('hold','mute','dtx','early_media'),valid=lambda x,c:x.capture_complete,ims='hold early_media',measurement='capture_complete',voicequal='mute dtx')

R.hypothesis('media-one-way',dict(expected_forward=10,expected_reverse=10,received_forward=10,received_reverse=10,unknown=0,active_both=1,streams_matched=1),dict(received_reverse=0))
R.add('media-one-way',1,lambda x,c:(x.received_forward==0 and x.received_reverse>0) or (x.received_reverse==0 and x.received_forward>0),valid=lambda x,c:min(x.expected_forward,x.expected_reverse)>=c.min_events and x.received_forward<=x.expected_forward and x.received_reverse<=x.expected_reverse and not x.unknown and x.active_both and x.streams_matched,flow='received_forward:n received_reverse:n',media='expected_forward:n expected_reverse:n unknown:n active_both streams_matched')

R.hypothesis('media-direction-mismatch',dict(expected_send=1,expected_receive=1,actual_send=1,actual_receive=1,negotiation_verified=1,dialog_matched=1,stale_sdp=0,forked=0,dtx=0,path_loss=0,capture_complete=1),dict(actual_receive=0))
DIR='expected_send expected_receive actual_send actual_receive'
def dir_mismatch(x,c):return x.expected_send!=x.actual_send or x.expected_receive!=x.actual_receive
R.add('media-direction-mismatch',1,dir_mismatch,valid=lambda x,c:x.negotiation_verified,ims='expected_send expected_receive negotiation_verified',media='actual_send actual_receive')
R.add('media-direction-mismatch',2,dir_mismatch,valid=lambda x,c:x.negotiation_verified and x.dialog_matched,ims='expected_send expected_receive negotiation_verified dialog_matched',media='actual_send actual_receive')
R.add('media-direction-mismatch',3,binary_exclusions('stale_sdp','forked','dtx','path_loss'),valid=lambda x,c:x.capture_complete,ims='stale_sdp forked',paths='path_loss',voicequal='dtx capture_complete')
FAMILY=R.family

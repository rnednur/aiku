"""SIP call establishment, dialog progress, negotiation and access-specific resource setup."""
from .voice_calculation import *
from .calculation_v073 import R as previous
R=Registry(74,previous)
R.hypothesis('invite-final-reject',dict(attempted=10,succeeded=10,rejected=0,timed_out=0,unresolved=0,final_verified=1,reason_verified=1,branch_matched=1,busy=0,declined=0,cancelled=0,fork_success=0,capture_complete=1),dict(succeeded=3,rejected=7))
R.add('invite-final-reject',1,rejected,valid=lambda x,c:eligible_ledger(x,c) and x.final_verified and not x.fork_success,ims=LEDGER+' final_verified fork_success')
R.add('invite-final-reject',2,rejected,valid=lambda x,c:eligible_ledger(x,c) and x.final_verified and x.reason_verified and x.branch_matched,ims=LEDGER+' final_verified reason_verified branch_matched')
R.add('invite-final-reject',3,binary_exclusions('busy','declined','cancelled','fork_success'),valid=lambda x,c:x.capture_complete,ims='busy declined cancelled fork_success',measurement='capture_complete')

R.hypothesis('invite-transaction-timeout',dict(attempted=10,succeeded=10,rejected=0,timed_out=0,unresolved=0,timeout_verified=1,boundary_matched=1,explicit_reject=0,cancelled=0,fork_success=0,capture_complete=1),dict(succeeded=3,timed_out=7))
R.add('invite-transaction-timeout',1,timed_out,valid=lambda x,c:eligible_ledger(x,c) and x.timeout_verified,ims=LEDGER+' timeout_verified')
R.add('invite-transaction-timeout',2,timed_out,valid=lambda x,c:eligible_ledger(x,c) and x.timeout_verified and x.boundary_matched,ims=LEDGER+' timeout_verified',proc='boundary_matched')
R.add('invite-transaction-timeout',3,binary_exclusions('explicit_reject','cancelled','fork_success'),valid=lambda x,c:x.capture_complete,ims='explicit_reject cancelled fork_success',measurement='capture_complete')

R.hypothesis('terminating-reachability',dict(attempted=10,succeeded=10,rejected=0,timed_out=0,unresolved=0,incoming_verified=1,registered=1,paged=10,restored=10,busy=0,no_answer=0,diverted=0,alternate_contact=0,capture_complete=1),dict(succeeded=3,timed_out=7,restored=3))
R.add('terminating-reachability',1,failed,valid=lambda x,c:eligible_ledger(x,c) and x.incoming_verified,ims=LEDGER+' incoming_verified',media='incoming_verified')
R.add('terminating-reachability',2,lambda x,c:(x.paged-x.restored)/x.paged>=c.deficit_increase,valid=lambda x,c:x.registered and x.paged>=c.min_events and x.restored<=x.paged,access='restored:n',ims='registered',paging='paged:n')
R.add('terminating-reachability',3,binary_exclusions('busy','no_answer','diverted','alternate_contact'),valid=lambda x,c:x.capture_complete,ims='busy no_answer diverted alternate_contact',measurement='capture_complete')

R.hypothesis('provisional-progress-delay',dict(current_ms=20,reference_ms=20,progress_verified=1,origin_ms=10,access_ms=15,route_ms=20,progress_ms=30,clock_verified=1,early_media_variant=0,expected_policy=0,no_answer_dwell=0,capture_complete=1),dict(current_ms=100,access_ms=80,route_ms=100,progress_ms=110))
R.add('provisional-progress-delay',1,latency_gap,valid=lambda x,c:complete_timing(x,c) and x.progress_verified,ims='progress_verified',pkt='current_ms:ms reference_ms:ms')
R.add('provisional-progress-delay',2,lambda x,c:x.progress_ms-x.origin_ms>x.reference_ms+c.timing_tolerance_ms,valid=lambda x,c:x.clock_verified and x.origin_ms<=x.access_ms<=x.route_ms<=x.progress_ms<=c.bin_seconds*1000,core='access_ms:ms',ims='origin_ms:ms progress_ms:ms reference_ms:ms',route='route_ms:ms',sync='clock_verified')
R.add('provisional-progress-delay',3,binary_exclusions('early_media_variant','expected_policy','no_answer_dwell'),valid=lambda x,c:x.capture_complete and x.clock_verified,ims='early_media_variant expected_policy no_answer_dwell',measurement='capture_complete',sync='clock_verified')

R.hypothesis('precondition-stall',dict(required=1,attempted=10,succeeded=10,rejected=0,timed_out=0,unresolved=0,resource_requested=10,resource_ready=10,profile_verified=1,valid_progress=0,endpoint_pending=0,capture_complete=1),dict(succeeded=3,timed_out=7,resource_ready=3))
R.add('precondition-stall',1,timed_out,valid=lambda x,c:eligible_ledger(x,c) and x.required,ims=LEDGER+' required')
R.add('precondition-stall',2,lambda x,c:(x.resource_requested-x.resource_ready)/x.resource_requested>=c.deficit_increase,valid=lambda x,c:x.required and x.resource_requested>=c.min_events and x.resource_ready<=x.resource_requested and x.profile_verified,admission='resource_requested:n',core='resource_ready:n',ims='required',qclass='profile_verified')
R.add('precondition-stall',3,lambda x,c:x.required and not(x.valid_progress or x.endpoint_pending),valid=lambda x,c:x.capture_complete,ims='required valid_progress endpoint_pending',measurement='capture_complete')

R.hypothesis('dialog-ack-gap',dict(answered=10,ack_received=10,missing=0,unknown=0,dialog_matched=1,success_response=1,duplicate=0,forked=0,non2xx=0,capture_complete=1),dict(ack_received=3,missing=7))
def ack_valid(x,c):return x.answered>=c.min_events and x.answered==x.ack_received+x.missing+x.unknown and not x.unknown and x.success_response
def ack_gap(x,c):return x.missing/x.answered>=c.deficit_increase
ACK='answered:n ack_received:n missing:n unknown:n success_response'
R.add('dialog-ack-gap',1,ack_gap,valid=ack_valid,ims=ACK)
R.add('dialog-ack-gap',2,ack_gap,valid=lambda x,c:ack_valid(x,c) and x.dialog_matched,ims=ACK,proc='dialog_matched')
R.add('dialog-ack-gap',3,binary_exclusions('duplicate','forked','non2xx'),valid=lambda x,c:x.capture_complete,ims='duplicate forked non2xx',measurement='capture_complete')

R.hypothesis('caller-cancel',dict(attempted=10,answered=10,cancelled=0,other=0,unknown=0,dialog_matched=1,preceding_impairment=0,race_2xx=0,intent_verified=1,capture_complete=1),dict(answered=3,cancelled=7))
def cancel_valid(x,c):return x.attempted>=c.min_events and x.attempted==x.answered+x.cancelled+x.other+x.unknown and not x.unknown
def cancel_share(x,c):return x.cancelled/x.attempted>=c.deficit_increase
CAN='attempted:n answered:n cancelled:n other:n unknown:n'
R.add('caller-cancel',1,cancel_share,valid=cancel_valid,ims=CAN)
R.add('caller-cancel',2,cancel_share,valid=lambda x,c:cancel_valid(x,c) and x.dialog_matched,ims=CAN+' dialog_matched')
R.add('caller-cancel',3,lambda x,c:not(x.preceding_impairment or x.race_2xx) and x.intent_verified,valid=lambda x,c:x.capture_complete,ims='race_2xx intent_verified',measurement='capture_complete',service='preceding_impairment')

R.hypothesis('codec-negotiation-gap',dict(offered=10,accepted=10,incompatible=0,unknown=0,offer_matched=1,accepted_verified=1,intended_hold=0,transcode_supported=0,transport_failure=0,definition_verified=1),dict(accepted=3,incompatible=7))
def codec_valid(x,c):return x.offered>=c.min_events and x.offered==x.accepted+x.incompatible+x.unknown and not x.unknown
def codec_gap(x,c):return x.incompatible/x.offered>=c.deficit_increase
R.add('codec-negotiation-gap',1,codec_gap,valid=lambda x,c:codec_valid(x,c) and x.offer_matched,ims='offered:n offer_matched',voicequal='accepted:n incompatible:n unknown:n')
R.add('codec-negotiation-gap',2,codec_gap,valid=lambda x,c:codec_valid(x,c) and x.offer_matched and x.accepted_verified,ims='offered:n offer_matched',voicequal='accepted:n incompatible:n unknown:n accepted_verified')
R.add('codec-negotiation-gap',3,binary_exclusions('intended_hold','transcode_supported','transport_failure'),valid=lambda x,c:x.definition_verified,ims='intended_hold',transport='transport_failure',voicequal='transcode_supported definition_verified')

R.hypothesis('volte-bearer-setup-gap',dict(attempted=10,succeeded=10,rejected=0,timed_out=0,unresolved=0,voice_profile=1,requested=1,stage_matched=1,radio_verified=1,existing_bearer=0,cancelled=0,capture_complete=1),dict(succeeded=3,rejected=7))
R.add('volte-bearer-setup-gap',1,failed,valid=lambda x,c:eligible_ledger(x,c) and x.voice_profile and x.requested,core=LEDGER,ims='requested',qclass='voice_profile')
R.add('volte-bearer-setup-gap',2,failed,valid=lambda x,c:eligible_ledger(x,c) and x.stage_matched and x.radio_verified,core=LEDGER,proc='stage_matched',rrc='radio_verified')
R.add('volte-bearer-setup-gap',3,lambda x,c:x.requested and not(x.existing_bearer or x.cancelled),valid=lambda x,c:x.capture_complete,core='existing_bearer',ims='requested cancelled',measurement='capture_complete')

R.hypothesis('vonr-flow-setup-gap',dict(attempted=10,succeeded=10,rejected=0,timed_out=0,unresolved=0,voice_profile=1,requested=1,stage_matched=1,radio_verified=1,existing_flow=0,eps_fallback=0,unrelated=0,capture_complete=1),dict(succeeded=3,rejected=7))
R.add('vonr-flow-setup-gap',1,failed,valid=lambda x,c:eligible_ledger(x,c) and x.voice_profile and x.requested,core=LEDGER,ims='requested',qclass='voice_profile')
R.add('vonr-flow-setup-gap',2,failed,valid=lambda x,c:eligible_ledger(x,c) and x.stage_matched and x.radio_verified and x.voice_profile,core=LEDGER,proc='stage_matched',qclass='voice_profile',rrc='radio_verified')
R.add('vonr-flow-setup-gap',3,binary_exclusions('existing_flow','eps_fallback','unrelated'),valid=lambda x,c:x.capture_complete,core='existing_flow unrelated',mclink='eps_fallback',measurement='capture_complete')
FAMILY=R.family

"""Voice fallback, continuity, midcall signaling, media boundaries and measurement mix."""
from .voice_calculation import *
from .calculation_v076 import R as previous
T['score']=('score','bounded_numeric_vector')
R=Registry(77,previous)

R.hypothesis('eps-fallback-required',dict(fallback_initiated=0,initial_nr=1,transition_verified=1,actual_lte_voice=0,call_completed=1,profile_verified=1,procedure_matched=1,ongoing_transfer=0,nsa_lte_origin=0,display_only=0,unrelated=0,capture_complete=1),dict(fallback_initiated=1,actual_lte_voice=1))
R.add('eps-fallback-required',1,lambda x,c:x.fallback_initiated and x.actual_lte_voice,valid=lambda x,c:x.initial_nr and x.transition_verified,ims='fallback_initiated actual_lte_voice',mclink='initial_nr',mob='transition_verified')
R.add('eps-fallback-required',2,lambda x,c:x.fallback_initiated and x.actual_lte_voice and x.call_completed,valid=lambda x,c:x.transition_verified and x.procedure_matched and x.profile_verified,core='transition_verified',ims='fallback_initiated call_completed actual_lte_voice',proc='procedure_matched',qclass='profile_verified')
R.add('eps-fallback-required',3,binary_exclusions('ongoing_transfer','nsa_lte_origin','display_only','unrelated'),valid=lambda x,c:x.capture_complete,mclink='nsa_lte_origin display_only',measurement='capture_complete',mob='ongoing_transfer unrelated')

R.hypothesis('eps-fallback-failure',dict(attempted=10,succeeded=10,rejected=0,timed_out=0,unresolved=0,initial_nr=1,fallback_verified=1,transition_matched=1,radio_verified=1,cancelled=0,late_success=0,direct_vonr=0,capture_complete=1),dict(succeeded=3,timed_out=7))
R.add('eps-fallback-failure',1,failed,valid=lambda x,c:eligible_ledger(x,c) and x.initial_nr and x.fallback_verified,ims='succeeded:n rejected:n timed_out:n unresolved:n',mclink='initial_nr',mob='attempted:n fallback_verified')
R.add('eps-fallback-failure',2,failed,valid=lambda x,c:eligible_ledger(x,c) and x.transition_matched and x.radio_verified,core='attempted:n',ims='succeeded:n rejected:n timed_out:n unresolved:n',mob='transition_matched',rrc='radio_verified')
R.add('eps-fallback-failure',3,binary_exclusions('cancelled','late_success','direct_vonr'),valid=lambda x,c:x.capture_complete,ims='cancelled direct_vonr',measurement='capture_complete',mob='late_success')

R.hypothesis('srvcc-continuity-gap',dict(attempted=10,succeeded=10,rejected=0,timed_out=0,unresolved=0,transfer_verified=1,media_matched=1,procedure_matched=1,deployment_supported=1,ordinary_ho=0,eps_fallback=0,normal_end=0),dict(succeeded=3,rejected=7))
R.add('srvcc-continuity-gap',1,failed,valid=lambda x,c:eligible_ledger(x,c) and x.transfer_verified and x.media_matched,ims='succeeded:n rejected:n timed_out:n unresolved:n',media='media_matched',mob='attempted:n transfer_verified')
R.add('srvcc-continuity-gap',2,failed,valid=lambda x,c:eligible_ledger(x,c) and x.transfer_verified and x.media_matched and x.procedure_matched,ims='succeeded:n rejected:n timed_out:n unresolved:n',media='media_matched',mob='attempted:n transfer_verified',proc='procedure_matched')
R.add('srvcc-continuity-gap',3,lambda x,c:x.deployment_supported and not(x.ordinary_ho or x.eps_fallback or x.normal_end),conf='deployment_supported',ims='normal_end',mclink='eps_fallback',mob='ordinary_ho')

R.hypothesis('sip-midcall-modification',dict(modification_verified=1,expected_state=1,actual_state=1,eligible=10,timely=10,late=0,lost=0,unknown=0,resource_verified=1,offer_matched=1,intended_hold=0,codec_change=0,unrelated_ho=0,capture_complete=1),dict(actual_state=2,timely=3,late=4,lost=3))
def mod_gap(x,c):return x.expected_state!=x.actual_state and violation(x,c)>=c.deficit_increase
R.add('sip-midcall-modification',1,mod_gap,valid=lambda x,c:observed_packets(x,c) and x.modification_verified,ims='modification_verified expected_state:n',media=PACKET+' actual_state:n')
R.add('sip-midcall-modification',2,mod_gap,valid=lambda x,c:observed_packets(x,c) and x.offer_matched and x.resource_verified,ims='expected_state:n offer_matched',media=PACKET+' actual_state:n',qclass='resource_verified')
R.add('sip-midcall-modification',3,binary_exclusions('intended_hold','codec_change','unrelated_ho'),valid=lambda x,c:x.capture_complete,ims='intended_hold codec_change',measurement='capture_complete',mob='unrelated_ho')

R.hypothesis('dialog-abnormal-end',dict(intended_end_ms=100,actual_end_ms=100,dialog_verified=1,eligible=10,failed=0,reference_eligible=10,reference_failed=0,bearer_matched=1,rf_matched=1,normal_hangup=0,expected_end=0,duplicate=0,capture_complete=1),dict(actual_end_ms=50,failed=7))
R.add('dialog-abnormal-end',1,lambda x,c:x.actual_end_ms<x.intended_end_ms,valid=lambda x,c:x.dialog_verified and 0<x.actual_end_ms<=c.bin_seconds*1000 and 0<x.intended_end_ms<=c.bin_seconds*1000,ims='actual_end_ms:ms dialog_verified',media='intended_end_ms:ms')
R.add('dialog-abnormal-end',2,lambda x,c:increased(x,c),valid=lambda x,c:ledger(x,c) and x.dialog_verified and x.bearer_matched and x.rf_matched,ims='dialog_verified',qclass='bearer_matched',rf='rf_matched',service=RATE)
R.add('dialog-abnormal-end',3,binary_exclusions('normal_hangup','expected_end','duplicate'),valid=lambda x,c:x.capture_complete,ims='normal_hangup expected_end',measurement='capture_complete',media='duplicate')

R.hypothesis('media-path-loss',dict(ingress=10,egress=10,lost=0,unknown=0,stream_matched=1,path_verified=1,clock_verified=1,independent_egress=10,radio_loss=0,receiver_discard=0,duplicate=0,transcode_change=0,capture_complete=1),dict(egress=3,lost=7,independent_egress=3))
def path_valid(x,c):return x.ingress>=c.min_events and x.ingress==x.egress+x.lost+x.unknown and not x.unknown
def path_loss(x,c):return x.lost/x.ingress>=c.deficit_increase
PATH='ingress:n egress:n lost:n unknown:n'
R.add('media-path-loss',1,path_loss,valid=lambda x,c:path_valid(x,c) and x.stream_matched and x.path_verified,flow='ingress:n egress:n',media='lost:n unknown:n stream_matched',paths='path_verified')
R.add('media-path-loss',2,path_loss,valid=lambda x,c:path_valid(x,c) and x.stream_matched and x.clock_verified and x.independent_egress==x.egress,media='lost:n unknown:n stream_matched',pkt='ingress:n egress:n independent_egress:n',sync='clock_verified')
R.add('media-path-loss',3,binary_exclusions('radio_loss','receiver_discard','duplicate','transcode_change'),valid=lambda x,c:x.capture_complete,measurement='capture_complete',pkt='duplicate',rf='radio_loss',voicequal='receiver_discard transcode_change')

R.hypothesis('voice-path-delay',dict(current_ms=20,reference_ms=20,active=1,send_ms=10,receive_ms=30,processing_ms=5,receiver_verified=1,boundary_matched=1,one_way_verified=1,clock_error_ms=1,codec_matched=1),dict(current_ms=100,receive_ms=110,processing_ms=30))
R.add('voice-path-delay',1,latency_gap,valid=lambda x,c:complete_timing(x,c) and x.active,media='active',pkt='current_ms:ms reference_ms:ms')
R.add('voice-path-delay',2,lambda x,c:x.receive_ms-x.send_ms>x.reference_ms+c.timing_tolerance_ms,valid=lambda x,c:x.boundary_matched and x.receiver_verified and x.send_ms<=x.receive_ms<=c.bin_seconds*1000 and x.processing_ms<=x.receive_ms-x.send_ms,media='boundary_matched',pkt='send_ms:ms receive_ms:ms reference_ms:ms',voicequal='processing_ms:ms receiver_verified')
R.add('voice-path-delay',3,lambda x,c:x.codec_matched and x.one_way_verified,valid=lambda x,c:x.clock_error_ms<=c.timing_tolerance_ms,pkt='one_way_verified',sync='clock_error_ms:ms',voicequal='codec_matched')

R.hypothesis('mos-model-bias',dict(reported_score=4,reference_score=4,reconstructed_score=4,model_changed=0,input_coverage_matched=1,independent_verified=1,real_impairment=0,model_scope_verified=1,aggregate_artifact=0,capture_complete=1),dict(reported_score=2,model_changed=1))
def score_gap(x,c):return abs(x.reported_score-x.reconstructed_score)>=c.deficit_increase
def score_valid(x,c):return 1<=x.reported_score<=5 and 1<=x.reconstructed_score<=5
R.add('mos-model-bias',1,lambda x,c:x.model_changed and score_gap(x,c),valid=lambda x,c:score_valid(x,c) and x.input_coverage_matched,measurement='model_changed input_coverage_matched',voicequal='reported_score:score reconstructed_score:score')
R.add('mos-model-bias',2,score_gap,valid=lambda x,c:score_valid(x,c) and x.independent_verified,model='reconstructed_score:score independent_verified',voicequal='reported_score:score')
R.add('mos-model-bias',3,lambda x,c:x.model_scope_verified and not(x.real_impairment or x.aggregate_artifact),valid=lambda x,c:x.capture_complete,measurement='capture_complete aggregate_artifact',media='real_impairment',voicequal='model_scope_verified')

R.hypothesis('voice-quality-denominator',dict(reported_num=2,reported_den=10,actual_num=2,actual_den=10,independent_num=2,independent_den=10,definition_verified=1,scope_matched=1,unknown_count=0,known_failures=2,unknown_as_good=0,capture_complete=1),dict(reported_den=4))
def den_valid(x,c):return x.actual_den>=c.min_events and x.reported_den>0 and x.reported_num<=x.reported_den and x.actual_num<=x.actual_den and x.definition_verified and x.scope_matched
def den_gap(x,c):return abs(x.reported_num/x.reported_den-x.actual_num/x.actual_den)>=c.deficit_increase
R.add('voice-quality-denominator',1,den_gap,valid=den_valid,measurement='reported_num:n reported_den:n definition_verified',media='actual_num:n actual_den:n scope_matched')
R.add('voice-quality-denominator',2,den_gap,valid=lambda x,c:den_valid(x,c) and x.independent_num==x.actual_num and x.independent_den==x.actual_den,measurement='reported_num:n reported_den:n definition_verified independent_num:n independent_den:n',media='actual_num:n actual_den:n scope_matched')
R.add('voice-quality-denominator',3,lambda x,c:not x.unknown_as_good and x.known_failures<=x.actual_den,valid=lambda x,c:x.capture_complete and not x.unknown_count,measurement='capture_complete unknown_as_good',media='known_failures:n actual_den:n unknown_count:n')

R.hypothesis('setup-delay-mix',dict(first_total=100,first_sum=1000,second_total=100,second_sum=9000,ref_first_total=100,ref_first_sum=1000,ref_second_total=100,ref_second_sum=9000,common_support=1,definitions_matched=1,stage_verified=1,clock_verified=1,censored=0,human_dwell=0,capture_complete=1),dict(first_total=20,first_sum=200,second_total=180,second_sum=16200))
DELAY_COUNTS='first_total:n second_total:n ref_first_total:n ref_second_total:n'
DELAY_SUMS='first_sum:ms second_sum:ms ref_first_sum:ms ref_second_sum:ms'
def delay_mix_valid(x,c):
    pairs=((x.first_total,x.first_sum),(x.second_total,x.second_sum),(x.ref_first_total,x.ref_first_sum),(x.ref_second_total,x.ref_second_sum))
    return all(n>=c.min_events and delay/n<=c.bin_seconds*1000 for n,delay in pairs)
def raw_delay_delta(x,c):return (x.first_sum+x.second_sum)/(x.first_total+x.second_total)-(x.ref_first_sum+x.ref_second_sum)/(x.ref_first_total+x.ref_second_total)
def standard_delay_delta(x,c):
    total=x.ref_first_total+x.ref_second_total
    return (x.first_sum/x.first_total-x.ref_first_sum/x.ref_first_total)*x.ref_first_total/total+(x.second_sum/x.second_total-x.ref_second_sum/x.ref_second_total)*x.ref_second_total/total
def mix_artifact(x,c):return raw_delay_delta(x,c)>c.timing_tolerance_ms and abs(standard_delay_delta(x,c))<=c.timing_tolerance_ms and mix_shift(x,c)>=c.deficit_increase
R.add('setup-delay-mix',1,lambda x,c:raw_delay_delta(x,c)>c.timing_tolerance_ms and mix_shift(x,c)>=c.deficit_increase,valid=delay_mix_valid,ims=DELAY_SUMS,measurement=DELAY_COUNTS,mob='first_total:n second_total:n')
R.add('setup-delay-mix',2,mix_artifact,valid=lambda x,c:delay_mix_valid(x,c) and x.common_support and x.definitions_matched and x.stage_verified,ims=DELAY_SUMS,measurement=DELAY_COUNTS+' common_support definitions_matched',pkt='stage_verified',metrics={'mean_raw_delay_delta':('ms',raw_delay_delta),'mean_standardized_delay_delta':('ms',standard_delay_delta)})
R.add('setup-delay-mix',3,binary_exclusions('censored','human_dwell'),valid=lambda x,c:x.capture_complete and x.definitions_matched and x.clock_verified,ims='human_dwell',measurement='capture_complete censored definitions_matched',sync='clock_verified')
FAMILY=R.family

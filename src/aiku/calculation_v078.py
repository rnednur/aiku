"""Common-support voice cohorts, temporal recurrence, intentional suppression and ambiguity."""
from .voice_calculation import *
from .calculation_v077 import R as previous
R=Registry(78,previous)
R.hypothesis('voice-device-cohort',dict(total=10,success=10,reference_total=10,reference_success=10,device_verified=1,cohort_matched=1,geography_matched=1,load_matched=1,rf_matched=1,path_matched=1,codec_matched=1,sampling_bias=0,subscription_changed=0,capability_proxy=0,model_changed=0,capture_complete=1),dict(success=3))
R.add('voice-device-cohort',1,lambda x,c:ratio_gap(x,c)>=c.deficit_increase,valid=lambda x,c:matched_rates(x,c) and x.device_verified and x.cohort_matched,cap='device_verified cohort_matched',ims='total:n reference_total:n',media='success:n reference_success:n')
R.add('voice-device-cohort',2,lambda x,c:ratio_gap(x,c)>=c.deficit_increase,valid=lambda x,c:matched_rates(x,c) and x.device_verified and x.geography_matched and x.load_matched and x.rf_matched and x.path_matched and x.codec_matched,budget='load_matched',cap='device_verified',paths='path_matched',rf='rf_matched',spatial='geography_matched',voicequal=COHORT+' codec_matched')
R.add('voice-device-cohort',3,binary_exclusions('sampling_bias','subscription_changed','capability_proxy','model_changed'),valid=lambda x,c:x.capture_complete and x.device_verified,cap='capability_proxy device_verified',core='subscription_changed',measurement='capture_complete model_changed',survey='sampling_bias')

R.hypothesis('voice-temporal-cluster',dict(windows=10,adverse_windows=0,reference_windows=10,reference_adverse=0,comparable=1,ims_verified=1,path_matched=1,rf_matched=1,service_bad=0,device_mix=0,mode_mix=0,codec_mix=0,sampling_changed=0,calendar_effect=0,capture_complete=1),dict(adverse_windows=8,service_bad=1))
def temporal_valid(x,c):return min(x.windows,x.reference_windows)>=c.min_events and x.adverse_windows<=x.windows and x.reference_adverse<=x.reference_windows and x.comparable
def temporal_gap(x,c):return x.adverse_windows/x.windows-x.reference_adverse/x.reference_windows>=c.deficit_increase
TEMP='windows:n adverse_windows:n reference_windows:n reference_adverse:n comparable'
R.add('voice-temporal-cluster',1,temporal_gap,valid=temporal_valid,media=TEMP)
R.add('voice-temporal-cluster',2,lambda x,c:temporal_gap(x,c) and x.service_bad,valid=lambda x,c:temporal_valid(x,c) and x.ims_verified and x.path_matched and x.rf_matched,ims='ims_verified',paths='path_matched',rf='rf_matched',service=TEMP+' service_bad')
R.add('voice-temporal-cluster',3,binary_exclusions('device_mix','mode_mix','codec_mix','sampling_changed','calendar_effect'),valid=lambda x,c:x.capture_complete,cap='device_mix',mclink='mode_mix',measurement='capture_complete sampling_changed calendar_effect',voicequal='codec_mix')

R.hypothesis('voice-silence-dtx',dict(expected_intervals=10,generated=10,received=10,suppressed=0,unknown=0,endpoint_verified=1,hold=0,mute=0,dtx=0,stream_matched=1,unexpected_loss=0,source_activity_known=1,capture_complete=1),dict(generated=3,received=3,suppressed=7,dtx=1))
def suppression_valid(x,c):return x.expected_intervals>=c.min_events and x.expected_intervals==x.generated+x.suppressed+x.unknown and not x.unknown and x.received<=x.generated and x.endpoint_verified
def suppressed(x,c):return x.suppressed/x.expected_intervals>=c.deficit_increase and (x.hold or x.mute or x.dtx)
R.add('voice-silence-dtx',1,suppressed,valid=suppression_valid,ims='hold mute',media='expected_intervals:n generated:n received:n suppressed:n unknown:n endpoint_verified',voicequal='dtx')
R.add('voice-silence-dtx',2,lambda x,c:suppressed(x,c) and x.generated==x.received,valid=lambda x,c:suppression_valid(x,c) and x.stream_matched,media='expected_intervals:n generated:n received:n suppressed:n unknown:n endpoint_verified stream_matched',voicequal='hold mute dtx')
R.add('voice-silence-dtx',3,lambda x,c:x.source_activity_known and not x.unexpected_loss,valid=lambda x,c:x.capture_complete,measurement='capture_complete',media='source_activity_known unexpected_loss')

R.hypothesis('voice-cross-domain-ambiguity',dict(eligible=10,matched=10,missing=0,ambiguous=0,join_verified=1,radio_scope=1,ims_scope=1,media_scope=1,duplicate_joins=0,coverage_verified=1,clock_error_ms=1,assumed_failed=0,content_used=0,causality_assumed=0,capture_complete=1),dict(matched=3,missing=4,ambiguous=3))
def join_valid(x,c):return x.eligible>=c.min_events and x.eligible==x.matched+x.missing+x.ambiguous and x.join_verified
def join_gap(x,c):return (x.missing+x.ambiguous)/x.eligible>=c.deficit_increase
JOIN='eligible:n matched:n missing:n ambiguous:n join_verified'
R.add('voice-cross-domain-ambiguity',1,join_gap,valid=lambda x,c:join_valid(x,c) and x.radio_scope and x.ims_scope and x.media_scope,ims='eligible:n ims_scope',media='matched:n missing:n media_scope',paths='ambiguous:n join_verified',rf='radio_scope')
R.add('voice-cross-domain-ambiguity',2,join_gap,valid=lambda x,c:join_valid(x,c) and x.coverage_verified and not x.duplicate_joins and x.clock_error_ms<=c.timing_tolerance_ms,measurement=JOIN+' coverage_verified duplicate_joins',sync='clock_error_ms:ms')
R.add('voice-cross-domain-ambiguity',3,binary_exclusions('assumed_failed','content_used','causality_assumed'),valid=lambda x,c:x.capture_complete,measurement='capture_complete causality_assumed',media='assumed_failed content_used')
FAMILY=R.family

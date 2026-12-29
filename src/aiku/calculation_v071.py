"""UPF, timing integrity, LTE service cohorts and class-mix normalization."""
from .qos_calculation import *
from .calculation_v070 import R as previous
R=Registry(71,previous)

R.hypothesis('upf-packet-discard',dict(ingress=10,forwarded=10,discarded=0,unknown=0,independent_drop=0,matched=1,policy_verified=1,enforcement=0,route_changed=0,duplicate=0,radio_loss=0,timing_matched=1,capture_complete=1),dict(forwarded=3,discarded=7,independent_drop=7,enforcement=1))
UPF='ingress:n forwarded:n discarded:n unknown:n'
def upf_valid(x,c):return x.ingress>=c.min_events and x.ingress==x.forwarded+x.discarded+x.unknown and not x.unknown
R.add('upf-packet-discard',1,lambda x,c:x.discarded/x.ingress>=c.deficit_increase,valid=lambda x,c:upf_valid(x,c) and x.matched,flow='ingress:n',pkt='matched',upf='forwarded:n discarded:n unknown:n')
R.add('upf-packet-discard',2,lambda x,c:x.discarded>0 and x.enforcement,valid=lambda x,c:upf_valid(x,c) and x.independent_drop==x.discarded and x.policy_verified,flow='ingress:n independent_drop:n',qclass='policy_verified',upf='forwarded:n discarded:n unknown:n enforcement')
R.add('upf-packet-discard',3,lambda x,c:x.timing_matched and not(x.route_changed or x.duplicate or x.radio_loss),valid=lambda x,c:x.capture_complete,measurement='timing_matched capture_complete',paths='route_changed',pkt='duplicate',rf='radio_loss')

R.hypothesis('rtt-oneway-confusion',dict(reported_ms=20,oneway_ms=20,rtt_ms=50,reported_semantics=1,required_semantics=1,metadata_verified=1,directional_verified=1,clock_error_ms=1,declared_estimate=0,valid_estimate=0,symmetric_verified=0,route_matched=1),dict(reported_ms=50,reported_semantics=2))
def wrong_semantics(x,c):return x.reported_semantics!=x.required_semantics and abs(x.reported_ms-x.oneway_ms)>c.timing_tolerance_ms
SEM='reported_semantics:code required_semantics:code'
TIME='reported_ms:ms oneway_ms:ms rtt_ms:ms'
R.add('rtt-oneway-confusion',1,wrong_semantics,valid=lambda x,c:x.metadata_verified,measurement=SEM+' metadata_verified',pkt=TIME)
R.add('rtt-oneway-confusion',2,wrong_semantics,valid=lambda x,c:x.metadata_verified and x.directional_verified and x.clock_error_ms<=c.timing_tolerance_ms,measurement=SEM+' metadata_verified',pkt=TIME,sync='directional_verified clock_error_ms:ms')
R.add('rtt-oneway-confusion',3,lambda x,c:x.reported_semantics!=x.required_semantics and not(x.declared_estimate and x.valid_estimate and x.symmetric_verified),valid=lambda x,c:x.route_matched,measurement=SEM+' declared_estimate valid_estimate',pkt='reported_ms:ms',route='route_matched symmetric_verified')

R.hypothesis('clock-alignment-gap',dict(send_ms=10,receive_ms=30,uncertainty_ms=1,offset_verified=1,timestamp_verified=1,alignment_verified=1,corrected=0,reorder=0,rtt_only=0,capture_complete=1),dict(receive_ms=5,uncertainty_ms=20))
def clock_gap(x,c):return x.receive_ms<x.send_ms or x.uncertainty_ms>c.timing_tolerance_ms
CLOCK='send_ms:ms receive_ms:ms'
R.add('clock-alignment-gap',1,clock_gap,valid=lambda x,c:x.offset_verified,pkt=CLOCK,sync='uncertainty_ms:ms offset_verified')
R.add('clock-alignment-gap',2,clock_gap,valid=lambda x,c:x.timestamp_verified and x.offset_verified and x.alignment_verified,measurement='timestamp_verified',pkt=CLOCK,sync='uncertainty_ms:ms offset_verified alignment_verified')
R.add('clock-alignment-gap',3,lambda x,c:not(x.corrected or x.reorder or x.rtt_only),valid=lambda x,c:x.capture_complete,measurement='capture_complete rtt_only',pkt='reorder',sync='corrected')

R.hypothesis('delay-variation',dict(low_ms=10,high_ms=20,ref_low_ms=10,ref_high_ms=20,count=10,reference_count=10,distribution_matched=1,clock_error_ms=1,statistic_verified=1,rtp_conflated=0,sampling_changed=0,scope_matched=1),dict(high_ms=80))
VAR='low_ms:ms high_ms:ms ref_low_ms:ms ref_high_ms:ms count:n reference_count:n'
def var_valid(x,c):return x.low_ms<=x.high_ms and x.ref_low_ms<=x.ref_high_ms and min(x.count,x.reference_count)>=c.min_events
def spread_change(x,c):return (x.high_ms-x.low_ms)-(x.ref_high_ms-x.ref_low_ms)
R.add('delay-variation',1,lambda x,c:spread_change(x,c)>c.timing_tolerance_ms,valid=var_valid,pkt=VAR,metrics={'mean_range_change':('ms',spread_change)})
R.add('delay-variation',2,lambda x,c:spread_change(x,c)>c.timing_tolerance_ms,valid=lambda x,c:var_valid(x,c) and x.distribution_matched and x.statistic_verified and x.clock_error_ms<=c.timing_tolerance_ms,measurement='distribution_matched statistic_verified',pkt=VAR,sync='clock_error_ms:ms')
R.add('delay-variation',3,lambda x,c:not(x.rtp_conflated or x.sampling_changed) and x.scope_matched,valid=lambda x,c:x.statistic_verified,measurement='statistic_verified sampling_changed',media='rtp_conflated',pkt='scope_matched')

R.hypothesis('qci-voice-cohort',dict(qci=1,media_verified=1,eligible=10,failed=1,reference_eligible=10,reference_failed=1,bearer_mapped=1,rf_matched=1,timing_verified=1,active_media=1,silent=0,normal_teardown=0,nonradio=0,session_linked=1),dict(failed=8))
R.add('qci-voice-cohort',1,increased,valid=lambda x,c:ledger(x,c) and x.qci==1 and x.media_verified,media='media_verified',qclass='qci:n',service=RATE)
R.add('qci-voice-cohort',2,increased,valid=lambda x,c:ledger(x,c) and x.qci==1 and x.media_verified and x.bearer_mapped and x.rf_matched and x.timing_verified,media='media_verified',pkt=RATE+' timing_verified',qclass='qci:n bearer_mapped',rf='rf_matched')
R.add('qci-voice-cohort',3,lambda x,c:x.active_media and not(x.silent or x.normal_teardown or x.nonradio),valid=lambda x,c:x.session_linked and x.media_verified,core='normal_teardown',demand='active_media silent',media='media_verified nonradio',paths='session_linked')

R.hypothesis('qci-data-cohort',dict(qci=9,eligible=10,failed=1,reference_eligible=10,reference_failed=1,unique_bytes=125000,active_seconds=1,reference_rate=1000000,offered_rate=1500000,role_verified=1,resource_eligible=10,granted=10,policy_verified=1,traffic_matched=1,default_assumed=0,equal_service_assumed=0,app_changed=0,capture_complete=1),dict(failed=8,unique_bytes=50000,granted=3))
R.add('qci-data-cohort',1,lambda x,c:increased(x,c) or measured_rate(x,c)<x.reference_rate*(1-c.deficit_increase),valid=lambda x,c:ledger(x,c) and rate_valid(x,c) and x.reference_rate>0 and x.offered_rate>=x.reference_rate and x.qci in (8,9),demand='offered_rate:bps',pkt=RATE,qclass='qci:n',rate='unique_bytes:n active_seconds:s reference_rate:bps')
R.add('qci-data-cohort',2,lambda x,c:x.granted/x.resource_eligible<=1-c.deficit_increase,valid=lambda x,c:x.resource_eligible>=c.min_events and x.granted<=x.resource_eligible and x.role_verified and x.policy_verified and x.traffic_matched,budget='resource_eligible:n granted:n',demand='traffic_matched',paths='role_verified',qclass='policy_verified')
R.add('qci-data-cohort',3,lambda x,c:x.traffic_matched and not(x.default_assumed or x.equal_service_assumed or x.app_changed),valid=lambda x,c:x.capture_complete,app='app_changed',demand='traffic_matched',measurement='capture_complete',qclass='default_assumed equal_service_assumed')

R.hypothesis('delay-critical-service-gap',dict(eligible=10,timely=10,late=0,lost=0,unknown=0,reference_eligible=10,reference_violations=0,profile_verified=1,delay_critical=1,conforming=1,boundary_matched=1,unique_delivered=10,rtt_only=0,per_definition_verified=1,congestion_conflated=0,capture_complete=1),dict(timely=3,late=5,lost=2,unique_delivered=8))
DC=PACKET+' reference_eligible:n reference_violations:n'
def dc_valid(x,c):return observed_packets(x,c) and x.reference_eligible>=c.min_events and x.reference_violations<=x.reference_eligible and x.profile_verified and x.delay_critical
def dc_gap(x,c):return violation(x,c)-x.reference_violations/x.reference_eligible>=c.deficit_increase
R.add('delay-critical-service-gap',1,dc_gap,valid=dc_valid,pkt=DC,qclass='profile_verified delay_critical')
R.add('delay-critical-service-gap',2,dc_gap,valid=lambda x,c:dc_valid(x,c) and x.conforming and x.boundary_matched and x.unique_delivered==x.timely+x.late,demand='conforming',flow='unique_delivered:n boundary_matched',pkt=DC,qclass='profile_verified delay_critical')
R.add('delay-critical-service-gap',3,lambda x,c:x.conforming and not(x.rtt_only or x.congestion_conflated),valid=lambda x,c:x.capture_complete and x.per_definition_verified and x.profile_verified,measurement='capture_complete per_definition_verified',pkt='rtt_only',qclass='profile_verified conforming',queue='congestion_conflated')

R.hypothesis('class-geographic-gap',dict(eligible=10,failed=1,reference_eligible=10,reference_failed=1,position_verified=1,cohort_matched=1,common_support=1,rf_matched=1,resource_matched=1,path_matched=1,exposure_matched=1,sampling_bias=0,mix_changed=0,survey_verified=1),dict(failed=8))
R.add('class-geographic-gap',1,increased,valid=lambda x,c:ledger(x,c) and x.position_verified and x.cohort_matched,qclass='cohort_matched',service=RATE,spatial='position_verified')
R.add('class-geographic-gap',2,increased,valid=lambda x,c:ledger(x,c) and x.common_support and x.rf_matched and x.resource_matched and x.path_matched,budget='resource_matched',paths='path_matched',rf='rf_matched',spatial=RATE+' common_support')
R.add('class-geographic-gap',3,lambda x,c:x.exposure_matched and not(x.sampling_bias or x.mix_changed),valid=lambda x,c:x.survey_verified and x.position_verified,demand='exposure_matched',qclass='mix_changed',spatial='position_verified',survey='survey_verified sampling_bias')

R.hypothesis('class-mix-shift',dict(first_total=100,first_bad=10,second_total=100,second_bad=90,ref_first_total=100,ref_first_bad=10,ref_second_total=100,ref_second_bad=90,common_support=1,definitions_matched=1,profile_changed=0,exposure_matched=1),dict(first_total=20,first_bad=2,second_total=180,second_bad=162))
def mix_artifact(x,c):return raw_mix(x,c)>=c.deficit_increase and abs(standardized_mix(x,c))<c.deficit_increase and mix_shift(x,c)>=c.deficit_increase
R.add('class-mix-shift',1,lambda x,c:raw_mix(x,c)>=c.deficit_increase and mix_shift(x,c)>=c.deficit_increase,valid=qualified_mix,qclass='first_total:n second_total:n ref_first_total:n ref_second_total:n',service='first_bad:n second_bad:n ref_first_bad:n ref_second_bad:n')
R.add('class-mix-shift',2,mix_artifact,valid=lambda x,c:qualified_mix(x,c) and x.common_support and x.definitions_matched and x.exposure_matched,demand='exposure_matched',measurement='definitions_matched',qclass=MIX+' common_support',metrics={'mean_raw_delta':('fraction',raw_mix),'mean_standardized_delta':('fraction',standardized_mix)})
R.add('class-mix-shift',3,lambda x,c:mix_artifact(x,c) and not x.profile_changed,valid=lambda x,c:qualified_mix(x,c) and x.common_support and x.definitions_matched,conf='profile_changed',measurement='definitions_matched',qclass=MIX+' common_support')

R.hypothesis('class-denominator',dict(reported_num=2,reported_den=10,actual_num=2,actual_den=10,independent_num=2,independent_den=10,definition_verified=1,population_matched=1,alternative_valid=0,transition=0,shared_unknown=0,duplicate=0,capture_complete=1),dict(reported_den=4))
DEN='reported_num:n reported_den:n actual_num:n actual_den:n'
def den_valid(x,c):return x.actual_den>=c.min_events and x.reported_den>0 and x.reported_num<=x.reported_den and x.actual_num<=x.actual_den and x.definition_verified and x.population_matched
def den_gap(x,c):return abs(x.reported_num/x.reported_den-x.actual_num/x.actual_den)>=c.deficit_increase
R.add('class-denominator',1,den_gap,valid=den_valid,measurement='reported_num:n reported_den:n definition_verified',qclass='actual_num:n actual_den:n population_matched')
R.add('class-denominator',2,den_gap,valid=lambda x,c:den_valid(x,c) and x.actual_num==x.independent_num and x.actual_den==x.independent_den,measurement='reported_num:n reported_den:n definition_verified independent_num:n independent_den:n',qclass='actual_num:n actual_den:n population_matched')
R.add('class-denominator',3,lambda x,c:not(x.alternative_valid or x.transition or x.shared_unknown or x.duplicate),valid=lambda x,c:x.capture_complete,measurement='alternative_valid capture_complete',paths='shared_unknown',pdcp='duplicate',qclass='transition')
FAMILY=R.family

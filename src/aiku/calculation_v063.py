"""RF/context and feedback opportunities; matched format composition."""
from .harq_calculation import *
from .calculation_v062 import R as PREVIOUS
R=Registry(63,PREVIOUS)
R.hypothesis('cqi-aging',dict(eligible=10,failed=1,reference_eligible=10,reference_failed=1,report_ms=100,grant_ms=110,age_limit_ms=50,quality_at_report=10,quality_at_grant=10,clock_matched=1,association_matched=1,table_matched=1,beam_matched=1,demand_matched=1,format_matched=1,inventory_complete=1),dict(failed=8,grant_ms=200,quality_at_grant=2))
def report_age(x,c):return x.grant_ms-x.report_ms
def report_valid(x,c):return 0<=x.report_ms<=x.grant_ms<=c.bin_seconds*1000 and x.age_limit_ms>0
R.add('cqi-aging',1,lambda x,c:increased(x,c) and report_age(x,c)>x.age_limit_ms,valid=lambda x,c:ledger(x,c) and report_valid(x,c),harq=RATE,rf='quality_at_report:db',sched='grant_ms:ms',sound='report_ms:ms age_limit_ms:ms',metrics={'mean_report_age':('ms',report_age)})
R.add('cqi-aging',2,lambda x,c:report_age(x,c)>x.age_limit_ms and x.quality_at_grant<x.quality_at_report,valid=lambda x,c:report_valid(x,c) and x.clock_matched and x.association_matched,rf='quality_at_report:db quality_at_grant:db',sched='grant_ms:ms',sound='report_ms:ms age_limit_ms:ms clock_matched association_matched')
R.add('cqi-aging',3,lambda x,c:x.table_matched and x.beam_matched and x.demand_matched and x.format_matched,valid=lambda x,c:x.inventory_complete,beam='beam_matched',demand='demand_matched',measurement='inventory_complete',sched='table_matched format_matched')

R.hypothesis('rank-codeword-risk',dict(eligible=10,failed=1,reference_eligible=10,reference_failed=1,rank=1,reference_rank=1,recommended_rank=1,codeword_margin=10,reference_margin=10,resource=100,unique_bytes=800,reference_bytes=800,beam_matched=1,capable=1,demand_matched=1,mcs_matched=1,tbs_matched=1),dict(rank=2,failed=8,codeword_margin=2,unique_bytes=300))
R.add('rank-codeword-risk',1,lambda x,c:x.rank>x.reference_rank and increased(x,c) and x.unique_bytes<x.reference_bytes,valid=lambda x,c:ledger(x,c) and min(x.rank,x.reference_rank,x.resource)>0,budget='resource:prbs',hproc=RATE,rate='unique_bytes:bytes reference_bytes:bytes',sched='rank:n reference_rank:n')
R.add('rank-codeword-risk',2,lambda x,c:x.rank>x.recommended_rank and increased(x,c) and x.codeword_margin<x.reference_margin,valid=lambda x,c:ledger(x,c) and min(x.rank,x.recommended_rank)>0,hproc=RATE,rf='codeword_margin:db reference_margin:db',sched='rank:n',sound='recommended_rank:n')
R.add('rank-codeword-risk',3,lambda x,c:x.beam_matched and x.capable and x.demand_matched and x.mcs_matched and x.tbs_matched,beam='beam_matched',cap='capable',demand='demand_matched',sched='mcs_matched tbs_matched')

R.hypothesis('weak-signal',dict(eligible=10,failed=1,reference_eligible=10,reference_failed=1,signal=-85,reference_signal=-85,quality=12,reference_quality=12,format_matched=1,beam_matched=1,noise_matched=1,mix_matched=1,inventory_complete=1),dict(failed=8,signal=-105,quality=2))
R.add('weak-signal',1,lambda x,c:increased(x,c) and x.signal<x.reference_signal,valid=ledger,hproc=RATE,rf='signal:p reference_signal:p',metrics={'mean_desired_signal_deficit':('dB',lambda x,c:x.reference_signal-x.signal)})
R.add('weak-signal',2,lambda x,c:increased(x,c) and x.quality<x.reference_quality,valid=lambda x,c:ledger(x,c) and x.format_matched,hproc=RATE,rf='quality:db reference_quality:db',sched='format_matched')
R.add('weak-signal',3,lambda x,c:x.beam_matched and x.noise_matched and x.mix_matched,valid=lambda x,c:x.inventory_complete,beam='beam_matched',interf='noise_matched',measurement='mix_matched inventory_complete')

R.hypothesis('interference-burst',dict(eligible=10,failed=1,reference_eligible=10,reference_failed=1,noise=-110,reference_noise=-110,quality=12,reference_quality=12,burst_start_ms=100,burst_end_ms=150,error_ms=300,signal=-85,reference_signal=-85,format_matched=1,beam_transition=0,inventory_complete=1,sched_changed=0),dict(failed=8,noise=-95,quality=2,error_ms=120))
def burst_valid(x,c):return 0<=x.burst_start_ms<x.burst_end_ms<=c.bin_seconds*1000 and 0<=x.error_ms<=c.bin_seconds*1000
R.add('interference-burst',1,lambda x,c:increased(x,c) and x.noise>x.reference_noise and x.quality<x.reference_quality and x.burst_start_ms<=x.error_ms<=x.burst_end_ms,valid=lambda x,c:ledger(x,c) and burst_valid(x,c),hproc=RATE+' error_ms:ms',interf='noise:p reference_noise:p burst_start_ms:ms burst_end_ms:ms',rf='quality:db reference_quality:db')
R.add('interference-burst',2,lambda x,c:increased(x,c) and x.noise>x.reference_noise and x.signal==x.reference_signal,valid=lambda x,c:ledger(x,c) and x.format_matched,hproc=RATE,interf='noise:p reference_noise:p',rf='signal:p reference_signal:p',sched='format_matched')
R.add('interference-burst',3,lambda x,c:not(x.beam_transition or x.sched_changed) and x.signal==x.reference_signal,valid=lambda x,c:x.inventory_complete,beam='beam_transition',measurement='inventory_complete',rf='signal:p reference_signal:p',sched='sched_changed')

R.hypothesis('beam-context',dict(eligible=10,failed=1,reference_eligible=10,reference_failed=1,beam_changed=0,context_matched=1,margin=10,reference_margin=10,signal_type_matched=1,format_matched=1,mobility_event=0,mapping_complete=1),dict(failed=8,beam_changed=1,margin=2))
R.add('beam-context',1,lambda x,c:x.beam_changed and increased(x,c),valid=lambda x,c:ledger(x,c) and x.context_matched,beam='beam_changed context_matched',harq=RATE)
R.add('beam-context',2,lambda x,c:x.beam_changed and increased(x,c) and x.margin<x.reference_margin,valid=lambda x,c:ledger(x,c) and x.context_matched,beam='beam_changed context_matched',hproc=RATE,rf='margin:db reference_margin:db')
R.add('beam-context',3,lambda x,c:x.signal_type_matched and x.format_matched and not x.mobility_event,valid=lambda x,c:x.mapping_complete,beam='signal_type_matched',measurement='mapping_complete',mob='mobility_event',sched='format_matched')

R.hypothesis('tbs-mix',dict(first_total=10,first_bad=1,second_total=10,second_bad=7,ref_first_total=10,ref_first_bad=1,ref_second_total=10,ref_second_bad=7,strata_matched=1,outcomes_complete=1,format_matched=1),dict(first_total=10,first_bad=1,second_total=90,second_bad=63,ref_first_total=90,ref_first_bad=9))
R.add('tbs-mix',1,lambda x,c:abs(raw_mix(x,c))>=c.deficit_increase and mix_shift(x,c)>=c.deficit_increase,valid=qualified_mix,hproc=MIX,measurement='strata_matched',sched='format_matched',metrics={'mean_raw_rate_shift':('fraction',raw_mix)})
R.add('tbs-mix',2,lambda x,c:abs(raw_mix(x,c))>=c.deficit_increase and abs(standardized_mix(x,c))<c.deficit_increase,valid=lambda x,c:qualified_mix(x,c) and x.strata_matched and x.format_matched,hproc=MIX,measurement='strata_matched',sched='format_matched',metrics={'mean_standardized_rate_shift':('fraction',standardized_mix)})
R.add('tbs-mix',3,lambda x,c:abs(x.first_bad/x.first_total-x.ref_first_bad/x.ref_first_total)<c.deficit_increase and abs(x.second_bad/x.second_total-x.ref_second_bad/x.ref_second_total)<c.deficit_increase,valid=lambda x,c:qualified_mix(x,c) and x.outcomes_complete,hproc=MIX,measurement='outcomes_complete')

R.hypothesis('rv-context',dict(actual_rv=0,expected_rv=0,grant_rv=0,decoder_rv=0,configuration_verified=1,history_complete=1,configured_repeat=0,reuse=0,alternate_allowed=0),dict(actual_rv=2,grant_rv=2,decoder_rv=2))
def rv_valid(x,c):return 0<=x.actual_rv<=3 and 0<=x.expected_rv<=3
R.add('rv-context',1,lambda x,c:x.actual_rv!=x.expected_rv,valid=lambda x,c:rv_valid(x,c) and x.configuration_verified,conf='expected_rv:n configuration_verified',hproc='actual_rv:n')
R.add('rv-context',2,lambda x,c:x.grant_rv==x.decoder_rv and x.actual_rv==x.grant_rv and x.actual_rv!=x.expected_rv,valid=lambda x,c:rv_valid(x,c) and 0<=x.grant_rv<=3 and 0<=x.decoder_rv<=3,hproc='actual_rv:n decoder_rv:n expected_rv:n',sched='grant_rv:n')
R.add('rv-context',3,lambda x,c:x.actual_rv!=x.expected_rv and not(x.configured_repeat or x.reuse or x.alternate_allowed),valid=lambda x,c:rv_valid(x,c) and x.history_complete,conf='expected_rv:n configured_repeat alternate_allowed',hproc='actual_rv:n reuse',measurement='history_complete')

R.hypothesis('feedback-opportunity',dict(expected=10,eligible=10,used=10,obligation_verified=1,slot_legal=1,timing_matched=1,deferred=0,ctrl_miss=0,decoded=1,inventory_complete=1),dict(eligible=2,used=2,slot_legal=0))
def opportunity_ledger(x,c):return x.expected>=c.min_events and x.used<=x.eligible<=x.expected
R.add('feedback-opportunity',1,lambda x,c:x.eligible<x.expected and x.used<x.expected,valid=lambda x,c:opportunity_ledger(x,c) and x.obligation_verified,ctrl='obligation_verified',hfb='expected:n eligible:n used:n',metrics={'mean_feedback_opportunity_deficit':('fraction',lambda x,c:gap(x.expected,x.eligible))})
R.add('feedback-opportunity',2,lambda x,c:x.eligible<x.expected and (not x.slot_legal or x.deferred),valid=lambda x,c:opportunity_ledger(x,c) and x.timing_matched,conf='timing_matched deferred',hfb='expected:n eligible:n used:n',sched='slot_legal')
R.add('feedback-opportunity',3,lambda x,c:x.eligible<x.expected and not x.ctrl_miss and x.decoded,valid=lambda x,c:x.inventory_complete and x.expected>0 and x.eligible<=x.expected,ctrl='ctrl_miss',hfb='expected:n eligible:n',hproc='decoded',measurement='inventory_complete')

R.hypothesis('uci-multiplexing',dict(nominal_expected=1,nominal_received=1,alternate_eligible=0,overlap=0,actual_pusch=0,alternate_decoded=0,feedback_required=1,mapping_matched=1,pusch_capture=1),dict(nominal_received=0,alternate_eligible=1,overlap=1,actual_pusch=1,alternate_decoded=1))
R.add('uci-multiplexing',1,lambda x,c:x.nominal_expected and not x.nominal_received and x.alternate_eligible and x.overlap,ctrl='alternate_eligible overlap',hfb='nominal_expected nominal_received')
R.add('uci-multiplexing',2,lambda x,c:x.actual_pusch and x.alternate_decoded and not x.nominal_received,valid=lambda x,c:(not x.actual_pusch or x.alternate_eligible) and (not x.alternate_decoded or x.actual_pusch),ctrl='actual_pusch alternate_eligible',hfb='nominal_received alternate_decoded')
R.add('uci-multiplexing',3,lambda x,c:x.feedback_required and not x.nominal_received and x.alternate_decoded,valid=lambda x,c:x.mapping_matched and x.pusch_capture,hfb='feedback_required nominal_received alternate_decoded mapping_matched',measurement='pusch_capture')

R.hypothesis('pucch-quality',dict(eligible=10,failed=1,reference_eligible=10,reference_failed=1,pucch=1,quality=10,reference_quality=10,pdsch_decoded=1,feedback_expected=1,alternate_route=0,codebook_matched=1,capture_complete=1),dict(failed=8,quality=2))
R.add('pucch-quality',1,lambda x,c:increased(x,c) and x.quality<x.reference_quality,valid=lambda x,c:ledger(x,c) and x.pucch,ctrl='pucch',hfb=RATE,rf='quality:db reference_quality:db')
R.add('pucch-quality',2,lambda x,c:increased(x,c) and x.pdsch_decoded and x.feedback_expected,valid=lambda x,c:ledger(x,c) and x.pucch,ctrl='pucch',hfb=RATE+' feedback_expected',hproc='pdsch_decoded')
R.add('pucch-quality',3,lambda x,c:increased(x,c) and not x.alternate_route,valid=lambda x,c:ledger(x,c) and x.codebook_matched and x.capture_complete,hfb=RATE+' alternate_route codebook_matched',measurement='capture_complete')
FAMILY=R.family

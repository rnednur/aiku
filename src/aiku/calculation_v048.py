"""NR measurement reporting and handover decision evidence."""
from .mobility_calculation import *
R=Registry(48)
# Normal and affected normalized records share the same transaction identities.
R.hypothesis('a3-offset',dict(serving=-85,target=-82,target_floor=-100,eligible=1,entered=1,source_offset=0,target_offset=0,event_offset=1,hysteresis=1,generated=1,received=1,opportunities=2,observed=2,capture_end_ms=500,report_deadline_ms=200),dict(event_offset=8,entered=0,generated=0,received=0))
R.add('a3-offset',1,lambda x,c:cred(x,c) and x.target>x.serving and not x.entered,
    mevent='entered',rf='serving:p target:p target_floor:p',topo='eligible')
R.add('a3-offset',2,lambda x,c:x.target>x.serving and not x.entered and x.target+x.target_offset<=x.serving+x.source_offset+x.event_offset+x.hysteresis,
    valid=lambda x,c:x.hysteresis>=0 and bool(x.entered)==(x.target+x.target_offset>x.serving+x.source_offset+x.event_offset+x.hysteresis),
    conf='source_offset:db target_offset:db event_offset:db hysteresis:db',mevent='entered',rf='serving:p target:p',
    metrics={'mean_effective_event_margin':('dB',lambda x,c:x.target+x.target_offset-x.serving-x.source_offset-x.event_offset-x.hysteresis)})
R.add('a3-offset',3,lambda x,c:not x.entered and x.generated==x.received==0 and x.observed==x.opportunities,
    valid=lambda x,c:0<x.opportunities and 0<=x.observed<=x.opportunities and x.entered==x.generated==x.received and x.capture_end_ms>=x.report_deadline_ms+c.timing_tolerance_ms and x.capture_end_ms<=c.bin_seconds*1000,
    measurement='opportunities:n observed:n',mevent='entered generated report_deadline_ms:ms',proc='received capture_end_ms:ms')

R.hypothesis('a5-threshold',dict(serving=-105,target=-90,target_floor=-100,serving_floor=-100,threshold1=-100,threshold2=-95,hysteresis=1,entered=1,generated=1,eligible=1,object_present=1,opportunities=2,observed=2),dict(threshold2=-80,entered=0,generated=0))
R.add('a5-threshold',1,lambda x,c:cred(x,c) and x.serving<x.serving_floor and not x.generated,
    mevent='generated',rf='serving:p target:p target_floor:p serving_floor:p',topo='eligible')
R.add('a5-threshold',2,lambda x,c:not x.entered and x.serving<x.threshold1-x.hysteresis and x.target<=x.threshold2+x.hysteresis,
    valid=lambda x,c:x.hysteresis>=0 and bool(x.entered)==(x.serving<x.threshold1-x.hysteresis and x.target>x.threshold2+x.hysteresis),
    conf='threshold1:p threshold2:p hysteresis:db',mevent='entered',rf='serving:p target:p',
    metrics={'mean_target_threshold_margin':('dB',lambda x,c:x.target-x.threshold2-x.hysteresis)})
R.add('a5-threshold',3,lambda x,c:x.eligible and x.object_present and x.observed==x.opportunities,
    valid=lambda x,c:0<x.opportunities and 0<=x.observed<=x.opportunities,
    cap='eligible',conf='object_present',mevent='opportunities:n observed:n',topo='eligible')

R.hypothesis('ttt-delay',dict(entry_ms=100,reset_ms=350,impairment_ms=400,ttt_ms=160,overlap_start_ms=0,overlap_end_ms=400,earlier_viable_ms=0,entered=1,prep_started=1,command_sent=1,reported=1,source_impairment=1),dict(reset_ms=180,impairment_ms=180,overlap_end_ms=180,prep_started=0,command_sent=0,reported=0))
tttvalid=lambda x,c:0<=x.entry_ms<=x.reset_ms<=c.bin_seconds*1000 and x.entry_ms<=x.impairment_ms<=c.bin_seconds*1000 and x.ttt_ms>0
R.add('ttt-delay',1,lambda x,c:x.entered and x.source_impairment and min(x.reset_ms,x.impairment_ms)-x.entry_ms<x.ttt_ms,
    valid=tttvalid,conf='ttt_ms:ms',mevent='entry_ms:ms reset_ms:ms impairment_ms:ms entered source_impairment',
    metrics={'mean_persistence_margin':('ms',lambda x,c:min(x.reset_ms,x.impairment_ms)-x.entry_ms-x.ttt_ms)})
R.add('ttt-delay',2,lambda x,c:x.entered and x.reset_ms-x.entry_ms<x.ttt_ms and x.overlap_end_ms-x.entry_ms<x.ttt_ms,
    valid=lambda x,c:tttvalid(x,c) and x.overlap_start_ms<=x.entry_ms<=x.overlap_end_ms<=x.impairment_ms,
    conf='ttt_ms:ms',mevent='entry_ms:ms reset_ms:ms impairment_ms:ms entered',rf='entry_ms:ms reset_ms:ms',spatial='overlap_start_ms:ms overlap_end_ms:ms')
R.add('ttt-delay',3,lambda x,c:x.source_impairment and not x.reported and not x.prep_started and not x.command_sent and x.entry_ms-x.earlier_viable_ms>=c.min_overlap_ms,
    valid=lambda x,c:0<=x.earlier_viable_ms<=x.entry_ms and not(x.command_sent and not x.prep_started) and not(x.prep_started and not x.reported),
    mevent='entry_ms:ms earlier_viable_ms:ms reported',mob='source_impairment',proc='prep_started command_sent')

R.hypothesis('filter-lag',dict(raw_previous=-80,raw_current=-81,filtered_previous=-80,filtered_current=-80.25,alpha=.25,raw_change_ms=100,filtered_report_ms=120,blockage=0,same_quantity=1,clock_uncertainty_ms=1,sampling_ms=20),dict(raw_current=-100,filtered_current=-85,filtered_report_ms=250))
R.add('filter-lag',1,lambda x,c:x.raw_previous-x.raw_current>=c.quality_margin_db and x.filtered_current-x.raw_current>=c.quality_margin_db and x.filtered_report_ms-x.raw_change_ms>=c.report_delay_ms,
    valid=lambda x,c:0<=x.raw_change_ms<=x.filtered_report_ms<=c.bin_seconds*1000,
    mevent='filtered_previous:p filtered_current:p filtered_report_ms:ms',rf='raw_previous:p raw_current:p raw_change_ms:ms',
    metrics={'mean_filter_disparity':('dB',lambda x,c:x.filtered_current-x.raw_current)})
R.add('filter-lag',2,lambda x,c:x.filtered_current-x.raw_current>=c.quality_margin_db and within(x.filtered_current,(1-x.alpha)*x.filtered_previous+x.alpha*x.raw_current,c.replay_tolerance_db),
    valid=lambda x,c:0<x.alpha<=1 and x.sampling_ms>0 and x.sampling_ms<=c.bin_seconds*1000,
    conf='alpha:f sampling_ms:ms',mevent='filtered_previous:p filtered_current:p',rf='raw_current:p')
R.add('filter-lag',3,lambda x,c:x.same_quantity and not x.blockage and x.filtered_current-x.raw_current>=c.quality_margin_db and x.filtered_report_ms-x.raw_change_ms>=c.report_delay_ms,
    valid=lambda x,c:x.clock_uncertainty_ms<=c.clock_uncertainty_ms and 0<=x.raw_change_ms<=x.filtered_report_ms<=c.bin_seconds*1000,
    measurement='same_quantity',mevent='filtered_current:p filtered_report_ms:ms',rf='raw_current:p raw_change_ms:ms',spatial='blockage',sync='clock_uncertainty_ms:ms')

R.hypothesis('hysteresis-instability',dict(enter_count=1,leave_count=0,transition_count=1,min_margin=0,max_margin=4,hysteresis=1,near_boundary=1,ordered=1,reverse_travel=0,serving_changes=0),dict(enter_count=3,leave_count=3,transition_count=6,min_margin=-3,max_margin=3,serving_changes=2))
crossvalid=lambda x,c:x.ordered and x.enter_count+x.leave_count==x.transition_count and abs(x.enter_count-x.leave_count)<=1 and x.min_margin<=x.max_margin
R.add('hysteresis-instability',1,lambda x,c:x.near_boundary and min(x.enter_count,x.leave_count)>=c.min_crossings,
    valid=crossvalid,mevent='enter_count:n leave_count:n transition_count:n ordered',rf='min_margin:db max_margin:db',spatial='near_boundary')
R.add('hysteresis-instability',2,lambda x,c:x.hysteresis<=c.max_small_hysteresis_db and x.min_margin< -x.hysteresis and x.max_margin>x.hysteresis and min(x.enter_count,x.leave_count)>=c.min_crossings,
    valid=lambda x,c:crossvalid(x,c) and x.hysteresis>=0,
    conf='hysteresis:db',mevent='enter_count:n leave_count:n transition_count:n ordered',rf='min_margin:db max_margin:db')
R.add('hysteresis-instability',3,lambda x,c:not x.reverse_travel and x.near_boundary and x.serving_changes>0,
    mob='serving_changes:n',spatial='reverse_travel near_boundary')

R.hypothesis('measurement-gap',dict(eligible=1,target_viable=1,requires_gap=1,opportunities=4,observed=4,timely=4,configured_gap=4,generated=1,received=1,other_frequency=1,failed=0),dict(observed=1,timely=0,configured_gap=1,generated=0,received=0,failed=1))
R.add('measurement-gap',1,lambda x,c:x.eligible and x.other_frequency and x.requires_gap and x.failed and x.timely<x.opportunities,
    valid=counts,cap='requires_gap',mevent='opportunities:n observed:n timely:n',mob='failed',topo='eligible other_frequency')
R.add('measurement-gap',2,lambda x,c:x.configured_gap<x.opportunities and x.timely<x.opportunities,
    valid=lambda x,c:counts(x,c) and x.observed<=x.configured_gap<=x.opportunities,
    conf='configured_gap:n',mevent='opportunities:n observed:n timely:n')
R.add('measurement-gap',3,lambda x,c:x.requires_gap and x.eligible and x.target_viable and x.timely<x.opportunities and x.generated==x.received,
    valid=lambda x,c:counts(x,c) and x.received<=x.generated,
    cap='requires_gap eligible',mevent='opportunities:n observed:n timely:n generated',proc='received',rf='target_viable')

R.hypothesis('measurement-object',dict(eligible=1,target_viable=1,opportunities=4,observed=4,object_present=1,expected_object='expected',actual_object='expected',policy_permits=1,band_supported=1),dict(observed=0,object_present=0,actual_object='verified-absent'))
R.add('measurement-object',1,lambda x,c:x.eligible and x.target_viable and x.observed==0,
    valid=lambda x,c:x.opportunities>0 and x.observed<=x.opportunities,
    mevent='opportunities:n observed:n',rf='target_viable',topo='eligible')
R.add('measurement-object',2,lambda x,c:(not x.object_present or x.expected_object!=x.actual_object) and x.observed==0,
    valid=lambda x,c:x.opportunities>0 and x.observed<=x.opportunities and (x.object_present or x.actual_object!=x.expected_object),
    conf='object_present expected_object:t actual_object:t',mevent='opportunities:n observed:n')
R.add('measurement-object',3,lambda x,c:x.eligible and x.policy_permits and x.band_supported,
    cap='band_supported',conf='policy_permits',topo='eligible')

R.hypothesis('quantity-mismatch',dict(analysis_serving=-90,analysis_target=-85,report_serving=-90,report_target=-85,matched_serving=-90,matched_target=-85,analysis_quantity='ssb',report_quantity='ssb',configured_quantity='ssb',matched_quantity='ssb'),dict(analysis_target=-100,analysis_quantity='alternate'))
ranking=lambda u,v:(u>v)-(u<v)
R.add('quantity-mismatch',1,lambda x,c:ranking(x.analysis_target,x.analysis_serving)!=ranking(x.report_target,x.report_serving),
    measurement='analysis_serving:p analysis_target:p',mevent='report_serving:p report_target:p',rf='report_serving:p report_target:p')
R.add('quantity-mismatch',2,lambda x,c:x.report_quantity==x.configured_quantity and x.analysis_quantity!=x.report_quantity,
    conf='configured_quantity:t',measurement='analysis_quantity:t',mevent='report_quantity:t')
R.add('quantity-mismatch',3,lambda x,c:x.matched_quantity==x.report_quantity and ranking(x.analysis_target,x.analysis_serving)!=ranking(x.report_target,x.report_serving) and within(x.matched_target,x.report_target,c.replay_tolerance_db) and within(x.matched_serving,x.report_serving,c.replay_tolerance_db),
    measurement='analysis_serving:p analysis_target:p matched_quantity:t matched_serving:p matched_target:p',mevent='report_quantity:t report_serving:p report_target:p',rf='matched_serving:p matched_target:p')

R.hypothesis('report-delivery',dict(generated=1,sent=1,received=1,generation_ms=100,receipt_ms=120,deadline_ms=200,capture_end_ms=500,ctrl_attempts=1,ctrl_delivered=1,rlc_attempts=1,rlc_delivered=1,same_event=1,clock_uncertainty_ms=1),dict(received=0,receipt_ms=0,ctrl_delivered=0,rlc_delivered=0))
R.add('report-delivery',1,late_report,valid=lambda x,c:event_times(x,c) and x.received<=x.sent<=x.generated,
    mevent='generated generation_ms:ms deadline_ms:ms',proc='sent received receipt_ms:ms capture_end_ms:ms')
R.add('report-delivery',2,lambda x,c:x.generated and x.ctrl_delivered<x.ctrl_attempts and x.rlc_delivered<x.rlc_attempts,
    valid=lambda x,c:0<x.ctrl_attempts and 0<x.rlc_attempts and x.ctrl_delivered<=x.ctrl_attempts and x.rlc_delivered<=x.rlc_attempts,
    ctrl='ctrl_attempts:n ctrl_delivered:n',rlc='rlc_attempts:n rlc_delivered:n',rrc='generated')
R.add('report-delivery',3,late_report,valid=lambda x,c:event_times(x,c) and x.received<=x.sent<=x.generated and x.same_event and x.clock_uncertainty_ms<=c.clock_uncertainty_ms,
    ctrl='sent received receipt_ms:ms capture_end_ms:ms',measurement='same_event',mevent='generated generation_ms:ms deadline_ms:ms',sync='clock_uncertainty_ms:ms')

R.hypothesis('decision-delay',dict(eligible=1,report_ms=100,prep_ms=120,response_ms=160,command_ms=190,viable=1,policy_permits=1,admission_permits=1),dict(prep_ms=260,response_ms=300,command_ms=330))
R.add('decision-delay',1,lambda x,c:x.viable and x.prep_ms-x.report_ms>=c.decision_delay_ms,
    valid=lambda x,c:0<=x.report_ms<=x.prep_ms<=c.bin_seconds*1000,
    mevent='report_ms:ms viable',proc='prep_ms:ms',metrics={'mean_decision_delay':('ms',lambda x,c:x.prep_ms-x.report_ms)})
R.add('decision-delay',2,lambda x,c:x.prep_ms-x.report_ms>=c.decision_delay_ms and x.response_ms-x.prep_ms<c.prep_budget_ms,
    valid=prep_times,mevent='report_ms:ms',proc='prep_ms:ms response_ms:ms command_ms:ms')
R.add('decision-delay',3,lambda x,c:x.eligible and x.policy_permits and x.admission_permits and x.response_ms-x.prep_ms<c.prep_budget_ms and x.command_ms-x.response_ms<c.command_budget_ms,
    valid=prep_times,admission='admission_permits',conf='policy_permits',proc='report_ms:ms prep_ms:ms response_ms:ms command_ms:ms',topo='eligible')
FAMILY=R.family

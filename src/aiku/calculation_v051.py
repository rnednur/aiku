"""Qualified handover failure, dominance and radio-link recovery evidence."""
from .mobility_calculation import *
from .calculation_v050 import R as PREVIOUS
R=Registry(51,PREVIOUS)
def failure_time(x,c):
    return 0<x.failure_ms<=x.capture_end_ms<=c.bin_seconds*1000
def recovery_time(x,c):
    return failure_time(x,c) and x.failure_ms<=x.recovery_ms<=x.capture_end_ms
def viable(x,c):return x.eligible and x.candidate_quality>=x.candidate_floor
def stages(x,c):return 0<x.attempts and x.completed<=x.attempts
def timer(x,c):return 0<x.timer_ms and x.start_ms+x.timer_ms<=x.capture_end_ms<=c.bin_seconds*1000 and ((x.expired and within(x.expiry_ms,x.start_ms+x.timer_ms,c.timing_tolerance_ms)) or (not x.expired and x.expiry_ms==0))

R.hypothesis('late-handover',dict(rlf=0,source_quality=10,source_floor=5,candidate_quality=12,candidate_floor=5,eligible=1,transition_completed=1,
    failure_ms=200,recovery_ms=300,capture_end_ms=800,report_ms=100,command_ms=150,recovery_cell='late-handover-target_cell',target_admitted=1,target_access_ok=1,planned_restriction=0,prep_delay_ms=25,decision_budget_ms=100,decision_delay_ms=50),
    dict(rlf=1,source_quality=0,transition_completed=0,command_ms=0,decision_delay_ms=200))
R.add('late-handover',1,lambda x,c:x.rlf and not x.transition_completed and x.source_quality<x.source_floor and viable(x,c),
    mob='transition_completed',rf='source_quality:db source_floor:db candidate_quality:db candidate_floor:db',rlm='rlf',topo='eligible')
R.add('late-handover',2,lambda x,c:x.rlf and x.recovery_cell==x.target_cell and (not x.command_ms or x.command_ms>x.failure_ms),
    valid=lambda x,c:recovery_time(x,c) and x.report_ms<x.failure_ms and (not x.command_ms or x.report_ms<=x.command_ms<=x.capture_end_ms),
    mevent='report_ms:ms',mob='command_ms:ms failure_ms:ms capture_end_ms:ms',rrc='rlf recovery_cell:t recovery_ms:ms',
    metrics={'mean_report_to_failure':('ms',lambda x,c:x.failure_ms-x.report_ms)})
R.add('late-handover',3,lambda x,c:x.target_admitted and x.target_access_ok and not x.planned_restriction and x.prep_delay_ms<=x.decision_budget_ms and x.decision_delay_ms>x.decision_budget_ms,
    valid=lambda x,c:x.decision_budget_ms>0 and x.decision_delay_ms<=c.bin_seconds*1000,
    admission='target_admitted',conf='planned_restriction decision_budget_ms:ms',proc='prep_delay_ms:ms decision_delay_ms:ms',rach='target_access_ok')

R.hypothesis('early-handover',dict(transition_completed=1,ho_ms=100,failure_ms=500,capture_end_ms=800,rlf=0,recovery_cell='source-cell',recovery_ms=600,early_window_ms=200,
    target_quality=12,target_floor=5,source_quality=10,source_floor=5,source_eligible=1,matched_trajectory=1,target_available=1,target_admitted=1,target_access_ok=1),
    dict(rlf=1,failure_ms=150,recovery_ms=200,target_quality=0))
R.add('early-handover',1,lambda x,c:x.transition_completed and x.rlf and x.recovery_cell==x.source_cell and x.failure_ms-x.ho_ms<=x.early_window_ms,
    valid=lambda x,c:recovery_time(x,c) and x.ho_ms<x.failure_ms and x.early_window_ms>0,
    mob='transition_completed ho_ms:ms failure_ms:ms capture_end_ms:ms early_window_ms:ms',rlm='rlf',rrc='recovery_cell:t recovery_ms:ms',
    metrics={'mean_post_ho_failure_interval':('ms',lambda x,c:x.failure_ms-x.ho_ms)})
R.add('early-handover',2,lambda x,c:x.matched_trajectory and x.source_eligible and x.source_quality>=x.source_floor and x.target_quality<x.target_floor,
    rf='target_quality:db target_floor:db source_quality:db source_floor:db',spatial='matched_trajectory',topo='source_eligible')
R.add('early-handover',3,lambda x,c:x.target_available and x.target_admitted and x.target_access_ok and x.transition_completed and x.rlf and x.failure_ms-x.ho_ms<=x.early_window_ms,
    valid=lambda x,c:failure_time(x,c) and x.ho_ms<x.failure_ms and x.early_window_ms>0,
    admission='target_admitted',availability='target_available',conf='early_window_ms:ms',mob='transition_completed rlf ho_ms:ms failure_ms:ms capture_end_ms:ms',rach='target_access_ok')

R.hypothesis('wrong-target',dict(transition_completed=1,rlf=0,recovery_cell='third-cell',third_cell='third-cell',third_eligible=1,third_quality=12,target_quality=12,quality_floor=5,capable=1,matched_region=1,identity_resolved=1,target_available=1),
    dict(rlf=1,target_quality=0))
R.add('wrong-target',1,lambda x,c:x.transition_completed and x.rlf and x.identity_resolved and x.recovery_cell not in (x.source_cell,x.target_cell) and x.recovery_cell==x.third_cell,
    mob='transition_completed',rrc='rlf recovery_cell:t',topo='third_cell:t identity_resolved')
R.add('wrong-target',2,lambda x,c:x.capable and x.third_eligible and x.matched_region and x.third_cell not in (x.source_cell,x.target_cell) and x.third_quality>=x.quality_floor and x.third_quality-x.target_quality>=c.quality_margin_db,
    cap='capable',rf='third_quality:db target_quality:db quality_floor:db',spatial='matched_region',topo='third_cell:t third_eligible')
R.add('wrong-target',3,lambda x,c:x.target_available and x.matched_region and x.identity_resolved and x.rlf and x.third_cell not in (x.source_cell,x.target_cell),
    availability='target_available',mob='rlf',spatial='matched_region',topo='identity_resolved third_cell:t')

R.hypothesis('ping-pong',dict(first_completed=1,return_completed=1,return_cell='source-cell',first_ms=100,return_ms=500,window_ms=200,eligible_sequences=10,short_returns=0,matched_trajectory=1,reverse_travel=0,load_policy=0,reestablished=0),
    dict(return_ms=150,short_returns=8))
R.add('ping-pong',1,lambda x,c:x.first_completed and x.return_completed and x.return_cell==x.source_cell and x.return_ms-x.first_ms<=x.window_ms,
    valid=lambda x,c:0<=x.first_ms<x.return_ms<=c.bin_seconds*1000 and x.window_ms>0 and x.return_completed<=x.first_completed,
    conf='window_ms:ms',mob='first_completed return_completed first_ms:ms return_ms:ms',topo='return_cell:t',
    metrics={'mean_residence':('ms',lambda x,c:x.return_ms-x.first_ms)})
R.add('ping-pong',2,lambda x,c:x.matched_trajectory and x.short_returns/x.eligible_sequences>=c.adverse_floor,
    valid=lambda x,c:x.eligible_sequences>=c.min_events and x.short_returns<=x.eligible_sequences,
    mob='eligible_sequences:n short_returns:n',spatial='matched_trajectory')
R.add('ping-pong',3,lambda x,c:not(x.reverse_travel or x.load_policy or x.reestablished) and x.return_ms-x.first_ms<=x.window_ms,
    valid=lambda x,c:0<=x.first_ms<x.return_ms<=c.bin_seconds*1000 and x.window_ms>0,
    conf='load_policy window_ms:ms',rrc='reestablished first_ms:ms return_ms:ms',spatial='reverse_travel')

R.hypothesis('dominance-oscillation',dict(rank_crossings=0,opportunities=6,source_quality=8,target_quality=10,independent_crossings=0,matched_track=1,same_quantity=1,identity_verified=1,reports=1,completed_ho=1),
    dict(rank_crossings=4,independent_crossings=4,reports=5,completed_ho=1))
R.add('dominance-oscillation',1,lambda x,c:x.matched_track and x.rank_crossings>=c.min_crossings and abs(x.source_quality-x.target_quality)<=c.quality_margin_db,
    valid=lambda x,c:x.opportunities>=c.min_events and x.rank_crossings<x.opportunities,
    mevent='rank_crossings:n opportunities:n',rf='source_quality:db target_quality:db',spatial='matched_track')
R.add('dominance-oscillation',2,lambda x,c:x.matched_track and x.independent_crossings>=c.min_crossings and within(x.rank_crossings,x.independent_crossings,1),
    valid=lambda x,c:x.opportunities>=c.min_events and max(x.rank_crossings,x.independent_crossings)<x.opportunities,
    rf='rank_crossings:n',spatial='matched_track',survey='independent_crossings:n opportunities:n')
R.add('dominance-oscillation',3,lambda x,c:x.same_quantity and x.identity_verified and x.reports-x.completed_ho>=c.min_crossings,
    valid=lambda x,c:x.completed_ho<=x.reports,
    measurement='same_quantity',mob='reports:n completed_ho:n',topo='identity_verified')

R.hypothesis('rlf-downlink',dict(rlf=0,dl_quality=12,dl_floor=5,oos=0,oos_limit=3,expired=0,start_ms=100,timer_ms=200,expiry_ms=0,capture_end_ms=600,beam_failure=0,t304_expired=0,access_failure=0),
    dict(rlf=1,dl_quality=0,oos=3,expired=1,expiry_ms=300))
R.add('rlf-downlink',1,lambda x,c:x.rlf and x.expired and x.dl_quality<x.dl_floor,
    rf='dl_quality:db dl_floor:db',rlm='expired',rrc='rlf')
R.add('rlf-downlink',2,lambda x,c:x.rlf and x.expired and x.oos>=x.oos_limit and x.dl_quality<x.dl_floor,
    valid=lambda x,c:timer(x,c) and x.oos_limit>0,
    rf='dl_quality:db dl_floor:db',rlm='oos:n oos_limit:n expired start_ms:ms timer_ms:ms expiry_ms:ms capture_end_ms:ms',rrc='rlf',
    metrics={'mean_rlm_timer':('ms',lambda x,c:x.timer_ms)})
R.add('rlf-downlink',3,lambda x,c:x.rlf and not(x.beam_failure or x.t304_expired or x.access_failure) and x.expired,
    beam='beam_failure',mob='t304_expired',rach='access_failure',rrc='rlf expired')

R.hypothesis('rlf-ul-access',dict(rlf=0,access_attempts=4,access_success=4,rlc_retries=0,rlc_limit=4,ul_failure_ms=100,failure_ms=300,capture_end_ms=600,
    tx_power=10,tx_limit=23,ul_quality=12,ul_floor=5,dl_rlm_expired=0,t304_expired=0,offered=10,delivered=10),
    dict(rlf=1,access_success=0,rlc_retries=4,tx_power=23,ul_quality=0,delivered=2))
R.add('rlf-ul-access',1,lambda x,c:x.rlf and x.access_success<x.access_attempts and x.rlc_retries>=x.rlc_limit and x.ul_failure_ms<x.failure_ms,
    valid=lambda x,c:failure_time(x,c) and 0<x.access_attempts and x.access_success<=x.access_attempts and x.rlc_limit>0,
    rach='access_attempts:n access_success:n',rlc='rlc_retries:n rlc_limit:n',rlm='ul_failure_ms:ms failure_ms:ms capture_end_ms:ms',rrc='rlf')
R.add('rlf-ul-access',2,lambda x,c:x.access_success<x.access_attempts and x.rlc_retries>=x.rlc_limit and x.ul_quality<x.ul_floor and x.tx_limit-x.tx_power<=c.ul_margin_db,
    valid=lambda x,c:0<x.access_attempts and x.access_success<=x.access_attempts and x.rlc_limit>0 and x.tx_power<=x.tx_limit,
    power='tx_power:p tx_limit:p',rach='access_attempts:n access_success:n',rf='ul_quality:db ul_floor:db',rlc='rlc_retries:n rlc_limit:n',
    metrics={'mean_power_margin':('dB',lambda x,c:x.tx_limit-x.tx_power)})
R.add('rlf-ul-access',3,lambda x,c:x.rlf and not(x.dl_rlm_expired or x.t304_expired) and x.delivered<x.offered,
    valid=lambda x,c:x.offered>0 and x.delivered<=x.offered,
    mob='t304_expired',rate='offered:n delivered:n',rlm='dl_rlm_expired',rrc='rlf')

R.hypothesis('rlf-beam',dict(rlf=0,beam_failure=0,bfr_attempts=1,bfr_success=1,beam_failure_ms=100,failure_ms=300,capture_end_ms=600,candidate_quality=12,candidate_floor=5,dl_rlm_expired=0,t304_expired=0),
    dict(rlf=1,beam_failure=1,bfr_success=0,candidate_quality=0))
R.add('rlf-beam',1,lambda x,c:x.rlf and x.beam_failure and x.bfr_success<x.bfr_attempts and x.beam_failure_ms<x.failure_ms,
    valid=lambda x,c:failure_time(x,c) and 0<x.bfr_attempts and x.bfr_success<=x.bfr_attempts,
    beam='beam_failure bfr_attempts:n bfr_success:n beam_failure_ms:ms',rlm='failure_ms:ms capture_end_ms:ms',rrc='rlf')
R.add('rlf-beam',2,lambda x,c:x.beam_failure and x.bfr_success<x.bfr_attempts and x.candidate_quality<x.candidate_floor,
    valid=lambda x,c:0<x.bfr_attempts and x.bfr_success<=x.bfr_attempts,
    beam='beam_failure bfr_attempts:n bfr_success:n',rf='candidate_quality:db candidate_floor:db')
R.add('rlf-beam',3,lambda x,c:x.rlf and x.beam_failure and not(x.dl_rlm_expired or x.t304_expired),
    beam='beam_failure',mob='t304_expired',rlm='dl_rlm_expired',rrc='rlf')

R.hypothesis('reestablishment-failure',dict(attempts=1,completed=1,access_ok=1,request_seen=1,rejected=0,eligible_cell=1,cell_quality=12,cell_floor=5,capture_verified=1,security_reject=0,context_reject=0,offered=10,delivered=10),
    dict(completed=0,rejected=1,context_reject=1,delivered=0))
R.add('reestablishment-failure',1,lambda x,c:x.completed<x.attempts and x.delivered<x.offered,
    valid=lambda x,c:stages(x,c) and x.offered>0 and x.delivered<=x.offered,
    rrc='attempts:n completed:n',service='offered:n delivered:n')
R.add('reestablishment-failure',2,lambda x,c:x.access_ok and x.request_seen and x.rejected and x.completed<x.attempts,
    valid=lambda x,c:stages(x,c) and x.rejected<=x.request_seen<=x.access_ok and not(x.rejected and x.completed),
    rach='access_ok',rrc='attempts:n completed:n request_seen rejected')
R.add('reestablishment-failure',3,lambda x,c:x.eligible_cell and x.cell_quality>=x.cell_floor and x.access_ok and x.rejected and (x.security_reject or x.context_reject),
    valid=lambda x,c:x.capture_verified and x.security_reject+x.context_reject<=x.rejected,
    measurement='capture_verified',rach='access_ok',rf='eligible_cell cell_quality:db cell_floor:db',rrc='rejected security_reject context_reject')

R.hypothesis('rlf-no-viable-neighbor',dict(rlf=0,eligible_candidates=4,measured_candidates=4,viable_candidates=2,survey_candidates=4,survey_viable=2,matched_region=1,scan_complete=1,relation_complete=1,restricted_candidates=0,coverage_complete=1),
    dict(rlf=1,viable_candidates=0,survey_viable=0))
R.add('rlf-no-viable-neighbor',1,lambda x,c:x.rlf and not x.viable_candidates,
    valid=lambda x,c:0<x.eligible_candidates==x.measured_candidates and x.viable_candidates<=x.measured_candidates,
    mevent='measured_candidates:n',rf='viable_candidates:n',rlm='rlf',topo='eligible_candidates:n')
R.add('rlf-no-viable-neighbor',2,lambda x,c:x.matched_region and not(x.viable_candidates or x.survey_viable),
    valid=lambda x,c:0<x.measured_candidates==x.survey_candidates and x.viable_candidates<=x.measured_candidates and x.survey_viable<=x.survey_candidates,
    mevent='measured_candidates:n',rf='viable_candidates:n',spatial='matched_region',survey='survey_candidates:n survey_viable:n')
R.add('rlf-no-viable-neighbor',3,lambda x,c:x.relation_complete and not x.restricted_candidates and not x.viable_candidates,
    valid=lambda x,c:x.scan_complete and x.coverage_complete and 0<x.eligible_candidates==x.measured_candidates and x.viable_candidates<=x.measured_candidates,
    conf='restricted_candidates:n',measurement='coverage_complete',mevent='scan_complete measured_candidates:n viable_candidates:n',topo='relation_complete eligible_candidates:n')
FAMILY=R.family

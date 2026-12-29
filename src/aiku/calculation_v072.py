"""Scoped delay budget observations and rate/tail/deadline accounting."""
from .qos_calculation import *
from .calculation_v071 import R as previous
R=Registry(72,previous)
R.hypothesis('pdb-exceedance',dict(eligible=10,over_budget=1,unknown=0,budget_ms=50,profile_verified=1,boundary_matched=1,conforming=1),dict(over_budget=8))
R.add('pdb-exceedance',1,lambda x,c:x.over_budget/x.eligible>=c.deficit_increase,valid=lambda x,c:x.eligible>=c.min_events and x.over_budget<=x.eligible and not x.unknown and x.budget_ms>0 and x.profile_verified and x.boundary_matched and x.conforming,pkt='eligible:n over_budget:n unknown:n boundary_matched conforming',qclass='budget_ms:ms profile_verified',metrics={'mean_budget_exceedance_share':('fraction',lambda x,c:x.over_budget/x.eligible)})

R.hypothesis('rate-denominator',dict(unique_bytes=125000,reported_bytes=125000,active_seconds=1,reported_seconds=1,independent_bytes=125000,qualified_seconds=1,definition_verified=1,scope_matched=1,demand_matched=1,cap_limited=0,actual_service_changed=0,duplicate_unreconciled=0,interval_complete=1),dict(reported_seconds=2))
RD='unique_bytes:n active_seconds:s reported_bytes:n reported_seconds:s'
def rate_denom_valid(x,c):return rate_valid(x,c) and x.unique_bytes>0 and x.reported_seconds>0 and x.reported_seconds<=c.bin_seconds and x.definition_verified and x.scope_matched
def rate_denom_gap(x,c):return abs(8*x.reported_bytes/x.reported_seconds-measured_rate(x,c))/measured_rate(x,c)>=c.deficit_increase
R.add('rate-denominator',1,rate_denom_gap,valid=rate_denom_valid,measurement='definition_verified',qclass='scope_matched',rate=RD)
R.add('rate-denominator',2,rate_denom_gap,valid=lambda x,c:rate_denom_valid(x,c) and x.unique_bytes==x.independent_bytes and x.active_seconds==x.qualified_seconds,flow='independent_bytes:n',measurement='definition_verified scope_matched qualified_seconds:s',rate=RD)
R.add('rate-denominator',3,lambda x,c:x.demand_matched and not(x.cap_limited or x.actual_service_changed or x.duplicate_unreconciled),valid=lambda x,c:x.interval_complete,demand='demand_matched actual_service_changed',measurement='interval_complete',pdcp='duplicate_unreconciled',qos='cap_limited')

SAMPLES=' '.join('delay'+str(i)+':ms' for i in range(10))
R.hypothesis('tail-statistic-mix',dict(**{'delay'+str(i):10 for i in range(9)},delay9=100,reported_tail=10,count=10,independent_count=10,estimator_verified=1,population_matched=1,true_tail_increase=0,composition_changed=0,clock_error_ms=1,capture_complete=1),dict(reported_tail=100))
def p90(x,c):return sorted(getattr(x,'delay'+str(i)) for i in range(10))[8]
def tail_gap(x,c):return abs(x.reported_tail-p90(x,c))>c.timing_tolerance_ms
def tail_valid(x,c):return x.count==10 and x.estimator_verified and x.population_matched
R.add('tail-statistic-mix',1,tail_gap,valid=tail_valid,measurement='reported_tail:ms estimator_verified population_matched',pkt=SAMPLES+' count:n',metrics={'mean_reconstructed_nearest_rank_p90':('ms',p90)})
R.add('tail-statistic-mix',2,tail_gap,valid=lambda x,c:tail_valid(x,c) and x.count==x.independent_count,measurement='reported_tail:ms estimator_verified population_matched independent_count:n',pkt=SAMPLES+' count:n')
R.add('tail-statistic-mix',3,lambda x,c:not(x.true_tail_increase or x.composition_changed),valid=lambda x,c:x.capture_complete and x.estimator_verified and x.clock_error_ms<=c.timing_tolerance_ms,measurement='capture_complete estimator_verified',pkt='true_tail_increase',qclass='composition_changed',sync='clock_error_ms:ms')

R.hypothesis('deadline-accounting',dict(eligible=10,timely=6,late=2,lost=2,unknown=0,reported_violations=4,include_late=1,definition_verified=1,profile_verified=1,independent_timely=6,independent_late=2,independent_lost=2,receiver_discard=0,network_loss_doublecount=0,capture_complete=1),dict(reported_violations=8))
def deadline_expected(x,c):return x.lost+x.late*x.include_late
def deadline_valid(x,c):return observed_packets(x,c) and x.reported_violations<=x.eligible and x.definition_verified and x.profile_verified
def deadline_gap(x,c):return abs(x.reported_violations-deadline_expected(x,c))/x.eligible>=c.deficit_increase
R.add('deadline-accounting',1,deadline_gap,valid=deadline_valid,measurement='reported_violations:n definition_verified',pkt=PACKET,qclass='include_late profile_verified')
R.add('deadline-accounting',2,deadline_gap,valid=lambda x,c:deadline_valid(x,c) and (x.timely,x.late,x.lost)==(x.independent_timely,x.independent_late,x.independent_lost),pkt=PACKET+' reported_violations:n independent_timely:n independent_late:n independent_lost:n',qclass='include_late profile_verified definition_verified',metrics={'mean_expected_violation_count':('count',deadline_expected)})
R.add('deadline-accounting',3,lambda x,c:not(x.receiver_discard or x.network_loss_doublecount),valid=lambda x,c:x.capture_complete,measurement='capture_complete',pkt='network_loss_doublecount',queue='receiver_discard')
FAMILY=R.family

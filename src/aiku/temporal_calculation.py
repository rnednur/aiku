"""Temporal evidence: typed, scope-matched synthetic observations, not decision policy."""
from .geo_calculation import *
from .mc_calculation import _field
from .reliability_calculation import Registry as BaseRegistry
from .calculation import _require,_q
# Separate symptom populations use exactly the registered logical source contracts.
SYMPTOMS={
 'service':('service','temporal'),
 'alarm':('alarms','temporal'),
 'measurement':('measurement','temporal'),
 'forecast':('forecast','temporal'),
 'business':('business','policy','temporal'),
}
class Registry(BaseRegistry):
    def __init__(self,version,previous=None):
        super().__init__(version,previous)
        self.symptoms={} if previous is None else dict(previous.symptoms)
        if previous is None:
            self.groups.clear();self.rules.clear();self.keys.clear();self.calculators.clear();self.defs.clear()
            self.fields={'ctx':{'comparison_eligible':('flag','bool'),'baseline_approved':('flag','bool')}}
            self.criteria['rf_drop_db']=5
            for kind,codes in SYMPTOMS.items():
                self.add_group('anomaly'+kind,None,all_valid,{},**{c:c+'_eligible_count:n '+c+'_adverse_count:n' for c in codes})
    def calculate(self,b,op):
        if not op.startswith('anomaly'):return super().calculate(b,op)
        b.context('current','baseline',baseline_normal=True)
        results=[]
        for cur,ref in zip(self.rows(b,op,'current'),self.rows(b,op,'baseline')):
            _require(all(cur[k]==ref[k] for k in ('id','sample_id','anchor','cohort_context','resource_context','procedure_context')),'baseline comparison identity mismatch')
            delta={}
            for src in self.groups[op]:
                rates=[]
                for row in (cur,ref):
                    a,n=row[src+'_adverse_count'],row[src+'_eligible_count']
                    _require(all(t>0 and 0<=u<=t for u,t in zip(a,n)),'invalid temporal eligible ledger')
                    rates.append(Fraction(sum(a),sum(n)))
                delta[src]=rates[0]-rates[1]
            results.append((max(delta.values())>=_q(b.criteria['deficit_increase']),{k+'_adverse_share_change':m(v) for k,v in delta.items()}))
        return sustain(b,[r[0] for r in results],[r[1] for r in results])
    @property
    def family(self):
        f=super().family
        f['target_map']={(u.replace('nr.rel.','time.int.'),e):'anomaly'+self.symptoms[u.removeprefix('nr.rel.')] if e=='symptom' else op
                         for (u,e),op in f['target_map'].items() if e=='symptom' or op in self.groups}
        f['calculator_prefix']='synthetic.calculator.temporal.'
        f['metrics']={op:'temporal_anomaly_observed' if op.startswith('anomaly') else 'temporal_'+op for op in self.groups}
        return f
def temporal_register(r,slug,symptom,*stages):
    r.symptoms[slug]=symptom
    register(r,slug,*stages)

def WindowGap(source,context):
    """Count ledger: one fine window is adverse while pooled qualified rate is healthy."""
    fs=tuple(_field(s+':'+k,'n',n,a) for s,k,n,a in ((source,'fine_failed',1,8),(source,'fine_eligible',10,10),(context,'other_failed',1,1),(context,'other_eligible',90,90)))
    def valid(x,c):return min(x.fine_eligible,x.other_eligible)>=c.min_events and x.fine_failed<=x.fine_eligible and x.other_failed<=x.other_eligible
    def fine(x,c):return Fraction(x.fine_failed,x.fine_eligible)
    def pooled(x,c):return Fraction(x.fine_failed+x.other_failed,x.fine_eligible+x.other_eligible)
    return Clause(fs,lambda x,c:fine(x,c)>=_q(c.adverse_floor) and pooled(x,c)<_q(c.deficit_increase),valid,{'fine_failure_share':('fraction',fine),'pooled_failure_share':('fraction',pooled)})

def WeightedRate(counts,reported):
    """Compare pooled numerator/denominator against the reported estimand."""
    fs=tuple(_field(s+':'+k,t,n,a) for s,k,t,n,a in ((counts,'first_failed','n',1,1),(counts,'first_eligible','n',10,10),(counts,'second_failed','n',81,81),(counts,'second_eligible','n',90,90),(reported,'reported_fraction','f',.82,.5)))
    def valid(x,c):return min(x.first_eligible,x.second_eligible)>=c.min_events and x.first_failed<=x.first_eligible and x.second_failed<=x.second_eligible
    def pooled(x,c):return Fraction(x.first_failed+x.second_failed,x.first_eligible+x.second_eligible)
    return Clause(fs,lambda x,c:abs(_q(x.reported_fraction)-pooled(x,c))>=_q(c.deficit_increase),valid,{'pooled_failure_fraction':('fraction',pooled),'reported_minus_pooled':('fraction',lambda x,c:_q(x.reported_fraction)-pooled(x,c))})

def CounterDiscontinuity(observation,continuity):
    fs=tuple(_field(s+':'+k,'n',n,a) for s,k,n,a in ((observation,'prior_count',100,990),(observation,'current_count',150,10),(observation,'reported_delta',50,980),(continuity,'modulus',1000,1000)))
    def valid(x,c):return 0<x.modulus and max(x.prior_count,x.current_count)<x.modulus
    def delta(x,c):return (x.current_count-x.prior_count)%x.modulus
    return Clause(fs,lambda x,c:x.current_count<x.prior_count and abs(x.reported_delta-delta(x,c))>=c.min_events,valid,{'wrap_adjusted_delta':('count',delta),'reported_delta_error':('count',lambda x,c:x.reported_delta-delta(x,c))})

def Trend(source,context):
    fs=tuple(_field(s+':'+k,'f',n,a) for s,k,n,a in ((source,'early_success',.9,.9),(source,'middle_success',.9,.65),(source,'late_success',.9,.4),(context,'reference_success',.9,.9)))
    return Clause(fs,lambda x,c:x.early_success>x.middle_success>x.late_success and _q(x.reference_success)-_q(x.late_success)>=_q(c.deficit_increase),all_valid,{'success_share_erosion':('fraction',lambda x,c:_q(x.early_success)-_q(x.late_success))})

def Step(source,context):
    fs=tuple(_field(s+':'+k,'f',n,a) for s,k,n,a in ((context,'before_success',.9,.9),(source,'after_first',.9,.4),(source,'after_second',.9,.4),(source,'after_third',.9,.4)))
    def gap(x,c):return min(_q(x.before_success)-_q(getattr(x,k)) for k in ('after_first','after_second','after_third'))
    return Clause(fs,lambda x,c:gap(x,c)>=_q(c.deficit_increase),all_valid,{'minimum_sustained_step':('fraction',gap)})

def Period(source,context):
    """Three distinct observed episodes, separated by verified healthy recovery.
    Timestamp gaps are matched to a prespecified cadence within uncertainty."""
    fs=tuple(_field(s+':'+k,t,n,a) for s,k,t,n,a in ((source,'first_start','sec',10,10),(source,'second_start','sec',40,70),(source,'third_start','sec',120,130),(context,'declared_period','sec',60,60),(context,'uncertainty_s','sec',5,5)))
    def valid(x,c):return 0<=x.first_start<x.second_start<x.third_start<=c.bin_seconds and 0<=x.uncertainty_s<x.declared_period/2
    def deviation(x,c):return max(abs(x.second_start-x.first_start-x.declared_period),abs(x.third_start-x.second_start-x.declared_period))
    return Clause(fs,lambda x,c:deviation(x,c)<=x.uncertainty_s,valid,{'maximum_period_deviation_seconds':('s',deviation)})

def Lag(source,context):
    fs=tuple(_field(s+':'+k,'sec',n,a) for s,k,n,a in ((source,'earlier_event',30,30),(source,'later_event',30,90),(context,'clock_uncertainty_s',5,5),(context,'max_justified_lag_s',120,120)))
    def lag(x,c):return x.later_event-x.earlier_event
    return Clause(fs,lambda x,c:x.clock_uncertainty_s<lag(x,c)<=x.max_justified_lag_s,lambda x,c:0<=x.earlier_event<=x.later_event<=c.bin_seconds and 0<=x.clock_uncertainty_s<x.max_justified_lag_s,{'qualified_lag_seconds':('s',lag)})

def ChangeContrast(service,comparison,improve=False):
    """Pre/post difference-in-differences; association only, no causal claim."""
    vals=((.5,.5,.5,.5),(.5,.9,.5,.5)) if improve else ((.9,.9,.9,.9),(.9,.4,.9,.9))
    fs=tuple(_field(s+':'+k,'f',n,a) for s,k,n,a in zip((service,service,comparison,comparison),('treated_before','treated_after','control_before','control_after'),*vals))
    def dd(x,c):return (_q(x.treated_after)-_q(x.treated_before))-(_q(x.control_after)-_q(x.control_before))
    return Clause(fs,lambda x,c:(dd(x,c) if improve else -dd(x,c))>=_q(c.deficit_increase),all_valid,{'comparator_adjusted_success_change':('fraction',dd)})

def WarningError(forecast,service,miss=False):
    """Matured complete true event/warning ledger; unknown and prevented outcomes are not errors."""
    fs=tuple(_field(s+':'+k,'n',n,a) for s,k,n,a in ((forecast,'qualified_warnings',10,2 if miss else 8),(service,'confirmed_events',10,8 if miss else 2),(service,'matched_true_positives',10,2),(service,'eligible_targets',10,10),(service,'unresolved_targets',0,0)))
    def valid(x,c):return x.eligible_targets>=c.min_events and not x.unresolved_targets and 0<=x.matched_true_positives<=min(x.qualified_warnings,x.confirmed_events) and x.qualified_warnings+x.confirmed_events-x.matched_true_positives<=x.eligible_targets
    def errors(x,c):return (x.confirmed_events if miss else x.qualified_warnings)-x.matched_true_positives
    return Clause(fs,lambda x,c:Fraction(errors(x,c),x.eligible_targets)>=_q(c.deficit_increase),valid,{'error_share_of_eligible_targets':('fraction',lambda x,c:Fraction(errors(x,c),x.eligible_targets))})

def Calibration(forecast,comparison):
    fs=tuple(_field(s+':'+k,t,n,a) for s,k,t,n,a in ((forecast,'predicted_probability','f',.8,.8),(comparison,'realized_events','n',80,30),(comparison,'matured_targets','n',100,100)))
    def valid(x,c):return x.matured_targets>=c.min_events and x.realized_events<=x.matured_targets
    def delta(x,c):return Fraction(x.realized_events,x.matured_targets)-_q(x.predicted_probability)
    return Clause(fs,lambda x,c:abs(delta(x,c))>=_q(c.deficit_increase),valid,{'observed_minus_forecast_probability':('fraction',delta)})

def Skill(forecast,comparison):
    """Matched Brier losses on the same completed holdout (lower is better)."""
    fs=tuple(_field(s+':'+k,'f',n,a) for s,k,n,a in ((forecast,'forecast_brier',.1,.3),(comparison,'reference_brier',.25,.25)))
    return Clause(fs,lambda x,c:x.forecast_brier>=x.reference_brier,all_valid,{'incremental_brier_loss':('fraction',lambda x,c:_q(x.forecast_brier)-_q(x.reference_brier))})

def ForecastHorizon(forecast,measurement):
    fs=tuple(_field(s+':'+k,'sec',n,a) for s,k,n,a in ((forecast,'target_start_s',60,60),(forecast,'target_end_s',120,120),(measurement,'observed_start_s',60,120),(measurement,'observed_end_s',120,180)))
    return Clause(fs,lambda x,c:(x.target_start_s,x.target_end_s)!=(x.observed_start_s,x.observed_end_s),lambda x,c:0<=x.target_start_s<x.target_end_s and 0<=x.observed_start_s<x.observed_end_s,{'horizon_start_offset_seconds':('s',lambda x,c:x.observed_start_s-x.target_start_s)})

def Leakage(forecast,comparison):
    fs=tuple(_field(s+':'+k,'sec',n,a) for s,k,n,a in ((forecast,'feature_available_s',30,90),(comparison,'origin_s',60,60)))
    return Clause(fs,lambda x,c:x.feature_available_s>x.origin_s,all_valid,{'post_origin_feature_offset_seconds':('s',lambda x,c:x.feature_available_s-x.origin_s)})

def RankUnstable(scenario,policy):
    fs=tuple(_field(s+':'+k,'f',n,a) for s,k,n,a in ((scenario,'candidate_a_low',.7,.2),(scenario,'candidate_a_high',.9,.9),(policy,'candidate_b_low',.4,.4),(policy,'candidate_b_high',.6,.6)))
    def valid(x,c):return x.candidate_a_low<=x.candidate_a_high and x.candidate_b_low<=x.candidate_b_high
    return Clause(fs,lambda x,c:x.candidate_a_low<x.candidate_b_high and x.candidate_a_high>x.candidate_b_low,valid,{'overlap_in_qualified_score_range':('fraction',lambda x,c:max(0,min(x.candidate_a_high,x.candidate_b_high)-max(x.candidate_a_low,x.candidate_b_low)))})

def TailGap(measurement,pkt):
    fs=tuple(_field(s+':'+k,'ms',n,a) for s,k,n,a in ((measurement,'median_ms',25,25),(measurement,'reference_median_ms',25,25),(pkt,'upper_tail_ms',50,100),(pkt,'reference_upper_tail_ms',50,50)))
    return Clause(fs,lambda x,c:abs(x.median_ms-x.reference_median_ms)<=c.timing_tolerance_ms and (x.upper_tail_ms-x.reference_upper_tail_ms)/x.reference_upper_tail_ms>=c.deficit_increase,
                  lambda x,c:0<x.reference_upper_tail_ms and x.median_ms<=x.upper_tail_ms and x.reference_median_ms<=x.reference_upper_tail_ms,{'tail_excess_ms':('ms',lambda x,c:x.upper_tail_ms-x.reference_upper_tail_ms)})

def FractionRise(current,reference):
    a,b=_field(current,'f',.3,.8),_field(reference,'f',.3,.3);n,d=a[1],b[1]
    def delta(x,c):return _q(getattr(x,n))-_q(getattr(x,d))
    return Clause((a,b),lambda x,c:delta(x,c)>=_q(c.deficit_increase),all_valid,{n+'_increase':('fraction',delta)})

def Increase(current,reference,kind='fwa_rate'):
    a,b=_field(current,kind,100,180),_field(reference,kind,100,100);n,d=a[1],b[1]
    def delta(x,c):return (getattr(x,n)-getattr(x,d))/getattr(x,d)
    return Clause((a,b),lambda x,c:delta(x,c)>=c.deficit_increase,lambda x,c:getattr(x,d)>0,{n+'_relative_increase':('fraction',delta)})

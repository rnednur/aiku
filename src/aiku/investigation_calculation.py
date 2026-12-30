"""Investigation intelligence over qualified synthetic case, candidate and trace ledgers.

No query scheduling, collection, case mutations, escalation execution or learning
promotion. These are evidence predicates for independent review.
"""
from .site_energy_calculation import *
from .mc_calculation import _field
from .reliability_calculation import Registry as BaseRegistry
from .calculation import _require,_q
HISTORICAL={'silent-trigger-gap','duplicate-investigation','contradictory-evidence','route-access-gap',
            'budget-exhaustion','priority-uncertainty','protected-scope','review-escalation','stop-premature','feedback-trace-gap'}
class Registry(BaseRegistry):
    def __init__(self,version,previous=None):
        super().__init__(version,previous)
        if previous is None:
            self.groups.clear();self.rules.clear();self.keys.clear();self.calculators.clear();self.defs.clear()
            self.fields={'ctx':{'comparison_eligible':('flag','bool'),'baseline_approved':('flag','bool')}}
            self.criteria['rf_drop_db']=5
            self.add_group('anomaly',None,all_valid,{},case='eligible_count:n adverse_count:n',evidence='eligible_count:n adverse_count:n')
    def calculate(self,b,op):
        if op!='anomaly':return super().calculate(b,op)
        b.context('current','baseline',baseline_normal=True)
        results=[]
        for cur,ref in zip(self.rows(b,op,'current'),self.rows(b,op,'baseline')):
            _require(all(cur[k]==ref[k] for k in ('id','sample_id','anchor','cohort_context','resource_context','procedure_context')),'baseline comparison identity mismatch')
            delta={}
            for src in ('case','evidence'):
                rates=[]
                for row in (cur,ref):
                    a,n=row[src+'_adverse_count'],row[src+'_eligible_count']
                    _require(all(t>0 and 0<=u<=t for u,t in zip(a,n)),'invalid eligible case/evidence discrepancy ledger')
                    rates.append(Fraction(sum(a),sum(n)))
                delta[src]=rates[0]-rates[1]
            results.append((max(delta.values())>=_q(b.criteria['deficit_increase']),{k+'_adverse_share_change':m(v) for k,v in delta.items()}))
        return sustain(b,[r[0] for r in results],[r[1] for r in results])
    @property
    def family(self):
        f=super().family
        f['target_map']={(u.replace('nr.rel.','invest.int.'),e):op for (u,e),op in f['target_map'].items() if u.removeprefix('nr.rel.') not in HISTORICAL}
        f['calculator_prefix']='synthetic.calculator.investigation.'
        f['metrics']={op:'investigation_review_gap_observed' if op=='anomaly' else 'investigation_'+op for op in self.groups}
        return f

def CandidateLedger(candidate,evidence,all_refuted=False):
    """Explicit tri-state candidate partition; neither unknown nor absent is false."""
    fs=tuple(_field(s+':'+k,'n',n,a) for s,k,n,a in (
        (candidate,'applicable_candidates',10,10),(evidence,'supported_candidates',8,0 if all_refuted else 7),
        (evidence,'refuted_candidates',1,10 if all_refuted else 2),(evidence,'unresolved_candidates',1,0 if all_refuted else 1)))
    def valid(x,c):return x.applicable_candidates>=c.min_events and x.supported_candidates+x.refuted_candidates+x.unresolved_candidates==x.applicable_candidates
    def condition(x,c):return x.refuted_candidates==x.applicable_candidates and not x.unresolved_candidates if all_refuted else x.refuted_candidates>=2
    return Clause(fs,condition,valid,{'qualified_refuted_share':('fraction',lambda x,c:Fraction(x.refuted_candidates,x.applicable_candidates)),
                                    'unresolved_candidate_share':('fraction',lambda x,c:Fraction(x.unresolved_candidates,x.applicable_candidates))})

def NecessaryPredicate(evidence,hypothesis):
    fs=tuple(_field(s+':'+k,'n',n,a) for s,k,n,a in (
      (hypothesis,'required_predicates',10,10),(evidence,'qualified_true',9,8),
      (evidence,'qualified_false',0,1),(evidence,'unknown_predicates',1,1)))
    def valid(x,c):return x.required_predicates>0 and x.qualified_true+x.qualified_false+x.unknown_predicates==x.required_predicates
    return Clause(fs,lambda x,c:x.qualified_false>0,valid,{'explicit_false_predicates':('count',lambda x,c:x.qualified_false),'unknown_predicates':('count',lambda x,c:x.unknown_predicates)})

def DecisionValue(evidence,hypothesis):
    """Known decision-relevant unresolved required predicates versus planned new checks."""
    fs=tuple(_field(s+':'+k,'n',n,a) for s,k,n,a in (
      (hypothesis,'unresolved_discriminators',10,10),(evidence,'planned_checks',10,10),
      (evidence,'distinct_new_discriminators',10,2),(evidence,'repeat_or_redundant_checks',0,8)))
    def valid(x,c):return x.unresolved_discriminators>0 and x.planned_checks>0 and x.distinct_new_discriminators<=x.unresolved_discriminators and x.distinct_new_discriminators+x.repeat_or_redundant_checks<=x.planned_checks
    return Clause(fs,lambda x,c:Fraction(x.distinct_new_discriminators,x.unresolved_discriminators)<=1-_q(c.adverse_floor),valid,{'unresolved_discriminator_coverage':('fraction',lambda x,c:Fraction(x.distinct_new_discriminators,x.unresolved_discriminators))})

def Before(now,ready):
    """Elapsed seconds relative to common declared timing anchor; no timer operation."""
    a,b=_field(now,'sec',90,30),_field(ready,'sec',60,60);n,d=a[1],b[1]
    return Clause((a,b),lambda x,c:getattr(x,n)<getattr(x,d),all_valid,{n+'_seconds_until_eligible':('s',lambda x,c:getattr(x,d)-getattr(x,n))})

def AgeExpired(evidence,context):
    fs=tuple(_field(s+':'+k,'sec',n,a) for s,k,n,a in ((evidence,'observation_age_s',30,120),(context,'predicate_max_age_s',60,60)))
    return Clause(fs,lambda x,c:x.observation_age_s>x.predicate_max_age_s,lambda x,c:x.predicate_max_age_s>0,{'age_excess_seconds':('s',lambda x,c:x.observation_age_s-x.predicate_max_age_s)})

def TriggerCriterion(forecast,trigger):
    a,b=_field(forecast+':forecast_risk','f',.3,.8),_field(trigger+':external_review_threshold','f',.6,.6)
    return Clause((a,b),lambda x,c:x.forecast_risk>x.external_review_threshold,lambda x,c:0<x.external_review_threshold<1,{'risk_minus_review_threshold':('fraction',lambda x,c:_q(x.forecast_risk)-_q(x.external_review_threshold))})

def TriggerResolved(service,temporal):
    fs=tuple(_field(s+':'+k,'n',n,a) for s,k,n,a in ((service,'trigger_failed',70,70),(service,'trigger_eligible',100,100),
        (service,'followup_failed',70,0),(service,'followup_eligible',100,100),(temporal,'unresolved_followup',0,0)))
    def valid(x,c):return min(x.trigger_eligible,x.followup_eligible)>=c.min_events and x.trigger_failed<=x.trigger_eligible and x.followup_failed+x.unresolved_followup<=x.followup_eligible and not x.unresolved_followup
    def delta(x,c):return Fraction(x.trigger_failed,x.trigger_eligible)-Fraction(x.followup_failed,x.followup_eligible)
    return Clause(fs,lambda x,c:delta(x,c)>=_q(c.deficit_increase) and x.followup_failed==0,valid,{'confirmed_qualified_recovery_share':('fraction',delta)})

def QueueAge(case,policy):
    fs=tuple(_field(s+':'+k,t,n,a) for s,k,t,n,a in ((case,'age_first_s','sec',30,100),(case,'age_second_s','sec',60,150),(policy,'approved_age_bound_s','sec',90,90)))
    def valid(x,c):return 0<=x.age_first_s<=x.age_second_s and x.approved_age_bound_s>0
    return Clause(fs,lambda x,c:x.age_first_s>x.approved_age_bound_s and x.age_second_s>x.approved_age_bound_s,valid,{'latest_age_excess_s':('s',lambda x,c:x.age_second_s-x.approved_age_bound_s)})

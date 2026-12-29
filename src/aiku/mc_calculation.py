"""Typed, independently joined NR multi-connectivity evidence.
All fields are normalized synthetic observations, not vendor counter mappings.
"""
from dataclasses import dataclass,field
from fractions import Fraction
from .voice_calculation import Registry as VoiceRegistry
from .voice_calculation import *
from .calculation import _require,_q
T.update(bytes=('bytes','integer_vector'),prb=('prb_symbol','integer_vector'))

class Registry(VoiceRegistry):
    def __init__(self,version,previous=None):
        super().__init__(version,previous)
        if previous is None:
            self.groups.clear();self.rules.clear();self.keys.clear();self.calculators.clear();self.defs.clear()
            self.fields={'ctx':{'comparison_eligible':('flag','bool'),'baseline_approved':('flag','bool')}}
            self.add_group('anomaly',None,all_valid,{},mclink='eligible_count:n adverse_count:n',service='eligible_count:n adverse_count:n')
    def calculate(self,b,op):
        if op!='anomaly':
            if op.startswith(('ul_ca_eligibility_','ul_shared_power_')):
                _require(b.scope['direction']=='UL','UL-only mechanism outside direction applicability')
            return super().calculate(b,op)
        b.context('current','baseline',baseline_normal=True)
        results=[]
        for cur,ref in zip(self.rows(b,op,'current'),self.rows(b,op,'baseline')):
            _require(all(cur[k]==ref[k] for k in ('id','sample_id','anchor','cohort_context','resource_context','procedure_context')),'baseline comparison identity mismatch')
            delta={}
            for src in ('mclink','service'):
                rates=[]
                for row in (cur,ref):
                    a,n=row[src+'_adverse_count'],row[src+'_eligible_count']
                    _require(all(t>0 and 0<=u<=t for u,t in zip(a,n)),'invalid multiconnectivity discrepancy ledger')
                    rates.append(Fraction(sum(a),sum(n)))
                delta[src]=rates[0]-rates[1]
            results.append((max(delta.values())>=_q(b.criteria['deficit_increase']),{k+'_adverse_share_change':m(v) for k,v in delta.items()}))
        return sustain(b,[r[0] for r in results],[r[1] for r in results])
    @property
    def family(self):
        f=super().family
        f['target_map']={(u.replace('ims.voice.','nr.mc.'),e):op for (u,e),op in f['target_map'].items()}
        f['calculator_prefix']='synthetic.calculator.mc.'
        f['metrics']={op:'mc_anomaly_observed' if op=='anomaly' else 'mc_'+op for op in self.groups}
        return f

@dataclass
class Clause:
    fields: tuple
    test: object
    valid: object=all_valid
    measures: dict=field(default_factory=dict)

def _field(ref,kind,normal,active):
    code,name=ref.split(':')
    return code,name,kind,normal,active

def F(ref,normal=0,adverse=1):
    """Observed binary state/event, not an inferred absence."""
    f=_field(ref,'b',normal,adverse);k=f[1]
    return Clause((f,),lambda x,c:getattr(x,k)==adverse)

def Q(ref):
    """Required independently verified applicability or context; missing/false -> unknown."""
    f=_field(ref,'b',1,1);k=f[1]
    return Clause((f,),all_valid,lambda x,c:getattr(x,k)==1)

def X(ref):
    """Explicit alternative explanation; present -> refute discriminator."""
    f=_field(ref,'b',0,0);k=f[1]
    return Clause((f,),lambda x,c:getattr(x,k)==0)

def Low(num,den,kind='n',normal=10,active=2,total=10):
    """Qualified useful/eligible fraction; denominator and count bounds checked."""
    a=_field(num,kind,normal,active);b=_field(den,kind,total,total);n,d=a[1],b[1]
    def val(x,c):return getattr(x,d)>=c.min_events and getattr(x,n)<=getattr(x,d)
    return Clause((a,b),lambda x,c:getattr(x,n)/getattr(x,d)<=1-c.adverse_floor,val,
        {n+'_fraction':('fraction',lambda x,c:getattr(x,n)/getattr(x,d))})

def High(num,den,kind='n',normal=0,active=7,total=10):
    """Known adverse/eligible fraction, not an absent-counter heuristic."""
    a=_field(num,kind,normal,active);b=_field(den,kind,total,total);n,d=a[1],b[1]
    def val(x,c):return getattr(x,d)>=c.min_events and getattr(x,n)<=getattr(x,d)
    return Clause((a,b),lambda x,c:getattr(x,n)/getattr(x,d)>=c.deficit_increase,val,
        {n+'_fraction':('fraction',lambda x,c:getattr(x,n)/getattr(x,d))})

def Delay(current,reference):
    """Comparable known completed timing pairs, measured in ms."""
    a=_field(current,'ms',20,100);b=_field(reference,'ms',20,20);n,d=a[1],b[1]
    return Clause((a,b),lambda x,c:getattr(x,n)-getattr(x,d)>c.timing_tolerance_ms,
        lambda x,c:max(getattr(x,n),getattr(x,d))<=c.bin_seconds*1000,
        {n+'_delta':('ms',lambda x,c:getattr(x,n)-getattr(x,d))})

def Drop(current,reference,kind='n',normal=100,active=40):
    """Relative deterioration against a comparable same-unit reference."""
    a=_field(current,kind,normal,active);b=_field(reference,kind,normal,normal);n,d=a[1],b[1]
    return Clause((a,b),lambda x,c:(getattr(x,d)-getattr(x,n))/getattr(x,d)>=c.deficit_increase,
        lambda x,c:getattr(x,d)>0,{n+'_relative_drop':('fraction',lambda x,c:(getattr(x,d)-getattr(x,n))/getattr(x,d))})

def Excess(reported,actual,kind='n'):
    """A reported total exceeding independently reconstructed unique total."""
    a=_field(reported,kind,100,180);b=_field(actual,kind,100,100);n,d=a[1],b[1]
    return Clause((a,b),lambda x,c:(getattr(x,n)-getattr(x,d))/getattr(x,d)>=c.deficit_increase,
        lambda x,c:getattr(x,d)>0,{n+'_relative_excess':('fraction',lambda x,c:(getattr(x,n)-getattr(x,d))/getattr(x,d))})

def Gap(reported,actual,kind='n'):
    """Magnitude of disagreement on matched populations."""
    a=_field(reported,kind,100,180);b=_field(actual,kind,100,100);n,d=a[1],b[1]
    return Clause((a,b),lambda x,c:abs(getattr(x,n)-getattr(x,d))/getattr(x,d)>=c.deficit_increase,
        lambda x,c:getattr(x,d)>0,{n+'_relative_disagreement':('fraction',lambda x,c:abs(getattr(x,n)-getattr(x,d))/getattr(x,d))})

def Utilization():
    """Compare state-conditioned used/eligible resources against reported values."""
    fields=(_field('measurement:reported_used','prb',30,80),_field('measurement:reported_eligible','prb',100,100),
            _field('budget:actual_used','prb',30,30),_field('mclink:actual_eligible','prb',100,100))
    def valid(x,c):return x.reported_eligible>=c.min_events and x.actual_eligible>=c.min_events and x.reported_used<=x.reported_eligible and x.actual_used<=x.actual_eligible
    def diff(x,c):return abs(x.reported_used/x.reported_eligible-x.actual_used/x.actual_eligible)
    return Clause(fields,lambda x,c:diff(x,c)>=c.deficit_increase,valid,{'utilization_disagreement':('fraction',diff)})

def CohortMix(standardized=False):
    """Two common-support strata, using exact successes and pooled stratum weights."""
    fields=tuple(_field('mclink:'+name,'n',normal,active) for name,normal,active in (
        ('a1_n',50,80),('a2_n',50,20),('b1_n',50,20),('b2_n',50,80)))+tuple(
        _field('service:'+name,'n',normal,active) for name,normal,active in (
        ('a1_success',45,72),('a2_success',15,6),('b1_success',45,18),('b2_success',15,24)))
    def valid(x,c):
        return all(getattr(x,s+'_n')>=c.min_events and getattr(x,s+'_success')<=getattr(x,s+'_n') for s in ('a1','a2','b1','b2'))
    def raw(x,c):return (x.a1_success+x.a2_success)/(x.a1_n+x.a2_n)-(x.b1_success+x.b2_success)/(x.b1_n+x.b2_n)
    def std(x,c):
        n=x.a1_n+x.a2_n+x.b1_n+x.b2_n
        return ((x.a1_success/x.a1_n-x.b1_success/x.b1_n)*(x.a1_n+x.b1_n)+(x.a2_success/x.a2_n-x.b2_success/x.b2_n)*(x.a2_n+x.b2_n))/n
    def test(x,c):return abs(raw(x,c))>=c.deficit_increase and (not standardized or abs(raw(x,c))-abs(std(x,c))>=c.deficit_increase)
    return Clause(fields,test,valid,{'raw_mode_success_difference':('fraction',raw),'standardized_mode_success_difference':('fraction',std)})

def register(r,slug,one,two=(),three=()):
    """Join distinct observations on exact event identities; never coerce unknown to zero.
    Each clause declares its owning logical source and actual measurement unit.
    """
    normal={};active={};stages=[]
    for clauses in (one,two,three):
        if isinstance(clauses,Clause):clauses=(clauses,)
        sources={};metrics={}
        for clause in clauses:
            for source,key,kind,n,a in clause.fields:
                if key in normal:_require((normal[key],active[key])==(n,a),'inconsistent cross-predicate fixture '+slug+'/'+key)
                normal[key]=n;active[key]=a
                spec=key+':'+kind
                if spec not in sources.setdefault(source,[]):sources[source].append(spec)
            metrics.update(clause.measures)
        stages.append((clauses,{k:' '.join(v) for k,v in sources.items()},metrics))
    r.hypothesis(slug,normal,active)
    for i,(clauses,sources,metrics) in enumerate(stages,1):
        if not clauses:continue
        r.add(slug,i,lambda x,c,cs=clauses:all(cl.test(x,c) for cl in cs),
              valid=lambda x,c,cs=clauses:all(cl.valid(x,c) for cl in cs),metrics=metrics,**sources)

"""FWA evidence: matched synthetic measurements, exact source and direction scope."""
from .mc_calculation import *
from .mc_calculation import _field
from .voice_calculation import Registry as VoiceRegistry
from .calculation import _require,_q
T.update(fwa_db=('dB','bounded_numeric_vector'),fwa_dbm=('dBm','rsrp'),fwa_rate=('bit/s','bounded_numeric_vector'))
class Registry(VoiceRegistry):
    def __init__(self,version,previous=None):
        super().__init__(version,previous)
        if previous is None:
            self.groups.clear();self.rules.clear();self.keys.clear();self.calculators.clear();self.defs.clear()
            self.criteria['rf_drop_db']=5
            self.fields={'ctx':{'comparison_eligible':('flag','bool'),'baseline_approved':('flag','bool')}}
            self.add_group('anomaly',None,all_valid,{},fwa='eligible_count:n adverse_count:n',service='eligible_count:n adverse_count:n')
    def calculate(self,b,op):
        if op!='anomaly':
            if op.startswith(('ul_resource_starvation_','uplink_power_limited_')):_require(b.scope['direction']=='UL','UL-specific mechanism outside applicable direction')
            if op.startswith('dl_resource_starvation_'):_require(b.scope['direction']=='DL','DL-specific mechanism outside applicable direction')
            return super().calculate(b,op)
        b.context('current','baseline',baseline_normal=True)
        results=[]
        for cur,ref in zip(self.rows(b,op,'current'),self.rows(b,op,'baseline')):
            _require(all(cur[k]==ref[k] for k in ('id','sample_id','anchor','cohort_context','resource_context','procedure_context')),'baseline comparison identity mismatch')
            delta={}
            for src in ('fwa','service'):
                rates=[]
                for row in (cur,ref):
                    a,n=row[src+'_adverse_count'],row[src+'_eligible_count']
                    _require(all(t>0 and 0<=u<=t for u,t in zip(a,n)),'invalid FWA discrepancy ledger')
                    rates.append(Fraction(sum(a),sum(n)))
                delta[src]=rates[0]-rates[1]
            results.append((max(delta.values())>=_q(b.criteria['deficit_increase']),{k+'_adverse_share_change':m(v) for k,v in delta.items()}))
        return sustain(b,[r[0] for r in results],[r[1] for r in results])
    @property
    def family(self):
        f=super().family
        f['target_map']={(u.replace('ims.voice.','fwa.exp.'),e):op for (u,e),op in f['target_map'].items()}
        f['calculator_prefix']='synthetic.calculator.fwa.'
        f['metrics']={op:'fwa_anomaly_observed' if op=='anomaly' else 'fwa_'+op for op in self.groups}
        return f

def RFDrop(current,ref):
    """Difference of matched logarithmic RF measurements; no dBm power summation."""
    a=_field(current,'fwa_dbm',-85,-100);b=_field(ref,'fwa_dbm',-85,-85);n,d=a[1],b[1]
    def delta(x,c):return getattr(x,d)-getattr(x,n)
    return Clause((a,b),lambda x,c:delta(x,c)>=c.rf_drop_db,all_valid,{n+'_drop_db':('dB',delta)})

def ForecastRange(measured,lower,upper):
    """Known outcome outside a comparable, approved forecast interval."""
    fields=(_field(measured,'fwa_rate',80_000_000,20_000_000),_field(lower,'fwa_rate',60_000_000,60_000_000),_field(upper,'fwa_rate',100_000_000,100_000_000))
    a,l,h=[f[1] for f in fields]
    def val(x,c):return 0<getattr(x,l)<=getattr(x,h)
    def gap(x,c):return max(0,getattr(x,l)-getattr(x,a),getattr(x,a)-getattr(x,h))
    return Clause(fields,lambda x,c:gap(x,c)/getattr(x,l)>=c.deficit_increase,val,{'forecast_interval_distance':('bit/s',gap)})

def RateCap(delivered,limit,demand):
    """Observed plateau near an effective positive rate limit and demand above it."""
    fields=(_field(delivered,'fwa_rate',90_000_000,50_000_000),_field(limit,'fwa_rate',50_000_000,50_000_000),_field(demand,'fwa_rate',100_000_000,100_000_000))
    r,l,d=[f[1] for f in fields]
    def dist(x,c):return abs(getattr(x,r)-getattr(x,l))/getattr(x,l)
    return Clause(fields,lambda x,c:dist(x,c)<=c.deficit_increase and getattr(x,d)>getattr(x,l),
      lambda x,c:getattr(x,l)>0 and getattr(x,r)<=getattr(x,d),{'relative_distance_to_cap':('fraction',dist)})

def OutcomeAccounting(reported,known_lost,late,delivered,unresolved,eligible):
    """Compare loss rate only after explicit known outcome partition."""
    refs=(reported,known_lost,late,delivered,unresolved,eligible)
    fields=tuple(_field(r,'n',n,a) for r,n,a in zip(refs,(1,1,3,6,0,10),(4,1,3,6,0,10)))
    r,l,t,d,u,e=[f[1] for f in fields]
    def valid(x,c):return getattr(x,e)>=c.min_events and getattr(x,r)<=getattr(x,e) and getattr(x,l)+getattr(x,t)+getattr(x,d)+getattr(x,u)==getattr(x,e) and not getattr(x,u)
    def delta(x,c):return abs(getattr(x,r)-getattr(x,l))/getattr(x,e)
    return Clause(fields,lambda x,c:delta(x,c)>=c.deficit_increase,valid,{'reported_unique_loss_disagreement':('fraction',delta)})

def CohortMix(count_source,success_source,standardized=False):
    """Two common-support strata; pooled weights remove population mix."""
    fields=tuple(_field(count_source+':'+k,'n',n,a) for k,n,a in (('a1_n',50,80),('a2_n',50,20),('b1_n',50,20),('b2_n',50,80)))+tuple(_field(success_source+':'+k,'n',n,a) for k,n,a in (('a1_success',45,72),('a2_success',15,6),('b1_success',45,18),('b2_success',15,24)))
    def valid(x,c):return all(getattr(x,s+'_n')>=c.min_events and getattr(x,s+'_success')<=getattr(x,s+'_n') for s in ('a1','a2','b1','b2'))
    def raw(x,c):return (x.a1_success+x.a2_success)/(x.a1_n+x.a2_n)-(x.b1_success+x.b2_success)/(x.b1_n+x.b2_n)
    def std(x,c):
        n=x.a1_n+x.a2_n+x.b1_n+x.b2_n
        return ((x.a1_success/x.a1_n-x.b1_success/x.b1_n)*(x.a1_n+x.b1_n)+(x.a2_success/x.a2_n-x.b2_success/x.b2_n)*(x.a2_n+x.b2_n))/n
    return Clause(fields,lambda x,c:abs(raw(x,c))>=c.deficit_increase and (not standardized or abs(raw(x,c))-abs(std(x,c))>=c.deficit_increase),valid,{'raw_success_rate_difference':('fraction',raw),'standardized_success_rate_difference':('fraction',std)})

def RatioMismatch(reported_n,reported_d,unique_n,unique_d):
    fields=tuple(_field(r,'n',n,a) for r,n,a in zip((reported_n,reported_d,unique_n,unique_d),(80,100,80,100),(80,200,80,100)))
    r,d,u,e=[f[1] for f in fields]
    def valid(x,c):return getattr(x,d)>=c.min_events and getattr(x,e)>=c.min_events and getattr(x,r)<=getattr(x,d) and getattr(x,u)<=getattr(x,e)
    def delta(x,c):return abs(getattr(x,r)/getattr(x,d)-getattr(x,u)/getattr(x,e))
    return Clause(fields,lambda x,c:delta(x,c)>=c.deficit_increase,valid,{'denominator_aligned_rate_difference':('fraction',delta)})

def Pressure(used,usable,kind='prb'):
    a=_field(used,kind,3,9);b=_field(usable,kind,10,10);n,d=a[1],b[1]
    def ratio(x,c):return getattr(x,n)/getattr(x,d)
    return Clause((a,b),lambda x,c:ratio(x,c)>=c.adverse_floor,lambda x,c:getattr(x,d)>=c.min_events and getattr(x,n)<=getattr(x,d),{n+'_pressure_fraction':('fraction',ratio)})

"""Typed spatial evidence on qualified, independently normalized aggregate observations.

Geometry, spatial membership and model metadata are prequalified inputs, not a GIS
engine. No individual trajectories, reverse geocoding or suppressed-cell recovery.
"""
from .fwa_calculation import *
from .mc_calculation import _field
from .calculation import _require,_q
from .voice_calculation import Registry as VoiceRegistry
T.update(area=('m2','bounded_numeric_vector'),sec=('s','bounded_numeric_vector'))
class Registry(VoiceRegistry):
    def __init__(self,version,previous=None):
        super().__init__(version,previous)
        if previous is None:
            self.groups.clear();self.rules.clear();self.keys.clear();self.calculators.clear();self.defs.clear()
            self.criteria['rf_drop_db']=5
            self.fields={'ctx':{'comparison_eligible':('flag','bool'),'baseline_approved':('flag','bool')}}
            self.add_group('anomaly',None,all_valid,{},exposure='eligible_count:n adverse_count:n',geoqual='eligible_count:n adverse_count:n',service='eligible_count:n adverse_count:n')
    def calculate(self,b,op):
        if op!='anomaly':
            if op.startswith(('ul_throughput_residual_','uplink_spatial_gap_')):_require(b.scope['direction']=='UL','UL-specific mechanism outside applicable direction')
            if op.startswith('dl_throughput_residual_'):_require(b.scope['direction']=='DL','DL-specific mechanism outside applicable direction')
            return super().calculate(b,op)
        b.context('current','baseline',baseline_normal=True)
        results=[]
        for cur,ref in zip(self.rows(b,op,'current'),self.rows(b,op,'baseline')):
            _require(all(cur[k]==ref[k] for k in ('id','sample_id','anchor','cohort_context','resource_context','procedure_context')),'baseline comparison identity mismatch')
            delta={}
            for src in ('exposure','geoqual','service'):
                rates=[]
                for row in (cur,ref):
                    a,n=row[src+'_adverse_count'],row[src+'_eligible_count']
                    _require(all(t>0 and 0<=u<=t for u,t in zip(a,n)),'invalid spatial eligible ledger')
                    rates.append(Fraction(sum(a),sum(n)))
                delta[src]=rates[0]-rates[1]
            results.append((max(delta.values())>=_q(b.criteria['deficit_increase']),{k+'_adverse_share_change':m(v) for k,v in delta.items()}))
        return sustain(b,[r[0] for r in results],[r[1] for r in results])
    @property
    def family(self):
        f=super().family
        f['target_map']={(u.replace('ims.voice.','geo.int.'),e):op for (u,e),op in f['target_map'].items()}
        f['calculator_prefix']='synthetic.calculator.geo.'
        f['metrics']={op:'geo_anomaly_observed' if op=='anomaly' else 'geo_'+op for op in self.groups}
        return f

def Residual(observed,predicted,kind='p'):
    """Signed logarithmic residual (observed minus predicted), never a dBm ratio."""
    ref=-85 if kind=='p' else -10
    a,b=_field(observed,kind,ref,ref-10),_field(predicted,kind,ref,ref);n,d=a[1],b[1]
    def delta(x,c):return getattr(x,n)-getattr(x,d)
    return Clause((a,b),lambda x,c:abs(delta(x,c))>=c.rf_drop_db,all_valid,{n+'_signed_residual_db':('dB',delta)})

def FractionGap(observed,reference):
    a,b=_field(observed,'f',.8,.3),_field(reference,'f',.8,.8);n,d=a[1],b[1]
    def delta(x,c):return getattr(x,n)-getattr(x,d)
    return Clause((a,b),lambda x,c:abs(delta(x,c))>=c.deficit_increase,all_valid,{n+'_signed_fraction_difference':('fraction',delta)})

def Above(current,bound,kind='m',normal=10,active=100,limit=25):
    a,b=_field(current,kind,normal,active),_field(bound,kind,limit,limit);n,d=a[1],b[1]
    return Clause((a,b),lambda x,c:getattr(x,n)>getattr(x,d),lambda x,c:getattr(x,d)>0,{n+'_excess':(T[kind][0],lambda x,c:getattr(x,n)-getattr(x,d))})

def Below(current,bound,kind='n',normal=20,active=3,limit=10):
    a,b=_field(current,kind,normal,active),_field(bound,kind,limit,limit);n,d=a[1],b[1]
    return Clause((a,b),lambda x,c:getattr(x,n)<getattr(x,d),lambda x,c:getattr(x,d)>0,{n+'_shortfall':(T[kind][0],lambda x,c:getattr(x,d)-getattr(x,n))})

def DensityReverse(counts,areas):
    fs=tuple(_field(s+':'+k,t,n,a) for s,k,t,n,a in ((counts,'count_a','n',200,200),(counts,'count_b','n',100,100),(areas,'area_a','area',100,1000),(areas,'area_b','area',100,100)))
    def diff(x,c):return x.count_a/x.area_a-x.count_b/x.area_b
    return Clause(fs,lambda x,c:(x.count_a-x.count_b)*diff(x,c)<0,lambda x,c:min(x.area_a,x.area_b)>0 and min(x.count_a,x.count_b)>=c.min_events,{'density_difference':('count/m2',diff)})

def IntervalMiss(counts,model):
    fs=tuple(_field(s+':'+k,t,n,a) for s,k,t,n,a in ((counts,'covered','n',90,50),(counts,'eligible_trials','n',100,100),(model,'lower_probability','f',.8,.8),(model,'upper_probability','f',.95,.95)))
    def valid(x,c):return x.eligible_trials>=c.min_events and x.covered<=x.eligible_trials and x.lower_probability<=x.upper_probability
    def dist(x,c):return max(0,x.lower_probability-x.covered/x.eligible_trials,x.covered/x.eligible_trials-x.upper_probability)
    return Clause(fs,lambda x,c:dist(x,c)>=c.deficit_increase,valid,{'interval_miss_fraction':('fraction',dist)})

def Multiplicity(model,measurement):
    fs=tuple(_field(s+':'+k,t,n,a) for s,k,t,n,a in ((model,'test_count','n',10,10),(model,'family_alpha','f',.05,.05),(measurement,'raw_p','f',.002,.02)))
    return Clause(fs,lambda x,c:x.raw_p<=x.family_alpha and x.raw_p>x.family_alpha/x.test_count,lambda x,c:x.test_count>0 and x.family_alpha>0,{'bonferroni_adjusted_p':('fraction',lambda x,c:min(1,x.test_count*x.raw_p))})

def Censor(alarms,sync):
    fs=tuple(_field(s+':'+k,'sec',n,a) for s,k,n,a in ((alarms,'observed_duration',60,60),(sync,'known_lower_bound',60,180),(sync,'capture_duration',300,300)))
    return Clause(fs,lambda x,c:x.known_lower_bound-x.observed_duration>0,lambda x,c:0<=x.observed_duration<=x.known_lower_bound<=x.capture_duration,{'minimum_duration_understatement':('s',lambda x,c:x.known_lower_bound-x.observed_duration)})

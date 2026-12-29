"""Synthetic transport/core evidence, with separately qualified observation and corroboration ledgers.

The normalized numerators count *known* observations satisfying the stated
mechanism or independent corroborating criterion, not raw vendor counters.
The classifier for each numerator remains a vendor-onboarding obligation.
"""
from .voice_calculation import Registry as VoiceRegistry
from .voice_calculation import *
from .calculation import _require,_q

class Registry(VoiceRegistry):
    def __init__(self,version,previous=None):
        super().__init__(version,previous)
        if previous is None:
            self.groups.clear();self.rules.clear();self.keys.clear();self.calculators.clear();self.defs.clear()
            self.fields={'ctx':{'comparison_eligible':('flag','bool'),'baseline_approved':('flag','bool')}}
            self.add_group('anomaly',None,all_valid,{},paths='eligible_count:n adverse_count:n',service='eligible_count:n adverse_count:n')
    def calculate(self,b,op):
        if op!='anomaly':return super().calculate(b,op)
        b.context('current','baseline',baseline_normal=True)
        results=[]
        for cur,ref in zip(self.rows(b,op,'current'),self.rows(b,op,'baseline')):
            _require(all(cur[k]==ref[k] for k in ('id','sample_id','anchor','cohort_context','resource_context','procedure_context')),'baseline comparison identity mismatch')
            delta={}
            for src in ('paths','service'):
                rates=[]
                for row in (cur,ref):
                    a,n=row[src+'_adverse_count'],row[src+'_eligible_count']
                    _require(all(t>0 and 0<=u<=t for u,t in zip(a,n)),'invalid eligible discrepancy ledger')
                    rates.append(Fraction(sum(a),sum(n)))
                delta[src]=rates[0]-rates[1]
            results.append((max(delta.values())>=_q(b.criteria['deficit_increase']),{k+'_adverse_share_change':m(v) for k,v in delta.items()}))
        return sustain(b,[r[0] for r in results],[r[1] for r in results])
    @property
    def family(self):
        f=super().family
        f['target_map']={(u.replace('ims.voice.','net.path.'),e):op for (u,e),op in f['target_map'].items()}
        f['calculator_prefix']='synthetic.calculator.path.'
        f['metrics']={op:'path_anomaly_observed' if op=='anomaly' else 'path_'+op for op in self.groups}
        return f

def _sources(codes,fields):
    """Partition a normalized ledger across precisely the route's sources."""
    result={c:[] for c in codes}
    for i,field in enumerate(fields):
        result[codes[i%len(codes)]].append(field)
    for code in codes:
        result[code].append(code+'_scope_verified')
    return {c:' '.join(fs) for c,fs in result.items()}

def register(r,slug,observation,corroboration,exclusions,one,two,three):
    """Distinct quantitative ledgers with explicit unresolved opportunities.

    Positives are synthetic prequalified events, not vendor detector validation.
    Corroboration accounts for independent observations on the same eligible
    population, including their intersection, not a mere second alarm.
    """
    a=one.split(',')
    b=two.split(',') if two else []
    d=three.split(',') if three else []
    o=observation; k=corroboration
    flags={c+'_scope_verified':1 for c in set(a+b+d)}
    ex=exclusions.split()
    normal={**flags,'eligible':10,o:0,'other_known':10,'unresolved':0}
    active={o:7,'other_known':3}
    if b:
        normal.update(independent_eligible=10,independent_other=10,independent_unresolved=0,matched_mechanism=0,**{k:0})
        active.update(independent_other=3,matched_mechanism=7,**{k:7})
    normal.update({x:0 for x in ex})
    r.hypothesis(slug,normal,active)
    def qualified(x,c,codes):return all(getattr(x,code+'_scope_verified') for code in codes)
    def v(x,c):
        return x.eligible>=c.min_events and x.eligible==getattr(x,o)+x.other_known+x.unresolved and not x.unresolved
    def obs(x,c):return getattr(x,o)/x.eligible
    r.add(slug,1,lambda x,c:obs(x,c)>=c.deficit_increase,valid=lambda x,c:v(x,c) and qualified(x,c,a),
          metrics={'mean_observed_fraction':('fraction',obs)},**_sources(a,['eligible:n',o+':n','other_known:n','unresolved:n']))
    if b:
        def v2(x,c):
            return v(x,c) and qualified(x,c,b) and x.independent_eligible==x.eligible and x.independent_eligible==getattr(x,k)+x.independent_other+x.independent_unresolved and not x.independent_unresolved and max(0,getattr(x,o)+getattr(x,k)-x.eligible)<=x.matched_mechanism<=min(getattr(x,o),getattr(x,k))
        def joint(x,c):return x.matched_mechanism/x.eligible
        r.add(slug,2,lambda x,c:joint(x,c)>=c.deficit_increase,valid=v2,metrics={'mean_corroborated_fraction':('fraction',joint)},
              **_sources(b,['eligible:n',o+':n','other_known:n','unresolved:n','independent_eligible:n',k+':n','independent_other:n','independent_unresolved:n','matched_mechanism:n']))
    if d:
        r.add(slug,3,binary_exclusions(*ex),valid=lambda x,c:qualified(x,c,d),**_sources(d,ex))

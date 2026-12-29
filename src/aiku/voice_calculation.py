"""Typed synthetic IMS comparison calculations; no subscriber identifiers or packet content."""
from .qos_calculation import *
from .reliability_calculation import Registry as BaseRegistry
from .calculation import _require,_q

class Registry(BaseRegistry):
    def __init__(self,version,previous=None):
        super().__init__(version,previous)
        if previous is None:
            self.groups.clear();self.rules.clear();self.keys.clear();self.calculators.clear();self.defs.clear()
            self.fields={'ctx':{'comparison_eligible':('flag','bool'),'baseline_approved':('flag','bool')}}
            self.add_group('anomaly',None,all_valid,{},ims='eligible_count:n adverse_count:n',service='eligible_count:n adverse_count:n',voicequal='eligible_count:n adverse_count:n')
    def calculate(self,b,op):
        if op!='anomaly':return super().calculate(b,op)
        b.context('current','baseline',baseline_normal=True)
        results=[]
        for cur,ref in zip(self.rows(b,op,'current'),self.rows(b,op,'baseline')):
            _require(all(cur[k]==ref[k] for k in ('id','sample_id','anchor','cohort_context','resource_context','procedure_context')),'baseline comparison identity mismatch')
            delta={}
            for src in ('ims','service','voicequal'):
                rates=[]
                for row in (cur,ref):
                    a=row[src+'_adverse_count'];n=row[src+'_eligible_count']
                    _require(all(t>0 and 0<=u<=t for u,t in zip(a,n)),'invalid eligible symptom ledger')
                    rates.append(Fraction(sum(a),sum(n)))
                delta[src]=rates[0]-rates[1]
            results.append((max(delta.values())>=_q(b.criteria['deficit_increase']),{k+'_adverse_share_change':m(v) for k,v in delta.items()}))
        return sustain(b,[r[0] for r in results],[r[1] for r in results])
    @property
    def family(self):
        f=super().family
        f['target_map']={(u.replace('nr.rel.','ims.voice.'),e):op for (u,e),op in f['target_map'].items() if op in self.groups}
        f['calculator_prefix']='synthetic.calculator.voice.'
        f['metrics']={op:'voice_anomaly_observed' if op=='anomaly' else 'voice_'+op for op in self.groups}
        return f

def eligible_ledger(x,c):
    return x.attempted>=c.min_events and x.attempted==x.succeeded+x.rejected+x.timed_out+x.unresolved and not x.unresolved
LEDGER='attempted:n succeeded:n rejected:n timed_out:n unresolved:n'
def failure_share(x,c):return (x.rejected+x.timed_out)/x.attempted
def failed(x,c):return failure_share(x,c)>=c.deficit_increase
def rejected(x,c):return x.rejected/x.attempted>=c.deficit_increase
def timed_out(x,c):return x.timed_out/x.attempted>=c.deficit_increase
def ratio_gap(x,c):return x.reference_success/x.reference_total-x.success/x.total
def matched_rates(x,c):return min(x.total,x.reference_total)>=c.min_events and x.success<=x.total and x.reference_success<=x.reference_total
COHORT='total:n success:n reference_total:n reference_success:n'
def latency_gap(x,c):return x.current_ms-x.reference_ms>c.timing_tolerance_ms
def complete_timing(x,c):return 0<=x.reference_ms<=c.bin_seconds*1000 and 0<=x.current_ms<=c.bin_seconds*1000
def binary_exclusions(*fields):return lambda x,c:not any(getattr(x,k) for k in fields)
def inventory(x,c):return x.total>=c.min_events and x.total==x.matched+x.mismatched+x.unresolved and not x.unresolved
INV='total:n matched:n mismatched:n unresolved:n'
def mismatch(x,c):return x.mismatched/x.total>=c.deficit_increase

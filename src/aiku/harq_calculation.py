"""Direction-qualified HARQ/link-layer evidence registry. Synthetic read-only inputs.

Independent normalized block, occasion and cohort identities are mandatory.
All ledgers classify actual observed outcomes separately from unresolved capture.
"""
from .reliability_calculation import *
from .reliability_calculation import Registry as BaseRegistry
from .calculation import _require,_q
T.update(bytes=('bytes','integer_vector'),prbs=('prb_symbol','integer_vector'))

class Registry(BaseRegistry):
    def __init__(self,version,previous=None):
        super().__init__(version,previous)
        if previous is None:
            # Replace reliability's symptom sources before defining the first HARQ release.
            self.groups.clear();self.rules.clear();self.keys.clear();self.calculators.clear()
            self.fields={'ctx':{'comparison_eligible':('flag','bool'),'baseline_approved':('flag','bool')}}
            self.defs.clear()
            self.add_group('anomaly',None,all_valid,{},
                budget='eligible_count:n adverse_count:n',harq='eligible_count:n adverse_count:n',
                service='eligible_count:n adverse_count:n')
    def calculate(self,b,op):
        if op!='anomaly':
            # DL/UL in a hypothesis name describes applicability, not a configurable direction.
            direction=b.scope['direction']
            if op.startswith(('dl_','ul_')):_require(direction==op[:2].upper(),'direction outside hypothesis applicability')
            return super().calculate(b,op)
        b.context('current','baseline',baseline_normal=True)
        results=[]
        for cur,ref in zip(self.rows(b,op,'current'),self.rows(b,op,'baseline')):
            _require(all(cur[k]==ref[k] for k in ('id','sample_id','anchor','cohort_context','resource_context','procedure_context')),'baseline comparison identity mismatch')
            d={}
            for source in ('budget','harq','service'):
                rates=[]
                for row in (cur,ref):
                    a=row[source+'_adverse_count'];n=row[source+'_eligible_count']
                    _require(all(t>0 and 0<=u<=t for u,t in zip(a,n)),'invalid eligible symptom ledger')
                    rates.append(Fraction(sum(a),sum(n)))
                d[source]=rates[0]-rates[1]
            results.append((max(d.values())>=_q(b.criteria['deficit_increase']),{k+'_adverse_share_change':m(v) for k,v in d.items()}))
        return sustain(b,[r[0] for r in results],[r[1] for r in results])
    @property
    def family(self):
        f=super().family
        f['target_map']={(u.replace('nr.rel.','nr.harq.'),e):op for (u,e),op in f['target_map'].items()}
        f['calculator_prefix']='synthetic.calculator.harq.'
        f['metrics']={op:'harq_anomaly_observed' if op=='anomaly' else 'harq_'+op for op in self.groups}
        return f

def ledger(x,c):
    return min(x.eligible,x.reference_eligible)>=c.min_events and x.failed<=x.eligible and x.reference_failed<=x.reference_eligible
def delta(x,c):return x.failed/x.eligible-x.reference_failed/x.reference_eligible
def increased(x,c):return delta(x,c)>=c.deficit_increase
RATE='eligible:n failed:n reference_eligible:n reference_failed:n'
def paired_counts(a,b,c,d,criteria):return min(a,c)>=criteria.min_events and b<=a and d<=c
def gap(a,b):return (a-b)/a
def timed(x,c):return 0<=x.start_ms<x.end_ms<=x.capture_end_ms<=c.bin_seconds*1000
def byte_ledger(x,c):return x.total_bytes>0 and x.unique_bytes+x.repeat_bytes+x.other_bytes==x.total_bytes
def resource_ledger(x,c):return x.total_prbs>0 and x.new_prbs+x.repeat_prbs+x.other_prbs==x.total_prbs
def repeat_share(x,c):return x.repeat_prbs/x.total_prbs
def initial_partition(x,c):
    return x.new_blocks==x.crc_ok+x.crc_fail+x.unknown_outcome and x.new_blocks>=c.min_events
def observed_initial(x,c):return initial_partition(x,c) and x.unknown_outcome==0
def adverse_share(x,c):return x.crc_fail/x.new_blocks
def lifetime(x,c):
    return x.attempts>0 and x.attempts==x.failed_attempts+x.success_attempts+x.unknown_attempts and x.success_attempts<=1 and x.unknown_attempts==0
def conditional(x,c):
    return min(x.repeat_eligible,x.reference_repeat_eligible)>=c.min_events and x.recovered<=x.repeat_eligible and x.reference_recovered<=x.reference_repeat_eligible
def recovery_deficit(x,c):return x.reference_recovered/x.reference_repeat_eligible-x.recovered/x.repeat_eligible

def qualified_mix(x,c):
    return x.first_total>=c.min_events and x.second_total>=c.min_events and x.ref_first_total>=c.min_events and x.ref_second_total>=c.min_events and x.first_bad<=x.first_total and x.second_bad<=x.second_total and x.ref_first_bad<=x.ref_first_total and x.ref_second_bad<=x.ref_second_total
MIX='first_total:n first_bad:n second_total:n second_bad:n ref_first_total:n ref_first_bad:n ref_second_total:n ref_second_bad:n'
def raw_mix(x,c):return (x.first_bad+x.second_bad)/(x.first_total+x.second_total)-(x.ref_first_bad+x.ref_second_bad)/(x.ref_first_total+x.ref_second_total)
def standardized_mix(x,c):
    return (x.first_bad/x.first_total-x.ref_first_bad/x.ref_first_total)*x.ref_first_total/(x.ref_first_total+x.ref_second_total)+(x.second_bad/x.second_total-x.ref_second_bad/x.ref_second_total)*x.ref_second_total/(x.ref_first_total+x.ref_second_total)
def mix_shift(x,c):return abs(x.first_total/(x.first_total+x.second_total)-x.ref_first_total/(x.ref_first_total+x.ref_second_total))

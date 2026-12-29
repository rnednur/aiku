"""Qualified, vendor-neutral QoS and latency comparison registry."""
from .harq_calculation import *
from .reliability_calculation import Registry as BaseRegistry
from .calculation import _require,_q
T.update(bps=('bit/s','bounded_numeric_vector'),s=('s','bounded_numeric_vector'))

class Registry(BaseRegistry):
    def __init__(self,version,previous=None):
        super().__init__(version,previous)
        if previous is None:
            self.groups.clear();self.rules.clear();self.keys.clear();self.calculators.clear();self.defs.clear()
            self.fields={'ctx':{'comparison_eligible':('flag','bool'),'baseline_approved':('flag','bool')}}
            self.add_group('anomaly',None,all_valid,{},qclass='eligible_count:n adverse_count:n',service='eligible_count:n adverse_count:n')
    def calculate(self,b,op):
        if op!='anomaly':
            if op.startswith('ul_'):_require(b.scope['direction']=='UL','direction outside hypothesis applicability')
            return super().calculate(b,op)
        b.context('current','baseline',baseline_normal=True)
        results=[]
        for cur,ref in zip(self.rows(b,op,'current'),self.rows(b,op,'baseline')):
            _require(all(cur[k]==ref[k] for k in ('id','sample_id','anchor','cohort_context','resource_context','procedure_context')),'baseline comparison identity mismatch')
            d={}
            for source in ('qclass','service'):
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
        f=super().family; f['target_map']={(u.replace('nr.rel.','qos.lat.'),e):op for (u,e),op in f['target_map'].items() if op in self.groups}
        f['calculator_prefix']='synthetic.calculator.qos.'
        f['metrics']={op:'qos_anomaly_observed' if op=='anomaly' else 'qos_'+op for op in self.groups}
        return f

def count_partition(x,c):return x.total>=c.min_events and x.total==x.matched+x.mismatched+x.unresolved
def mismatch_share(x,c):return x.mismatched/x.total
CLASS='total:n matched:n mismatched:n unresolved:n'
def complete_class(x,c):return count_partition(x,c) and x.unresolved==0
def measured_rate(x,c):return 8*x.unique_bytes/x.active_seconds
def rate_valid(x,c):return 0<x.active_seconds<=c.bin_seconds and x.unique_bytes>=0
def queue_ledger(x,c):return x.start_queue+x.arrivals==x.departed+x.discarded+x.end_queue
QUEUE='start_queue:n arrivals:n departed:n discarded:n end_queue:n'
def packet_ledger(x,c):
    return x.eligible>=c.min_events and x.eligible==x.timely+x.late+x.lost+x.unknown
PACKET='eligible:n timely:n late:n lost:n unknown:n'
def observed_packets(x,c):return packet_ledger(x,c) and x.unknown==0
def violation(x,c):return (x.late+x.lost)/x.eligible
def duration(x,c):return x.end_ms-x.start_ms

def family_for(registry,packs,technology):
    """Use one exact compatible overlay per technology; dual-compatible units
    have a single NR representative in this bounded implementation."""
    _require(technology in ('NR','LTE'),'unsupported QoS comparison technology')
    family=registry.family
    units={uid:u for pack in packs.values() for uid,u in pack.units.items()}
    def assigned(uid):
        tech={c['technology'] for c in units[uid]['compatibility']}
        return 'NR' if 'NR' in tech else 'LTE'
    family['target_map']={k:v for k,v in family['target_map'].items() if assigned(k[0])==technology}
    return family

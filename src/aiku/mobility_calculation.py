"""Reusable read-only mobility calculation family for exact catalog routes.

Inputs are independently normalized, ordered eligible transaction observations.
Explicit status 0 means verified absence inside complete applicable capture,
never absent source data. No signaling collection or network operation.
"""
from fractions import Fraction
from types import SimpleNamespace
from .calculation import _require,_q
from .calculation_v038 import q,m,sustain
from .calculation_v029 import _paired_context
from .calculation_v031 import _joined_bins
from .calculation_v043 import aligned,share
from .calculation_v044 import avg

PREFIX='synthetic.calculator.mob.'
T={'b':('flag','binary_vector'),'n':('count','integer_vector'),'db':('dB','rsrp'),
   'p':('dBm','rsrp'),'ms':('ms','bounded_numeric_vector'),'f':('fraction','fraction_samples'),
   't':('token','token'),'m':('m','bounded_numeric_vector'),'code':('outcome_code','direction_vector')}
IDENTITY={'id':('token','token'),'source_cell':('token','token'),'target_cell':('token','token'),
          'procedure_context':('token','token'),'resource_context':('token','token'),
          'qualified':('flag','binary_vector')}
BASE_CRITERIA={'bin_seconds':300,'min_events':6,'sustained_bin_fraction':.66,'adverse_floor':.6,
    'deficit_increase':.2,'timing_tolerance_ms':5,'report_delay_ms':100,'decision_delay_ms':100,
    'prep_budget_ms':200,'command_budget_ms':100,'quality_margin_db':3,'replay_tolerance_db':1,
    'min_crossings':2,'max_small_hysteresis_db':2,'min_overlap_ms':50,'admission_pressure':.8,
    'ul_margin_db':2,'interruption_ms':100,'loss_fraction':.1,'stage_delay_ms':100,
    'clock_uncertainty_ms':5}
def all_valid(x,c):return True
def cred(x,c):return x.eligible and x.target>=x.target_floor
def counts(x,c):return x.opportunities>0 and 0<=x.timely<=x.observed<=x.opportunities
def event_times(x,c):return 0<=x.generation_ms<=x.deadline_ms<x.capture_end_ms<=c.bin_seconds*1000 and ((x.received and x.generation_ms<=x.receipt_ms<=x.capture_end_ms) or (not x.received and x.receipt_ms==0))
def late_report(x,c):return x.generated and x.sent and (not x.received or x.receipt_ms>x.deadline_ms) and x.capture_end_ms>=x.deadline_ms+c.timing_tolerance_ms
def prep_times(x,c):return 0<=x.report_ms<=x.prep_ms<=x.response_ms<=x.command_ms<=c.bin_seconds*1000
def received_times(x,c):return 0<=x.command_ms<=x.deadline_ms<x.capture_end_ms<=c.bin_seconds*1000 and ((x.command_received and x.command_ms<=x.receipt_ms<=x.capture_end_ms) or (not x.command_received and x.receipt_ms==0))
def cmd_late(x,c):return x.command_sent and (not x.command_received or x.receipt_ms>x.deadline_ms) and x.capture_end_ms>=x.deadline_ms+c.timing_tolerance_ms
def partition(x,c):return x.attempts>0 and x.attempts==x.success+x.reject+x.timeout+x.unresolved and x.unresolved==0
def ratemask(x,c):return x.attempts>0 and x.failures<=x.attempts
def combined(*checks):return lambda x,c:all(fn(x,c) for fn in checks)
def within(a,b,t):return abs(a-b)<=t
def bounded(x,c):return x.capture_end_ms<=c.bin_seconds*1000

class Registry:
    def __init__(self,version,previous=None):
        self.version=version
        self.groups={} if previous is None else dict(previous.groups)
        self.rules={} if previous is None else dict(previous.rules)
        self.fields={'ctx':{'comparison_eligible':('flag','bool'),'baseline_approved':('flag','bool')}} if previous is None else {c:dict(fs) for c,fs in previous.fields.items()}
        self.defs={} if previous is None else {c:dict(fs) for c,fs in previous.defs.items()}
        self.slugs=[] if previous is None else list(previous.slugs)
        self.samples={} if previous is None else dict(previous.samples)
        self.keys={} if previous is None else dict(previous.keys)
        self.calculators={} if previous is None else dict(previous.calculators)
        self.criteria=dict(BASE_CRITERIA) if previous is None else dict(previous.criteria)
        if previous is None:
            self.add_group('anomaly',None,all_valid,{},mob='eligible_count:n adverse_count:n',service='eligible_count:n adverse_count:n')
    def add_group(self,op,rule,valid,metrics,**sources):
        self.groups[op]=tuple(sources);self.rules[op]=(rule,valid,metrics);self.keys[op]={}
        for c,spec in sources.items():
            fields=dict(IDENTITY)
            for item in spec.split():
                k,kind=(item.split(':') if ':' in item else (item,'b'))
                _require(k not in fields,'duplicate normalized field')
                fields[k]=T[kind]
            self.keys[op][c]=tuple(fields)
            fields.update({'context':('token','token'),'lineage':('token','token'),'complete':('flag','bool')})
            for k,(unit,kind) in fields.items():
                name=op+'_'+k
                _require(name not in self.fields.setdefault(c,{}),'duplicate normalized mobility field')
                self.fields[c][name]=(unit,kind)
                semantics={'id':'Distinct ordered eligible observation identities (same reconciled population across sources)',
                    'qualified':'Actual independently qualified observation, exact scope and applicable definition',
                    'context':'Exact independently verified comparison context','lineage':'Unique independently reconciled bin observation lineage',
                    'complete':'Actual complete applicable capture, explicit absence only within monitoring opportunity'}.get(k,
                    'Actual independently resolved '+k.replace('_',' ')+' in the '+c+' contract; same eligible transaction population and applicable definition')
                self.defs.setdefault(c,{})[name]=semantics
        self.calculators[op]=lambda b,op=op:self.calculate(b,op)
    def hypothesis(self,slug,normal,active):
        _require(slug not in self.slugs,'duplicate mobility hypothesis')
        self.slugs.append(slug);self.samples[slug]=(normal,active)
    def add(self,slug,index,rule,valid=all_valid,metrics=None,**sources):
        _require(slug in self.slugs,'register hypothesis before its predicates')
        op=slug.replace('-','_')+'_'+('observation','corroboration','discriminator')[index-1]
        self.add_group(op,rule,valid,metrics or {},**sources)
    def rows(self,b,op,phase):
        codes=self.groups[op];_paired_context(b,*[(c,op+'_context') for c in codes],phases=(phase,))
        fields={c:[op+'_'+k for k in self.keys[op][c]] for c in codes};checks={c:[] for c in codes}
        if op!='anomaly':
            for c in codes:
                for other in self.groups:
                    if other!=op and other.rsplit('_',1)[0]==op.rsplit('_',1)[0] and c in self.groups[other]:
                        for k in self.keys[op][c]:
                            if k!='qualified' and k in self.keys[other][c]:
                                fields[c].append(other+'_'+k);checks[c].append((op+'_'+k,other+'_'+k))
        seen=set()
        for row in _joined_bins(b,phase,codes,op,fields,seen):
            # _joined_bins also validates complete distinct lineage within this phase.
            merged={};lengths=set()
            for c,z in row.items():
                _require(all(z[k]==z[v] for k,v in checks[c]),'same-source cross-predicate inconsistency')
                for k in self.keys[op][c]:
                    value=z[op+'_'+k]
                    if isinstance(value,list):lengths.add(len(value))
                    if k=='qualified':
                        _require(all(value),'unqualified actual observation: '+c);merged['qualified']=value
                        continue
                    if k in merged and not(op=='anomaly' and k in ('eligible_count','adverse_count')):
                        _require(value==merged[k],'independent normalized source accounts conflict: '+k)
                    if op=='anomaly' and k in ('eligible_count','adverse_count'):merged[c+'_'+k]=value
                    else:merged[k]=value
            vectors={len(v) for v in merged.values() if isinstance(v,list)}
            _require(len(vectors)==1 and len(lengths)==1 and next(iter(vectors))>=b.criteria['min_events'],'insufficient distinct aligned observations')
            _require(merged['source_cell']!=merged['target_cell'] and merged['source_cell']==b.scope['anchor_token'] and merged['resource_context']==b.scope['frequency_scope_token'],'unmatched directed source or resource scope')
            yield merged
    def calculate(self,b,op):
        c=SimpleNamespace(**{k:_q(v) for k,v in b.criteria.items()})
        if op=='anomaly':
            b.context('current','baseline',baseline_normal=True)
            pairs=list(zip(self.rows(b,op,'current'),self.rows(b,op,'baseline')))
            results=[]
            for cur,ref in pairs:
                _require(all(cur[k]==ref[k] for k in ('id','source_cell','target_cell','resource_context','procedure_context')),'baseline comparison identity mismatch')
                d={}
                for source in ('mob','service'):
                    rates=[]
                    for row in (cur,ref):
                        a=row[source+'_adverse_count'];n=row[source+'_eligible_count']
                        _require(all(t>0 and 0<=u<=t for u,t in zip(a,n)),'invalid eligible discrepancy ledger')
                        rates.append(Fraction(sum(a),sum(n)))
                    d[source]=rates[0]-rates[1]
                results.append((max(d.values())>=c.deficit_increase,{k+'_adverse_share_change':m(v) for k,v in d.items()}))
        else:
            b.context('current');rule,valid,metrics=self.rules[op];results=[]
            for row in self.rows(b,op,'current'):
                n=next(len(v) for v in row.values() if isinstance(v,list))
                samples=[SimpleNamespace(**{k:_q(v[i]) if isinstance(v,list) else v for k,v in row.items()}) for i in range(n)]
                _require(all(valid(x,c) for x in samples),'impossible, sparse or incomplete qualified transaction accounting')
                mask=[bool(rule(x,c)) for x in samples]
                p=share(mask)
                measures={'joint_qualified_share':m(p)}
                for k,(unit,fn) in metrics.items():measures[k]=avg([fn(x,c) for x in samples],unit)
                results.append((p>=c.adverse_floor,measures))
        return sustain(b,[r[0] for r in results],[r[1] for r in results])
    @property
    def family(self):
        targets={('nr.mob.'+s,e):'anomaly' if e=='symptom' else s.replace('-','_')+'_'+k for s in self.slugs for e,k in [('symptom',''),('e1','observation'),('e2','corroboration'),('e3','discriminator')]}
        return dict(definition_version='0.'+str(self.version-27)+'.0',
            definition_schema='calculation-definition-v'+str(self.version).zfill(3),snapshot_schema='calculation-snapshot-v'+str(self.version).zfill(3),
            target_map=targets,required_map={op:{'ctx',*codes} for op,codes in self.groups.items()},
            metrics={op:'mobility_anomaly_observed' if op=='anomaly' else 'mobility_'+op for op in self.groups},
            fields=self.fields,calculators=self.calculators,calculator_prefix=PREFIX,direction=('DL','UL'))

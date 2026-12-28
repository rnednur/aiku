"""Reusable read-only reliability calculation family for exact catalog routes.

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

PREFIX='synthetic.calculator.rel.'
T={'b':('flag','binary_vector'),'n':('count','integer_vector'),'db':('dB','rsrp'),
   'p':('dBm','rsrp'),'ms':('ms','bounded_numeric_vector'),'f':('fraction','fraction_samples'),
   't':('token','token'),'m':('m','bounded_numeric_vector'),'code':('outcome_code','direction_vector')}
IDENTITY={'id':('token','token'),'sample_id':('count','integer_vector'),
          'anchor':('token','token'),'cohort_context':('token','token'),
          'procedure_context':('token','token'),'resource_context':('token','token'),
          'qualified':('flag','binary_vector')}
BASE_CRITERIA={'bin_seconds':300,'min_events':6,'sustained_bin_fraction':.66,'adverse_floor':.6,
    'deficit_increase':.2,'timing_tolerance_ms':5,'admission_pressure':.8}
def all_valid(x,c):return True
def combined(*checks):return lambda x,c:all(fn(x,c) for fn in checks)
def within(a,b,t):return abs(a-b)<=t
def stage(x,c):return 0<x.attempted and x.completed<=x.attempted
def deadline(x,c):
    return 0<=x.start_ms<x.deadline_ms<x.capture_end_ms<=c.bin_seconds*1000 and ((x.completed and x.start_ms<=x.finish_ms<=x.capture_end_ms) or (not x.completed and x.finish_ms==0))
def delayed(x,c):return not x.completed or x.finish_ms>x.deadline_ms
def timed_expiry(x,c):
    return 0<x.timer_ms and 0<=x.start_ms<x.start_ms+x.timer_ms<x.capture_end_ms<=c.bin_seconds*1000 and ((x.expired and within(x.expiry_ms,x.start_ms+x.timer_ms,c.timing_tolerance_ms)) or (not x.expired and x.expiry_ms==0))
def partition(x,c):return x.attempted>0 and x.attempted==x.completed+x.rejected+x.timed_out+x.unresolved and x.unresolved==0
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
            self.add_group('anomaly',None,all_valid,{},availability='eligible_count:n adverse_count:n',service='eligible_count:n adverse_count:n')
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
                _require(name not in self.fields.setdefault(c,{}),'duplicate normalized reliability field')
                self.fields[c][name]=(unit,kind)
                semantics={'id':'Reconciled eligible observation population identifier',
                    'sample_id':'Distinct pseudonymous ordered eligible transaction identifiers, unique within each phase',
                    'qualified':'Actual independently qualified observation, exact scope and applicable definition',
                    'context':'Exact independently verified comparison context','lineage':'Unique independently reconciled bin observation lineage',
                    'complete':'Actual complete applicable capture, explicit absence only within monitoring opportunity'}.get(k,
                    'Actual independently resolved '+k.replace('_',' ')+' in the '+c+' contract; same eligible transaction population and applicable definition')
                self.defs.setdefault(c,{})[name]=semantics
        self.calculators[op]=lambda b,op=op:self.calculate(b,op)
    def hypothesis(self,slug,normal,active):
        _require(slug not in self.slugs,'duplicate reliability hypothesis')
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
        seen=set();sample_ids=set()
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
            _require(merged['anchor']==b.scope['anchor_token'] and merged['resource_context']==b.scope['frequency_scope_token'] and merged['cohort_context']==b.scope['cohort_token'] and merged['procedure_context']==b.scope['measurement_context_token'],'unmatched anchor, cohort, procedure or resource scope')
            ids=merged['sample_id'];_require(all(i>0 for i in ids) and len(set(ids))==len(ids) and not (sample_ids & set(ids)),'duplicate or invalid transaction identity')
            sample_ids.update(ids)
            yield merged
    def calculate(self,b,op):
        c=SimpleNamespace(**{k:_q(v) for k,v in b.criteria.items()})
        if op=='anomaly':
            b.context('current','baseline',baseline_normal=True)
            pairs=list(zip(self.rows(b,op,'current'),self.rows(b,op,'baseline')))
            results=[]
            for cur,ref in pairs:
                _require(all(cur[k]==ref[k] for k in ('id','sample_id','anchor','cohort_context','resource_context','procedure_context')),'baseline comparison identity mismatch')
                d={}
                for source in ('availability','service'):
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
        targets={('nr.rel.'+s,e):'anomaly' if e=='symptom' else s.replace('-','_')+'_'+k for s in self.slugs for e,k in [('symptom',''),('e1','observation'),('e2','corroboration'),('e3','discriminator')]}
        return dict(definition_version='0.'+str(self.version-27)+'.0',
            definition_schema='calculation-definition-v'+str(self.version).zfill(3),snapshot_schema='calculation-snapshot-v'+str(self.version).zfill(3),
            target_map=targets,required_map={op:{'ctx',*codes} for op,codes in self.groups.items()},
            metrics={op:'reliability_anomaly_observed' if op=='anomaly' else 'reliability_'+op for op in self.groups},
            fields=self.fields,calculators=self.calculators,calculator_prefix=PREFIX,direction=('DL','UL'))

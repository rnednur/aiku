"""Qualified capacity resource-cost comparisons, with exact scoped accounting.

No native counter mapping, link prediction, scheduler emulation or execution.
"""
from . import calculation_v039 as prev
from .calculation import _require,_ratio,_q
from .calculation_v029 import _paired_context
from .calculation_v031 import _joined_bins

FIELDS={c:dict(v) for c,v in prev.FIELDS.items()}
CALC_PREFIX=prev.CALC_PREFIX;PHASES=prev.PHASES;T=prev.T
DEFS={};GROUPS={};G_FIELDS={};MATCH={}
f=prev.f;identity=prev.identity;partition=prev.partition;resources=prev.resources;backlog=prev.backlog
q=prev.q;m=prev.m;sustain=prev.sustain;rat=prev.rat;change=prev.change;util=prev.util;back=prev.back;part=prev.part;med=prev.med;ident=prev.ident

def group(op,**sources):
    GROUPS[op]=tuple(sources);G_FIELDS[op]={}
    for code,fields in sources.items():
        G_FIELDS[op][code]=[]
        for name,kind,desc in fields:
            field=op+'_'+name;DEFS.setdefault(code,{})[field]=(*T[kind],desc);G_FIELDS[op][code].append(field)

def payload():return [f('allocated','r','Actual allocated PRB-symbols under exact independently matched traffic-resource definition'),f('delivered','b','Actual distinct useful new delivered bytes at the qualified delivery boundary')]
def count(desc):return [f('total','n',desc)]
def exclude(op,**sources):group(op,**{c:partition(d) for c,d in sources.items()})
def repeat_resource():return [f('allocated','r','Total actual distinct allocated traffic PRB-symbols in matched attempt population'),f('first','r','Actual first-transmission resource ownership'),f('repeat','r','Actual physical HARQ repeat resource ownership; mutually exclusive with first transmissions'),f('unresolved_resource','r','Unresolved resource ownership')]
def rlc_bytes():return [f('original','b','Actual distinct original RLC workload bytes'),f('repeated','b','Actual RLC retransmitted workload bytes, excluding physical-only repeats'),f('total','b','Actual complete RLC workload bytes including resolved repeated workload'),f('unresolved','b','Unresolved workload bytes')]
def histogram(label):
    return [f('hist','rv','Actual allocated PRB-symbol distribution over exact ordered '+label+' bins'),f('delivered','bv','Actual distinct useful delivered bytes in the same mutually exclusive bins'),*identity('Exact ordered '+label+' definition, matched allocation and delivery boundary')]
def nominal():
    return [f('nominal','r','Actual nominal directional resource exposure for exact applicable time-frequency grid'),f('overhead','r','Actual mutually exclusive non-payload control/reference/reserved resource exposure'),f('traffic','r','Actual remaining usable traffic resource exposure'),f('unresolved_grid','r','Unresolved resource exposure')]
def symbols():return [f('nominal','r','Actual total direction-specific PRB-symbol exposure on matched grid'),f('unusable','r','Actual independently verified unavailable traffic PRB-symbol exposure'),f('usable','r','Actual remaining usable traffic PRB-symbol exposure'),f('unresolved_grid','r','Unresolved applicability/ownership exposure')]
def cohorts(label):
    return [*identity('Exact two mutually exclusive ordered matched cohort definitions: '+label),
            f('allocated','rv','Actual allocated resource per cohort'),f('delivered','bv','Distinct useful delivered bytes per cohort')]
def matched_demand(label):
    return [*identity('Exact independently matched two cohort definitions: '+label),f('offered','bv','Distinct offered new demand bytes per cohort'),f('eligible','sv','Actual comparable eligible exposure seconds per cohort'),f('backlogged','sv','Actual backlogged exposure seconds per cohort')]
def opportunity():
    return [f('eligible','n','Distinct qualified actually CA-eligible backlogged scheduling opportunities with usable secondary leg'),f('inactive','n','Eligible opportunities with secondary leg confirmed inactive'),f('unscheduled','n','Eligible opportunities active but not scheduled on secondary leg'),f('scheduled_no_payload','n','Eligible opportunities scheduled without useful secondary payload'),f('useful','n','Eligible opportunities with useful secondary payload'),f('unresolved','n','Unresolved opportunity stage')]

group('resource_efficiency_anomaly',budget=resources()+count('Independent complete eligible matched resource/service discrepancy observations'),
      service=payload()+partition('Distinct independently qualified resource or service distribution comparisons; adverse means verified departure from applicable resource/service expectation, not a declared fault'))
group('retransmission_tax_observation',budget=resources(),rate=payload())
group('retransmission_tax_corroboration',budget=repeat_resource(),hproc=repeat_resource()+partition('Distinct resolved HARQ attempts; adverse means actual repeat attempt'),
      rf=partition('Same actual matched attempts; adverse means confirmed repeat in independently qualified degraded link context'))
exclude('retransmission_tax_discriminator',ctrl='Actual matched resource observations; adverse means expanded control/reference overhead',demand='Actual matched demand observations; adverse means changed original offered workload',rlc='Actual matched RLC workload; adverse means increased RLC repeat workload')
group('rlc_repeat_tax_observation',rate=[f('delivered','b','Distinct useful new upper-layer delivered bytes')],rlc=rlc_bytes())
group('rlc_repeat_tax_corroboration',budget=repeat_resource(),rlc=rlc_bytes()+[f('allocated','r','Actual scoped traffic allocation'),f('repeat_resource','r','Actual allocation independently attributed to RLC repeated payload, with HARQ-only repeats excluded')])
exclude('rlc_repeat_tax_discriminator',hproc='Actual matched RLC byte population; adverse means HARQ-only repeats misclassified as RLC',measurement='Actual matched workload observations; adverse means misaligned measurement layer or definition',pdcp='Actual matched upper-layer delivery observations; adverse means duplicate delivery counting')

for slug,label in (('rank_mix','scheduled layers 1 through 8'),('mcs_mix','ordered scheduled MCS indices 0 through 31 of exact applicable table')):
    group(slug+'_observation',rate=payload(),sched=histogram(label))
group('rank_mix_corroboration',demand=matched_demand('qualified link/traffic strata')+partition('Matched cohort observations; adverse means materially changed offered traffic context'),
      rate=cohorts('qualified link/traffic strata'),rf=identity('Independent matched link/traffic strata')+partition('Matched observations; adverse means materially changed link context'),
      sched=cohorts('qualified link/traffic strata')+[f('layer_weight','nv','Sum of scheduled layers weighted by actual allocated PRB-symbols per stratum')])
exclude('rank_mix_discriminator',hproc='Matched resource observations; adverse means changed HARQ workload',measurement='Matched observations; adverse means rank/measurement definition mismatch',sched='Actual matched allocated observations; adverse means changed MCS distribution')
group('mcs_mix_corroboration',hproc=identity('Exact two matched rank/resource strata')+cohorts('matched rank/resource strata')[1:]+partition('Actual matched scheduled observations; adverse means unresolved or failed decode within selected successful-decode scope'),
      rf=identity('Exact two independently matched rank/resource strata')+partition('Matched selected observations; adverse means materially changed link context'),
      sched=cohorts('matched rank/resource strata')+[f('mcs_weight','nv','Sum of actual scheduled MCS indices weighted by resource in each matched stratum'),f('rank_weight','nv','Sum of actual scheduled layers weighted by resource in each matched stratum'),f('table','t','Exact applicable ordered MCS table identity')])
exclude('mcs_mix_discriminator',hproc='Matched attempts; adverse means aggressive MCS followed by retries',measurement='Matched observations; adverse means different applicable MCS table or measurement boundary',rf='Matched observations; adverse means independently justified adaptation to changed link context')
group('overhead_expansion_observation',budget=nominal(),rate=[f('delivered','b','Actual distinct useful delivered bytes at matched boundary')])
group('overhead_expansion_corroboration',budget=nominal(),ctrl=[f('control','r','Actual control resource exposure'),f('reference','r','Actual reference resource exposure'),f('reserved','r','Actual other reserved non-payload exposure')],
      hproc=repeat_resource())
group('overhead_expansion_discriminator',budget=nominal()+identity('Exact nominal grid and traffic exclusion definition'),measurement=nominal()+identity('Independently reconciled denominator/exclusion definition')+partition('Compared resource observations; adverse means already excluded overhead counted again'))
group('usable_symbol_loss_observation',budget=symbols(),rate=[f('delivered','b','Distinct useful delivered bytes at exact matched boundary'),f('seconds','s','Actual matched observation exposure seconds')])
group('usable_symbol_loss_corroboration',budget=symbols()+identity('Actual applicable direction-specific grid and traffic-symbol definition'),
      conf=symbols()+identity('Independent effective configuration/observed usable direction-specific grid definition'))
exclude('usable_symbol_loss_discriminator',hproc='Actual matched resource observations; adverse means physical retransmission-only efficiency loss',measurement='Actual matched resource observations; adverse means changed PRB/grid definition')
group('edge_load_cost_observation',budget=resources(),rate=cohorts('weak-link active, other active'),rf=cohorts('weak-link active, other active')+partition('Actual matched active users; adverse means independently verified weak-link context'))
group('edge_load_cost_corroboration',budget=cohorts('matched weak-link and other active strata'),
      cap=identity('Exact independently matched device/feature strata')+partition('Matched active users; adverse means incompatible feature/capability context'),
      demand=matched_demand('matched weak-link and other active strata'))
exclude('edge_load_cost_discriminator',interf='Matched active observations; adverse means verified interference impairment',qos='Matched observations; adverse means binding unequal policy or priority',rf='Matched weak-link observations; adverse means cost within independently approved expected coverage-service envelope',sched='Matched observations; adverse means independently confirmed scheduling disparity')
group('allocation_disparity_observation',demand=matched_demand('comparable backlogged cohorts'),sched=cohorts('comparable backlogged cohorts'),
      service=cohorts('comparable backlogged cohorts'))
group('allocation_disparity_corroboration',demand=matched_demand('comparable backlogged cohorts')+[f('opening','bv','Actual opening queue bytes per cohort'),f('closing','bv','Actual closing queue bytes per cohort'),f('discard','bv','Actual explicitly discarded bytes per cohort')],
      sched=cohorts('comparable backlogged cohorts')+[f('a_samples','rv','Actual useful allocation resource per distinct equal-exposure cohort A interval'),f('b_samples','rv','Actual useful allocation resource per distinct equal-exposure cohort B interval')])
exclude('allocation_disparity_discriminator',cap='Matched cohort observations; adverse means device/feature limit',qos='Matched cohort observations; adverse means intentional priority or rate cap',rf='Matched cohort observations; adverse means independently resolved RF/resource feasibility restriction')
group('carrier_aggregation_unused_observation',budget=[f('available','r','Actual usable eligible secondary-carrier traffic PRB-symbols'),f('allocated','r','Actual allocated eligible secondary-carrier traffic PRB-symbols')],cap=identity('Exact CA-capable eligible carrier/cohort definition')+count('Actual eligible backlogged secondary-carrier opportunities'),
      demand=backlog()+identity('Exact CA-eligible backlogged cohort definition'),paths=identity('Exact CA-eligible usable secondary-carrier population')+opportunity()+[f('primary','b','Distinct useful new payload on primary leg'),f('secondary','b','Distinct useful new payload on secondary leg')])
group('carrier_aggregation_unused_corroboration',demand=identity('Exact CA-capable backlogged eligible cohort')+count('Independent eligible backlogged secondary-carrier opportunities'),
      paths=identity('Exact CA-capable backlogged eligible cohort')+opportunity(),sched=identity('Exact independently matched CA opportunity population')+opportunity())
exclude('carrier_aggregation_unused_discriminator',cap='Matched eligible observations; adverse means device/combination capability restriction',conf='Matched observations; adverse means deliberate secondary-carrier deactivation or applicable restriction',demand='Matched observations; adverse means inactivity or no demand',power='Matched observations; adverse means independently verified power-sharing restriction',rf='Matched observations; adverse means target RF/resource feasibility restriction')

for c,fields in DEFS.items():FIELDS.setdefault(c,{}).update({k:v[:2] for k,v in fields.items()})
for op,codes in GROUPS.items():
    for c in codes:FIELDS[c].update({op+'_context':('token','token'),op+'_lineage':('token','token'),op+'_complete':('flag','bool')})
NEW_SLUGS=('retransmission-tax','rlc-repeat-tax','rank-mix','mcs-mix','overhead-expansion','usable-symbol-loss','edge-load-cost','allocation-disparity','carrier-aggregation-unused')
SLUGS=(*prev.SLUGS,*NEW_SLUGS)
TARGETS={**prev.TARGETS,**{('nr.cap.'+s,e):'resource_efficiency_anomaly' if e=='symptom' else s.replace('-','_')+'_'+u for s in NEW_SLUGS for e,u in [('symptom',''),('e1','observation'),('e2','corroboration'),('e3','discriminator')]}}
REQUIRED={**prev.REQUIRED,**{op:{'ctx',*codes} for op,codes in GROUPS.items()}}
METRICS={**prev.METRICS,**{op:'capacity_anomaly_observed' if op=='resource_efficiency_anomaly' else 'capacity_'+op for op in GROUPS}}
MATCH.update({
 'retransmission_tax_corroboration':{'budget':('retransmission_tax_observation',('allocated',))},
 'rlc_repeat_tax_corroboration':{'rlc':('rlc_repeat_tax_observation',('original','repeated','total','unresolved'))},
 'overhead_expansion_corroboration':{'budget':('overhead_expansion_observation',('nominal','overhead','traffic','unresolved_grid'))},
 'overhead_expansion_discriminator':{'budget':('overhead_expansion_observation',('nominal','overhead','traffic','unresolved_grid'))},
 'usable_symbol_loss_corroboration':{'budget':('usable_symbol_loss_observation',('nominal','unusable','usable','unresolved_grid'))},
 'allocation_disparity_corroboration':{c:('allocation_disparity_observation',('id','allocated','delivered') if c=='sched' else ('id','offered','eligible','backlogged')) for c in ('demand','sched')},
 'carrier_aggregation_unused_corroboration':{'paths':('carrier_aggregation_unused_observation',('id','eligible','inactive','unscheduled','scheduled_no_payload','useful','unresolved'))},
})
def rows(b,op,phases):
    b.context(*phases,baseline_normal='baseline' in phases);codes=GROUPS[op];seen=set()
    _paired_context(b,*[(c,op+'_context') for c in codes],phases=phases)
    checks=MATCH.get(op,{})
    fields={c:list(G_FIELDS[op][c]) for c in codes}
    if op in ('rank_mix_corroboration','mcs_mix_corroboration'):
        fields['sched'].extend(op.replace('_corroboration','_observation')+'_'+k for k in ('hist','delivered'))
    for c,(other,keys) in checks.items():fields[c].extend(other+'_'+k for k in keys)
    out=[]
    for p in phases:
        data=[]
        for row in _joined_bins(b,p,codes,op,fields,seen):
            for c,(other,keys) in checks.items():
                _require(all(row[c][op+'_'+k]==row[c][other+'_'+k] for k in keys),'same-source matched predicate accounting conflicts')
            data.append({c:{k.removeprefix(op+'_'):v for k,v in vals.items()} for c,vals in row.items()})
        out.append(data)
    return out

def compare(b,op,fn,phases=('current',)):
    results=[fn(*r) for r in zip(*rows(b,op,phases))]
    return sustain(b,[x[0] for x in results],[x[1] for x in results])
def efficiency(r):return _ratio(r['delivered']*8,r['allocated'],'actual allocated traffic resource')
def identity_stable(a,c):
    _require(ident(a)==ident(c),'matched reference definition changed')
def same(a,c,keys):_require(all(a[k]==c[k] for k in keys),'independent matched resource or outcome accounting conflicts')
def conserved(r,total,keys):
    unresolved={'allocated':'unresolved_resource','nominal':'unresolved_grid'}.get(total,'unresolved')
    _require(r[unresolved]==0 and sum(r[k] for k in keys)==r[total],'incomplete or nonconserving resource/workload accounting')
def vector(r,key,n):
    x=list(map(_q,r[key]));_require(len(x)==n,'incompatible ordered population vector');return x
def symptom(b):
    def val(row):
        z,s=row['budget'],row['service'];util(z);same(z,s,('allocated','total'))
        return part(b,s),efficiency(s)
    def calc(a,c):
        x,y=val(a),val(c)
        return x[0]-y[0]>=q(b,'deficit_increase'),{'observed_discrepancy_share':m(x[0]),'reference_share':m(y[0]),'delivered_bits_per_allocated_resource':m(x[1],'bit/prb_symbol')}
    return compare(b,'resource_efficiency_anomaly',calc,PHASES)
def harq_obs(b):
    def val(r):
        same(r['budget'],r['rate'],('allocated',));return util(r['budget']),efficiency(r['rate'])
    def calc(a,c):
        x,y=val(a),val(c);decline=-change(x[1],y[1])
        return min(x[0],y[0])>=q(b,'high_utilization') and decline>=q(b,'growth_floor'),{'resource_utilization':m(x[0]),'efficiency_decline':m(decline)}
    return compare(b,'retransmission_tax_observation',calc,PHASES)
def harq_cor(b):
    def val(r):
        z,h,rf=r['budget'],r['hproc'],r['rf'];same(z,h,('allocated','first','repeat','unresolved_resource'))
        conserved(z,'allocated',('first','repeat'));p=part(b,h);quality=part(b,rf);same(h,rf,('total',))
        _require(rf['bad']<=h['bad'],'degraded-link repeats exceed observed repeats')
        return rat(z['repeat'],z['allocated']),p,quality
    def calc(a,c):
        x,y=val(a),val(c);rise=x[0]-y[0]
        return rise>=q(b,'deficit_increase') and x[1]>y[1] and x[2]>y[2],{'repeat_resource_share':m(x[0]),'repeat_resource_share_increase':m(rise),'degraded_link_repeat_share':m(x[2])}
    return compare(b,'retransmission_tax_corroboration',calc,PHASES)
def rlc_obs(b):
    def val(r):
        z=r['rlc'];conserved(z,'total',('original','repeated'))
        return _ratio(z['repeated'],r['rate']['delivered'],'unique upper-layer delivered bytes')
    def calc(a,c):
        x,y=val(a),val(c);return x-y>=q(b,'deficit_increase'),{'repeat_bytes_per_unique_delivered_byte':m(x),'reference_ratio':m(y)}
    return compare(b,'rlc_repeat_tax_observation',calc,PHASES)
def rlc_cor(b):
    def val(r):
        z,s=r['budget'],r['rlc'];conserved(z,'allocated',('first','repeat'));conserved(s,'total',('original','repeated'));same(z,s,('allocated',))
        _require(s['repeat_resource']<=z['first'],'RLC-only workload allocation overlaps physical repeats')
        return rat(s['repeated'],s['total']),rat(s['repeat_resource'],s['allocated'])
    def calc(a,c):
        x,y=val(a),val(c)
        return min(x[0]-y[0],x[1]-y[1])>=q(b,'deficit_increase'),{'rlc_repeat_workload_share':m(x[0]),'rlc_repeat_resource_share':m(x[1])}
    return compare(b,'rlc_repeat_tax_corroboration',calc,PHASES)
def mix_obs(b,slug):
    n,start=(8,1) if slug=='rank_mix' else (32,0)
    def val(r):
        s,rate=r['sched'],r['rate'];h,d=vector(s,'hist',n),vector(s,'delivered',n)
        _require(sum(h)==rate['allocated'] and sum(d)==rate['delivered'] and all(x>0 or y==0 for x,y in zip(h,d)),'histogram does not reconcile exact allocation and delivery')
        return _ratio(sum((i+start)*x for i,x in enumerate(h)),sum(h),'scheduled weighted allocation'),efficiency(rate)
    def calc(a,c):
        identity_stable(a,c);x,y=val(a),val(c)
        return -change(x[0],y[0])>=q(b,'growth_floor') and -change(x[1],y[1])>=q(b,'growth_floor'),{'weighted_scheduled_mix':m(x[0],'count'),'reference_mix':m(y[0],'count'),'efficiency_decline':m(-change(x[1],y[1]))}
    return compare(b,slug+'_observation',calc,PHASES)
def cohort_cost(r):
    a,d=vector(r,'allocated',2),vector(r,'delivered',2)
    return a,d,[_ratio(y*8,x,'qualified cohort resource') for x,y in zip(a,d)]
def demand_stats(r):
    o,e,k=(vector(r,key,2) for key in ('offered','eligible','backlogged'))
    return o,e,[rat(x,y,'eligible cohort exposure') for x,y in zip(k,e)]
def mix_cor(b,slug):
    def val(r):
        ident(r);s=r['sched'];a,d,ef=cohort_cost(s)
        other=r['rate'] if slug=='rank_mix' else r['hproc'];same(s,other,('allocated','delivered'))
        weight=vector(s,'layer_weight' if slug=='rank_mix' else 'mcs_weight',2)
        lo,hi=(1,8) if slug=='rank_mix' else (0,31)
        obs=slug+'_observation_';h=vector(s,obs+'hist',hi-lo+1);p=vector(s,obs+'delivered',hi-lo+1)
        _require(sum(h)==sum(a) and sum(p)==sum(d) and sum((i+lo)*v for i,v in enumerate(h))==sum(weight),'conditional scheduled strata do not reconcile observed mix')
        _require(all(lo*x<=y<=hi*x for x,y in zip(a,weight)),'weighted scheduled mix outside exact bin definition')
        weighted=[_ratio(y,x,'matched stratum allocation') for x,y in zip(a,weight)]
        share=[rat(x,sum(a)) for x in a]
        conf=[part(b,r['rf'])]
        if slug=='rank_mix':
            o,e,k=demand_stats(r['demand']);conf.append(part(b,r['demand']))
            extra=[_ratio(x,y,'eligible demand exposure') for x,y in zip(o,e)]+k
        else:
            conf.append(part(b,r['hproc']));rank=vector(s,'rank_weight',2)
            _require(all(x<=y<=8*x for x,y in zip(a,rank)),'rank-weighted allocation invalid')
            extra=[_ratio(y,x,'matched rank resource') for x,y in zip(a,rank)]
        return weighted,ef,share,conf,extra
    def calc(a,c):
        identity_stable(a,c)
        if slug=='mcs_mix':same(a['sched'],c['sched'],('table',))
        x,y=val(a),val(c)
        stable=all(abs(p-z)<=q(b,'stability') for p,z in zip(x[2],y[2])) and all(abs(change(p,z))<=q(b,'stability') for p,z in zip(x[4],y[4]))
        mix=[-change(p,z) for p,z in zip(x[0],y[0])];eff=[-change(p,z) for p,z in zip(x[1],y[1])]
        return stable and max(x[3]+y[3])<=q(b,'confounder_max') and min(mix+eff)>=q(b,'growth_floor'),{'conditional_mix_declines':[m(v) for v in mix],'conditional_efficiency_declines':[m(v) for v in eff],'current_resource_shares':[m(v) for v in x[2]]}
    return compare(b,slug+'_corroboration',calc,PHASES)
def grid(r,excluded,remaining):
    conserved(r,'nominal',(excluded,remaining));return rat(r[excluded],r['nominal'])
def overhead(b,cor=False):
    def val(r):
        z=r['budget'];p=grid(z,'overhead','traffic')
        if cor:
            ctrl,h=r['ctrl'],r['hproc'];_require(sum(ctrl[k] for k in ('control','reference','reserved'))==z['overhead'],'exclusive overhead partition mismatch')
            conserved(h,'allocated',('first','repeat'));_require(h['allocated']<=z['traffic'],'traffic allocation exceeds remaining grid')
            return p,rat(h['repeat'],h['allocated'])
        return p,_ratio(r['rate']['delivered']*8,z['nominal'],'nominal resource')
    def calc(a,c):
        x,y=val(a),val(c);rise=x[0]-y[0]
        ok=abs(x[1]-y[1])<=q(b,'stability') if cor else -change(x[1],y[1])>=q(b,'growth_floor')
        return rise>=q(b,'deficit_increase') and ok,{'overhead_share':m(x[0]),'overhead_share_increase':m(rise),'repeat_share_change' if cor else 'nominal_efficiency_decline':m(x[1]-y[1] if cor else -change(x[1],y[1]))}
    return compare(b,'overhead_expansion_'+('corroboration' if cor else 'observation'),calc,PHASES)
def overhead_dis(b):
    def calc(r):
        z,s=r['budget'],r['measurement'];ident(r);grid(z,'overhead','traffic');same(z,s,('nominal','overhead','traffic','unresolved_grid'));p=part(b,s)
        return p<=q(b,'confounder_max'),{'double_count_share':m(p)}
    return compare(b,'overhead_expansion_discriminator',calc)
def symbol(b,cor=False):
    def val(r):
        z=r['budget'];grid(z,'unusable','usable')
        if cor:ident(r);same(z,r['conf'],('nominal','unusable','usable','unresolved_grid'));return z['nominal'],z['usable'],None
        s=r['rate'];return z['nominal'],z['usable'],_ratio(s['delivered']*8,s['seconds'],'actual matched exposure')
    def calc(a,c):
        if cor:identity_stable(a,c)
        x,y=val(a),val(c);decline=-change(x[1],y[1]);stable=abs(change(x[0],y[0]))<=q(b,'stability')
        return stable and decline>=q(b,'growth_floor') and (cor or -change(x[2],y[2])>=q(b,'growth_floor')),{'usable_resource_decline':m(decline),'nominal_resource_change':m(change(x[0],y[0]))}
    return compare(b,'usable_symbol_loss_'+('corroboration' if cor else 'observation'),calc,PHASES)
def edge(b,cor=False):
    def calc(r):
        ident(r)
        if cor:
            a,d,ef=cohort_cost(r['budget']);o,e,k=demand_stats(r['demand'])
            dem=[_ratio(x,y,'eligible offered demand exposure') for x,y in zip(o,e)]
            extra=abs(change(*dem))<=q(b,'stability') and min(k)>=q(b,'backlog_floor') and part(b,r['cap'])<=q(b,'confounder_max')
        else:
            a,d,ef=cohort_cost(r['rate']);same(r['rate'],r['rf'],('allocated','delivered'));util(r['budget'])
            _require(sum(a)==r['budget']['allocated'],'weak-link resource partition does not reconcile budget')
            extra=part(b,r['rf'])>0
        excess=rat(a[0],sum(a))-rat(d[0],sum(d))
        return extra and excess>=q(b,'deficit_increase') and -change(*ef)>=q(b,'growth_floor'),{'weak_link_resource_share':m(rat(a[0],sum(a))),'weak_link_payload_share':m(rat(d[0],sum(d))),'resource_payload_excess':m(excess),'conditional_efficiency_gap':m(-change(*ef))}
    return compare(b,'edge_load_cost_'+('corroboration' if cor else 'observation'),calc)
def disparity(b,cor=False):
    def calc(r):
        ident(r);s,d=r['sched'],r['demand'];a,p,ef=cohort_cost(s);o,e,k=demand_stats(d)
        demand=[_ratio(x,y,'eligible demand exposure') for x,y in zip(o,e)]
        allocation=[_ratio(x,y,'equal cohort exposure') for x,y in zip(a,e)]
        service=[_ratio(x,y,'equal cohort exposure') for x,y in zip(p,e)]
        gap=lambda v:1-rat(min(v),max(v))
        stable=gap(demand)<=q(b,'stability') and min(k)>=q(b,'backlog_floor')
        extra=True
        if cor:
            op,cl,discard=(vector(d,key,2) for key in ('opening','closing','discard'))
            _require(all(x+y==z+t+w for x,y,z,t,w in zip(op,o,p,cl,discard)),'queue workload does not conserve')
            sa,sb=s['a_samples'],s['b_samples'];_require(len(sa)==len(sb)>=b.criteria['min_events'] and sum(map(_q,sa))==a[0] and sum(map(_q,sb))==a[1],'allocation sample distribution does not reconcile')
            medians=[med(b,sa),med(b,sb)];loser=0 if allocation[0]<allocation[1] else 1;other=1-loser
            extra=gap(medians)>=q(b,'growth_floor') and medians[loser]<medians[other] and cl[loser]-op[loser]>cl[other]-op[other]
        else:same(s,r['service'],('allocated','delivered'))
        return stable and extra and gap(allocation)>=q(b,'growth_floor') and gap(service)>=q(b,'growth_floor') and (allocation[0]-allocation[1])*(service[0]-service[1])>0,{'allocation_disparity':m(gap(allocation)),'service_disparity':m(gap(service))}
    return compare(b,'allocation_disparity_'+('corroboration' if cor else 'observation'),calc)
def ca(b,cor=False):
    def calc(r):
        ident(r);p=r['paths'];keys=('inactive','unscheduled','scheduled_no_payload','useful');conserved(p,'eligible',keys)
        _require(p['eligible']>=b.criteria['min_events'],'insufficient distinct CA opportunity population')
        loss=1-rat(p['useful'],p['eligible'])
        if cor:
            same(p,r['sched'],('eligible',*keys,'unresolved'));_require(r['demand']['total']==p['eligible'],'unmatched backlogged opportunity population')
            extra=max(rat(p[k],p['eligible']) for k in keys[:-1])>=q(b,'deficit_increase')
            details={k+'_share':m(rat(p[k],p['eligible'])) for k in keys}
        else:
            _require(r['cap']['total']==p['eligible'],'unmatched CA capability population')
            share=rat(p['secondary'],p['primary']+p['secondary']);headroom=1-util(r['budget'])
            _require((p['useful']>0)==(p['secondary']>0),'secondary useful outcome and payload contradict')
            extra=share<=q(b,'confounder_max') and headroom>=q(b,'target_headroom') and back(r['demand'])>=q(b,'backlog_floor')
            details={'secondary_payload_share':m(share),'qualified_secondary_headroom':m(headroom)}
        return extra and loss>=q(b,'adverse_floor'),{'lost_multicarrier_opportunity_share':m(loss),**details}
    return compare(b,'carrier_aggregation_unused_'+('corroboration' if cor else 'observation'),calc)
def exc(b,op):
    def calc(r):
        shares=[part(b,x) for x in r.values()]
        return max(shares)<=q(b,'confounder_max'),{'confounder_shares':[m(x) for x in shares]}
    return compare(b,op,calc)
CALCULATORS={**prev.CALCULATORS,'resource_efficiency_anomaly':symptom,
 'retransmission_tax_observation':harq_obs,'retransmission_tax_corroboration':harq_cor,
 'rlc_repeat_tax_observation':rlc_obs,'rlc_repeat_tax_corroboration':rlc_cor,
 'rank_mix_observation':lambda b:mix_obs(b,'rank_mix'),'rank_mix_corroboration':lambda b:mix_cor(b,'rank_mix'),
 'mcs_mix_observation':lambda b:mix_obs(b,'mcs_mix'),'mcs_mix_corroboration':lambda b:mix_cor(b,'mcs_mix'),
 'overhead_expansion_observation':overhead,'overhead_expansion_corroboration':lambda b:overhead(b,True),'overhead_expansion_discriminator':overhead_dis,
 'usable_symbol_loss_observation':symbol,'usable_symbol_loss_corroboration':lambda b:symbol(b,True),
 'edge_load_cost_observation':edge,'edge_load_cost_corroboration':lambda b:edge(b,True),
 'allocation_disparity_observation':disparity,'allocation_disparity_corroboration':lambda b:disparity(b,True),
 'carrier_aggregation_unused_observation':ca,'carrier_aggregation_unused_corroboration':lambda b:ca(b,True)}
for op in GROUPS:
    if op.endswith('_discriminator') and op not in CALCULATORS:CALCULATORS[op]=lambda b,op=op:exc(b,op)
assert set(CALCULATORS)==set(REQUIRED)==set(METRICS)
FAMILY=dict(prev.FAMILY,definition_version='0.13.0',definition_schema='calculation-definition-v040',snapshot_schema='calculation-snapshot-v040',
            target_map=TARGETS,required_map=REQUIRED,metrics=METRICS,fields=FIELDS,calculators=CALCULATORS)

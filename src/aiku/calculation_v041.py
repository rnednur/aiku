"""Qualified service, demand and capacity-accessibility comparisons.

All event/flow identities and policy applicability are independently normalized.
No native counters, network access, policy enforcement or steering.
"""
from . import calculation_v040 as prev
from .calculation import _require,_ratio,_q
from .calculation_v029 import _paired_context
from .calculation_v031 import _joined_bins

FIELDS={c:dict(v) for c,v in prev.FIELDS.items()}
CALC_PREFIX=prev.CALC_PREFIX;PHASES=prev.PHASES
T={**prev.T,'bpsv':('bit/s','bounded_numeric_vector'),'binary':('flag','binary_vector')}
DEFS={};GROUPS={};G_FIELDS={};MATCH={}
f=prev.f;identity=prev.identity;partition=prev.partition;resources=prev.resources;backlog=prev.backlog
q=prev.q;m=prev.m;sustain=prev.sustain;rat=prev.rat;change=prev.change;util=prev.util;back=prev.back;part=prev.part;ident=prev.ident
same=prev.same;vector=prev.vector;identity_stable=prev.identity_stable

def group(op,**sources):
    GROUPS[op]=tuple(sources);G_FIELDS[op]={}
    for c,fields in sources.items():
        G_FIELDS[op][c]=[]
        for name,kind,desc in fields:
            field=op+'_'+name;_require(field not in DEFS.setdefault(c,{}),'duplicate field')
            DEFS[c][field]=(*T[kind],desc);G_FIELDS[op][c].append(field)
def exclude(op,**sources):group(op,**{c:partition(d) for c,d in sources.items()})
def count(desc):return [f('total','n',desc)]
def scoped(label):return identity('Exact ordered independently resolved '+label+' population and boundary')
def bytes_demand():return [f('offered','b','Actual available distinct new demand bytes, including opening eligible backlog')]+backlog()
def rate_bytes():return [f('delivered','b','Actual distinct useful delivered bytes at exact matched service boundary'),f('seconds','s','Actual matched observation exposure seconds')]
def flow_policy(label):
    return scoped(label)+[f('objective','bpsv','Actual effective applicable '+label+' bit-rate per ordered scope (not nominal class label)'),f('seconds','sv','Actual qualified eligible active exposure seconds for each scope')]
def flow_workload(label):
    return scoped(label)+[f('offered','bv','Actual eligible distinct available demand bytes, including opening backlog, per ordered scope')]
def flow_delivery(label):
    return scoped(label)+[f('delivered','bv','Actual distinct useful delivered bytes at matched boundary per ordered scope'),f('seconds','sv','Actual qualified eligible active exposure seconds for each scope')]
def classes_policy():
    return scoped('two simultaneously active classes sharing exact scheduler')+[f('objective','bv','Independently approved applicable service objective bytes during each class exposure'),f('priority','nv','Actual effective relative scheduling priority order, smaller value higher; not a 5QI inference')]
def classes_workload():
    return scoped('two simultaneous classes')+[f('offered','bv','Actual distinct available demand bytes per class including opening queue'),f('eligible','sv','Actual eligible exposure seconds per class'),f('backlogged','sv','Actual new-data-backlogged exposure seconds per class')]
def classes_delivery():
    return scoped('two simultaneous classes')+[f('delivered','bv','Actual useful distinct service bytes per class')]
def boundary():
    return scoped('distinct actual matched non-radio boundary')+[f('opening','b','Actual opening distinct byte queue'),f('arrival','b','Actual distinct incoming bytes'),f('egress','b','Actual distinct successfully transferred bytes to next boundary'),f('discard','b','Explicit distinct discarded bytes'),f('closing','b','Actual closing distinct queued bytes'),f('unresolved_bytes','b','Unresolved distinct bytes in workload')]
def carrier_grid():
    return scoped('directional matched configured carrier opportunity set')+[f('configured','r','Actual applicable configured equivalent traffic PRB-symbol exposure over complete window'),f('available','r','Actual verified usable exposure from surviving carriers'),f('unavailable','r','Actual verified unavailable exposure, disjoint from usable'),f('unresolved_grid','r','Unresolved exposure')]
def target_budget():
    return [f('available','r','Actual usable direction-specific target resource exposure'),f('allocated','r','Actual allocated target resource exposure, same denominator')]
def cohort_stage(label):
    return scoped(label)+[f('total','n','Distinct observed eligible requests with complete follow-up'),f('retained','n','Distinct confirmed retained on source layer'),f('transitioned','n','Distinct confirmed successful transfer to target'),f('other','n','Other resolved outcomes'),f('unresolved','n','Unresolved outcomes')]
def feasibility(label):return scoped(label)+[f('eligible','binary','Ordered actual per-request independently verified eligibility indicator (1 eligible, 0 explicitly ineligible); no unresolved outcomes')]

group('gbr_shortfall_observation',demand=flow_workload('GBR flow'),qos=flow_policy('GBR flow'),rate=flow_delivery('GBR flow'))
group('gbr_shortfall_corroboration',budget=resources(),flow=flow_workload('GBR flow')+flow_delivery('GBR flow')[1:],qos=flow_policy('GBR flow'))
group('gbr_shortfall_discriminator',demand=flow_workload('GBR flow'),qos=flow_policy('GBR flow')+partition('Actual matched GBR flow observations; adverse means policy applicability mismatch'),flow=partition('Actual matched eligible GBR flow observations; adverse means confirmed upstream service-feed constraint')+scoped('GBR flow'))

group('qos_contention_observation',budget=resources(),qos=classes_policy(),service=classes_workload()+classes_delivery()[1:])
group('qos_contention_corroboration',demand=classes_workload()+[f('opening','bv','Actual opening queue bytes per class'),f('closing','bv','Actual closing queue bytes per class'),f('discard','bv','Actual explicit discarded bytes per class')],qos=classes_policy(),rate=classes_delivery()+[f('allocated','rv','Actual eligible shared scheduler allocation per class')])
exclude('qos_contention_discriminator',admission='Matched concurrent class requests; adverse means distinct admission failures',qos='Matched concurrent class observations; adverse means applicable policing or configured rate limits rather than contention')

group('ambr_mix_observation',demand=flow_workload('applicable aggregate rate-policy scope')+[f('backlogged','sv','Actual new-demand-backlogged exposure seconds per exact aggregate policy scope')],qos=flow_policy('applicable aggregate rate-policy scope'),rate=flow_delivery('applicable aggregate rate-policy scope'),
      sched=resources()+partition('Actual matched policy-scope requests; adverse means confirmed resource constraint'))
group('ambr_mix_corroboration',qos=flow_policy('applicable aggregate rate-policy scope')+partition('Actual matched scopes; adverse means confirmed policy attribution mismatch'),
      rate=flow_delivery('applicable aggregate rate-policy scope')+[f('observed_cap','bpsv','Independently verified applicable aggregate policy ceiling per exact session/UE scope')])
exclude('ambr_mix_discriminator',app='Matched aggregate policy scopes; adverse means application limitation',qos='Matched scopes; adverse means policy applied to a different scope or layer',sched='Matched scopes; adverse means radio resource shortage')

group('application_demand_observation',availability=target_budget(),rate=rate_bytes(),sched=target_budget())
group('application_demand_corroboration',demand=bytes_demand(),flow=boundary()+backlog())
exclude('application_demand_discriminator',cap='Matched eligible demand observations; adverse means unsupported actual target capability',flow='Matched demand observations; adverse means upstream feed constraint',qos='Matched demand observations; adverse means applicable shaping or rate ceiling',rf='Matched demand observations; adverse means inaccessible radio target')

group('dl_buffer_starvation_observation',demand=bytes_demand()+count('Actual distinct qualified demand-present sampling opportunities'),flow=partition('Actual matched demand-present DL scheduling opportunities; adverse means verified empty target scheduling buffer'),sched=partition('Independent actual same demand-present opportunities; adverse means verified empty target scheduling buffer'))
group('dl_buffer_starvation_corroboration',demand=bytes_demand(),flow=boundary()+[f('target_opening','b','Actual opening radio scheduling buffer bytes'),f('target_delivered','b','Actual distinct useful target queue egress bytes'),f('target_discard','b','Actual explicitly resolved target buffer discard bytes'),f('target_closing','b','Actual closing target scheduling buffer bytes'),f('target_unresolved','b','Unresolved target buffer bytes')])
exclude('dl_buffer_starvation_discriminator',app='Actual matched demand observations; adverse means application limitation',measurement='Matched scheduler buffer samples; adverse means incomplete or wrong buffer visibility',qos='Matched observations; adverse means applicable rate policy')

group('transport_feed_observation',budget=resources(),demand=bytes_demand(),flow=rate_bytes()+partition('Actual matched non-radio boundary observations; adverse means verified feed impairment'),rate=rate_bytes())
group('transport_feed_corroboration',demand=bytes_demand(),flow=boundary(),transport=boundary()+partition('Actual matched non-radio boundary observations; adverse means verified queue/loss/delay/processing impairment'))
exclude('transport_feed_discriminator',app='Matched demand observations; adverse means low application demand',measurement='Matched service boundaries; adverse means measurement-layer or identity mismatch',qos='Matched scopes; adverse means applicable rate policy ceiling')

group('carrier_unavailability_observation',availability=carrier_grid(),budget=target_budget()+identity('Exact directional surviving resource opportunity set'))
group('carrier_unavailability_corroboration',availability=carrier_grid(),budget=target_budget()+identity('Exact directional surviving resource opportunity set'),mob=cohort_stage('matched affected original carrier cohort'))
exclude('carrier_unavailability_discriminator',cap='Matched affected observations; adverse means unsupported UE combination rather than lost carrier',conf='Matched affected observations; adverse means deliberate energy saving with no unmet service',demand='Matched affected observations; adverse means no unmet eligible demand')

group('band_eligibility_observation',budget=target_budget(),demand=bytes_demand()+count('Distinct actual backlogged source-layer cohort opportunities'),paths=cohort_stage('actual source to alternate-layer matched cohort'))
group('band_eligibility_corroboration',cap=feasibility('actual device/combination eligibility'),conf=feasibility('effective target configuration/restriction'),rf=feasibility('actual independently qualified target link feasibility'),topo=feasibility('actual topology and target relationship eligibility'))
group('band_eligibility_discriminator',availability=target_budget(),demand=bytes_demand())

group('smallcell_offload_observation',budget=target_budget()+[f('source_available','r','Actual usable source macro resources'),f('source_allocated','r','Actual allocated source macro resources')],demand=bytes_demand()+count('Distinct backlogged macro requests in exact candidate population'),topo=partition('Actual matched macro requests; adverse means verified overlapping actual small-cell service opportunity'))
group('smallcell_offload_corroboration',cap=scoped('actually feasible target small-cell cohort')+count('Distinct actual eligible macro-to-smallcell requests'),mob=cohort_stage('actually feasible target small-cell cohort'),service=scoped('actually feasible target small-cell cohort')+partition('Distinct actual eligible requests; adverse means confirmed retained source service with unmet demand'))
exclude('smallcell_offload_discriminator',demand='Matched request observations; adverse means only transient demand',rf='Matched actual eligible observations; adverse means unsuitable target RF coverage',spatial='Matched actual eligible observations; adverse means different service area')

for c,fields in DEFS.items():FIELDS.setdefault(c,{}).update({k:v[:2] for k,v in fields.items()})
for op,codes in GROUPS.items():
    for c in codes:FIELDS[c].update({op+'_context':('token','token'),op+'_lineage':('token','token'),op+'_complete':('flag','bool')})
NEW_SLUGS=('gbr-shortfall','qos-contention','ambr-mix','application-demand','dl-buffer-starvation','transport-feed','carrier-unavailability','band-eligibility','smallcell-offload')
SLUGS=(*prev.SLUGS,*NEW_SLUGS)
TARGETS={**prev.TARGETS,**{('nr.cap.'+s,e):'resource_efficiency_anomaly' if e=='symptom' else s.replace('-','_')+'_'+u for s in NEW_SLUGS for e,u in [('symptom',''),('e1','observation'),('e2','corroboration'),('e3','discriminator')]}}
REQUIRED={**prev.REQUIRED,**{op:{'ctx',*codes} for op,codes in GROUPS.items()}}
METRICS={**prev.METRICS,**{op:'capacity_'+op for op in GROUPS}}
MATCH.update({
 'gbr_shortfall_corroboration':{'qos':('gbr_shortfall_observation',('id','objective','seconds'))},
 'gbr_shortfall_discriminator':{'qos':('gbr_shortfall_observation',('id','objective','seconds')),'demand':('gbr_shortfall_observation',('id','offered'))},
 'qos_contention_corroboration':{'qos':('qos_contention_observation',('id','objective','priority'))},
 'ambr_mix_corroboration':{c:('ambr_mix_observation',('id','objective','seconds') if c=='qos' else ('id','delivered','seconds')) for c in ('qos','rate')},
 'dl_buffer_starvation_corroboration':{'demand':('dl_buffer_starvation_observation',('offered','eligible','backlogged'))},
 'transport_feed_corroboration':{'demand':('transport_feed_observation',('offered','eligible','backlogged'))},
 'carrier_unavailability_corroboration':{c:('carrier_unavailability_observation',('id','configured','available','unavailable','unresolved_grid') if c=='availability' else ('id','available','allocated')) for c in ('availability','budget')},
 'band_eligibility_discriminator':{'demand':('band_eligibility_observation',('offered','eligible','backlogged'))},
})
def rows(b,op,phases):
    if op.startswith('dl_buffer_starvation'):_require(b.scope['direction']=='DL','DL scheduling buffer starvation not applicable to UL')
    b.context(*phases,baseline_normal='baseline' in phases);codes=GROUPS[op];seen=set()
    _paired_context(b,*[(c,op+'_context') for c in codes],phases=phases)
    checks=MATCH.get(op,{});fields={c:list(G_FIELDS[op][c]) for c in codes}
    for c,(other,keys) in checks.items():fields[c].extend(other+'_'+k for k in keys)
    out=[]
    for phase in phases:
        data=[]
        for row in _joined_bins(b,phase,codes,op,fields,seen):
            for c,(other,keys) in checks.items():_require(all(row[c][op+'_'+k]==row[c][other+'_'+k] for k in keys),'same-source matched predicate accounting conflicts')
            data.append({c:{k.removeprefix(op+'_'):v for k,v in vls.items()} for c,vls in row.items()})
        out.append(data)
    return out
def compare(b,op,fn,phases=('current',)):
    res=[fn(*r) for r in zip(*rows(b,op,phases))]
    return sustain(b,[x[0] for x in res],[x[1] for x in res])

def policy_vectors(b,row,work=None,delivery=None):
    ident(row);p=row['qos'];n=len(p['objective']);_require(n>=b.criteria['min_events'],'insufficient independent policy scope population')
    cap=vector(p,'objective',n);sec=vector(p,'seconds',n)
    _require(all(x>0 for x in cap+sec),'nonpositive actual policy objective or exposure')
    targets=[x*y/8 for x,y in zip(cap,sec)]
    offered=vector(row[work],'offered',n) if work else None
    delivered=None
    if delivery:
        d=row[delivery];_require(vector(d,'seconds',n)==sec,'independent active scope exposure mismatch')
        delivered=vector(d,'delivered',n)
    if offered is not None and delivered is not None:_require(all(d<=o for d,o in zip(delivered,offered)),'delivered bytes exceed distinct available demand')
    return cap,targets,offered,delivered

def gbr(b,kind):
    op='gbr_shortfall_'+kind
    def calc(r):
        work='flow' if kind=='corroboration' else 'demand'
        delivery='flow' if kind=='corroboration' else 'rate' if kind=='observation' else None
        _,t,o,d=policy_vectors(b,r,work,delivery);adequate=[x>=y for x,y in zip(o,t)]
        eligible_share=_ratio(_q(sum(adequate)),len(t),'ordered active GBR scopes')
        if kind=='discriminator':
            p=[part(b,r[c]) for c in ('qos','flow')]
            _require(all(r[c]['total']==len(t) for c in ('qos','flow')),'discriminator scope population mismatch')
            return eligible_share>=1-q(b,'confounder_max') and max(p)<=q(b,'confounder_max'),{'adequate_demand_share':m(eligible_share),'confounder_shares':[m(x) for x in p]}
        deficit=[max(_q(0),1-_ratio(x,y,'applicable GBR service objective')) for x,y in zip(d,t)]
        short=_ratio(_q(sum(a and z>=q(b,'growth_floor') for a,z in zip(adequate,deficit))),len(t),'active GBR scope population')
        ok=short>=q(b,'adverse_floor');details={'adequate_demand_share':m(eligible_share),'deficient_flow_share':m(short)}
        if kind=='corroboration':
            u=util(r['budget']);ok=ok and u>=q(b,'high_utilization');details['radio_utilization']=m(u)
        return ok,details
    return compare(b,op,calc)

def qos_contention(b,cor=False):
    def calc(r):
        ident(r);pol=r['qos'];d=r['demand' if cor else 'service'];s=r['rate' if cor else 'service']
        t=vector(pol,'objective',2);priority=vector(pol,'priority',2)
        o,e,k=(vector(d,key,2) for key in ('offered','eligible','backlogged'));v=vector(s,'delivered',2)
        _require(all(x>0 for x in t+e) and all(x<=y for x,y in zip(v,o)) and priority[0]!=priority[1],'noncomparable class service, demand or actual priority definition')
        bk=[rat(x,y) for x,y in zip(k,e)];deficit=[max(_q(0),1-_ratio(x,y,'class service objective')) for x,y in zip(v,t)]
        low=0 if priority[0]>priority[1] else 1;high=1-low
        gap=deficit[low]-deficit[high];ok=all(a>=z for a,z in zip(o,t)) and min(bk)>=q(b,'backlog_floor') and gap>=q(b,'deficit_increase')
        details={'lower_priority_deficit':m(deficit[low]),'higher_priority_deficit':m(deficit[high]),'deficit_gap':m(gap)}
        if cor:
            opening,closing,discard=(vector(d,key,2) for key in ('opening','closing','discard'))
            _require(all(a<=z and v[i]+closing[i]+discard[i]==z for i,(a,z) in enumerate(zip(opening,o))),'class queue conservation failed')
            allocation=vector(s,'allocated',2);_require(sum(allocation)>0,'no actual shared resource allocation')
            ok=ok and closing[low]-opening[low]>closing[high]-opening[high] and _ratio(allocation[low],e[low],'class exposure')<_ratio(allocation[high],e[high],'class exposure')
            details['lower_priority_allocation_share']=m(rat(allocation[low],sum(allocation)))
        else:
            u=util(r['budget']);ok=ok and u>=q(b,'high_utilization');details['radio_utilization']=m(u)
        return ok,details
    return compare(b,'qos_contention_'+('corroboration' if cor else 'observation'),calc)

def ambr(b,cor=False):
    def calc(r):
        cap,t,o,d=policy_vectors(b,r,None if cor else 'demand','rate')
        near=[abs(change(x,y))<=q(b,'stability') for x,y in zip(d,t)]
        if cor:
            _require(vector(r['rate'],'observed_cap',len(cap))==cap and r['qos']['total']==len(cap),'independent applicable rate policy ceiling/scope mismatch')
            eligible=part(b,r['qos'])<=q(b,'confounder_max')
        else:
            eligible=1-util(r['sched'])>=q(b,'target_headroom') and part(b,r['sched'])<=q(b,'confounder_max')
            _require(r['sched']['total']==len(t),'matched scheduler policy-scope count mismatch')
            seconds=vector(r['qos'],'seconds',len(t));backlogged=vector(r['demand'],'backlogged',len(t));shares=[rat(k,e,'actual policy-scope active exposure') for k,e in zip(backlogged,seconds)]
            near=[n and a>=z*(1+q(b,'growth_floor')) and k>=q(b,'backlog_floor') for n,a,z,k in zip(near,o,t,shares)]
        s=_ratio(_q(sum(near)),len(t),'qualified policy scope population')
        return eligible and s>=q(b,'adverse_floor'),{'near_ceiling_scope_share':m(s),'applicable_policy_scope_count':m(_q(len(t)),'count')}
    return compare(b,'ambr_mix_'+('corroboration' if cor else 'observation'),calc)

def service_boundary(r):
    _require(r['unresolved_bytes']==0 and r['opening']+r['arrival']==r['egress']+r['discard']+r['closing'],'non-radio boundary queue byte accounting does not conserve')
    return r['opening']+r['arrival']
def application(b,cor=False):
    def val(r):
        if cor:
            s=r['flow'];d=r['demand'];available=service_boundary(s);_require(available==d['offered'] and s['eligible']==d['eligible'] and s['backlogged']==d['backlogged'],'independent available workload/backlog conflict')
            return _ratio(available,d['eligible'],'qualified demand exposure'),back(d),s
        a,s=r['availability'],r['sched'];same(a,s,('available','allocated'));d=r['rate']
        return _ratio(d['delivered']*8,d['seconds'],'actual matched observation exposure'),util(s),s
    def calc(a,c):
        x,y=val(a),val(c);decline=-change(x[0],y[0]);ok=decline>=q(b,'growth_floor')
        if cor:
            s=x[2];ok=ok and x[1]<=q(b,'confounder_max') and s['discard']==0 and s['closing']<=s['opening'] and s['egress']==a['demand']['offered']-s['closing']
            details={'offered_rate_decline':m(decline),'backlog_share':m(x[1])}
        else:
            ok=ok and abs(change(x[2]['available'],y[2]['available']))<=q(b,'stability') and x[1]<=q(b,'target_headroom')
            details={'useful_rate_decline':m(decline),'usable_resource_headroom':m(1-x[1])}
        return ok,details
    return compare(b,'application_demand_'+('corroboration' if cor else 'observation'),calc,PHASES)

def scarcity(b,cor=False):
    def calc(r):
        d,s=r['demand'],r['flow'];bk=back(d)
        if not cor:
            other=r['sched'];same(s,other,('total','bad','other','unresolved'));_require(s['total']==d['total'],'demand-present population mismatch')
            p=part(b,s);return bk>=q(b,'backlog_floor') and p>=q(b,'adverse_floor'),{'demand_backlog_share':m(bk),'observed_empty_buffer_share':m(p)}
        available=service_boundary(s);_require(available==d['offered'],'upstream available workload mismatch')
        _require(s['target_unresolved']==0 and s['target_opening']+s['egress']==s['target_delivered']+s['target_discard']+s['target_closing'],'radio scheduling buffer conservation failed')
        short=1-rat(s['egress'],available);return bk>=q(b,'backlog_floor') and short>=q(b,'deficit_increase') and s['closing']>s['opening'] and s['target_closing']<=s['target_opening'],{'upstream_feed_shortfall':m(short),'upstream_queue_growth':m(s['closing']-s['opening'],'byte'),'radio_buffer_closing':m(s['target_closing'],'byte')}
    return compare(b,'dl_buffer_starvation_'+('corroboration' if cor else 'observation'),calc)

def transport(b,cor=False):
    def calc(r):
        d,s=r['demand'],r['flow'];bk=back(d)
        if cor:
            t=r['transport'];ident(r);same(s,t,('opening','arrival','egress','discard','closing','unresolved_bytes'));available=service_boundary(s)
            _require(available==d['offered'],'actual boundary demand mismatch')
            p=part(b,t);short=1-rat(s['egress'],available)
            return bk>=q(b,'backlog_floor') and p>=q(b,'adverse_floor') and short>=q(b,'deficit_increase') and (s['closing']>s['opening'] or s['discard']>0),{'boundary_undelivered_share':m(short),'boundary_impairment_share':m(p)}
        rate=r['rate'];same(rate,s,('delivered','seconds'));p=part(b,s);short=1-rat(rate['delivered'],d['offered']);head=1-util(r['budget'])
        return bk>=q(b,'backlog_floor') and head>=q(b,'target_headroom') and short>=q(b,'deficit_increase') and p>=q(b,'adverse_floor'),{'demand_delivery_shortfall':m(short),'radio_headroom':m(head),'verified_feed_impairment_share':m(p)}
    return compare(b,'transport_feed_'+('corroboration' if cor else 'observation'),calc)

def stages(b,r):
    _require(r['unresolved']==0 and r['total']>=b.criteria['min_events'] and r['retained']+r['transitioned']+r['other']==r['total'],'unresolved or nonconserving cohort stages')
    return rat(r['retained'],r['total']),rat(r['transitioned'],r['total'])
def carrier(b,cor=False):
    def val(r):
        a,z=r['availability'],r['budget'];_require(a['unresolved_grid']==0 and a['configured']==a['available']+a['unavailable'] and a['available']==z['available'],'carrier availability and surviving resource accounting conflict')
        return rat(a['available'],a['configured']),util(z)
    def calc(a,c):
        for code in ('availability','budget'):same(a[code],c[code],('id',))
        _require(a['availability']['configured']==c['availability']['configured'],'configured resource opportunity changed')
        x,y=val(a),val(c);loss=y[0]-x[0];rise=x[1]-y[1]
        ok=loss>=q(b,'deficit_increase') and rise>=q(b,'deficit_increase')
        detail={'usable_exposure_loss':m(loss),'surviving_load_increase':m(rise)}
        if cor:
            _,mv=stages(b,a['mob']);_,ref=stages(b,c['mob']);same(a['mob'],c['mob'],('id',))
            ok=ok and mv>=q(b,'adverse_floor') and mv-ref>=q(b,'deficit_increase')
            detail['affected_cohort_migration_share']=m(mv)
        return ok,detail
    return compare(b,'carrier_unavailability_'+('corroboration' if cor else 'observation'),calc,PHASES)

def band(b,kind):
    def calc(r):
        if kind=='corroboration':
            ident(r);codes=('cap','conf','rf','topo');n=len(r['cap']['eligible'])
            _require(n>=b.criteria['min_events'] and all(len(r[c]['eligible'])==n for c in codes),'actual ordered target eligibility population mismatch')
            x=[r[c]['eligible'] for c in codes];joint=[all(v) for v in zip(*x)];blocked=1-_ratio(_q(sum(joint)),n,'exact matched candidate opportunities')
            return blocked>=q(b,'adverse_floor'),{'ineligible_intersection_share':m(blocked),'per_constraint_ineligible_shares':[m(1-_ratio(_q(sum(v)),n,'candidate population')) for v in x]}
        d=r['demand'];bk=back(d);head=1-util(r['availability' if kind=='discriminator' else 'budget'])
        if kind=='discriminator':return bk>=q(b,'backlog_floor') and head>=q(b,'target_headroom'),{'actual_alternate_headroom':m(head),'backlog_share':m(bk)}
        p=r['paths'];ret,_=stages(b,p);_require(p['total']==d['total'],'backlogged source population mismatch')
        return bk>=q(b,'backlog_floor') and head>=q(b,'target_headroom') and ret>=q(b,'adverse_floor'),{'retained_source_share':m(ret),'actual_alternate_headroom':m(head)}
    return compare(b,'band_eligibility_'+kind,calc)

def smallcell(b,cor=False):
    def calc(r):
        if cor:
            ident(r);p=r['mob'];ret,moved=stages(b,p);s=r['service'];_require(p['total']==r['cap']['total']==s['total'] and s['bad']<=p['retained'],'independent actual eligible transition/service population conflict')
            bad=part(b,s);return ret>=q(b,'adverse_floor') and bad>=q(b,'adverse_floor'),{'eligible_retained_macro_share':m(ret),'retained_unmet_service_share':m(bad),'transition_share':m(moved)}
        z,d,t=r['budget'],r['demand'],r['topo'];_require(t['total']==d['total'],'macro overlapping request population mismatch')
        overlap=part(b,t);head=1-util(z);source=rat(z['source_allocated'],z['source_available'])
        return back(d)>=q(b,'backlog_floor') and overlap>=q(b,'adverse_floor') and head>=q(b,'target_headroom') and source>=q(b,'high_utilization'),{'macro_utilization':m(source),'smallcell_headroom':m(head),'actual_overlap_share':m(overlap)}
    return compare(b,'smallcell_offload_'+('corroboration' if cor else 'observation'),calc)

def exc(b,op):
    def calc(r):
        p=[part(b,x) for x in r.values()]
        return max(p)<=q(b,'confounder_max'),{'confounder_shares':[m(v) for v in p]}
    return compare(b,op,calc)
CALCULATORS={**prev.CALCULATORS}
for kind in ('observation','corroboration','discriminator'):
    CALCULATORS['gbr_shortfall_'+kind]=lambda b,kind=kind:gbr(b,kind)
    CALCULATORS['band_eligibility_'+kind]=lambda b,kind=kind:band(b,kind)
for slug,fn in (('qos_contention',qos_contention),('ambr_mix',ambr),('application_demand',application),('dl_buffer_starvation',scarcity),('transport_feed',transport),('carrier_unavailability',carrier),('smallcell_offload',smallcell)):
    for cor in (False,True):CALCULATORS[slug+'_'+('corroboration' if cor else 'observation')]=lambda b,fn=fn,cor=cor:fn(b,cor)
for op in GROUPS:
    if op.endswith('_discriminator') and op not in CALCULATORS:CALCULATORS[op]=lambda b,op=op:exc(b,op)
assert set(CALCULATORS)==set(REQUIRED)==set(METRICS)
FAMILY=dict(prev.FAMILY,definition_version='0.14.0',definition_schema='calculation-definition-v041',snapshot_schema='calculation-snapshot-v041',
            target_map=TARGETS,required_map=REQUIRED,metrics=METRICS,fields=FIELDS,calculators=CALCULATORS)

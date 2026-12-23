"""Initial capacity comparisons; read-only, synthetic and qualified upstream.

Exact source contracts are intentionally separate from throughput calculators.
No production threshold, historical sampling, traffic transfer or prediction is performed.
"""
from .calculation import _require,_ratio,_q,_metric,_fraction_true
from .calculation_v029 import _paired_context
from .calculation_v031 import _joined_bins
from statistics import median

PHASES=('current','baseline')
CALC_PREFIX='synthetic.calculator.capacity.'
FIELDS={'ctx':{'comparison_eligible':('flag','bool'),'baseline_approved':('flag','bool')}}
DEFS={};GROUPS={};G_FIELDS={}
T={'n':('count','int'),'b':('byte','int'),'r':('prb_symbol','int'),'s':('s','num'),
   'ms':('ms','num'),'m':('ms','ms_samples'),'t':('token','token'),'f':('flag','bool'),
   'bv':('byte','bounded_numeric_vector'),'sv':('s','bounded_numeric_vector'),
   'rv':('prb_symbol','bounded_numeric_vector'),'nv':('count','integer_vector')}
def f(name,kind,description):return name,kind,description
def group(op,**sources):
    GROUPS[op]=tuple(sources);G_FIELDS[op]={}
    for code,fields in sources.items():
        G_FIELDS[op][code]=[]
        for name,kind,desc in fields:
            field=op+'_'+name;DEFS.setdefault(code,{})[field]=(*T[kind],desc)
            G_FIELDS[op][code].append(field)
def identity(desc):return [f('id','t',desc)]
def resources():return [f('available','r','Actual usable direction-specific traffic PRB-symbols after all exclusions'),f('allocated','r','Actual allocated usable traffic PRB-symbols under the same definition')]
def offered():return [f('offered','b','Distinct actual new offered demand bytes; includes independently observed unmet demand'),f('seconds','s','Qualified actual matched active observation exposure')]
def backlog():return [f('eligible','s','Eligible scoped new-demand exposure seconds'),f('backlogged','s','Actual new-byte-backlogged exposure seconds')]
def delivered():return [f('delivered','b','Distinct actual useful delivered bytes at the matched delivery boundary'),f('seconds','s','Qualified actual matched exposure seconds')]
def partition(desc):return [f('total','n','Distinct eligible observations: '+desc),f('bad','n','Confirmed adverse/disqualifying subset: '+desc),f('other','n','Other resolved distinct observations: '+desc),f('unresolved','n','Unresolved or ambiguous distinct observations: '+desc)]
def service_account():
    return [f('offered','b','Actual distinct newly offered bytes'),f('delivered','b','Actual distinct delivered useful bytes'),f('opening','b','Actual unresolved delivery queue bytes at opening'),f('closing','b','Actual unresolved delivery queue bytes at closing'),f('discard','b','Confirmed discarded bytes; no unresolved outcomes'),f('seconds','s','Qualified actual matched observation exposure seconds')]
group('anomaly',budget=resources(),service=service_account())
group('dl_demand_saturation_observation',budget=resources(),demand=backlog(),service=service_account())
group('ul_demand_saturation_observation',budget=resources(),demand=backlog(),ctrl=[f('wait','m','Actual resolved relevant UL request-to-opportunity wait samples; complete follow-up')])
for slug in ('dl','ul'):
    group(slug+'_demand_saturation_corroboration',budget=resources(),demand=offered()+[f('age','m','Actual qualified queue-age sample population at matched demand boundary')],rate=delivered())
group('dl_demand_saturation_discriminator',budget=resources(),ctrl=partition('Actual eligible scheduling requests; adverse is confirmed control deferral'),flow=partition('Eligible backlogged traffic opportunities; adverse is verified upstream starvation'),hproc=[f('retx','r','Actual HARQ retransmission PRB-symbol allocation'),f('allocated','r','Independently reconciled total eligible allocated PRB-symbols')])
group('ul_demand_saturation_discriminator',conf=[f('intended','r','Actual intended eligible UL PRB-symbols under the applicable UL configuration'),f('usable','r','Actual usable subset after exclusions')],ctrl=partition('Actual eligible UL scheduling requests; adverse is confirmed control deferral'),power=partition('Distinct eligible UE grant opportunities; adverse is verified effective TX power limitation'),rf=partition('Distinct actual matched UL opportunities; adverse is calibrated insufficient received quality'))
group('busy_hour_pressure_observation',demand=[f('days','n','Distinct comparable local day high-demand strata with resolved independently selected busy intervals'),f('exposed','n','Distinct eligible high-demand day strata')],service=partition('Distinct actual high-demand day strata, adverse is independently verified queued service deficit'))
group('busy_hour_pressure_corroboration',budget=[f('available','rv','Actual usable traffic PRB-symbols per fixed distinct comparable high-demand day stratum'),f('allocated','rv','Actual allocated traffic PRB-symbols per same day strata')],demand=[f('required','rv','Independent qualified demand-equivalent resource requirement per same day strata using matched applicable productivity'),f('days','n','Distinct eligible comparable day strata, not adjacent samples within one day')])
group('busy_hour_pressure_discriminator',availability=partition('Matched days; adverse means verified maintenance/outage'),cap=partition('Matched cohort exposures; adverse means material traffic mix change'),conf=partition('Matched windows; adverse means actual scheduled maintenance or resource configuration change'),measurement=partition('Matched records; adverse means incompatible measurement definition or reporting change'))
group('offpeak_pressure_observation',demand=[f('outside','n','Distinct eligible windows outside independently established local usual busy-period definition'),f('total','n','Independent matched outside-busy eligible windows')],service=partition('Distinct actual outside-busy windows; adverse means resolved queue/service deficit'))
group('offpeak_pressure_corroboration',budget=resources(),demand=offered())
group('offpeak_pressure_discriminator',availability=partition('Matched off-peak windows; adverse means actual outage or maintenance'),measurement=partition('Matched windows; adverse means changed measurement semantics'),sync=[f('uncertainty','ms','Independently bounded clock alignment uncertainty for actual compared windows'),f('limit','ms','Approved applicable maximum alignment uncertainty for those windows')])
group('connected_density_observation',rrc=[f('connected','n','Actual independently scoped connected UE exposure count')],ctrl=[f('wait','m','Actual resolved control wait samples for matched UE cohort')],service=[f('wait','m','Actual independently observed service delay samples for matched cohort')])
group('connected_density_corroboration',budget=[f('context_limit','n','Independently approved usable effective context capacity on exact scoped node'),f('occupied','n','Actual context occupancy on same capacity boundary')],ctrl=partition('Actual distinct relevant control requests; adverse is resolved pressure-induced deferral'),demand=[f('active','n','Distinct independently observed connected UEs with actual active demand')],rrc=[f('connected','n','Actual connected UE exposure count'),f('active','n','Independently observed active connected subset'),f('occupied','n','Independent actual context occupancy')])
group('connected_density_discriminator',measurement=identity('Exact stable connected-population sampling and exposure definition'),rrc=identity('Independent same stable sampling definition')+[f('connected','n','Actual connected population'),f('active','n','Actual active connected subset'),f('inactive','n','Actual resolved inactive connected subset'),f('unknown','n','Unresolved population')])
group('burst_queue_observation',budget=resources(),demand=[f('age','m','Actual fine-grain resolved queue-age sample population')])
group('burst_queue_corroboration',demand=[f('arrivals','bv','Distinct actual new arrivals per equal fine-grain subwindow'),f('opening','bv','Actual opening queue bytes per subwindow'),f('closing','bv','Actual closing queue bytes per subwindow')],rate=[f('delivered','bv','Distinct actual useful delivered bytes per same subwindow')],sched=[f('available','rv','Actual usable PRB-symbols per subwindow'),f('allocated','rv','Actual allocated PRB-symbols per subwindow'),f('duration','ms','Actual equal subwindow duration, independently matched')])
group('burst_queue_discriminator',ctrl=partition('Distinct fine-grain eligible windows; adverse is confirmed control failure'),demand=[f('active','n','Independent count of actual active-demand fine-grain windows'),f('total','n','Distinct eligible fine-grain windows')],measurement=[f('duration','ms','Actual independently verified resolved measurement resolution'),f('limit','ms','Approved maximum sufficient resolution for this comparison')])

# Paired alternatives have a distinct independently qualified source and target identity.
def pair_budget():
    return identity('Exact ordered affected and distinct candidate target resource identity; actual usable resource definitions')+[
      f('a_available','r','Actual affected usable traffic resource'),f('a_used','r','Actual affected allocated usable resource'),
      f('b_available','r','Actual target usable traffic resource, excluding inaccessible resources'),f('b_used','r','Actual target allocated usable resource')]
def pair_demand():
    return identity('Exact ordered affected and distinct candidate target identity')+backlog()
for slug,obs,cor,dis in (
 ('sector_imbalance',('budget','demand','topo'),('cap','demand','rf','spatial'),('availability','demand','spatial')),
 ('band_imbalance',('budget','demand'),('cap','demand','rf'),('availability','cap','qos','spatial')),
 ('site_imbalance',('budget','demand','topo'),('cap','demand','paths','rf'),('budget','rf','spatial')),
 ('latent_capacity',('budget','demand','spatial'),('budget','cap','demand','paths','rf'),('cap','demand','spatial'))):
    os={'budget':pair_budget(),'demand':pair_demand()}
    for c in obs:
        if c not in os:os[c]=identity('Independently verified distinct paired identities, actual neighbor/overlap relationship; no assumed transferability')
    group(slug+'_observation',**os)
    cs={}
    dimensions={'cap':'actual effective device/feature and target capability eligibility','rf':'calibrated actual target radio/coverage feasibility','spatial':'independently resolved usable overlap and geographic eligibility','paths':'actual supported accessible end-to-end path including non-radio constraints','budget':'actual usable target resource admission with independently established demand equivalent'}
    for c in cor:
        cs[c]=identity('Exact independently matched affected and distinct candidate target identity')+[f('total','n','Distinct eligible backlogged source cohort members with complete follow-up')]
        if c=='demand':cs[c]+=[f('joint','n','Actual independently identity-joined backlogged cohort members satisfying every applicable target feasibility dimension'),f('unresolved','n','Unresolved intersection members')]
        else:cs[c]+=[f('eligible','n','Distinct original cohort members satisfying '+dimensions[c]),f('unresolved','n','Unresolved dimension eligibility')]
    group(slug+'_corroboration',**cs)
    dims={'availability':'actual alternative resource unavailable','demand':'actual non-substitutable source demand','spatial':'actual uncovered/unsuitable geography','cap':'actual unsupported target or feature','qos':'actual binding rate/eligibility policy','budget':'nominal but unusable target resource','rf':'actual unsuitable target RF'}
    group(slug+'_discriminator',**{c:identity('Exact same independently qualified pair identity')+partition(dims[c]) for c in dis})
group('demand_shift_observation',
      budget=identity('Exact ordered pair of comparable source and target cells')+[f('available','rv','Actual usable resource vector for fixed ordered cell pair')],
      demand=identity('Independent exact ordered same pair')+[f('offered','bv','Distinct offered new demand bytes by fixed ordered cell pair, not delivered bytes')])
group('demand_shift_corroboration',
      demand=identity('Actual ordered cell pair and movement direction')+partition('Independent distinct eligible cohort transitions; adverse denotes verified shifted offered-demand exposure, not served rate'),
      flow=identity('Independent same actual transition pair')+partition('Independently matched traffic transition identities; adverse denotes verified offered-demand shift'),
      mob=identity('Independent actual same transition pair')+partition('Independently matched UE transitions; adverse denotes verified shifted offered-demand exposure'))
group('demand_shift_discriminator',availability=partition('Matched cell windows; adverse means actual outage-induced spillover'),cap=partition('Matched cohort members; adverse means changed device or traffic mix'),measurement=partition('Matched records; adverse means changed measurement semantics'))
group('growth_pressure_observation',demand=offered()+backlog())
group('growth_pressure_corroboration',budget=resources(),demand=offered(),rate=delivered())
group('growth_pressure_discriminator',availability=partition('Matched windows; adverse means outage or temporary event'),demand=partition('Actual eligible offered demand observations; adverse means traffic reclassification or censored demand'),measurement=partition('Matched observation windows; adverse means changed sampling or rate denominator'))

# Every group has exact normalized context, unique reconciled bin identity and completeness.
for code,fields in DEFS.items():FIELDS.setdefault(code,{}).update({k:v[:2] for k,v in fields.items()})
for op,codes in GROUPS.items():
    for c in codes:FIELDS[c].update({op+'_context':('token','token'),op+'_lineage':('token','token'),op+'_complete':('flag','bool')})
SLUGS=('dl-demand-saturation','ul-demand-saturation','busy-hour-pressure','offpeak-pressure','connected-density','burst-queue','sector-imbalance','band-imbalance','site-imbalance','latent-capacity','demand-shift','growth-pressure')
TARGETS={('nr.cap.'+slug,eid):('anomaly' if eid=='symptom' else slug.replace('-','_')+'_'+suffix)
         for slug in SLUGS for eid,suffix in [('symptom',''),('e1','observation'),('e2','corroboration'),('e3','discriminator')]}
REQUIRED={op:{'ctx',*codes} for op,codes in GROUPS.items()}
METRICS={op:('capacity_anomaly_observed' if op=='anomaly' else 'capacity_'+op) for op in GROUPS}
def q(b,name):return _q(b.criteria[name])
def m(v,unit='fraction'):return _metric(v,unit)
def sustain(b,flags,details):
    fraction=_fraction_true(flags);return fraction>=q(b,'sustained_bin_fraction'),{'qualified_bin_fraction':m(fraction),'per_bin':details}
def rows(b,op,phases=('current',)):
    if op.startswith('dl_demand_'):_require(b.scope['direction']=='DL','DL hypothesis not applicable to exact UL scope')
    if op.startswith('ul_demand_'):_require(b.scope['direction']=='UL','UL hypothesis not applicable to exact DL scope')
    b.context(*phases,baseline_normal='baseline' in phases)
    codes=GROUPS[op];_paired_context(b,*[(c,op+'_context') for c in codes],phases=phases);seen=set()
    fields={c:list(v) for c,v in G_FIELDS[op].items()}
    # Cross-predicate identity consistency only within sources contracted to this route.
    # Do not pull additional sources or conflate independent populations.
    prefix=op.rsplit('_',1)[0]
    if prefix in ('sector_imbalance','band_imbalance','site_imbalance','latent_capacity','demand_shift'):
        for c in codes:
            if op+'_id' not in fields[c]:continue
            for suffix in ('observation','corroboration','discriminator'):
                other=prefix+'_'+suffix
                if other!=op and other+'_id' in G_FIELDS.get(other,{}).get(c,[]):
                    fields[c].append(other+'_id')
    out=[]
    for phase in phases:
        result=[]
        for row in _joined_bins(b,phase,codes,op,fields,seen):
            for c,v in row.items():
                if op+'_id' in v:
                    _require(all(v[k]==v[op+'_id'] for k in fields[c] if k.endswith('_id')),'paired identity contradicts another predicate in the same source')
            result.append({c:{k.removeprefix(op+'_'):v for k,v in vals.items()} for c,vals in row.items()})
        out.append(result)
    return out
def rat(a,c,label='qualified denominator'):return _ratio(a,c,label,bounded=True)
def change(a,c):return _ratio(a-c,c,'positive matched reference')
def util(r):return rat(r['allocated'],r['available'],'usable resource')
def back(r):return rat(r['backlogged'],r['eligible'],'eligible backlog exposure')
def byte_rate(r,key):return _ratio(r[key]*8,r['seconds'],'positive matched observation time')
def part(b,r):
    _require(r['total']>=b.criteria['min_events'] and r['unknown' if 'unknown' in r else 'unresolved']==0 and r['bad']+r['other']==r['total'],'incomplete distinct outcome partition')
    return rat(r['bad'],r['total'],'resolved observation population')
def ident(row):
    ids={v['id'] for v in row.values() if 'id' in v};_require(len(ids)==1,'actual paired identity mismatch')
    return next(iter(ids))
def med(b,v):
    _require(len(v)>=b.criteria['min_events'],'insufficient actual sample population')
    return median(map(_q,v))
def deficit(r):
    _require(r['seconds']>0 and r['opening']+r['offered']==r['delivered']+r['discard']+r['closing'],'service byte conservation or exposure mismatch')
    return rat(r['discard']+r['closing'],r['opening']+r['offered'],'actual available demand bytes')
def _anomaly(b):
    flags=[];details=[]
    for a,c in zip(*rows(b,'anomaly',PHASES)):
        u,v=util(a['budget']),util(c['budget']);x,y=deficit(a['service']),deficit(c['service'])
        flags.append(x-y>=q(b,'deficit_increase'));details.append({'service_deficit':m(x),'reference_deficit':m(y),'resource_utilization':m(u),'reference_utilization':m(v)})
    return sustain(b,flags,details)
def _sat_observation(b,op):
    flags=[];details=[]
    for row in rows(b,op)[0]:
        u,backlog=util(row['budget']),back(row['demand'])
        value=deficit(row['service']) if op.startswith('dl') else med(b,row['ctrl']['wait'])
        threshold=q(b,'deficit_increase' if op.startswith('dl') else 'wait_ms')
        flags.append(u>=q(b,'high_utilization') and backlog>=q(b,'backlog_floor') and value>=threshold)
        details.append({'utilization':m(u),'backlogged':m(backlog),'deficit_or_wait':m(value,'fraction' if op.startswith('dl') else 'ms')})
    return sustain(b,flags,details)
def _sat_corroboration(b,op):
    flags=[];details=[]
    for a,c in zip(*rows(b,op,PHASES)):
        stats=[]
        for row in (a,c):
            d,r=row['demand'],row['rate'];_require(d['seconds']==r['seconds']>0,'matched offered and delivered exposure mismatch')
            stats.append((util(row['budget']),byte_rate(d,'offered'),byte_rate(r,'delivered'),med(b,d['age'])))
        (u,o,r,age),(v,p,s,baseage)=stats
        demand=change(o,p);service=change(r,s);agegap=age-baseage
        ok=(abs(service)<=q(b,'stability') if op.startswith('ul') else demand-service>=q(b,'growth_floor') and agegap>=q(b,'wait_ms'))
        flags.append(u>=q(b,'high_utilization') and demand>=q(b,'growth_floor') and ok)
        details.append({'offered_growth':m(demand),'delivered_growth':m(service),'queue_age_excess':m(agegap,'ms')})
    return sustain(b,flags,details)
def _sat_discriminator(b,op):
    flags=[];details=[]
    for row in rows(b,op)[0]:
        if op.startswith('dl'):
            a=row['budget'];h=row['hproc'];u=util(a);_require(h['allocated']==a['allocated'],'HARQ allocation and usable resource accounting mismatch')
            vals=[rat(h['retx'],h['allocated'],'actual allocated resources'),part(b,row['ctrl']),part(b,row['flow'])]
        else:
            c=row['conf'];vals=[1-rat(c['usable'],c['intended'],'effective intended UL resource'),part(b,row['ctrl']),part(b,row['rf']),part(b,row['power'])]
        flags.append(max(vals)<=q(b,'confounder_max'));details.append([m(v) for v in vals])
    return sustain(b,flags,details)
def _busy_observation(b,op):
    flags=[];details=[]
    for row in rows(b,op)[0]:
        d,s=row['demand'],row['service'];n=d['days'] if op.startswith('busy') else d['outside'];total=d['exposed'] if op.startswith('busy') else d['total']
        _require(n==total==s['total'] and n>=b.criteria['min_events'],'independent distinct eligible high/outside-busy window population mismatch')
        x=part(b,s);flags.append(x>=q(b,'adverse_floor'));details.append(m(x))
    return sustain(b,flags,details)
def _busy_boundary(b):
    flags=[];details=[]
    for row in rows(b,'busy_hour_pressure_corroboration')[0]:
        x,d=row['budget'],row['demand'];a,u,v=x['available'],x['allocated'],d['required']
        _require(len(a)==len(u)==len(v)==d['days']>=b.criteria['min_events'],'distinct matched comparable day vector mismatch')
        hits=[rat(_q(y),_q(z),'usable day resources')>=q(b,'high_utilization') and _q(w)>_q(z) for z,y,w in zip(a,u,v)]
        share=_fraction_true(hits);flags.append(share>=q(b,'adverse_floor'));details.append(m(share))
    return sustain(b,flags,details)
def _offpeak_boundary(b):
    flags=[];details=[]
    for a,c in zip(*rows(b,'offpeak_pressure_corroboration',PHASES)):
        vals=[]
        for r in (a,c):
            util(r['budget']);d=r['demand'];_require(d['seconds']>0,'positive exposure required')
            vals.append(_ratio(d['offered'],r['budget']['available'],'actual available resource'))
        x=change(*vals);flags.append(x>=q(b,'growth_floor'));details.append(m(x))
    return sustain(b,flags,details)
def _exclusions(b,op):
    flags=[];details=[];ids=set()
    for row in rows(b,op)[0]:
        if any('id' in r for r in row.values()):ids.add(ident(row))
        vals=[part(b,r) for r in row.values() if 'bad' in r]
        if 'sync' in row:
            r=row['sync'];_require(r['limit']>0,'actual timing tolerance unresolved');vals.append(_ratio(r['uncertainty'],r['limit'],'timing uncertainty limit')*q(b,'confounder_max'))
        flags.append(max(vals)<=q(b,'confounder_max'));details.append([m(v) for v in vals])
    _require(len(ids)<=1,'alternative identity changes')
    return sustain(b,flags,details)
def _density_observation(b):
    flags=[];details=[]
    for a,c in zip(*rows(b,'connected_density_observation',PHASES)):
        growth=change(a['rrc']['connected'],c['rrc']['connected']);cw=med(b,a['ctrl']['wait'])-med(b,c['ctrl']['wait']);sw=med(b,a['service']['wait'])-med(b,c['service']['wait'])
        flags.append(growth>=q(b,'growth_floor') and max(cw,sw)>=q(b,'wait_ms'));details.append({'connected_growth':m(growth),'control_wait_excess':m(cw,'ms'),'service_wait_excess':m(sw,'ms')})
    return sustain(b,flags,details)
def _density_corroboration(b):
    flags=[];details=[]
    for row in rows(b,'connected_density_corroboration')[0]:
        r,d,z=row['rrc'],row['demand'],row['budget'];_require(d['active']==r['active'] and z['occupied']==r['occupied'],'independent population or occupancy accounting mismatch')
        a=rat(r['active'],r['connected'],'connected population');u=rat(r['occupied'],z['context_limit'],'usable context capacity');p=part(b,row['ctrl'])
        flags.append(a>=q(b,'backlog_floor') and (u>=q(b,'high_utilization') or p>=q(b,'adverse_floor')));details.append({'active_share':m(a),'context_utilization':m(u),'control_deferral_share':m(p)})
    return sustain(b,flags,details)
def _density_discriminator(b):
    flags=[];details=[];ids=set()
    for a,c in zip(*rows(b,'connected_density_discriminator',PHASES)):
        vals=[]
        for row in (a,c):
            ids.add(ident(row));r=row['rrc'];_require(r['unknown']==0 and r['active']+r['inactive']==r['connected'],'connected population partition unresolved')
            vals.append(rat(r['active'],r['connected'],'connected population'))
        flags.append(vals[0]>=q(b,'backlog_floor') and vals[0]>=vals[1]-q(b,'stability'));details.append([m(v) for v in vals])
    _require(len(ids)==1,'population sampling definition changed')
    return sustain(b,flags,details)
def _burst_observation(b):
    flags=[];details=[]
    for a,c in zip(*rows(b,'burst_queue_observation',PHASES)):
        u=util(a['budget']);x=a['demand']['age'];y=c['demand']['age'];med(b,x);med(b,y)
        # Nearest-rank 90th percentile on qualified finite actual samples.
        rank=lambda v:sorted(map(_q,v))[(9*len(v)+9)//10-1]
        delta=rank(x)-rank(y)
        flags.append(u<=q(b,'moderate_utilization') and delta>=q(b,'wait_ms'));details.append({'mean_utilization':m(u),'tail_queue_age_excess':m(delta,'ms')})
    return sustain(b,flags,details)
def _burst_corroboration(b):
    flags=[];details=[]
    for row in rows(b,'burst_queue_corroboration')[0]:
        d,r,s=row['demand'],row['rate'],row['sched'];v=[d['arrivals'],d['opening'],d['closing'],r['delivered'],s['available'],s['allocated']]
        _require(len({len(x) for x in v})==1 and len(v[0])>=b.criteria['min_events'] and s['duration']>0,'fine-grain observations unresolved')
        hits=[]
        for a,o,c,y,z,u in zip(*v):
            _require(_q(o)+_q(a)==_q(c)+_q(y),'fine-grain queue conservation conflicts')
            hits.append(a>y and c>o and rat(_q(u),_q(z),'fine-grain usable resources')>=q(b,'high_utilization'))
        _require(all(_q(d['closing'][i])==_q(d['opening'][i+1]) for i in range(len(hits)-1)),'queue continuity conflicts')
        fraction=_fraction_true(hits);flags.append(q(b,'burst_floor')<=fraction<q(b,'adverse_floor'));details.append(m(fraction))
    return sustain(b,flags,details)
def _burst_discriminator(b):
    flags=[];details=[]
    for row in rows(b,'burst_queue_discriminator')[0]:
        d,z=row['demand'],row['measurement'];p=part(b,row['ctrl']);a=rat(d['active'],d['total'],'active demand window')
        _require(z['duration']>0 and z['limit']>0 and d['total']==row['ctrl']['total'],'fine-grain definition or independent population unresolved')
        flags.append(p<=q(b,'confounder_max') and a>=q(b,'backlog_floor') and z['duration']<=z['limit']);details.append({'control_failure_share':m(p),'active_share':m(a),'resolution':m(z['duration'],'ms')})
    return sustain(b,flags,details)
def _pair_observation(b,op):
    flags=[];details=[];ids=set()
    for row in rows(b,op)[0]:
        ids.add(ident(row));z=row['budget'];u=rat(z['a_used'],z['a_available'],'actual affected usable resource');h=1-rat(z['b_used'],z['b_available'],'actual target usable resource');a=back(row['demand'])
        flags.append((u>=q(b,'high_utilization') or op.startswith('latent')) and h>=q(b,'target_headroom') and a>=q(b,'backlog_floor'))
        details.append({'affected_utilization':m(u),'target_headroom':m(h),'affected_backlog':m(a)})
    _require(len(ids)==1,'alternative pair changes')
    return sustain(b,flags,details)
def _pair_corroboration(b,op):
    flags=[];details=[];ids=set()
    for row in rows(b,op)[0]:
        ids.add(ident(row));d=row['demand'];n=d['total'];joint=d['joint'];_require(n>=b.criteria['min_events'] and all(r['total']==n and r['unresolved']==0 for r in row.values()),'independent cohort eligibility population unresolved')
        counts=[r['eligible'] for c,r in row.items() if c!='demand'];_require(all(0<=x<=n for x in counts) and max(0,sum(counts)-(len(counts)-1)*n)<=joint<=min(counts),'joint target eligibility contradicts actual component dimensions')
        fraction=rat(joint,n,'identity-joined eligible backlogged cohort');flags.append(fraction>=q(b,'transferable_floor'));details.append(m(fraction))
    _require(len(ids)==1,'alternative pair changes')
    return sustain(b,flags,details)
def _shift(b):
    flags=[];details=[];ids=set()
    for a,c in zip(*rows(b,'demand_shift_observation',PHASES)):
        vals=[]
        for row in (a,c):
            ids.add(ident(row));u=row['budget']['available'];v=row['demand']['offered'];_require(len(u)==len(v)==2 and all(x>0 for x in u),'matched pair vector unresolved')
            vals.append((list(map(_q,u)),rat(_q(v[1]),sum(map(_q,v)),'actual offered pair demand')))
        (u,x),(v,y)=vals;stable=max(abs(change(i,j)) for i,j in zip(u,v))
        flags.append(stable<=q(b,'stability') and x-y>=q(b,'growth_floor'));details.append({'offered_target_share_change':m(x-y),'resource_change_max':m(stable)})
    _require(len(ids)==1,'ordered pair changes')
    return sustain(b,flags,details)
def _shift_corroboration(b):
    flags=[];details=[];ids=set()
    for a,c in zip(*rows(b,'demand_shift_corroboration',PHASES)):
        vals=[]
        for row in (a,c):
            ids.add(ident(row));d=row['demand'];_require(all(all(r[k]==d[k] for k in ('total','bad','other','unresolved')) for r in row.values()),'distinct independent transition outcomes mismatch')
            vals.append(part(b,d))
        x=vals[0]-vals[1];flags.append(x>=q(b,'growth_floor'));details.append(m(x))
    _require(len(ids)==1,'actual transition pair changes')
    return sustain(b,flags,details)
def _growth(b):
    flags=[];details=[]
    for a,c in zip(*rows(b,'growth_pressure_observation',PHASES)):
        x,y=a['demand'],c['demand'];growth=change(byte_rate(x,'offered'),byte_rate(y,'offered'));increase=back(x)-back(y)
        flags.append(growth>=q(b,'growth_floor') and increase>=q(b,'growth_floor'));details.append({'offered_growth':m(growth),'backlogged_exposure_increase':m(increase)})
    return sustain(b,flags,details)
def _growth_margin(b):
    flags=[];details=[]
    for a,c in zip(*rows(b,'growth_pressure_corroboration',PHASES)):
        vals=[]
        for row in (a,c):
            z,d,r=row['budget'],row['demand'],row['rate'];util(z);_require(d['seconds']==r['seconds']>0,'qualified offered and delivered exposures mismatch')
            efficiency=_ratio(r['delivered'],z['allocated'],'actual allocated resource');capacity=z['available']*efficiency
            _require(capacity>0,'positive measured service envelope required')
            vals.append((z['available'],efficiency,_ratio(capacity-d['offered'],capacity,'conditional service margin')))
        (u,x,p),(v,y,s)=vals;unstable=max(abs(change(u,v)),abs(change(x,y)));delta=s-p
        flags.append(unstable<=q(b,'stability') and delta>=q(b,'growth_floor'));details.append({'conditional_margin_loss':m(delta),'resource_productivity_change_max':m(unstable)})
    return sustain(b,flags,details)
CALCULATORS={'anomaly':_anomaly,
 'dl_demand_saturation_observation':lambda b:_sat_observation(b,'dl_demand_saturation_observation'),
 'ul_demand_saturation_observation':lambda b:_sat_observation(b,'ul_demand_saturation_observation'),
 'dl_demand_saturation_corroboration':lambda b:_sat_corroboration(b,'dl_demand_saturation_corroboration'),
 'ul_demand_saturation_corroboration':lambda b:_sat_corroboration(b,'ul_demand_saturation_corroboration'),
 'dl_demand_saturation_discriminator':lambda b:_sat_discriminator(b,'dl_demand_saturation_discriminator'),
 'ul_demand_saturation_discriminator':lambda b:_sat_discriminator(b,'ul_demand_saturation_discriminator'),
 'busy_hour_pressure_observation':lambda b:_busy_observation(b,'busy_hour_pressure_observation'),
 'offpeak_pressure_observation':lambda b:_busy_observation(b,'offpeak_pressure_observation'),
 'busy_hour_pressure_corroboration':_busy_boundary,'offpeak_pressure_corroboration':_offpeak_boundary,
 'connected_density_observation':_density_observation,'connected_density_corroboration':_density_corroboration,'connected_density_discriminator':_density_discriminator,
 'burst_queue_observation':_burst_observation,'burst_queue_corroboration':_burst_corroboration,'burst_queue_discriminator':_burst_discriminator,
 'demand_shift_observation':_shift,'demand_shift_corroboration':_shift_corroboration,
 'growth_pressure_observation':_growth,'growth_pressure_corroboration':_growth_margin}
for slug in ('sector_imbalance','band_imbalance','site_imbalance','latent_capacity'):
    CALCULATORS[slug+'_observation']=lambda b,op=slug+'_observation':_pair_observation(b,op)
    CALCULATORS[slug+'_corroboration']=lambda b,op=slug+'_corroboration':_pair_corroboration(b,op)
for op in GROUPS:
    if op.endswith('_discriminator') and op not in CALCULATORS:
        CALCULATORS[op]=lambda b,op=op:_exclusions(b,op)
assert set(CALCULATORS)==set(GROUPS)
FAMILY=dict(definition_version='0.11.0',definition_schema='calculation-definition-v038',snapshot_schema='calculation-snapshot-v038',
    target_map=TARGETS,required_map=REQUIRED,metrics=METRICS,fields=FIELDS,calculators=CALCULATORS,calculator_prefix=CALC_PREFIX,direction=('DL','UL'))

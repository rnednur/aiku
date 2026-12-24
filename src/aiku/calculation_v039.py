"""Control, random access and admission capacity comparisons.

Normalized, independently qualified observations only; no scheduler reconstruction,
raw event correlation, live network access or operational authorization.
"""
from . import calculation_v038 as prev
from .calculation import _require,_ratio,_q,_fraction_true
from .calculation_v029 import _paired_context
from .calculation_v031 import _joined_bins
from statistics import median

FIELDS={c:dict(v) for c,v in prev.FIELDS.items()};CALC_PREFIX=prev.CALC_PREFIX
PHASES=prev.PHASES;T={**prev.T,'c':('cce','int')}
DEFS={};GROUPS={};G_FIELDS={}
f=prev.f;identity=prev.identity;partition=prev.partition;backlog=prev.backlog;resources=prev.resources
def group(op,**sources):
    GROUPS[op]=tuple(sources);G_FIELDS[op]={}
    for c,fields in sources.items():
        G_FIELDS[op][c]=[]
        for name,kind,desc in fields:
            field=op+'_'+name;DEFS.setdefault(c,{})[field]=(*T[kind],desc);G_FIELDS[op][c].append(field)
def count(desc):return [f('total','n',desc)]
def control_budget():
    return [f('available','c','Actual eligible usable CCE count over exact scoped monitoring occasions; nonusable excluded'),
            f('used','c','Actual allocated distinct CCE count over same eligible occasions')]
def cce_assignments():return control_budget()+[f('dci','n','Distinct actually scheduled DCI assignments'),f('occasions','n','Distinct applicable eligible monitoring occasions')]
def wait(desc):return [f('wait','m',desc)]
def stage():
    return [f(k,'n',d) for k,d in (
        ('total','Distinct eligible contention-based access attempts with full follow-up at exact stage boundary'),
        ('undetected','Confirmed preamble nondetection from paired observation, not absent network trace'),
        ('response_fail','Confirmed detected preamble followed by response-stage failure'),
        ('contention_fail','Confirmed response followed by actual contention-stage failure'),
        ('other_fail','Other resolved post-response completion failures'),
        ('completed','Confirmed completed attempts'),('unresolved','Unresolved or ambiguous outcomes'))]
def limit_budget():
    return [f('limit','n','Independently verified effective applicable resource/context limit, not nominal platform maximum'),
            f('used','n','Actual occupied same-boundary resource or context units')]
def exclusions(op,**sources):group(op,**{c:partition(d) for c,d in sources.items()})
group('control_access_anomaly',budget=resources()+count('Independent complete eligible control/access/service request population at exact boundary'),
      service=partition('Distinct eligible access/control/service requests; adverse means resolved rejection, failed or delayed service at applicable independently approved service criterion'))
group('control_capacity_observation',budget=resources(),ctrl=partition('Distinct eligible actual scheduling requests; adverse means confirmed deferral due to unavailable control opportunity'),demand=backlog())
group('control_capacity_corroboration',budget=control_budget(),
      ctrl=control_budget()+partition('Distinct eligible applicable monitoring requests; adverse means verified contention for usable CCE/control opportunities'))
exclusions('control_capacity_discriminator',ctrl='Actual intended assignments, adverse means confirmed failed decoding rather than contention',demand='Eligible opportunities, adverse means no actual new-data demand',sched='Actual eligible data scheduling opportunities, adverse means unavailable payload symbols')
group('aggregation_level_pressure_observation',budget=cce_assignments(),
      ctrl=cce_assignments(),sched=[f('dci','n','Independently matched distinct scheduled DCI assignments'),f('useful','n','Actual useful matched assignments with complete follow-up')])
group('aggregation_level_pressure_corroboration',budget=cce_assignments(),
      ctrl=cce_assignments()+[f('hist','nv','Distinct assigned DCI histogram in fixed ordered aggregation levels 1,2,4,8,16; actual qualified CCE ownership')])
group('aggregation_level_pressure_discriminator',budget=cce_assignments(),
      conf=[f('occasions','n','Actual applicable configured and usable CORESET monitoring occasions, independent resolved count')],
      ctrl=partition('Eligible assignments; adverse means verified search-space/candidate restriction')+
      [f('adaptation','n','Independently verified deliberate reliability-adaptation requests within same population')],
      rlm=partition('Actual matched control-link observations; adverse means independently verified degraded control-link context requiring reliability adaptation'))
group('searchspace_constraint_observation',budget=control_budget(),
      ctrl=partition('Distinct eligible monitored scheduling requests; adverse means verified no applicable feasible candidate despite available aggregate CCE'))
group('searchspace_constraint_corroboration',budget=control_budget(),
      conf=identity('Exact effective applicable CORESET/search-space/monitoring definition')+
      [f('requests','n','Independent actual eligible applicable monitored assignment request count')],
      ctrl=identity('Independent actual same effective CORESET/search-space/monitoring definition')+
      [f('free','nv','Actual aggregate free CCE count per distinct eligible monitored request'),f('candidates','nv','Actual applicable feasible candidate count for same ordered distinct requests'),f('blocked','nv','Actual confirmed candidate-related blocked outcome (0 or 1), no unresolved outcomes')])
exclusions('searchspace_constraint_discriminator',ctrl='Actual relevant issued assignments; adverse means decode impairment',demand='Eligible scheduling requests; adverse means confirmed absent new payload demand')
group('rach_contention_observation',budget=[f('opportunities','n','Actual usable contention-based shared access opportunities, independently reconciled')],
      demand=count('Independent distinct actual offered contention-based access attempts'),rach=stage())
group('rach_contention_corroboration',rach=stage())
exclusions('rach_contention_discriminator',ctrl='Matched detected attempts; adverse means response scheduling scarcity',measurement='Matched attempts; adverse means collector duplication or incompatible attempt identity',rf='Matched attempts; adverse means verified weak coverage or insufficient link quality')
group('rach_opportunity_pressure_observation',budget=[f('opportunities','n','Actual usable applicable access opportunities')],
      rach=partition('Distinct actual eligible offered contention-based attempts; adverse means confirmed unsuccessful or delayed access with resolved follow-up'))
group('rach_opportunity_pressure_corroboration',budget=[f('configured','n','Actual applicable configured access occasions'),f('usable','n','Actual usable applicable configured access occasions'),f('busy','n','Distinct usable occasions observed at applicable admission/attempt limit')],
      conf=identity('Exact effective configured applicable access occasion and contention-based mode')+
      [f('configured','n','Independent actual applicable configured access occasion count')],
      rach=identity('Independent actual same applicable access mode and opportunity definition')+
      partition('Distinct offered attempts with resolved stage; adverse means confirmed wait/failure due to unavailable or busy applicable access opportunity'))
exclusions('rach_opportunity_pressure_discriminator',conf='Actual eligible access population; adverse means deliberate restriction',rach='Qualified actual attempts; adverse means inapplicable access mode or misclassified stage',rf='Qualified actual attempts; adverse means weak-link failure')
group('rach_response_pressure_observation',rach=stage()+wait('Actual resolved detected-preamble-to-response/completion wait for matched response stage observations'))
group('rach_response_pressure_corroboration',
      budget=limit_budget(),ctrl=partition('Distinct detected preambles with applicable response request; adverse means explicit response scheduling/processing constraint'),
      rach=partition('Independent same detected-preamble response requests; adverse means explicitly resolved response scheduling/processing constraint'))
group('rach_response_pressure_discriminator',conf=partition('Actual eligible access attempts; adverse means deliberate access restriction'),rach=stage())
group('admission_pressure_observation',admission=partition('Distinct actual eligible admission requests; adverse means explicit rejection, not timeout or absent trace'),budget=limit_budget())
group('admission_pressure_corroboration',admission=partition('Distinct actual eligible admission requests; adverse means explicit applicable resource-related denial'),
      budget=limit_budget(),proc=partition('Independent same actual admission requests; adverse means confirmed resource-related denial at verified failure stage'))
exclusions('admission_pressure_discriminator',admission='Matched eligible requests; adverse means explicit nonresource denial',cap='Matched eligible attempts; adverse means unsupported context or capability',conf='Matched attempts; adverse means binding policy restriction',proc='Matched attempts; adverse means signaling timeout rather than explicit resource denial')
group('context_pressure_observation',access=partition('Distinct eligible matched access/admission requests; adverse means confirmed access/admission failure'),
      admission=partition('Independent same distinct eligible requests; adverse means independently confirmed failure'),budget=resources())
group('context_pressure_corroboration',admission=partition('Distinct actual eligible requests; adverse means explicit context/processing-resource denial'),
      budget=limit_budget(),proc=partition('Independent same distinct requests; adverse means verified context/processing failure stage'))
exclusions('context_pressure_discriminator',qos='Matched eligible requests; adverse means applicable QoS/rate restriction',rach='Matched eligible requests; adverse means actual RACH stage failure',transport='Matched eligible requests; adverse means verified signaling transport problem')
group('control_link_impairment_observation',ctrl=count('Actual issued intended applicable monitored assignments, with explicitly resolved follow-up'),
      sched=partition('Matching distinct actually issued intended assignments; adverse means confirmed corresponding UE behavior missing or delayed'))
group('control_link_impairment_corroboration',ctrl=partition('Actual matched issued monitored assignments; adverse means confirmed decode failure from qualified UE/network evidence'),
      rf=partition('Independent matched actual same assignments; adverse means confirmed decode failure corroborated by calibrated link context')+
      [f('weak','n','Distinct matched assigned observations with actual independently qualified insufficient link quality')])
group('control_link_impairment_discriminator',ctrl=partition('Distinct actual intended eligible assignment requests; adverse means assignment not issued'),
      drx=partition('Actual matched assignment windows; adverse means nonmonitoring due to DRX'),measurement=partition('Actual matched captured observations; adverse means proven collector omissions'),
      sync=[f('uncertainty','ms','Independently bounded actual clock uncertainty'),f('limit','ms','Applicable independently approved timing alignment bound')])
group('ul_grant_wait_observation',demand=backlog()+count('Distinct actual new-payload-backlogged eligible requests observed with complete follow-up'),
      sched=count('Independent distinct same eligible requests')+wait('Actual resolved request-to-useful-grant wait for distinct backlogged requests'))
group('ul_grant_wait_corroboration',ctrl=count('Distinct actual backlogged request-to-assignment sequences with complete resolved timing')+
      [f('pre','m','Actual request-to-issued-grant time per distinct qualified request')],
      sched=count('Independent matched same sequences')+[f('pre','m','Independent actual request-to-issued-grant time'),f('post','m','Actual issued-grant-to-useful-opportunity time'),f('end','m','Actual full request-to-useful-grant time')])
exclusions('ul_grant_wait_discriminator',conf='Matched requests; adverse means configured-grant/nonapplicable dynamic request scope',ctrl='Matched requests; adverse means confirmed control decode failure or stale BSR',measurement='Matched requests; adverse means stale or incomplete demand/request measurement',power='Matched requests; adverse means verified effective power limitation')

for c,fields in DEFS.items():FIELDS.setdefault(c,{}).update({k:v[:2] for k,v in fields.items()})
for op,codes in GROUPS.items():
    for c in codes:FIELDS[c].update({op+'_context':('token','token'),op+'_lineage':('token','token'),op+'_complete':('flag','bool')})
NEW_SLUGS=('control-capacity','aggregation-level-pressure','searchspace-constraint','rach-contention','rach-opportunity-pressure','rach-response-pressure','admission-pressure','context-pressure','control-link-impairment','ul-grant-wait')
SLUGS=(*prev.SLUGS,*NEW_SLUGS)
TARGETS={**prev.TARGETS,**{('nr.cap.'+s,e):'control_access_anomaly' if e=='symptom' else s.replace('-','_')+'_'+u for s in NEW_SLUGS for e,u in [('symptom',''),('e1','observation'),('e2','corroboration'),('e3','discriminator')]}}
REQUIRED={**prev.REQUIRED,**{op:{'ctx',*codes} for op,codes in GROUPS.items()}}
METRICS={**prev.METRICS,**{op:'capacity_anomaly_observed' if op=='control_access_anomaly' else 'capacity_'+op for op in GROUPS}}
q=prev.q;m=prev.m;sustain=prev.sustain;rat=prev.rat;change=prev.change;util=prev.util;back=prev.back;part=prev.part;med=prev.med;ident=prev.ident
# Reconcile shared normalized populations on the same contracted source only.
# Distinct groups retain independent lineage and applicability.
MATCH={
 'control_capacity_corroboration':{'ctrl':('control_capacity_observation',('total','bad','other','unresolved'))},
 'aggregation_level_pressure_corroboration':{c:('aggregation_level_pressure_observation',('available','used','dci','occasions')) for c in ('budget','ctrl')},
 'rach_contention_corroboration':{'rach':('rach_contention_observation',('total','undetected','response_fail','contention_fail','other_fail','completed','unresolved'))},
 'rach_response_pressure_discriminator':{'rach':('rach_response_pressure_observation',('total','undetected','response_fail','contention_fail','other_fail','completed','unresolved'))},
 'admission_pressure_corroboration':{'budget':('admission_pressure_observation',('limit','used'))},
 'control_link_impairment_corroboration':{'ctrl':('control_link_impairment_observation',('total',))},
}
def rows(b,op,phases=('current',),extra=None):
    if op.startswith('ul_grant_wait'):_require(b.scope['direction']=='UL','UL grant comparison not applicable to exact DL scope')
    b.context(*phases,baseline_normal='baseline' in phases);codes=GROUPS[op]
    _paired_context(b,*[(c,op+'_context') for c in codes],phases=phases);seen=set()
    checks=MATCH.get(op,{})
    fields={c:[*G_FIELDS[op][c],*(extra or {}).get(c,[])] for c in codes}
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
def compare(b,op,fn,phases=('current',),extra=None):
    data=rows(b,op,phases,extra);result=[fn(*r) for r in zip(*data)]
    return sustain(b,[x[0] for x in result],[x[1] for x in result])
def equal_part(b,row,a,c):
    x,y=row[a],row[c];_require(all(x[k]==y[k] for k in ('total','bad','other','unresolved')),'independent distinct request outcomes conflict')
    return part(b,x)
def cc(r):return rat(r['used'],r['available'],'effective aggregate CCE')
def cap(r):return rat(r['used'],r['limit'],'effective applicable resource limit')
def stages(b,r):
    n=r['total'];keys=('undetected','response_fail','contention_fail','other_fail','completed')
    _require(n>=b.criteria['min_events'] and r['unresolved']==0 and sum(r[k] for k in keys)==n,'access stage outcomes incomplete or inconsistent')
    detected=n-r['undetected'];responded=detected-r['response_fail']
    return n,detected,responded
def anomaly(b):
    def calc(a,c):
        vals=[]
        for row in (a,c):
            z,s=row['budget'],row['service'];u=util(z);_require(z['total']==s['total'],'independent scoped request population mismatch')
            vals.append((part(b,s),u))
        (x,u),(y,v)=vals
        return x-y>=q(b,'deficit_increase'),{'adverse_request_share':m(x),'reference_share':m(y),'traffic_utilization':m(u)}
    return compare(b,'control_access_anomaly',calc,PHASES)
def control_obs(b):
    def calc(row):
        u=util(row['budget']);p=part(b,row['ctrl']);d=back(row['demand'])
        return 1-u>=q(b,'target_headroom') and p>=q(b,'adverse_floor') and d>=q(b,'backlog_floor'),{'traffic_headroom':m(1-u),'control_deferral_share':m(p),'backlog_share':m(d)}
    return compare(b,'control_capacity_observation',calc)
def control_cor(b):
    def calc(row):
        z,c=row['budget'],row['ctrl'];_require(z['used']==c['used'] and z['available']==c['available'],'independent CCE accounting mismatch')
        u,p=cc(z),part(b,c)
        return u>=q(b,'high_utilization') and p>=q(b,'adverse_floor'),{'cce_utilization':m(u),'contention_share':m(p)}
    return compare(b,'control_capacity_corroboration',calc)
def agg_stats(b,row,hist=False):
    z,c=row['budget'],row['ctrl'];_require(all(z[k]==c[k] for k in ('used','available','dci','occasions')) and z['dci']>=b.criteria['min_events'] and z['occasions']>0,'independent CCE/DCI/occasion denominator mismatch')
    if hist:
        h=c['hist'];_require(len(h)==5 and sum(h)==z['dci'] and sum(a*n for a,n in zip((1,2,4,8,16),h))==z['used'],'aggregation histogram and CCE allocation do not reconcile')
    return cc(z),_ratio(z['used'],z['dci'],'actual scheduled DCI'),z['occasions']
def aggregation(b,obs):
    op='aggregation_level_pressure_'+('observation' if obs else 'corroboration')
    def calc(a,c):
        x,y=agg_stats(b,a,not obs),agg_stats(b,c,not obs);growth=change(x[1],y[1]);details={'cce_per_dci':m(x[1],'cce'),'reference_cce_per_dci':m(y[1],'cce'),'cost_growth':m(growth)}
        ok=growth>=q(b,'growth_floor')
        if obs:
            rate=[]
            for row,st in ((a,x),(c,y)):
                s=row['sched'];_require(s['dci']==row['ctrl']['dci'] and s['useful']<=s['dci'],'useful assignment accounting mismatch')
                rate.append(_ratio(s['useful'],st[2],'actual monitoring occasions'))
            decline=-change(*rate);ok=ok and decline>=q(b,'growth_floor');details['useful_assignment_decline']=m(decline)
        else:ok=ok and x[0]>=q(b,'high_utilization')
        return ok,details
    return compare(b,op,calc,PHASES)
def agg_dis(b):
    def calc(a,c):
        vals=[]
        for row in (a,c):
            z,conf,ctrl=row['budget'],row['conf'],row['ctrl'];cc(z)
            _require(z['occasions']==conf['occasions']>0,'effective CORESET occasion count conflicts')
            vals.append((z['occasions'],part(b,ctrl),rat(ctrl['adaptation'],ctrl['total'],'actual eligible adaptation requests'),part(b,row['rlm'])))
        x,y=vals;d=abs(change(x[0],y[0]))
        return max(x[1:])<=q(b,'confounder_max') and d<=q(b,'stability'),{'occasion_change':m(d),'candidate_adaptation_link_shares':[m(v) for v in x[1:]]}
    return compare(b,'aggregation_level_pressure_discriminator',calc,PHASES)
def search_obs(b):
    def calc(row):
        h=1-cc(row['budget']);p=part(b,row['ctrl'])
        return h>=q(b,'target_headroom') and p>=q(b,'adverse_floor'),{'aggregate_cce_headroom':m(h),'candidate_failure_share':m(p)}
    return compare(b,'searchspace_constraint_observation',calc)
def search_cor(b):
    ids=set()
    def calc(row):
        ids.add(ident(row));z,c=row['budget'],row['ctrl'];a,v,k=c['free'],c['candidates'],c['blocked']
        _require(len(a)==len(v)==len(k)==row['conf']['requests']>=b.criteria['min_events'] and all(x in (0,1) for x in k),'candidate observations or outcomes unresolved')
        _require(all((not x or (y>0 and n==0)) and y<=z['available'] for x,y,n in zip(k,a,v)),'blocked candidate outcome contradicts actual feasibility')
        _require(len(k)==c['searchspace_constraint_observation_total'] and sum(k)==c['searchspace_constraint_observation_bad'],'candidate and observed blocked-request accounting conflicts')
        h=1-cc(z);p=_fraction_true([x==1 for x in k])
        return h>=q(b,'target_headroom') and p>=q(b,'adverse_floor'),{'candidate_block_share':m(p),'aggregate_headroom':m(h)}
    result=compare(b,'searchspace_constraint_corroboration',calc,extra={'ctrl':['searchspace_constraint_observation_total','searchspace_constraint_observation_bad']});_require(len(ids)==1,'applicable candidate configuration changes');return result
def contention(b,obs):
    op='rach_contention_'+('observation' if obs else 'corroboration')
    def calc(a,c):
        vals=[]
        for row in (a,c):
            r=row['rach'];n,d,z=stages(b,r);p=rat(r['contention_fail'],z,'resolved post-response contenders')
            load=None
            if obs:
                _require(row['demand']['total']==n,'independent offered access attempt count mismatch')
                load=_ratio(n,row['budget']['opportunities'],'actual usable shared opportunities')
            vals.append((p,load,rat(r['undetected'],n,'actual attempts'),rat(r['response_fail'],d,'detected attempts')))
        x,y=vals;ok=x[0]-y[0]>=q(b,'deficit_increase') and x[0]>=q(b,'adverse_floor')
        if obs:ok=ok and change(x[1],y[1])>=q(b,'growth_floor')
        else:ok=ok and max(x[2:])<=q(b,'confounder_max')
        return ok,{'contention_failure_share':m(x[0]),'reference_share':m(y[0]),'undetected_share':m(x[2]),'response_failure_share':m(x[3])}
    return compare(b,op,calc,PHASES)
def rach_opp_obs(b):
    def calc(a,c):
        vals=[]
        for row in (a,c):
            r=row['rach'];vals.append((part(b,r),_ratio(r['total'],row['budget']['opportunities'],'usable access occasions')))
        x,y=vals
        return x[0]-y[0]>=q(b,'deficit_increase') and change(x[1],y[1])>=q(b,'growth_floor'),{'adverse_share':m(x[0]),'attempts_per_occasion':m(x[1])}
    return compare(b,'rach_opportunity_pressure_observation',calc,PHASES)
def rach_opp_cor(b):
    ids=set()
    def calc(row):
        ids.add(ident(row));z,c,r=row['budget'],row['conf'],row['rach']
        _require(z['configured']==c['configured'],'configured applicable occasion accounting mismatch')
        unavailable=1-rat(z['usable'],z['configured'],'configured occasions');busy=rat(z['busy'],z['usable'],'usable occasions');adverse=part(b,r)
        return adverse>=q(b,'adverse_floor') and (unavailable>=q(b,'deficit_increase') or busy>=q(b,'high_utilization')),{'unavailable_share':m(unavailable),'busy_share':m(busy),'opportunity_related_failure_share':m(adverse)}
    result=compare(b,'rach_opportunity_pressure_corroboration',calc);_require(len(ids)==1,'access configuration changes');return result
def response_obs(b):
    def calc(a,c):
        vals=[]
        for row in (a,c):
            r=row['rach'];n,d,z=stages(b,r)
            _require(len(r['wait'])==d,'response wait population inconsistent with detected attempts')
            vals.append((rat(r['response_fail'],d,'actual detected attempts'),med(b,r['wait'])))
        x,y=vals
        return x[0]-y[0]>=q(b,'deficit_increase') and x[1]-y[1]>=q(b,'wait_ms'),{'response_failure_share':m(x[0]),'wait_increase':m(x[1]-y[1],'ms')}
    return compare(b,'rach_response_pressure_observation',calc,PHASES)
def response_dis(b):
    def calc(row):
        r=row['rach'];n,d,z=stages(b,r);v=[rat(r['undetected'],n),rat(r['contention_fail'],z),part(b,row['conf'])]
        return max(v)<=q(b,'confounder_max'),[m(x) for x in v]
    return compare(b,'rach_response_pressure_discriminator',calc)
def explicit_pressure(b,op,a,c=None,modest=False,phases=('current',)):
    def calc(*items):
        row=items[0];p=equal_part(b,row,a,c) if c else part(b,row[a]);z=row['budget'];u=util(z) if modest else cap(z)
        if op in ('admission_pressure_corroboration','context_pressure_corroboration'):
            obs=op.replace('_corroboration','_observation')
            r=row['admission'];_require(r['total']==r[obs+'_total'] and r['bad']<=r[obs+'_bad'],'explicit resource denial exceeds matched observed rejection population')
        ok=(u<=q(b,'moderate_utilization') if modest else u>=q(b,'high_utilization')) and p>=q(b,'adverse_floor')
        if len(items)==2:
            other=items[1];prior=equal_part(b,other,a,c) if c else part(b,other[a]);ok=ok and p-prior>=q(b,'deficit_increase')
        return ok,{'resolved_adverse_share':m(p),'resource_utilization':m(u)}
    extras={'admission':[op.replace('_corroboration','_observation')+'_'+k for k in ('total','bad')]} if op in ('admission_pressure_corroboration','context_pressure_corroboration') else None
    return compare(b,op,calc,phases,extras)
def ctrl_link(b,obs):
    op='control_link_impairment_'+('observation' if obs else 'corroboration')
    def calc(row):
        c=row['ctrl']
        if obs:
            s=row['sched'];_require(c['total']==s['total'],'actual issued assignment population mismatch');p=part(b,s)
        else:
            r=row['rf'];p=equal_part(b,row,'ctrl','rf');_require(r['bad']<=r['weak']<=r['total'],'qualified weak link and decode evidence inconsistent')
        return p>=q(b,'adverse_floor'),{'resolved_affected_assignment_share':m(p)}
    return compare(b,op,calc)
def grant_obs(b):
    def calc(a,c):
        vals=[]
        for row in (a,c):
            d,s=row['demand'],row['sched'];_require(d['total']==s['total']==len(s['wait']),'matched request-to-useful-grant sample population mismatch');vals.append((back(d),med(b,s['wait'])))
        x,y=vals
        return x[0]>=q(b,'backlog_floor') and x[1]-y[1]>=q(b,'wait_ms'),{'backlog_share':m(x[0]),'useful_grant_wait_increase':m(x[1]-y[1],'ms')}
    return compare(b,'ul_grant_wait_observation',calc,PHASES)
def grant_cor(b):
    def calc(a,c):
        vals=[]
        for row in (a,c):
            x,s=row['ctrl'],row['sched'];n=s['total']
            _require(n==x['total']==len(x['pre'])==len(s['pre'])==len(s['post'])==len(s['end'])>=b.criteria['min_events'] and x['pre']==s['pre'],'independent matched grant stage samples conflict')
            _require(all(_q(p)+_q(z)==_q(t) for p,z,t in zip(s['pre'],s['post'],s['end'])) and s['end']==s['ul_grant_wait_observation_wait'] and n==s['ul_grant_wait_observation_total'],'stage wait accounting conflict')
            vals.append((med(b,s['pre']),med(b,s['post']),med(b,s['end'])))
        x,y=vals;delta=[p-z for p,z in zip(x,y)]
        return delta[2]>=q(b,'wait_ms') and max(delta[:2])>=q(b,'wait_ms'),{'request_to_assignment_excess':m(delta[0],'ms'),'assignment_to_useful_excess':m(delta[1],'ms'),'full_wait_excess':m(delta[2],'ms')}
    return compare(b,'ul_grant_wait_corroboration',calc,PHASES,{'sched':['ul_grant_wait_observation_wait','ul_grant_wait_observation_total']})
def exc(b,op):
    def calc(row):
        p=[part(b,r) for r in row.values() if 'bad' in r];ok=max(p)<=q(b,'confounder_max');details={'confounder_shares':[m(x) for x in p]}
        if 'sync' in row:
            r=row['sync'];_require(r['limit']>0,'applicable timing uncertainty limit missing');ok=ok and r['uncertainty']<=r['limit'];details['clock_uncertainty']=m(r['uncertainty'],'ms')
        return ok,details
    return compare(b,op,calc)
CALCULATORS={**prev.CALCULATORS,'control_access_anomaly':anomaly,'control_capacity_observation':control_obs,'control_capacity_corroboration':control_cor,
 'aggregation_level_pressure_observation':lambda b:aggregation(b,True),'aggregation_level_pressure_corroboration':lambda b:aggregation(b,False),'aggregation_level_pressure_discriminator':agg_dis,
 'searchspace_constraint_observation':search_obs,'searchspace_constraint_corroboration':search_cor,
 'rach_contention_observation':lambda b:contention(b,True),'rach_contention_corroboration':lambda b:contention(b,False),
 'rach_opportunity_pressure_observation':rach_opp_obs,'rach_opportunity_pressure_corroboration':rach_opp_cor,
 'rach_response_pressure_observation':response_obs,'rach_response_pressure_corroboration':lambda b:explicit_pressure(b,'rach_response_pressure_corroboration','ctrl','rach'),
 'rach_response_pressure_discriminator':response_dis,
 'admission_pressure_observation':lambda b:explicit_pressure(b,'admission_pressure_observation','admission',phases=PHASES),
 'admission_pressure_corroboration':lambda b:explicit_pressure(b,'admission_pressure_corroboration','admission','proc'),
 'context_pressure_observation':lambda b:explicit_pressure(b,'context_pressure_observation','access','admission',True,PHASES),
 'context_pressure_corroboration':lambda b:explicit_pressure(b,'context_pressure_corroboration','admission','proc'),
 'control_link_impairment_observation':lambda b:ctrl_link(b,True),'control_link_impairment_corroboration':lambda b:ctrl_link(b,False),
 'ul_grant_wait_observation':grant_obs,'ul_grant_wait_corroboration':grant_cor}
for op in GROUPS:
    if op.endswith('_discriminator') and op not in CALCULATORS:CALCULATORS[op]=lambda b,op=op:exc(b,op)
assert set(CALCULATORS)==set(REQUIRED)==set(METRICS)
FAMILY=dict(prev.FAMILY,definition_version='0.12.0',definition_schema='calculation-definition-v039',snapshot_schema='calculation-snapshot-v039',
            target_map=TARGETS,required_map=REQUIRED,metrics=METRICS,fields=FIELDS,calculators=CALCULATORS)

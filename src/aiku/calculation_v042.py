"""Final capacity comparisons: composition, accounting, residuals and change context.

All comparison artifacts and observed outcomes are independently qualified.
No forecasting, simulation, measurement collection, change execution or causal proof.
"""
from . import calculation_v041 as prev
from .calculation import _require,_ratio,_q
from .calculation_v029 import _paired_context
from .calculation_v031 import _joined_bins

FIELDS={c:dict(v) for c,v in prev.FIELDS.items()}
CALC_PREFIX=prev.CALC_PREFIX;PHASES=prev.PHASES
T={**prev.T,'frac':('fraction','num'),'eff':('bit/prb_symbol','num'),'ev':('bit/prb_symbol','bounded_numeric_vector')}
DEFS={};GROUPS={};G_FIELDS={};MATCH={}
f=prev.f;identity=prev.identity;scoped=prev.scoped;partition=prev.partition;resources=prev.resources;backlog=prev.backlog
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
def cohort_resource():return scoped('two ordered mutually exclusive actual device/RF/service strata')+[f('exposure','rv','Actual allocated directional resource exposure by matched stratum')]
def cohort_rate():return cohort_resource()+[f('delivered','bv','Distinct useful delivered bytes by exact matched stratum')]
def directional_grid():
    return scoped('paired primary and opposite directional resource set')+[f('primary_dl','f','True if primary observation scope is DL; false if UL'),f('available','rv','Actual available directional PRB-symbol exposures ordered primary, opposite'),f('allocated','rv','Actual allocated directional PRB-symbol exposures ordered primary, opposite')]
def directional_demand():
    return scoped('paired primary and opposite directional population')+[f('primary_dl','f','Primary direction mapping; true DL, false UL'),f('offered','bv','Actual distinct available demand bytes including opening backlog, primary then opposite'),f('eligible','sv','Qualified directional demand observation seconds, primary then opposite'),f('backlogged','sv','Actual directional new-data-backlogged seconds, primary then opposite')]
def model_identity():return scoped('existing approved model output, applicable inputs and prediction version')
def model_calibration():return model_identity()+partition('Qualified matched model validation observations; adverse means confirmed model inapplicability or excessive held-out calibration error')
def efficiency_account():return resources()+[f('delivered','b','Independently matched actual distinct useful delivered bytes for this resource scope')]
def residual_budget():return efficiency_account()+[f('reference_id','t','Exact existing approved efficiency-accounting comparison artifact and scope'),f('reference_efficiency','eff','Independently qualified expected useful bits per allocated resource from matched comparison artifact')]
def source_pressure():
    return scoped('matched source carrier cohort and source-to-neighbor relation')+[f('configured','r','Actual applicable configured source resource opportunity exposure'),f('available','r','Actual usable source exposure'),f('unavailable','r','Actual verified unavailable source exposure'),f('unresolved_grid','r','Unresolved source resource exposure')]+partition('Matched eligible source requests; adverse means independently confirmed service constraint')
def spill_demand():
    return scoped('matched target cohort including distinct incoming migrated demand')+prev.bytes_demand()+[f('native','b','Actual distinct target-local available workload excluding identified migrated demand'),f('migrated','b','Actual distinct available workload attributed to completed source-to-target transitions')]
def report_util():
    return scoped('reported utilization and exact comparable independent measurement boundary')+[f('reported_allocated','r','Recorded KPI numerator resource exposure'),f('reported_available','r','Recorded KPI denominator resource exposure'),f('reported','frac','Reported utilization as a fraction under its documented denominator')]
def fine_grid():
    return scoped('complete ordered disjoint fine-bin or layer opportunity partition')+[f('available','rv','Actual usable resource exposure per disjoint fine-bin/layer; resource-time already integrated'),f('allocated','rv','Actual allocated resource exposure per matching disjoint fine-bin/layer'),f('total_available','r','Independent complete total available exposure'),f('total_allocated','r','Independent complete total allocated exposure')]
def margin_grid():return scoped('qualified observed service-margin boundary')+resources()+[f('eligible_spare','r','Actual independently qualified eligible additional usable resource exposure for known unmet demand'),f('margin','b','Independently established achievable additional distinct useful bytes for eligible demand over this window, not nominal peak')]
def model_margin():return model_identity()+[f('predicted_margin','b','Existing approved prediction of additional useful bytes over the matched eligible exposure')]
def change_record():return identity('Exact recorded relevant change and matched control set')+[f('verified','f','Independently verified relevant effective-time change and approved baseline/control context'),f('post_change','f','Actual observation wholly after effective time, false for wholly before'),f('mechanism','t','Documented relevant mechanism class: resource, efficiency or queue')]
def regression_grid():return resources()+[f('margin','b','Actual independently qualified additional service margin bytes at matched boundary'),f('control_available','r','Actual comparable unaffected control usable resources'),f('control_allocated','r','Actual comparable unaffected control allocated resources'),f('control_margin','b','Actual independently qualified control additional service margin')]

group('cohort_mix_observation',budget=resources(),cap=cohort_resource(),rate=cohort_rate(),rf=cohort_resource())
group('cohort_mix_corroboration',budget=resources(),cap=cohort_resource(),measurement=cohort_rate()+partition('Matched actual cohort observations; adverse means mismatched composition measurement boundary'),rate=cohort_rate(),rf=cohort_resource())
group('cohort_mix_discriminator',budget=resources(),measurement=cohort_rate()+partition('Matched actual cohort observations; adverse means changed counter or cohort definition'),rate=cohort_rate())

group('direction_mismatch_observation',budget=directional_grid(),demand=directional_demand())
group('direction_mismatch_corroboration',conf=directional_grid(),demand=directional_demand(),service=directional_grid()+[f('delivered','bv','Actual distinct useful delivered bytes ordered primary, opposite')])
group('direction_mismatch_discriminator',budget=directional_grid(),conf=directional_grid()+[f('transferable','r','Independently approved potentially transferable subset of actual idle opposite opportunities under applicable constraints; not inferred from headroom')],
      interf=partition('Matched paired directional observations; adverse means calibrated cross-link or other interference invalidating spare-capacity interpretation'),sync=partition('Matched observations; adverse means neighbor timing/synchronization incompatibility'))

group('efficiency_residual_observation',budget=residual_budget(),model=model_identity()+[f('expected','eff','Existing approved expected distinct useful bits per actually allocated resource unit')],rate=efficiency_account())
group('efficiency_residual_corroboration',budget=residual_budget(),cap=cohort_resource(),
      hproc=resources()+[f('first','rv','Actual first-transmission resource by mutually exclusive matched stratum'),f('repeat','rv','Actual physical HARQ repeat resource by stratum'),f('unresolved_resource','r','Unresolved actual resource ownership')],
      sched=cohort_rate()+[f('first','rv','Independent actual first-transmission resource by stratum'),f('repeat','rv','Independent actual physical repeat resource by stratum'),f('rank','nv','Actual qualified scheduled layer count of each homogeneous stratum'),f('mcs','nv','Actual qualified applicable scheduled data MCS index of each stratum'),f('table','t','Exact applicable qualified MCS table and eligibility definition'),f('reference','ev','Independently qualified matched reference useful bits per first-transmission resource for same rank/MCS/device stratum'),f('reference_id','t','Exact independently reconciled applicable comparison artifact and scope')])
group('efficiency_residual_discriminator',measurement=partition('Matched scope observations; adverse means payload, denominator or unit mismatch'),model=model_calibration()+[f('expected','eff','Existing approved expected useful bits per allocated resource')])

group('spillover_observation',availability=source_pressure(),budget=resources(),demand=spill_demand())
group('spillover_corroboration',demand=spill_demand(),flow=scoped('matched target cohort including distinct incoming migrated demand')+[f('migrated','b','Actual matched distinct workload entering target after completed source transition'),f('released','b','Independent actual source released workload corresponding to same directed transfers'),f('total','n','Distinct tracked requests for source-to-target transition')],mob=scoped('matched target cohort including distinct incoming migrated demand')+partition('Distinct tracked source-to-target requests; adverse means verified completed migration following source constraint'))
group('spillover_discriminator',budget=resources(),demand=spill_demand()+partition('Matched target observations; adverse means common external demand event'),measurement=partition('Matched observations; adverse means reporting or aggregation change'))

group('denominator_change_observation',budget=resources(),demand=prev.bytes_demand(),measurement=report_util())
group('denominator_change_corroboration',budget=resources(),measurement=report_util())
group('denominator_change_discriminator',availability=resources(),conf=resources())

group('aggregation_alias_observation',budget=fine_grid(),measurement=fine_grid()+[f('reported','frac','Actual aggregate reported utilization fraction over matched complete opportunity partition')])
group('aggregation_alias_corroboration',budget=fine_grid(),measurement=fine_grid()+[f('reported','frac','Actual aggregate utilization fraction over complete opportunity partition')])
group('aggregation_alias_discriminator',budget=fine_grid(),demand=prev.bytes_demand()+partition('Qualified fine observations; adverse means independently verified real offered-demand spike'),measurement=fine_grid()+partition('Qualified fine observations; adverse means changed counter semantics or coverage'))

group('headroom_residual_observation',budget=margin_grid(),model=model_margin())
group('headroom_residual_corroboration',budget=margin_grid(),demand=prev.bytes_demand(),rate=efficiency_account()+[f('marginal_efficiency','eff','Independently qualified attainable useful bits per eligible spare opportunity on same service boundary')])
group('headroom_residual_discriminator',demand=prev.bytes_demand()+partition('Actual eligible demand observations; adverse means incomplete demand qualification'),measurement=partition('Actual matched comparison observations; adverse means mismatched model/measurement scope or units'),model=model_calibration()+[f('predicted_margin','b','Existing approved prediction of additional useful bytes over matched eligible exposure')])

group('capacity_regression_observation',budget=regression_grid(),conf=change_record())
group('capacity_regression_corroboration',budget=regression_grid(),conf=change_record(),demand=prev.bytes_demand()+[f('control_offered','b','Actual distinct available control demand bytes'),f('control_eligible','s','Actual matched control eligible demand exposure'),f('control_backlogged','s','Actual matched control backlogged exposure')],rate=efficiency_account()+[f('control_allocated','r','Independent actual matched control allocated resource'),f('control_delivered','b','Actual distinct delivered control useful bytes')])
exclude('capacity_regression_discriminator',availability='Matched observations; adverse means concurrent unrelated outages',cap='Matched observations; adverse means changed device or feature cohort',demand='Matched observations; adverse means changed demand or seasonality',measurement='Matched observations; adverse means changed measurement definition or counter semantics')

for c,fields in DEFS.items():FIELDS.setdefault(c,{}).update({k:v[:2] for k,v in fields.items()})
for op,codes in GROUPS.items():
    for c in codes:FIELDS[c].update({op+'_context':('token','token'),op+'_lineage':('token','token'),op+'_complete':('flag','bool')})
NEW_SLUGS=('cohort-mix','direction-mismatch','efficiency-residual','spillover','denominator-change','aggregation-alias','headroom-residual','capacity-regression')
SLUGS=(*prev.SLUGS,*NEW_SLUGS)
TARGETS={**prev.TARGETS,**{('nr.cap.'+s,e):'resource_efficiency_anomaly' if e=='symptom' else s.replace('-','_')+'_'+u for s in NEW_SLUGS for e,u in [('symptom',''),('e1','observation'),('e2','corroboration'),('e3','discriminator')]}}
REQUIRED={**prev.REQUIRED,**{op:{'ctx',*codes} for op,codes in GROUPS.items()}}
METRICS={**prev.METRICS,**{op:'capacity_'+op for op in GROUPS}}
RESOURCE=('available','allocated');COHORT=('id','exposure');CRATE=(*COHORT,'delivered')
DGRID=('id','primary_dl',*RESOURCE);DDEMAND=('id','primary_dl','offered','eligible','backlogged')
SPILL=('id','offered','eligible','backlogged','native','migrated');FINE=('id',*RESOURCE,'total_available','total_allocated')
MARGIN=('id',*RESOURCE,'eligible_spare','margin');REG=(*RESOURCE,'margin','control_available','control_allocated','control_margin')
MATCH.update({
 'cohort_mix_corroboration':{c:('cohort_mix_observation',RESOURCE if c=='budget' else CRATE if c=='rate' else COHORT) for c in ('budget','cap','rate','rf')},
 'cohort_mix_discriminator':{c:('cohort_mix_observation',RESOURCE if c=='budget' else CRATE) for c in ('budget','rate')},
 'direction_mismatch_corroboration':{'demand':('direction_mismatch_observation',DDEMAND)},
 'direction_mismatch_discriminator':{'budget':('direction_mismatch_observation',DGRID),'conf':('direction_mismatch_corroboration',DGRID)},
 'efficiency_residual_corroboration':{'budget':('efficiency_residual_observation',(*RESOURCE,'delivered','reference_id','reference_efficiency'))},
 'efficiency_residual_discriminator':{'model':('efficiency_residual_observation',('id','expected'))},
 'spillover_corroboration':{'demand':('spillover_observation',SPILL)},
 'spillover_discriminator':{'budget':('spillover_observation',RESOURCE),'demand':('spillover_observation',SPILL)},
 'denominator_change_corroboration':{'budget':('denominator_change_observation',RESOURCE),'measurement':('denominator_change_observation',('id','reported_allocated','reported_available','reported'))},
 'aggregation_alias_corroboration':{'budget':('aggregation_alias_observation',FINE),'measurement':('aggregation_alias_observation',(*FINE,'reported'))},
 'aggregation_alias_discriminator':{c:('aggregation_alias_observation',FINE) for c in ('budget','measurement')},
 'headroom_residual_corroboration':{'budget':('headroom_residual_observation',MARGIN)},
 'headroom_residual_discriminator':{'model':('headroom_residual_observation',('id','predicted_margin')),'demand':('headroom_residual_corroboration',('offered','eligible','backlogged'))},
 'capacity_regression_corroboration':{'budget':('capacity_regression_observation',REG),'conf':('capacity_regression_observation',('id','verified','post_change','mechanism'))},
})
def rows(b,op,phases):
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
def stable(b,x,y):return abs(change(x,y))<=q(b,'stability')
def efficiency(r):return _ratio(r['delivered']*8,r['allocated'],'actual allocated resource')
def cohort(b,kind):
    def val(r):
        ident(r);z=r['budget'];util(z);s=r['rate'];a,d=vector(s,'exposure',2),vector(s,'delivered',2)
        _require(sum(a)==z['allocated'],'cohort allocated resource mismatch')
        for code in ('cap','rf','measurement'):
            if code in r:same(s,r[code],CRATE if code=='measurement' else COHORT)
        e=[_ratio(y*8,x,'actual matched stratum allocation') for x,y in zip(a,d)]
        w=[rat(x,sum(a)) for x in a];agg=sum(x*y for x,y in zip(w,e))
        p=part(b,r['measurement']) if 'measurement' in r else _q(0)
        return w,e,agg,p
    def calc(a,c):
        identity_stable(a,c);x,y=val(a),val(c);delta=change(x[2],y[2]);shift=max(abs(p-z) for p,z in zip(x[0],y[0]))
        reweighted=sum(w*e for w,e in zip(x[0],y[1]));mix_delta=change(reweighted,y[2]);residual=change(x[2],reweighted)
        within=all(stable(b,p,z) for p,z in zip(x[1],y[1]))
        if kind=='observation':ok=abs(delta)>=q(b,'growth_floor') and shift>=q(b,'deficit_increase')
        elif kind=='corroboration':ok=within and abs(delta)>=q(b,'growth_floor') and abs(mix_delta)>=q(b,'growth_floor') and delta*mix_delta>0 and abs(residual)<=q(b,'stability') and max(x[3],y[3])<=q(b,'confounder_max')
        else:ok=within and max(x[3],y[3])<=q(b,'confounder_max')
        return ok,{'aggregate_efficiency_change':m(delta),'resource_mix_shift':m(shift),'reference_reweighted_change':m(mix_delta),'within_mix_residual':m(residual)}
    return compare(b,'cohort_mix_'+kind,calc,PHASES)
def directional(b,r):
    _require(r['primary_dl']==(b.scope['direction']=='DL'),'primary direction does not match requested scope')
    a,z=vector(r,'available',2),vector(r,'allocated',2)
    return [rat(x,y,'actual usable directional exposure') for x,y in zip(z,a)]
def directional_work(b,r):
    _require(r['primary_dl']==(b.scope['direction']=='DL'),'primary direction does not match requested scope')
    o,e,k=(vector(r,n,2) for n in ('offered','eligible','backlogged'))
    return o,[rat(x,y,'eligible directional exposure') for x,y in zip(k,e)]
def direction(b,kind):
    def calc(r):
        ident(r);z=r.get('budget',r.get('conf'));u=directional(b,z)
        if kind=='discriminator':
            s=r['conf'];same(z,s,DGRID);idle=_q(z['available'][1])-_q(z['allocated'][1]);t=s['transferable']
            _require(t<=idle,'qualifying transferable exposure exceeds idle opposite exposure')
            p=rat(t,idle,'actual idle opposite resource');bad=max(part(b,r[c]) for c in ('interf','sync'))
            return p>=q(b,'transferable_floor') and bad<=q(b,'confounder_max'),{'qualified_transferable_idle_share':m(p),'confounder_share':m(bad)}
        o,k=directional_work(b,r['demand'])
        ok=k[0]>=q(b,'backlog_floor') and k[1]<=q(b,'confounder_max') and u[0]>=q(b,'high_utilization') and 1-u[1]>=q(b,'target_headroom')
        detail={'primary_backlog_share':m(k[0]),'opposite_headroom':m(1-u[1])}
        if kind=='corroboration':
            s=r['service'];same(z,s,DGRID);d=vector(s,'delivered',2);short=[1-rat(x,y,'actual available directional demand') for x,y in zip(d,o)]
            ok=ok and short[0]>=q(b,'deficit_increase') and short[1]<=q(b,'confounder_max')
            detail.update(primary_shortfall=m(short[0]),opposite_shortfall=m(short[1]))
        return ok,detail
    return compare(b,'direction_mismatch_'+kind,calc)

def residual(b,kind):
    def calc(r):
        if kind=='discriminator':
            t=r['model'];_require(t['expected']>0,'nonpositive applicable model expectation');p=max(part(b,t),part(b,r['measurement']))
            return p<=q(b,'confounder_max'),{'validation_confounder_share':m(p)}
        z=r['budget'];util(z);actual=efficiency(z)
        if kind=='observation':
            s=r['rate'];same(z,s,(*RESOURCE,'delivered'));expected=r['model']['expected'];_require(z['reference_id']==r['model']['id'] and expected==z['reference_efficiency'],'budget/model comparison artifact mismatch')
        else:
            ident(r);h,s,c=r['hproc'],r['sched'],r['cap'];same(z,h,RESOURCE);same(s,c,COHORT);same(s,h,('first','repeat'))
            a,d=vector(s,'exposure',2),vector(s,'delivered',2);first,repeat=vector(h,'first',2),vector(h,'repeat',2)
            rank,mcs,ref=(vector(s,n,2) for n in ('rank','mcs','reference'))
            _require(h['unresolved_resource']==0 and sum(a)==z['allocated'] and sum(d)==z['delivered'] and all(x+y==v for x,y,v in zip(first,repeat,a)),'actual resource/payload ledger does not conserve')
            _require(all(1<=x<=8 for x in rank) and all(0<=x<=31 for x in mcs) and all(x>0 for x in ref),'inapplicable rank/MCS/reference stratum')
            expected=_ratio(sum(x*y for x,y in zip(first,ref)),sum(a),'actual allocated exposure');_require(z['reference_id']==s['reference_id'] and expected==z['reference_efficiency'],'reconciled resource reference disagrees with independently qualified expectation')
        delta=change(actual,expected)
        return abs(delta)>=q(b,'growth_floor'),{'observed_efficiency':m(actual,'bit/prb_symbol'),'expected_efficiency':m(expected,'bit/prb_symbol'),'relative_residual':m(delta)}
    return compare(b,'efficiency_residual_'+kind,calc)

def demand_ledger(d):
    _require(d['native']+d['migrated']==d['offered'],'target native/migrated demand ledger does not conserve');return d['offered']
def spill(b,kind):
    def calc(a,c):
        x,y=a['demand'],c['demand'];same(x,y,('id',));demand_ledger(x);demand_ledger(y)
        growth=change(x['offered'],y['offered']);k=back(x)-back(y)
        if kind=='observation':
            z,w=a['availability'],c['availability'];same(z,w,('id','configured'))
            def pressure(s):
                _require(s['unresolved_grid']==0 and s['available']+s['unavailable']==s['configured'],'incomplete or inconsistent source availability')
                return rat(s['unavailable'],s['configured']),part(b,s)
            p,ref=pressure(z),pressure(w);u=util(a['budget']);v=util(c['budget'])
            ok=growth>=q(b,'growth_floor') and k>=q(b,'deficit_increase') and u-v>=q(b,'deficit_increase') and stable(b,a['budget']['available'],c['budget']['available']) and max(p[0]-ref[0],p[1]-ref[1])>=q(b,'deficit_increase')
            return ok,{'target_demand_growth':m(growth),'target_backlog_increase':m(k),'source_unavailable_increase':m(p[0]-ref[0]),'source_constraint_increase':m(p[1]-ref[1])}
        if kind=='corroboration':
            for row in (a,c):
                ident(row);d,f,mob=row['demand'],row['flow'],row['mob'];same(d,f,('migrated',));_require(f['released']==f['migrated'] and f['total']==mob['total'],'independent directed workload/transition population mismatch')
                part(b,mob);_require((f['migrated']>0)==(mob['bad']>0),'migration outcomes and matched bytes contradict')
            increase=x['offered']-y['offered'];migrated=x['migrated']-y['migrated']
            # A nonpositive total increase is a qualified negative, not a denominator error.
            share=_ratio(migrated,increase,'observed target demand increase') if increase>0 else _q(0)
            return growth>=q(b,'growth_floor') and share>=q(b,'transferable_floor') and part(b,a['mob'])>=q(b,'adverse_floor'),{'target_demand_growth':m(growth),'migration_share_of_increase':m(share)}
        native=change(x['native'],y['native']);p=max(part(b,a['demand']),part(b,a['measurement']))
        return abs(native)<=q(b,'stability') and p<=q(b,'confounder_max') and util(c['budget'])<=q(b,'moderate_utilization'),{'native_demand_change':m(native),'reference_target_utilization':m(util(c['budget'])),'confounder_share':m(p)}
    return compare(b,'spillover_'+kind,calc,PHASES)

def denominator(b,kind):
    def calc(a,c):
        if kind=='discriminator':
            for row in (a,c):same(row['availability'],row['conf'],RESOURCE);util(row['availability'])
            x,y=a['availability'],c['availability']
            return stable(b,x['available'],y['available']),{'actual_available_change':m(change(x['available'],y['available']))}
        def val(r):
            z,s=r['budget'],r['measurement'];_require(z['allocated']==s['reported_allocated'],'reported and actual numerator differ')
            reported=rat(s['reported_allocated'],s['reported_available'],'reported denominator')
            _require(reported==s['reported'],'reported KPI does not reconstruct exactly')
            return reported,util(z),s['reported_available']
        identity_stable(a,c);x,y=val(a),val(c)
        shift=x[0]-y[0];ok=shift>=q(b,'deficit_increase') and stable(b,x[1],y[1]) and stable(b,a['budget']['allocated'],c['budget']['allocated']) and x[2]<y[2]
        if kind=='observation':ok=ok and stable(b,a['demand']['offered'],c['demand']['offered']) and abs(back(a['demand'])-back(c['demand']))<=q(b,'stability')
        return ok,{'reported_utilization_increase':m(shift),'normalized_utilization_increase':m(x[1]-y[1]),'reported_denominator_change':m(change(x[2],y[2]))}
    return compare(b,'denominator_change_'+kind,calc,PHASES)

def fine(b,r):
    z,s=r['budget'],r['measurement'];ident(r);same(z,s,FINE)
    n=len(z['available']);_require(n>=2,'insufficient disjoint fine strata')
    a,v=vector(z,'available',n),vector(z,'allocated',n)
    _require(sum(a)==z['total_available'] and sum(v)==z['total_allocated'],'fine opportunity coverage does not conserve independently known aggregate')
    u=[rat(x,y,'actual fine denominator') for x,y in zip(v,a)];total=rat(sum(v),sum(a))
    hot=rat(sum(x for x,y in zip(a,u) if y>=q(b,'high_utilization')),sum(a))
    return a,v,total,hot
def alias(b,kind):
    if kind=='discriminator':
        def calc(a,c):
            identity_stable(a,c);x,y=fine(b,a),fine(b,c)
            p=max(part(b,a['demand']),part(b,a['measurement']))
            _require(len(x[0])==len(y[0]),'fine reference partition length mismatch')
            exposure_stable=all(stable(b,u,v) for u,v in zip(x[0],y[0]));demand_change=change(a['demand']['offered'],c['demand']['offered'])
            ok=exposure_stable and abs(demand_change)<=q(b,'stability') and p<=q(b,'confounder_max')
            return ok,{'fine_usable_exposure_stable':exposure_stable,'offered_demand_change':m(demand_change),'confounder_share':m(p)}
        return compare(b,'aggregation_alias_'+kind,calc,PHASES)
    def calc(r):
        _,_,total,hot=fine(b,r);reported=r['measurement']['reported'];_require(reported<=1,'invalid reported utilization')
        ok=reported<=q(b,'moderate_utilization') and hot>=q(b,'burst_floor')
        if kind=='corroboration':_require(reported==total,'reported aggregate not reconciled with actual resource-time weighted coverage')
        return ok and total<=q(b,'moderate_utilization'),{'reported_utilization':m(reported),'weighted_utilization':m(total),'high_utilization_resource_share':m(hot)}
    return compare(b,'aggregation_alias_'+kind,calc)

def margin(b,kind):
    def calc(r):
        if kind=='discriminator':
            model=r['model'];_require(model['predicted_margin']>0,'missing positive approved predicted margin');p=max(part(b,r[c]) for c in ('model','measurement','demand'))
            return p<=q(b,'confounder_max'),{'validation_confounder_share':m(p)}
        z=r['budget'];util(z);_require(z['eligible_spare']<=z['available']-z['allocated'],'eligible spare exceeds actual unused resource')
        if kind=='observation':
            expected=r['model']['predicted_margin'];delta=change(z['margin'],expected)
            return abs(delta)>=q(b,'growth_floor'),{'observed_margin':m(z['margin'],'byte'),'predicted_margin':m(expected,'byte'),'relative_margin_residual':m(delta)}
        d,s=r['demand'],r['rate'];same(z,s,RESOURCE);_require(s['delivered']<=d['offered'] and s['marginal_efficiency']>0,'inconsistent qualified served/unmet demand or attainable marginal efficiency')
        unmet=d['offered']-s['delivered'];attainable=z['eligible_spare']*s['marginal_efficiency']/8;estimated=min(unmet,attainable)
        _require(estimated==z['margin'],'observed usable margin does not reconcile qualified resource, marginal efficiency and eligible demand')
        return back(d)>=q(b,'backlog_floor') and unmet>0,{'eligible_unmet_demand':m(unmet,'byte'),'eligible_resource_margin':m(attainable,'byte'),'reconciled_margin':m(estimated,'byte')}
    return compare(b,'headroom_residual_'+kind,calc)

def regression(b,kind):
    def calc(a,c):
        x,y=a['conf'],c['conf'];same(x,y,('id','mechanism'));_require(x['verified'] and y['verified'] and x['post_change'] and not y['post_change'],'recorded applicable change not bracketed by qualified before/after observation')
        mechanism=x['mechanism'];_require(mechanism in ('synthetic-resource-exposure','synthetic-efficiency','synthetic-queue'),'unsupported recorded mechanism class')
        z,w=a['budget'],c['budget'];util(z);util(w)
        for s in (z,w):rat(s['control_allocated'],s['control_available'],'actual control resources')
        decline=-change(z['margin'],w['margin']);control=change(z['control_margin'],w['control_margin'])
        ok=decline>=q(b,'growth_floor') and abs(control)<=q(b,'stability')
        detail={'observed_margin_decline':m(decline),'control_margin_change':m(control)}
        if kind=='corroboration':
            d,e=a['demand'],c['demand'];r,s=a['rate'],c['rate']
            for budget,rate,demand in ((z,r,d),(w,s,e)):
                same(budget,rate,(*RESOURCE,'control_allocated'));_require(rate['delivered']<=demand['offered'] and rate['control_delivered']<=demand['control_offered'],'delivered exceeds actual available workload')
            resource_decline=-change(z['available'],w['available']);eff_decline=-change(efficiency(r),efficiency(s));queue=back(d)-back(e)
            control_eff=change(_ratio(r['control_delivered']*8,r['control_allocated'],'control allocation'),_ratio(s['control_delivered']*8,s['control_allocated'],'control allocation'))
            control_queue=rat(d['control_backlogged'],d['control_eligible'])-rat(e['control_backlogged'],e['control_eligible'])
            control_stable=stable(b,z['control_available'],w['control_available']) and stable(b,d['control_offered'],e['control_offered']) and abs(control_eff)<=q(b,'stability') and abs(control_queue)<=q(b,'stability')
            matches={'synthetic-resource-exposure':resource_decline>=q(b,'growth_floor'),'synthetic-efficiency':eff_decline>=q(b,'growth_floor'),'synthetic-queue':queue>=q(b,'deficit_increase')}
            ok=ok and matches[mechanism] and stable(b,d['offered'],e['offered']) and control_stable
            detail.update(resource_decline=m(resource_decline),efficiency_decline=m(eff_decline),backlog_increase=m(queue),control_efficiency_change=m(control_eff))
        return ok,detail
    return compare(b,'capacity_regression_'+kind,calc,PHASES)

def exc(b,op):
    def calc(r):
        p=[part(b,x) for x in r.values()]
        return max(p)<=q(b,'confounder_max'),{'confounder_shares':[m(v) for v in p]}
    return compare(b,op,calc)
CALCULATORS={**prev.CALCULATORS}
for slug,fn in (('cohort_mix',cohort),('direction_mismatch',direction),('efficiency_residual',residual),('spillover',spill),('denominator_change',denominator),('aggregation_alias',alias),('headroom_residual',margin),('capacity_regression',regression)):
    for kind in ('observation','corroboration','discriminator'):
        op=slug+'_'+kind
        CALCULATORS[op]=(lambda b,op=op:exc(b,op)) if op=='capacity_regression_discriminator' else (lambda b,fn=fn,kind=kind:fn(b,kind))
assert set(CALCULATORS)==set(REQUIRED)==set(METRICS)
FAMILY=dict(prev.FAMILY,definition_version='0.15.0',definition_schema='calculation-definition-v042',snapshot_schema='calculation-snapshot-v042',
            target_map=TARGETS,required_map=REQUIRED,metrics=METRICS,fields=FIELDS,calculators=CALCULATORS)

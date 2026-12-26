"""Foundational RF coverage comparisons over qualified, synthetic aligned cohorts.

No propagation solver, RF collection, vendor mapping, or causal proof. Missing
or unqualified evidence is unknown, not a measured zero or negative outcome.
"""
from fractions import Fraction
from .calculation import _require, _q
from .calculation_v038 import q, m, sustain
from .calculation_v029 import _paired_context
from .calculation_v031 import _joined_bins

CALC_PREFIX='synthetic.calculator.rf.'
FIELDS={'ctx':{'comparison_eligible':('flag','bool'),'baseline_approved':('flag','bool')}}
T={'b':('flag','binary_vector'),'p':('dBm','rsrp'),'db':('dB','rsrp'),
   'n':('count','integer_vector'),'d':('m','bounded_numeric_vector'),'t':('token','token')}
DEFS={}; GROUPS={}; G_FIELDS={}; RULES={}
SLUGS=tuple('dead-zone weak-outdoor weak-indoor deep-indoor basement-coverage vertical-coverage indoor-system-gap terrain-shadow clutter-shadow coverage-gap low-band-only high-band-eligibility uplink-coverage redundancy-gap corridor-gap'.split())

def f(name,kind,description):return (name,kind,description)
def flag(name,description):return f(name,'b',description)
def powerpair(description):
    return [f('reference','p','Actual qualified comparator desired reference power: '+description),
            f('observed','p','Actual qualified affected desired reference power, same signal type: '+description),
            f('signal_type','t','Exact reconciled reference-signal definition and direction')]
def viablepair(description):
    return [flag('reference_viable','Confirmed eligible comparator radio service viable: '+description),
            flag('observed_viable','Confirmed eligible affected radio service viable: '+description)]
def candidates(description):
    return [f('eligible','n','Distinct independently inventoried eligible candidate paths per observation: '+description),
            f('assessed','n','Distinct eligible paths with resolved actual service assessment: '+description),
            f('viable','n','Distinct eligible paths confirmed usable: '+description)]
def indoor():
    return [f('expected','n','Approved distinct eligible indoor contributors expected in each location'),
            f('operational','n','Expected contributors verified operational'),
            f('contributing','n','Operational expected contributors independently verified providing intended service')]
def qualified(description):return [flag('qualified',description)]
def bad(description):return [flag('bad',description)]
def control(description):return [flag('confounder',description)]
def point(description):return [flag('matched',description)]
def route():
    return [f('distance','d','Ordered distinct sampling locations in metres along same referenced route'),
            flag('matched','Each route point independently verified in matched space/time and qualified sampling opportunity')]
def depths():
    return [f('near_depth','d','Near-envelope interior depth from same building reference'),
            f('deep_depth','d','Deeper interior depth from same building reference'),
            flag('matched','Paired position, same floor, band, device and modality verified')]
def levels():
    return [f('lower_height','d','Lower floor elevation relative to shared local nonnegative datum'),
            f('upper_height','d','Upper floor elevation relative to same datum'),
            flag('matched','Same building, horizontal comparison location, and measurement definition verified')]
def group(op,fn,**sources):
    GROUPS[op]=tuple(sources); RULES[op]=fn; G_FIELDS[op]={}
    for c,fields in sources.items():
        store=DEFS.setdefault(c,{})
        G_FIELDS[op][c]=[]
        for name,kind,desc in [f('id','t','Exact ordered distinct aligned observation cohort identity'),*fields]:
            field=op+'_'+name
            _require(field not in store,'duplicate RF field')
            store[field]=(*T[kind],desc);G_FIELDS[op][c].append(field)

def aligned(r):
    _require(len({v['id'] for v in r.values()})==1,'ordered sample population identity mismatch')
    lengths={len(v) for row in r.values() for v in row.values() if isinstance(v,list)}
    _require(len(lengths)==1,'actual ordered observation population lengths differ')
    return next(iter(lengths))
def a(r,c,k):return r[c][k]
def eq(r,c,d,*keys):
    _require(all(a(r,c,k)==a(r,d,k) for k in keys),'independent matched observation accounting conflicts')
def share(xs):return Fraction(sum(xs),len(xs))
def joint(b,*vectors,minimum=None):
    p=share([all(v) for v in zip(*vectors)])
    return p>=q(b,'adverse_floor' if minimum is None else minimum),{'joint_qualified_share':m(p)}
def inverse(x):return [1-v for v in x]
def require_matched(r,c='spatial',k='matched'):
    _require(all(a(r,c,k)),'unqualified position, modality or comparison opportunity')
def ledger(r,c='rf'):
    x=r[c];e,h,v=(x[k] for k in ('eligible','assessed','viable'))
    _require(all(i==j and 0<=k<=j for i,j,k in zip(e,h,v)),'eligible candidate assessment incomplete or inconsistent')
    return v
def indoor_ledger(r):
    eq(r,'asset','availability','expected','operational','contributing')
    x=r['asset'];e,o,c=(x[k] for k in ('expected','operational','contributing'))
    _require(all(0<=z<=y<=x for x,y,z in zip(e,o,c)),'indoor contributor accounting does not conserve')
    return [int(z<x) for x,z in zip(e,c)]
def drops(r,code='rf'):
    x=r[code];return [u-v for u,v in zip(x['reference'],x['observed'])]
def paired_drop(b,r,survey=False,vertical=False):
    require_matched(r);d=drops(r)
    if survey:
        eq(r,'rf','survey','signal_type')
        sd=drops(r,'survey')
        _require(all(abs(x-y)<=q(b,'survey_tolerance_db') for x,y in zip(d,sd)),'survey and RF paired decrement conflict')
    if 'near_depth' in r['spatial']:
        _require(all(y-x>=q(b,'geometry_delta_m') for x,y in zip(a(r,'spatial','near_depth'),a(r,'spatial','deep_depth'))),'no qualified interior depth separation')
    if vertical:
        _require(all(y-x>=q(b,'geometry_delta_m') for x,y in zip(a(r,'spatial','lower_height'),a(r,'spatial','upper_height'))),'no qualified level separation')
        pos=share([x>=q(b,'decrement_db') for x in d]);neg=share([x<=-q(b,'decrement_db') for x in d])
        p=max(pos,neg)
    else:p=share([x>=q(b,'decrement_db') for x in d])
    return p>=q(b,'adverse_floor'),{'paired_power_decrement_share':m(p),'mean_paired_decrement':m(sum(d)/len(d),'dB')}
def paired_service(b,r,extra=()):
    eq(r,'rf','service','reference_viable','observed_viable')
    require_matched(r)
    return joint(b,a(r,'service','reference_viable'),inverse(a(r,'service','observed_viable')),*extra)
def alternatives(b,r,one=False,survey=False,extra=()):
    eq(r,'rf','topo','eligible');v=ledger(r);t=ledger(r,'topo');_require(v==t,'RF and topology resolved viable candidate counts conflict')
    if survey:
        eq(r,'rf','survey','eligible','assessed','viable');ledger(r,'survey')
    return joint(b,[x==int(one) for x in v],*extra)
def exclude(b,r):
    p=share([any(vals) for vals in zip(*(x['confounder'] for x in r.values()))])
    return p<=q(b,'confounder_max'),{'combined_confounder_share':m(p)}
def continuity(b,r):
    require_matched(r);d=a(r,'spatial','distance')
    _require(all(0<y-x<=q(b,'max_sampling_gap_m') for x,y in zip(d,d[1:])),'route sampling is unordered, duplicate or has skipped interval')
    source='rf' if 'rf' in r else 'survey'
    eq(r,source,'service','bad');v=a(r,'service','bad')
    # Only bounded poor runs with observed good points on both sides.
    longest=Fraction(0);start=None
    for i,x in enumerate(v):
        if x and start is None:start=i
        if not x and start is not None:
            if start>0:longest=max(longest,d[i-1]-d[start])
            start=None
    p=share(v);return longest>=q(b,'min_gap_m') and p>=q(b,'adverse_floor'),{'bounded_poor_interval':m(longest,'m'),'poor_point_share':m(p)}

# A measured discrepancy may be RF, service or measurement semantics; never
# declare network fault from this common gate. Compare separately by domain.
def anomaly(b,r,base):
    require_matched(r);require_matched(base)
    _require(r['spatial']['id']==base['spatial']['id'] and aligned(r)==aligned(base),'matched baseline cohort differs')
    changes={c:share(a(r,c,'bad'))-share(a(base,c,'bad')) for c in ('rf','measurement','service')}
    return max(changes.values())>=q(b,'deficit_increase'),{c+'_discrepancy_increase':m(v) for c,v in changes.items()}
group('anomaly',anomaly,rf=bad('Observed qualified relevant directional RF departure'),measurement=bad('Independently established measurement inconsistency, not missing record'),service=bad('Observed eligible service departure'),spatial=point('Verified matched spatial population and comparison semantics'))

def add(slug,index,fn,**sources):
    group(slug.replace('-','_')+'_'+('observation','corroboration','discriminator')[index-1],fn,**sources)

def no_path(b,r):
    eq(r,'rf','service','bad');eq(r,'rf','survey','bad')
    return joint(b,a(r,'rf','bad'),a(r,'access','bad'))
add('dead-zone',1,no_path,access=bad('Qualified actual failed RF access opportunity'),rf=bad('Verified no usable eligible NR radio path'),service=bad('Actual service opportunity with no usable radio path'),survey=bad('Independently observed no usable path after qualified survey checks'))
add('dead-zone',2,lambda b,r:alternatives(b,r,survey=True),rf=candidates('alternate eligible paths'),survey=candidates('alternate eligible paths actually checked'),topo=candidates('reconciled eligible alternate candidate assessment'))
def rf_stage(b,r):
    eq(r,'access','paths','rf_failure','nonrf_failure');eq(r,'access','survey','rf_failure')
    x=r['access'];_require(not any(u and v for u,v in zip(x['rf_failure'],x['nonrf_failure'])),'mutually exclusive failure stages overlap')
    return joint(b,x['rf_failure'],inverse(x['nonrf_failure']))
stage=[flag('rf_failure','Resolved actual failure at RF availability stage'),flag('nonrf_failure','Resolved registration, policy or core failure instead')]
add('dead-zone',3,rf_stage,access=stage,paths=stage,survey=[stage[0]])

add('weak-outdoor',1,paired_drop,rf=powerpair('locally validated matched outdoor serving comparison'),spatial=point('Verified outdoor matched location, signal type, and device cohort'))
add('weak-outdoor',2,lambda b,r:(require_matched(r) or alternatives(b,r)),rf=candidates('stronger usable outdoor alternative distinct from serving path'),spatial=point('Same outdoor sampling locations and signal semantics'),topo=candidates('eligible stronger usable alternatives reconciled with actual measurement'))
add('weak-outdoor',3,lambda b,r:(require_matched(r) or joint(b,a(r,'rf','bad'),a(r,'service','bad'))),rf=bad('Confirmed material adverse radio quality in weak-power region'),service=bad('Actual adverse eligible service in same tested weak region'),spatial=point('Matched weak-power spatial population'))

add('weak-indoor',1,lambda b,r:paired_drop(b,r,True),rf=powerpair('outdoor entry to matched indoor position'),spatial=point('Verified matched building entry, band and signal type'),survey=powerpair('independent entry survey'))
def indoor_alternatives(b,r):
    ok,detail=paired_service(b,r)
    x,more=alternatives(b,r,extra=(a(r,'service','reference_viable'),inverse(a(r,'service','observed_viable'))))
    return ok and x,{**detail,**more}
add('weak-indoor',2,indoor_alternatives,rf=viablepair('outdoor versus indoor same-band')+candidates('indoor same-band alternatives'),service=viablepair('outdoor versus indoor actual service'),spatial=point('Verified outdoor/indoor matched building entry'),topo=candidates('same-band indoor alternatives'))
add('weak-indoor',3,lambda b,r:(require_matched(r) or joint(b,a(r,'service','bad'),inverse(a(r,'asset','confounder')),inverse(a(r,'measurement','confounder')))),asset=control('Different indoor system coverage explains service difference'),measurement=control('Different observation modality or signal semantics'),service=bad('Actual eligible indoor service degradation paired to entry reference'),spatial=point('Matched entry population and indoor-system coverage region'))
add('deep-indoor',1,lambda b,r:paired_drop(b,r,True),rf=powerpair('near-envelope versus deeper same-floor interior'),spatial=depths(),survey=powerpair('independent interior route measurements'))
add('deep-indoor',2,paired_service,rf=viablepair('near-envelope versus deeper matched interior'),service=viablepair('near-envelope versus deeper actual service'),spatial=point('Verified paired same-floor interior route depths'))
add('deep-indoor',3,exclude,asset=control('Changed serving indoor system accounts for depth comparison'),spatial=control('Changed floor or envelope location invalidates depth comparison'),topo=control('Different eligible carrier or serving path explains apparent depth effect'))

add('basement-coverage',1,lambda b,r:(require_matched(r) or no_path_basement(b,r)),rf=bad('Confirmed poor eligible underground signal/quality'),service=bad('Poor actual eligible radio service underground'),spatial=point('Independently verified basement/underground level and cohort'),survey=bad('Independent qualified underground poor-service observation'))
def no_path_basement(b,r):return joint(b,a(r,'rf','bad'),a(r,'service','bad'),a(r,'survey','bad'))
def basement_compare(b,r):
    eq(r,'service','survey','reference_viable','observed_viable')
    return paired_service(b,r)
add('basement-coverage',2,basement_compare,rf=viablepair('above-grade/entrance versus basement same-band service'),service=viablepair('above-grade versus basement'),spatial=point('Verified above-grade/underground matched pair and same band'),survey=viablepair('independent above-grade/basement comparison'))
def basement_status(b,r):
    indoor_ledger(r)
    return exclude(b,r)
add('basement-coverage',3,basement_status,asset=indoor()+control('Expected indoor-system loss explains apparent basement attenuation'),availability=indoor()+control('Temporary indoor-system unavailability explains observed basement difference'))

add('vertical-coverage',1,lambda b,r:paired_drop(b,r,True,True),rf=powerpair('lower versus upper floor'),spatial=levels(),survey=powerpair('independent floor-specific paired signal observations'))
def visibility(b,r):
    require_matched(r);eq(r,'asset','topo','lower_visible','upper_visible')
    _require(all(y-x>=q(b,'geometry_delta_m') for x,y in zip(a(r,'spatial','lower_height'),a(r,'spatial','upper_height'))),'insufficient vertical separation')
    return joint(b,[u!=v for u,v in zip(a(r,'asset','lower_visible'),a(r,'asset','upper_visible'))])
vis=[f('lower_visible','n','Verified eligible visible contributors at lower elevation'),f('upper_visible','n','Verified eligible visible contributors at upper elevation')]
add('vertical-coverage',2,visibility,asset=vis,spatial=levels(),topo=vis)
def floor_service(b,r):
    require_matched(r);eq(r,'rf','service','reference_viable','observed_viable')
    return joint(b,[x!=y for x,y in zip(a(r,'service','reference_viable'),a(r,'service','observed_viable'))],inverse(a(r,'measurement','confounder')))
add('vertical-coverage',3,floor_service,measurement=control('Indoor/outdoor condition or measurement definition differs across floors'),rf=viablepair('lower/upper floor radio quality'),service=viablepair('lower/upper floor actual service'),spatial=point('Matched floor populations and building conditions'))

add('indoor-system-gap',1,lambda b,r:joint(b,indoor_ledger(r)),asset=indoor(),availability=indoor())
def system_measure(b,r):
    require_matched(r);_require(all(a(r,'measurement','qualified')),'missing verified indoor measurement opportunity')
    eq(r,'rf','survey','bad')
    return joint(b,a(r,'rf','bad'))
add('indoor-system-gap',2,system_measure,measurement=qualified('Actual measurement opportunity for intended indoor contributor'),rf=bad('Confirmed weak viable coverage in intended indoor source area'),spatial=point('Verified intended floor-specific coverage area'),survey=bad('Independent qualified weak-service survey'))
add('indoor-system-gap',3,lambda b,r:alternatives(b,r,extra=(indoor_ledger(r),)),asset=indoor(),availability=indoor(),rf=candidates('outdoor macro viable alternatives'),topo=candidates('outdoor macro eligible candidates'))

def obstruction(b,r):
    require_matched(r);_require(all(a(r,'model','qualified')),'existing LOS model applicability or validation unqualified')
    return joint(b,a(r,'asset','bad'),a(r,'model','bad'))
add('terrain-shadow',1,obstruction,asset=bad('Verified intervening terrain intersects relevant direct path'),model=bad('Existing validated LOS analysis identifies same obstructed path')+qualified('Existing terrain analysis applicable and independently validated')+[f('artifact','t','Exact existing validated terrain/LOS analysis artifact and version')],spatial=point('Verified path endpoints and spatial registration to terrain artifact'))
add('terrain-shadow',2,lambda b,r:paired_drop(b,r,True),rf=powerpair('unobstructed comparator versus predicted terrain shadow'),spatial=point('Matched predicted obstructed/unobstructed locations from qualified existing terrain artifact'),survey=powerpair('independent obstruction transition survey'))
add('terrain-shadow',3,lambda b,r:alternatives(b,r,extra=(a(r,'rf','bad'),a(r,'service','bad'))),rf=candidates('alternative eligible contributors')+bad('Actual affected radio quality poor'),service=bad('Actual poor service independent of LOS prediction'),topo=candidates('alternative eligible contributors actually assessed'))
add('clutter-shadow',1,lambda b,r:(require_matched(r) or joint(b,a(r,'asset','bad'))),asset=bad('Verified local structure or vegetation intersects relevant propagation path'),spatial=point('Matched local obstruction geometry and path endpoints'))
add('clutter-shadow',2,lambda b,r:paired_drop(b,r,True),rf=powerpair('clear comparator versus behind verified clutter'),spatial=point('Matched path locations with verified clutter presence/absence'),survey=powerpair('independent behind-clutter versus comparator survey'))
add('clutter-shadow',3,exclude,asset=control('Relevant antenna state differs'),availability=control('Different operational state explains deficit'),conf=control('Relevant configuration/state change not isolated'))

add('coverage-gap',1,continuity,rf=bad('Confirmed inadequate best eligible signal at ordered points'),service=bad('Actual poor eligible service at ordered points'),spatial=route())
add('coverage-gap',2,lambda b,r:alternatives(b,r,survey=True),rf=candidates('bounding sector alternate paths within gap'),survey=candidates('independently surveyed bounding sectors'),topo=candidates('complete eligible bounding sector candidate assessment'))
add('coverage-gap',3,exclude,availability=control('Temporary eligible layer unavailability alone explains measured gap'))

def bands(b,r):return paired_service(b,r)
add('low-band-only',1,bands,rf=viablepair('eligible low-band versus higher-band against respective qualified thresholds'),service=viablepair('eligible low versus higher band actual service'),spatial=point('Same locations and matched band measurement semantics'))
add('low-band-only',2,lambda b,r:joint(b,a(r,'cap','qualified'),a(r,'conf','qualified'),a(r,'topo','qualified')),cap=qualified('UE eligible for intended higher band'),conf=qualified('Higher band deployed/configured and applicable'),topo=qualified('Higher-band layer eligible at evaluated locations'))
def high_deficit(b,r):
    _require(all(a(r,'measurement','qualified')),'higher band opportunity unverified')
    return joint(b,a(r,'availability','qualified'),a(r,'rf','bad'))
add('low-band-only',3,high_deficit,availability=qualified('Higher band operational in exact observation window'),measurement=qualified('Higher band actual measurement opportunity verified'),rf=bad('Confirmed higher-band inadequacy despite valid measurement opportunity'))

def missing_layer(b,r):
    eligible=a(r,'cap','eligible');opportunity=a(r,'measurement','qualified');missing=a(r,'rf','missing')
    _require(all(not o or e for o,e in zip(opportunity,eligible)),'measurement opportunity contradicts eligibility')
    n=sum(missing)
    if n==0:return False,{'missing_ineligible_share':m(0),'missing_report_count':m(0,'count')}
    _require(n>=b.criteria['min_events'],'insufficient actual missing-layer reports')
    p=Fraction(sum(x and not(e and o) for x,e,o in zip(missing,eligible,opportunity)),n)
    return p>=q(b,'adverse_floor'),{'missing_ineligible_share':m(p),'missing_report_count':m(n,'count')}
elig=[flag('eligible','Verified UE/interval eligibility for higher-band measurement')]
report_missing=[flag('missing','Actual report records higher layer missing; not an inferred RF zero')]
add('high-band-eligibility',1,missing_layer,cap=elig,measurement=qualified('Verified applicable actual higher-band measurement opportunity'),rf=report_missing)
def eligible_presence(b,r):
    e=a(r,'cap','eligible');o=a(r,'rf','qualified');v=a(r,'rf','present')
    _require(all(not p or (x and y) for x,y,p in zip(e,o,v)),'reported eligible presence without valid opportunity')
    vals=[p for x,y,p in zip(e,o,v) if x and y];_require(len(vals)>=b.criteria['min_events'],'insufficient eligible valid comparison observations')
    p=share(vals);return p>=q(b,'adverse_floor'),{'eligible_observable_share':m(p),'eligible_comparison_count':m(len(vals),'count')}
add('high-band-eligibility',2,eligible_presence,cap=elig,rf=qualified('Actual valid eligible higher-band opportunity')+[flag('present','Higher layer actually observed within valid opportunity')])
add('high-band-eligibility',3,lambda b,r:(require_matched(r) or joint(b,a(r,'availability','qualified'))),availability=qualified('Higher band operational throughout matched comparison'),spatial=point('Matched geospatial/time/deployment context across eligibility strata'))

add('uplink-coverage',1,lambda b,r:(require_matched(r) or joint(b,a(r,'rf','qualified'),a(r,'service','qualified'))),rf=qualified('Paired DL reference signal meets qualified viability criterion'),service=qualified('Actual matched DL service viable'),spatial=point('Matched DL and affected UL locations/device context'))
add('uplink-coverage',2,lambda b,r:(require_matched(r) or joint(b,a(r,'access','bad'),a(r,'demand','qualified'),a(r,'rf','bad'),a(r,'service','bad'))),access=bad('Actual failed UL access/receive opportunity'),demand=qualified('Verified active distinct offered UL or access demand'),rf=bad('Verified poor desired UL receive quality'),service=bad('Actual eligible UL service failure'),spatial=point('Same locations and context as viable paired DL'))
def ul_power(b,r):
    actual=a(r,'power','tx_power');limit=a(r,'power','tx_limit')
    _require(all(x<=y for x,y in zip(actual,limit)),'observed UE power exceeds independently qualified applicable limit')
    margins=[y-x for x,y in zip(actual,limit)]
    excess=[x-y for x,y in zip(a(r,'interf','observed'),a(r,'interf','reference'))]
    ok,details=joint(b,[v<=q(b,'ul_power_margin_db') for v in margins],
        [v<=q(b,'interference_rise_db') for v in excess],inverse(a(r,'interf','confounder')),a(r,'sched','qualified'))
    return ok,{**details,'mean_tx_margin':m(sum(margins)/len(margins),'dB'),'mean_receiver_interference_rise':m(sum(excess)/len(excess),'dB')}
add('uplink-coverage',3,ul_power,interf=[f('reference','p','Existing qualified matched receiver interference comparison power'),f('observed','p','Actual receiver interference power on same qualified bandwidth/opportunity'),f('signal_type','t','Exact reconciled receiver interference measurement definition')]+control('Receiver interference independently accounts for desired UL impairment'),
    power=[f('tx_power','p','Actual UE transmit power on qualified UL opportunity'),f('tx_limit','p','Independently established applicable UE transmit limit for same opportunity')],
    sched=qualified('Actual valid applicable UL grant / access resource opportunity'))

add('redundancy-gap',1,lambda b,r:alternatives(b,r,one=True,extra=(a(r,'service','qualified'),)),rf=candidates('all serving and alternate eligible sources'),service=qualified('Actual primary eligible serving service viable'),topo=candidates('all serving and alternate eligible sources assessed'))
def backup(b,r):
    _require(all(a(r,'model','qualified')),'historical replay/counterfactual artifact not qualified')
    v=ledger(r,'topo')
    return joint(b,[x==1 for x in v],a(r,'service','qualified'),a(r,'model','bad'))
add('redundancy-gap',2,backup,model=qualified('Existing approved historical replay or independently calibrated counterfactual applicable to same scope')+bad('Existing replay outcome shows loss of backup service after removing sole contributor')+[f('artifact','t','Exact existing approved replay or calibrated counterfactual artifact/version')],service=qualified('Actual current sole serving service viable'),topo=candidates('all eligible serving and alternate paths'))
def redundancy_opportunity(b,r):
    _require(all(a(r,'measurement','qualified')),'alternate measurement opportunity or representativeness unverified')
    return joint(b,a(r,'cap','qualified'),[v==1 for v in ledger(r)])
add('redundancy-gap',3,redundancy_opportunity,cap=qualified('All assessed alternate carrier/path eligibility independently verified'),measurement=qualified('Actual valid alternate observation opportunity and representative cohort'),rf=candidates('all eligible serving and alternate paths'))

add('corridor-gap',1,continuity,service=bad('Actual poor eligible radio service on ordered route'),spatial=route(),survey=bad('Independent repeated authorized route survey service outcome'))
def corridor_comparison(b,r):
    _require(all(a(r,'measurement','qualified')),'route measurement semantics differ or missing')
    return continuity(b,r)
add('corridor-gap',2,corridor_comparison,measurement=qualified('Consistent qualified adjacent segment measurement semantics'),service=bad('Actual poor service on matched corridor and adjacent segments'),spatial=route(),survey=bad('Independent matched corridor and adjacent segment service outcome'))
def corridor_controls(b,r):
    require_matched(r);d=a(r,'spatial','distance')
    _require(all(0<y-x<=q(b,'max_sampling_gap_m') for x,y in zip(d,d[1:])),'unresolved location continuity or skipped samples')
    return joint(b,a(r,'measurement','qualified'),inverse(a(r,'mob','confounder')))
add('corridor-gap',3,corridor_controls,measurement=qualified('Actual complete observation opportunities with reconciled location/time and no skipped samples'),mob=control('Adverse observations confined to an isolated mobility transition'),spatial=route())

for c,fields in DEFS.items():FIELDS[c]={k:v[:2] for k,v in fields.items()}
for op,codes in GROUPS.items():
    for c in codes:FIELDS[c].update({op+'_context':('token','token'),op+'_lineage':('token','token'),op+'_complete':('flag','bool')})
TARGETS={('nr.rf.'+s,e):'anomaly' if e=='symptom' else s.replace('-','_')+'_'+k for s in SLUGS for e,k in [('symptom',''),('e1','observation'),('e2','corroboration'),('e3','discriminator')]}
REQUIRED={op:{'ctx',*codes} for op,codes in GROUPS.items()}
METRICS={op:'rf_anomaly_observed' if op=='anomaly' else 'rf_'+op for op in GROUPS}
def rows(b,op,phases):
    if op.startswith('uplink_coverage_'):_require(b.scope['direction']=='UL','requires affected UL scope with explicitly paired DL evidence')
    b.context(*phases,baseline_normal='baseline' in phases)
    codes=GROUPS[op];seen=set()
    _paired_context(b,*[(c,op+'_context') for c in codes],phases=phases)
    fields={c:list(G_FIELDS[op][c]) for c in codes}
    for c in codes:
        # Preserve cross-predicate ordered population identity where the same source
        # participates, without widening the route's source contract.
        if op!='anomaly':
            for other in GROUPS:
                if other!=op and other.rsplit('_',1)[0]==op.rsplit('_',1)[0] and c in GROUPS[other]:
                    fields[c].append(other+'_id')
    for phase in phases:
        out=[]
        for row in _joined_bins(b,phase,codes,op,fields,seen):
            for c,vals in row.items():
                _require(all(vals[k]==vals[op+'_id'] for k in fields[c] if k.endswith('_id')),'same-source cross-predicate cohort mismatch')
            r={c:{k.removeprefix(op+'_'):list(map(_q,v)) if isinstance(v,list) else v for k,v in vals.items() if k in G_FIELDS[op][c]} for c,vals in row.items()}
            _require(aligned(r)>=b.criteria['min_events'],'insufficient independently qualified matched observations')
            out.append(r)
        yield out
def calculate(b,op):
    phases=('current','baseline') if op=='anomaly' else ('current',)
    results=[RULES[op](b,*r) for r in zip(*rows(b,op,phases))]
    return sustain(b,[v[0] for v in results],[v[1] for v in results])
CALCULATORS={op:(lambda b,op=op:calculate(b,op)) for op in GROUPS}
assert set(CALCULATORS)==set(REQUIRED)==set(METRICS)
FAMILY=dict(definition_version='0.16.0',definition_schema='calculation-definition-v043',snapshot_schema='calculation-snapshot-v043',target_map=TARGETS,required_map=REQUIRED,metrics=METRICS,fields=FIELDS,calculators=CALCULATORS,calculator_prefix=CALC_PREFIX,direction=('DL','UL'))

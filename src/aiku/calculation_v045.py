"""Matched synthetic RF interference, receiver and timing evidence.

Independent measurements are compared in their documented units and resource
context. Spectral compatibility and association are not source attribution or
causal proof. No collection, RF simulation, or network execution.
"""
from fractions import Fraction
from . import calculation_v044 as prev
from .calculation import _require,_q
from .calculation_v038 import q,m,sustain
from .calculation_v029 import _paired_context
from .calculation_v031 import _joined_bins

FIELDS={c:dict(v) for c,v in prev.FIELDS.items()}
T={**prev.T,'khz':('kHz','bounded_numeric_vector'),'us':('us','bounded_numeric_vector'),
   'dir':('direction_code','direction_vector'),'integer_signed':('coefficient','rsrp')}
DEFS={};GROUPS={**prev.GROUPS};G_FIELDS={**prev.G_FIELDS};RULES={**prev.RULES}
NEW_SLUGS=tuple('cochannel-interference reference-pollution adjacent-interference ul-interference crosslink-interference synchronization-mismatch external-interference receiver-blocking intermodulation noise-floor-shift receiver-branch intermittent-interference'.split())
SLUGS=(*prev.SLUGS,*NEW_SLUGS);CALC_PREFIX=prev.CALC_PREFIX
f=prev.f;flag=prev.flag;qualified=prev.qualified;control=prev.control;point=prev.point;tokens=prev.tokens
a=prev.a;eq=prev.eq;share=prev.share;joint=prev.joint;inverse=prev.inverse;aligned=prev.aligned
verify=prev.verify;result=prev.result;avg=prev.avg;require_matched=prev.require_matched

def add(slug,index,fn,**sources):
    op=slug.replace('-','_')+'_'+('observation','corroboration','discriminator')[index-1]
    GROUPS[op]=tuple(sources);RULES[op]=fn;G_FIELDS[op]={}
    for c,fields in sources.items():
        G_FIELDS[op][c]=[]
        for name,kind,desc in [f('id','t','Exact independently reconciled ordered distinct observation population'),*fields]:
            k=op+'_'+name
            _require(k not in DEFS.setdefault(c,{}),'duplicate RF normalization field')
            DEFS[c][k]=(*T[kind],desc);G_FIELDS[op][c].append(k)

def pair(name,kind,desc):return [f(name+'_reference',kind,'Applicable independently qualified matched reference '+desc),f(name+'_observed',kind,'Actual independently observed '+desc)]
def diff(r,c,name):return [y-x for x,y in zip(a(r,c,name+'_reference'),a(r,c,name+'_observed'))]
def stable(b,r,c,name,criterion='survey_tolerance_db'):return [abs(v)<=q(b,criterion) for v in diff(r,c,name)]
def rises(b,r,c,name):return [v>=q(b,'interference_rise_db') for v in diff(r,c,name)]
def drops(b,r,c,name='quality'):return [v<=-q(b,'quality_delta_db') for v in diff(r,c,name)]
def energy(name,desc):return pair(name,'p',desc)
def receive():return energy('desired','wanted receive power at exact matched signal/resource')+pair('quality','db','wanted link quality in dB')+tokens('resource','signal_type')
def calibrated(name,desc):
    return energy(name,desc)+tokens('resource','bandwidth','calibration')+qualified('Same calibrated receiver bandwidth, gain and actual matched resource observation')
def signal_energy(b,r,name,extra=()):
    verify(r,'interf');eq(r,'interf','rf','resource')
    d=diff(r,'interf',name);k=diff(r,'rf','quality')
    return result(b,[x and y and z and all(w) for x,y,z,*w in zip(rises(b,r,'interf',name),stable(b,r,'rf','desired'),drops(b,r,'rf'),*extra)],
                  {'mean_energy_rise':avg(d,'dB'),'mean_wanted_quality_change':avg(k,'dB')})
def counts():
    return [f('victim_count','n','Distinct applicable observed victim receive resource opportunities'),
            f('source_count','n','Distinct actual observed contributing-source active resource opportunities on same reconciled grid'),
            f('overlap_count','n','Distinct joint victim/source actual time-frequency resource intersections'),
            f('grid_count','n','Distinct resolved resource opportunities in full common comparison grid')]+tokens('resource','victim','source','carrier')
def overlap_share(r,c):
    x=r[c];v,s,o,g=(x[k] for k in ('victim_count','source_count','overlap_count','grid_count'))
    _require(x['victim']!=x['source'],'victim and contributor identity not distinct')
    _require(all(0<i<=k and 0<=j<=k and max(0,i+j-k)<=h<=min(i,j) for i,j,h,k in zip(v,s,o,g)),'inconsistent resolved resource-intersection ledger')
    return [h/i for i,h in zip(v,o)]
def align_clock(b,r,c='sync'):
    verify(r,c)
    _require(all(x<=q(b,'max_clock_uncertainty_us') for x in a(r,c,'clock_uncertainty')),'clock uncertainty exceeds matched-resource tolerance')
def clock():return [f('clock_uncertainty','us','Conservative residual alignment uncertainty after approved clock correction')]+tokens('resource','clock')+qualified('Independent actual clock lineage/correction established for comparison')
def topo_overlap():return tokens('resource','victim','source','carrier')+qualified('Distinct actual plausible contributing source topology/frequency attribution verified')
def overlap_rule(b,r,extra=()):
    eq(r,'interf','sched',*(x[0] for x in counts()))
    align_clock(b,r);verify(r,'topo')
    eq(r,'interf','sync','resource');eq(r,'interf','topo','resource','victim','source','carrier')
    p=overlap_share(r,'interf')
    return result(b,[v>=q(b,'resource_overlap_floor') and all(w) for v,*w in zip(p,*extra)],{'mean_resolved_overlap_fraction':avg(p,'fraction')})

# Co-channel association: comparative calibrated energy/quality plus actual
# resource intersection, not configured neighbor list or nominal load.
add('cochannel-interference',1,lambda b,r:signal_energy(b,r,'cochannel'),interf=calibrated('cochannel','co-channel undesired receive energy in matched bandwidth'),rf=receive())
add('cochannel-interference',2,overlap_rule,interf=counts(),sched=counts(),sync=clock(),topo=topo_overlap())
add('cochannel-interference',3,lambda b,r:signal_energy(b,r,'cochannel',(stable(b,r,'interf','adjacent'),)),interf=calibrated('cochannel','co-channel undesired receive energy')+energy('adjacent','independent adjacent-channel energy control'),rf=receive())

# Reference pollution: actual powers of three distinct eligible reference sources;
# no assumption that strong neighbors necessarily interfere.
def reference_powers():
    return [f('primary_power','p','Observed primary reference power'),f('competitor_a_power','p','Observed eligible distinct reference A power'),f('competitor_b_power','p','Observed eligible distinct reference B power')]+tokens('primary','competitor_a','competitor_b','carrier','signal_type')
def ref_pollution(b,r):
    require_matched(r);verify(r,'topo');eq(r,'rf','topo','primary','competitor_a','competitor_b','carrier','signal_type')
    x=r['rf'];_require(len({x[k] for k in ('primary','competitor_a','competitor_b')})==3,'reference identities not distinct')
    spread=[max(v)-min(v) for v in zip(x['primary_power'],x['competitor_a_power'],x['competitor_b_power'])]
    return result(b,[v<=q(b,'reference_spread_db') for v in spread],{'mean_three_source_spread':avg(spread,'dB')})
add('reference-pollution',1,ref_pollution,rf=reference_powers(),spatial=point('Same qualified reference-signal spatial/time sample population'),topo=tokens('primary','competitor_a','competitor_b','carrier','signal_type')+qualified('Three independently resolved eligible reference identities and comparable signal types'))
def competition():return [f('clear_count','n','Actual resolved count of comparably strong eligible references in matched clearer context'),f('crowded_count','n','Actual resolved count of comparably strong eligible references in crowded context')]+tokens('resource')
def pollution_quality(b,r):
    eq(r,'interf','rf','clear_count','crowded_count','resource');verify(r,'interf')
    return joint(b,[v>=3 and u<=1 for u,v in zip(a(r,'rf','clear_count'),a(r,'rf','crowded_count'))],stable(b,r,'rf','desired'),drops(b,r,'rf'))
add('reference-pollution',2,pollution_quality,interf=competition()+qualified('Independent same-context competing reference counts'),rf=receive()+[x for x in competition() if x[0]!='resource'])
def pollution_overlap(b,r):
    align_clock(b,r);verify(r,'topo');eq(r,'sched','sync','resource');eq(r,'sched','topo','resource','victim','source','carrier')
    p=overlap_share(r,'sched')
    return result(b,[x>=q(b,'resource_overlap_floor') or y for x,y in zip(p,a(r,'topo','ambiguity'))],{'mean_resolved_overlap_fraction':avg(p,'fraction')})
add('reference-pollution',3,pollution_overlap,sched=counts(),sync=clock(),topo=topo_overlap()+[flag('ambiguity','Independently established actual reference-resource identity/dominance ambiguity')])

def band_fields():
    return [f(k,'khz',desc) for k,desc in [('victim_low','Actual wanted band lower edge'),('victim_high','Actual wanted band upper edge'),('source_low','Actual observed unwanted-source band lower edge'),('source_high','Actual observed unwanted-source band upper edge')]]+tokens('resource','receiver')
def band_gap(r,c):
    x=r[c];lo,hi,sl,sh=(x[k] for k in ('victim_low','victim_high','source_low','source_high'))
    _require(all(0<l<h and 0<s<t for l,h,s,t in zip(lo,hi,sl,sh)),'invalid actual frequency interval')
    # Signed separation: nonnegative means disjoint/touching; negative means overlap.
    return [max(s-h,l-t) for l,h,s,t in zip(lo,hi,sl,sh)]

add('adjacent-interference',1,lambda b,r:signal_energy(b,r,'adjacent'),interf=calibrated('adjacent','adjacent-channel energy'),rf=receive())
def adjacent_activity(b,r):
    eq(r,'rf','sched','resource');verify(r,'sched')
    return signal_energy(b,r,'adjacent',([abs(x)<=q(b,'service_stability_fraction') for x in diff(r,'sched','cochannel_load')],))
add('adjacent-interference',2,adjacent_activity,interf=calibrated('adjacent','adjacent-channel energy'),rf=receive(),sched=pair('cochannel_load','fraction','actual matched co-channel resource occupancy fraction')+tokens('resource')+qualified('Comparable matched co-channel load conditions resolved'))
def adjacent_band(b,r):
    eq(r,'interf','topo',*(x[0] for x in band_fields()));eq(r,'interf','rf','resource','receiver');verify(r,'interf');verify(r,'rf');verify(r,'topo')
    gap=band_gap(r,'interf')
    return result(b,[0<=x<=q(b,'adjacent_gap_khz') and y for x,y in zip(gap,a(r,'rf','coupling'))],{'mean_signed_band_gap':avg(gap,'kHz')})
add('adjacent-interference',3,adjacent_band,interf=band_fields()+qualified('Calibrated observed unwanted band identity and edges'),rf=tokens('resource','receiver')+qualified('Actual receiver context verified')+[flag('coupling','Independently observed wanted-channel impairment compatible with adjacent coupling, distinct from overlap')],topo=band_fields()+qualified('Independent actual relevant wanted and neighboring channel boundaries'))

# Uplink: calibrated receive energy, not downlink RSRP or UE power alone.
def energy_rise(b,r,name):
    verify(r,'interf');v=diff(r,'interf',name)
    return result(b,[x>=q(b,'interference_rise_db') for x in v],{'mean_energy_rise':avg(v,'dB')})
add('ul-interference',1,lambda b,r:energy_rise(b,r,'ul_energy'),interf=calibrated('ul_energy','actual gNB UL undesired energy/noise'))
def ue_power():
    return energy('tx','actual UE transmit power')+pair('phr','db','actual applicable UE power headroom')+tokens('resource','ue_context')
def ul_quality(b,r):
    eq(r,'rf','power','resource');eq(r,'rf','sched','resource')
    verify(r,'sched')
    _require(all(x>0 for x in a(r,'sched','allocation_reference')+a(r,'sched','allocation_observed')),'no resolved actual UL allocation opportunity')
    return joint(b,stable(b,r,'rf','desired'),drops(b,r,'rf'),stable(b,r,'power','tx'),stable(b,r,'power','phr'),[x==0 for x in diff(r,'sched','allocation')])
add('ul-interference',2,ul_quality,power=ue_power(),rf=receive(),sched=pair('allocation','n','actual matched eligible UL allocation resource count')+tokens('resource')+qualified('Same UL allocation, receive resources and active offered context'))
def ul_discriminator(b,r):
    verify(r,'interf');verify(r,'sched');eq(r,'interf','power','resource');eq(r,'interf','sched','resource')
    tx=a(r,'power','tx_observed');lim=a(r,'power','tx_limit');phr=a(r,'power','phr_observed')
    _require(all(x<=y for x,y in zip(tx,lim)),'actual UE transmit power exceeds independently qualified limit')
    margins=[y-x for x,y in zip(tx,lim)];p=overlap_share(r,'sched')
    return result(b,[e and s and h>=q(b,'ul_power_margin_db') and k>=q(b,'ul_power_margin_db') and o>=q(b,'resource_overlap_floor') for e,s,h,k,o in zip(rises(b,r,'interf','ul_energy'),stable(b,r,'interf','desired'),margins,phr,p)],{'mean_tx_margin':avg(margins,'dB'),'mean_overlap_fraction':avg(p,'fraction')})
add('ul-interference',3,ul_discriminator,interf=calibrated('ul_energy','actual gNB UL undesired energy/noise')+energy('desired','independent matched desired UL receive power'),power=ue_power()+[f('tx_limit','p','Actual applicable UE transmit limit')],sched=counts()+qualified('Actual valid UL resource opportunity with resolved overlap'))

# Direction code: 0 neither, 1 actual DL, 2 actual UL. Opportunity counts
# always refer to actual resource observations, never configured symbols alone.
def directions(prefix='actual'):
    return [f(prefix+'_victim','dir','Verified '+prefix+' victim direction code (0 neither, 1 DL, 2 UL)'),f(prefix+'_source','dir','Verified '+prefix+' source direction code (0 neither, 1 DL, 2 UL)')]
def opposing(r,c,prefix='actual'):return [x==2 and y==1 for x,y in zip(a(r,c,prefix+'_victim'),a(r,c,prefix+'_source'))]
def crosslink(b,r):
    eq(r,'interf','sched','actual_victim','actual_source')
    return overlap_rule(b,r,(opposing(r,'sched'),))
add('crosslink-interference',1,crosslink,interf=counts()+directions(),sched=counts()+directions(),sync=clock(),topo=topo_overlap())
def overlap_control():
    return [f('nonoverlap_count','n','Actual distinct matched victim UL observations without contributing DL overlap')]+tokens('resource')
def crosslink_energy(b,r):
    verify(r,'interf');eq(r,'interf','sched','resource')
    p=overlap_share(r,'sched');none=a(r,'sched','nonoverlap_count')
    _require(all(0<n==v-o for n,v,o in zip(none,a(r,'sched','victim_count'),a(r,'sched','overlap_count'))),'missing or inconsistent actual matched non-overlap control opportunity')
    return result(b,[x>=q(b,'resource_overlap_floor') and y and d>=q(b,'interference_rise_db') for x,y,d in zip(p,opposing(r,'sched'),diff(r,'interf','overlap_energy'))],{'mean_overlap_control_rise':avg(diff(r,'interf','overlap_energy'),'dB')})
add('crosslink-interference',2,crosslink_energy,interf=calibrated('overlap_energy','receiver energy on matched non-overlap reference versus actual overlap opportunity'),sched=counts()+directions()+[overlap_control()[0]])
def clock_direction(b,r):
    align_clock(b,r);verify(r,'measurement');eq(r,'measurement','sync','resource','clock','clock_uncertainty')
    eq(r,'conf','measurement','resource','actual_victim','actual_source')
    return joint(b,opposing(r,'measurement'),a(r,'conf','qualified'))
add('crosslink-interference',3,clock_direction,conf=directions()+tokens('resource')+qualified('Actual direction comparison consistent with applicable verified configuration context'),measurement=clock()+directions(),sync=clock())

def phase():
    return [f('phase_offset','us','Actual absolute relative timing/phase discrepancy against documented intended clock relationship'),f('phase_uncertainty','us','Conservative combined phase comparison uncertainty')]+tokens('clock','resource')+qualified('Independent actual phase/time reference and uncertainty established')
def phase_bad(b,r,c):return [x-u>=q(b,'phase_delta_us') for x,u in zip(a(r,c,'phase_offset'),a(r,c,'phase_uncertainty'))]
def phase_observation(b,r):
    verify(r,'sync');verify(r,'measurement');eq(r,'sync','measurement',*(x[0] for x in phase() if x[0]!='qualified'))
    d=a(r,'sync','phase_offset')
    return result(b,phase_bad(b,r,'sync'),{'mean_absolute_phase_discrepancy':avg(d,'us')})
add('synchronization-mismatch',1,phase_observation,measurement=phase(),sync=phase())
def phase_overlap(b,r):
    verify(r,'sync');verify(r,'interf');eq(r,'sync','sched','resource');eq(r,'interf','sched','resource')
    p=overlap_share(r,'sched')
    return joint(b,phase_bad(b,r,'sync'),opposing(r,'sched'),[x>=q(b,'resource_overlap_floor') for x in p],rises(b,r,'interf','overlap_energy'))
add('synchronization-mismatch',2,phase_overlap,interf=calibrated('overlap_energy','receiver energy in actual unwanted-overlap versus matched nonoverlap context'),sched=counts()+directions(),sync=phase())
def phase_controls(b,r):
    verify(r,'conf');verify(r,'measurement');verify(r,'sync')
    eq(r,'conf','measurement','resource','intended_victim','intended_source','actual_victim','actual_source')
    eq(r,'measurement','sync',*(x[0] for x in phase() if x[0]!='qualified'))
    same=[x==y and x in (1,2) for x,y in zip(a(r,'conf','intended_victim'),a(r,'conf','intended_source'))]
    return joint(b,phase_bad(b,r,'sync'),same,opposing(r,'measurement'))
add('synchronization-mismatch',3,phase_controls,conf=directions('intended')+directions()+tokens('resource')+qualified('Applicable intended direction pattern and actual observed configuration verified'),measurement=phase()+directions('intended')+directions(),sync=phase())

# Unexplained energy is an unresolved association within an explicit accounted
# candidate set; it never asserts the identity or physical origin of an emitter.
add('external-interference',1,lambda b,r:signal_energy(b,r,'unexplained'),interf=calibrated('unexplained','observed residual undesired energy in affected wanted resource after documented preliminary comparison'),rf=receive())
def known_activity():
    return [f('candidate_count','n','Distinct independently inventoried plausible authorized candidates'),f('assessed_count','n','Distinct candidates with resolved actual activity assessment'),
            f('energy_events','n','Distinct observed unwanted-energy opportunities'),f('explained_events','n','Observed unwanted-energy opportunities reconciled with known activity')]+tokens('resource')+qualified('Complete applicable known activity assessment within declared evidence scope')
def unexplained(b,r):
    for c in ('interf','sched','topo'):verify(r,c)
    for c in ('sched','topo'):eq(r,'interf',c,*(x[0] for x in known_activity() if x[0]!='qualified'))
    x=r['interf'];_require(all(i==j and k<=n for i,j,n,k in zip(x['candidate_count'],x['assessed_count'],x['energy_events'],x['explained_events'])),'incomplete known-source candidate or observed-energy accounting')
    p=[(n-k)/n if n else Fraction(0) for n,k in zip(x['energy_events'],x['explained_events'])]
    return result(b,[n>0 and v>=q(b,'adverse_floor') for n,v in zip(x['energy_events'],p)],{'mean_unexplained_observed_event_fraction':avg(p,'fraction')})
add('external-interference',2,unexplained,interf=known_activity(),sched=known_activity(),topo=known_activity())
def corroborated_feature(b,r,other='measurement'):
    verify(r,'interf');verify(r,other);eq(r,'interf',other,'resource')
    _require(r['interf']['observation_site']!=r[other]['observation_site'] or r['interf']['observation_interval']!=r[other]['observation_interval'],'no distinct independent point or interval')
    gap=[abs(x-y) for x,y in zip(a(r,'interf','feature_khz'),a(r,other,'feature_khz'))]
    return joint(b,[v<=q(b,'spectral_tolerance_khz') for v in gap],rises(b,r,'interf','feature_energy'),rises(b,r,other,'feature_energy'))
def feature():
    return [f('feature_khz','khz','Actual calibrated observed unwanted spectral feature frequency')]+calibrated('feature_energy','actual spectral feature energy in matched bandwidth')+tokens('observation_site','observation_interval')
add('external-interference',3,corroborated_feature,interf=feature(),measurement=feature())

def offchannel(b,r):
    require_matched(r);return energy_rise(b,r,'offchannel')
add('receiver-blocking',1,offchannel,interf=calibrated('offchannel','actual off-channel energy at affected receiver'),spatial=point('Actual qualified receiver-location and matched time comparison'))
add('receiver-blocking',2,lambda b,r:signal_energy(b,r,'offchannel',(stable(b,r,'interf','inband'),)),interf=calibrated('offchannel','actual off-channel energy')+energy('inband','actual in-band interference control'),rf=receive())
def blocking_context(b,r):
    verify(r,'asset');verify(r,'interf');eq(r,'asset','interf',*(x[0] for x in band_fields()))
    gap=band_gap(r,'interf')
    return joint(b,[v>=q(b,'offchannel_gap_khz') for v in gap],a(r,'asset','response'),a(r,'interf','response'))
add('receiver-blocking',3,blocking_context,asset=band_fields()+qualified('Receiver-specific applicable calibrated observation or approved test context, not nominal specification')+[flag('response','Actual independent receiver desensitization compatible with observed off-channel context')],interf=band_fields()+qualified('Calibrated actual off-channel source interval and receiver context')+[flag('response','Actual independent wanted recovery impairment with off-channel feature')])

# Explicit low-order mixing compatibility. No attribution from product arithmetic.
def mixing_fields():
    return [f('f_a','khz','Independently observed actual contributing signal A frequency'),f('f_b','khz','Independently observed actual contributing signal B frequency'),
            f('coef_a','integer_signed','Qualified integer mixing coefficient for signal A'),f('coef_b','integer_signed','Qualified integer mixing coefficient for signal B'),
            f('feature_khz','khz','Actual observed unwanted spectral feature frequency'),f('victim_low','khz','Actual receive-band lower edge'),f('victim_high','khz','Actual receive-band upper edge')]+tokens('resource','calibration','source_a','source_b')+qualified('Applicable independently qualified candidate mixing context and measured spectral feature')
def mixing(b,r):
    verify(r,'interf');x=r['interf']
    _require(x['source_a']!=x['source_b'],'mixing contributor identities not distinct')
    vals=list(zip(*(x[k] for k in ('f_a','f_b','coef_a','coef_b','feature_khz','victim_low','victim_high'))))
    _require(all(u>0 and v>0 and u!=v and 0<l<h and w>0 and c.denominator==d.denominator==1 and c!=0 and d!=0 and abs(c)+abs(d) in (2,3) for u,v,c,d,w,l,h in vals),'invalid or unsupported two-source second/third-order mixing context')
    residual=[abs(abs(c*u+d*v)-w) for u,v,c,d,w,l,h in vals]
    return result(b,[l<=w<=h and z<=q(b,'spectral_tolerance_khz') for (_,_,_,_,w,l,h),z in zip(vals,residual)],{'mean_product_frequency_residual':avg(residual,'kHz')})
add('intermodulation',1,mixing,interf=mixing_fields())
def activity():
    return [flag('source_a_active','Actual independently observed contributing signal A active'),flag('source_b_active','Actual independently observed contributing signal B active')]+tokens('source_a','source_b','resource')
def conditional(b,events,values):
    on=[v for e,v in zip(events,values) if e];off=[v for e,v in zip(events,values) if not e]
    _require(min(len(on),len(off))>=b.criteria['min_events'],'insufficient distinct event and non-event observations')
    p,s=share(on),share(off)
    return p,s
def mixing_activity(b,r):
    verify(r,'interf');verify(r,'sched');eq(r,'interf','sched',*(x[0] for x in activity()))
    _require(r['interf']['source_a']!=r['interf']['source_b'],'mixing source identities not distinct')
    on=[x and y for x,y in zip(a(r,'sched','source_a_active'),a(r,'sched','source_b_active'))]
    p,s=conditional(b,on,rises(b,r,'interf','feature_energy'))
    return p>=q(b,'adverse_floor') and p-s>=q(b,'deficit_increase'),{'feature_event_share':m(p),'feature_non_event_share':m(s)}
add('intermodulation',2,mixing_activity,interf=calibrated('feature_energy','unwanted spectral feature energy')+[x for x in activity() if x[0]!='resource'],sched=activity()+qualified('Actual independently resolved contributing signal activity and comparison opportunities'))
def mixing_passive(b,r):
    verify(r,'asset');verify(r,'interf');eq(r,'asset','interf','resource','source_a','source_b')
    _require(r['asset']['artifact']!=r['interf']['artifact'],'independent existing passive/inspection artifact required')
    gap=[abs(x-y) for x,y in zip(a(r,'asset','feature_khz'),a(r,'interf','feature_khz'))]
    events=rises(b,r,'interf','feature_energy')
    if not any(events):return False,{'corroborated_feature_share':m(0)}
    _require(sum(events)>=b.criteria['min_events'],'insufficient actual elevated feature observations for independent corroboration')
    resolved=[g<=q(b,'spectral_tolerance_khz') and c for g,c,e in zip(gap,a(r,'asset','corroborated'),events) if e]
    p=share(resolved)
    return p>=q(b,'adverse_floor'),{'corroborated_feature_share':m(p),'elevated_feature_observations':m(sum(events),'count')}
add('intermodulation',3,mixing_passive,asset=[f('feature_khz','khz','Independently observed feature from existing approved inspection/passive measurement')]+tokens('resource','source_a','source_b','artifact')+qualified('Independent existing approved passive or inspection artifact')+[flag('corroborated','Independent actual passive observation or inspection supports mixing candidate')],interf=[f('feature_khz','khz','Calibrated observed spectral feature')]+calibrated('feature_energy','calibrated measured spectral feature energy')+tokens('source_a','source_b','artifact'))

add('noise-floor-shift',1,lambda b,r:energy_rise(b,r,'noise'),interf=calibrated('noise','actual receiver noise baseline on appropriate quiet matched resources'))
add('noise-floor-shift',2,lambda b,r:signal_energy(b,r,'noise'),interf=calibrated('noise','actual receiver noise baseline'),rf=receive())
def noise_controls(b,r):
    eq(r,'interf','measurement','resource','bandwidth','calibration','gain_reference','gain_observed','activity_reference','activity_observed')
    verify(r,'interf');verify(r,'measurement')
    return joint(b,stable(b,r,'interf','gain'),[abs(x)<=q(b,'service_stability_fraction') for x in diff(r,'interf','activity')],inverse(a(r,'measurement','confounder')))
noise_context=pair('gain','db','actual matched receiver gain in dB')+pair('activity','fraction','actual independently assessed known activity fraction')+tokens('resource','bandwidth','calibration')+qualified('Same independently qualified calibrated receiver and quiet resource comparison')
add('noise-floor-shift',3,noise_controls,interf=noise_context,measurement=noise_context+control('Known changed calibration/report semantics explains noise baseline shift'))

def rx_branch():
    return energy('branch_a','calibrated affected receive branch A power')+energy('branch_b','calibrated comparable receive branch B control power')+[f('expected_delta','db','Approved signed A minus B receive branch weighting difference')]+tokens('branch_a','branch_b','resource','calibration')
def branch_drop(b,r):
    x=r['rf'];_require(x['branch_a']!=x['branch_b'],'same receive branch identity')
    d=[u-v-e for u,v,e in zip(x['branch_a_observed'],x['branch_b_observed'],x['expected_delta'])]
    base=[u-v-e for u,v,e in zip(x['branch_a_reference'],x['branch_b_reference'],x['expected_delta'])]
    return [u<=-q(b,'loss_delta_db') and abs(v)<=q(b,'survey_tolerance_db') for u,v in zip(d,base)],d
def receiver_branch(b,r):
    eq(r,'asset','rf',*(x[0] for x in rx_branch()));verify(r,'asset')
    mask,d=branch_drop(b,r)
    return result(b,mask,{'mean_signed_receive_branch_residual':avg(d,'dB')})
add('receiver-branch',1,receiver_branch,asset=rx_branch()+qualified('Independent actual calibrated receive path observation'),rf=rx_branch())
def branch_quality(b,r):
    eq(r,'asset','rf',*(x[0] for x in rx_branch()));verify(r,'asset')
    mask,_=branch_drop(b,r)
    return joint(b,mask,stable(b,r,'rf','branch_b'),drops(b,r,'rf','branch_a_quality'),stable(b,r,'rf','branch_b_quality'))
add('receiver-branch',2,branch_quality,asset=rx_branch()+qualified('Independent actual affected receive branch identity and matched UE/interval observations'),rf=rx_branch()+pair('branch_a_quality','db','actual affected receive branch A quality')+pair('branch_b_quality','db','actual matched control branch B quality'))
def branch_context(b,r):
    for c in ('asset','beam','interf','measurement'):verify(r,c)
    for c in ('beam','measurement'):eq(r,'asset',c,'branch_a','branch_b','expected_delta','resource','calibration')
    eq(r,'asset','interf','resource');_require(r['asset']['branch_a']!=r['asset']['branch_b'],'same receive branch')
    return joint(b,stable(b,r,'interf','undesired'))
branch_mapping=[f('expected_delta','db','Approved applicable signed receive branch weighting difference')]+tokens('branch_a','branch_b','resource','calibration')+qualified('Independent actual branch/beam/calibration and weighting semantics verified')
add('receiver-branch',3,branch_context,asset=branch_mapping,beam=branch_mapping,interf=calibrated('undesired','actual matched known interference control'),measurement=branch_mapping)

# Bursts are evaluated on ordered time samples. Require multiple disjoint
# rising-energy runs with real non-event controls; no interpolation.
def burst_trace():
    return [f('sample_time','seconds','Ordered distinct actual observation offset within exact bin')]+calibrated('burst_energy','actual time-resolved undesired energy on same receiver resource')
def episodes(b,r,c='interf'):
    verify(r,c);t=a(r,c,'sample_time')
    _require(all(0<=x<b.criteria['bin_seconds'] for x in t) and all(0<v-u<=q(b,'max_episode_gap_s') for u,v in zip(t,t[1:])),'duplicate, unordered or skipped time-resolved observations')
    high=rises(b,r,c,'burst_energy')
    # Count bounded elevated runs (observed lower energy before and after).
    starts=sum(not high[i-1] and high[i] for i in range(1,len(high)))
    ends=sum(high[i-1] and not high[i] for i in range(1,len(high)))
    bounded=starts-int(bool(high[-1])) if starts else 0
    # A run starting at boundary does not qualify as a bounded episode.
    _require(bounded>=0 and ends>=bounded,'inconsistent bounded transient accounting')
    return high,bounded
def burst_observation(b,r):
    high,n=episodes(b,r)
    return n>=b.criteria['min_episodes'] and sum(high)>=b.criteria['min_events'] and sum(not v for v in high)>=b.criteria['min_events'],{'bounded_episode_count':m(n,'count'),'elevated_sample_share':m(share(high))}
add('intermittent-interference',1,burst_observation,interf=burst_trace())
def burst_quality(b,r):
    high,n=episodes(b,r);eq(r,'interf','rf','resource','sample_time')
    v=[x and y for x,y in zip(drops(b,r,'rf'),stable(b,r,'rf','desired'))]
    if n==0:return False,{'bounded_episode_count':m(0,'count')}
    p,s=conditional(b,high,v)
    return n>=b.criteria['min_episodes'] and p>=q(b,'adverse_floor') and p-s>=q(b,'deficit_increase'),{'bounded_episode_count':m(n,'count'),'event_quality_drop_share':m(p),'non_event_quality_drop_share':m(s)}
add('intermittent-interference',2,burst_quality,interf=burst_trace(),rf=receive()+[f('sample_time','seconds','Actual aligned wanted receive quality observation offset within bin')])
def burst_independent(b,r):
    align_clock(b,r);eq(r,'interf','measurement','resource');eq(r,'measurement','sync','resource')
    verify(r,'measurement')
    t,u=a(r,'interf','sample_time'),a(r,'measurement','sample_time')
    _require(all(abs(x-y)*1000000<=q(b,'max_clock_uncertainty_us') for x,y in zip(t,u)),'independent actual episode time alignment conflicts')
    _require(r['interf']['calibration']!=r['measurement']['calibration'],'independent calibrated observation required')
    x,n=episodes(b,r);y,k=episodes(b,r,'measurement')
    if n==0 or k==0:return False,{'independent_bounded_episode_count':m(k,'count')}
    p,s=conditional(b,x,y)
    return n>=b.criteria['min_episodes'] and k>=b.criteria['min_episodes'] and p>=q(b,'adverse_floor') and s<=q(b,'confounder_max'),{'independent_bounded_episode_count':m(k,'count'),'independent_event_agreement':m(p),'non_event_elevated_share':m(s)}
add('intermittent-interference',3,burst_independent,interf=burst_trace(),measurement=burst_trace(),sync=clock())

for c,fields in DEFS.items():FIELDS.setdefault(c,{}).update({k:v[:2] for k,v in fields.items()})
for op,codes in GROUPS.items():
    if op in prev.GROUPS:continue
    for c in codes:FIELDS[c].update({op+'_context':('token','token'),op+'_lineage':('token','token'),op+'_complete':('flag','bool')})
TARGETS={**prev.TARGETS,**{('nr.rf.'+s,e):'anomaly' if e=='symptom' else s.replace('-','_')+'_'+k for s in NEW_SLUGS for e,k in [('symptom',''),('e1','observation'),('e2','corroboration'),('e3','discriminator')]}}
REQUIRED={op:{'ctx',*codes} for op,codes in GROUPS.items()}
METRICS={op:'rf_anomaly_observed' if op=='anomaly' else 'rf_'+op for op in GROUPS}
def rows(b,op):
    if op.startswith(('ul_interference_','crosslink_interference_','synchronization_mismatch_')):
        _require(b.scope['direction']=='UL','requires matched affected UL receiver scope')
    b.context('current');codes=GROUPS[op];seen=set()
    _paired_context(b,*[(c,op+'_context') for c in codes],phases=('current',))
    fields={c:list(G_FIELDS[op][c]) for c in codes};checks={c:[] for c in codes}
    for c in codes:
        for other in GROUPS:
            if other!=op and other.rsplit('_',1)[0]==op.rsplit('_',1)[0] and c in GROUPS[other]:
                # Same-source fields with identical semantics must reconcile.
                for k in G_FIELDS[op][c]:
                    key=k.removeprefix(op+'_')
                    if key=='qualified' or key=='confounder':continue
                    v=other+'_'+key
                    if v in G_FIELDS[other][c]:
                        # Independent observation artifact has its own identity,
                        # and reference/observed pairs for different predicates
                        # may represent distinct prequalified opportunities.
                        if key not in ('artifact','observation_site','observation_interval') and not (key=='calibration' and op.startswith('intermodulation_')):
                            fields[c].append(v);checks[c].append((k,v))
    for row in _joined_bins(b,'current',codes,op,fields,seen):
        for c,vals in row.items():
            _require(all(vals[x]==vals[y] for x,y in checks[c]),'same-source cross-predicate observation or identity mismatch')
        r={c:{k.removeprefix(op+'_'):list(map(_q,v)) if isinstance(v,list) else v for k,v in vals.items() if k in G_FIELDS[op][c]} for c,vals in row.items()}
        _require(aligned(r)>=b.criteria['min_events'],'insufficient distinct resolved matched observations')
        yield r
def calculate(b,op):
    out=[RULES[op](b,r) for r in rows(b,op)]
    return sustain(b,[v[0] for v in out],[v[1] for v in out])
CALCULATORS={**prev.CALCULATORS,**{op:(lambda b,op=op:calculate(b,op)) for op in GROUPS if op not in prev.GROUPS}}
assert set(CALCULATORS)==set(REQUIRED)==set(METRICS)
FAMILY=dict(prev.FAMILY,definition_version='0.18.0',definition_schema='calculation-definition-v045',snapshot_schema='calculation-snapshot-v045',target_map=TARGETS,required_map=REQUIRED,metrics=METRICS,fields=FIELDS,calculators=CALCULATORS)

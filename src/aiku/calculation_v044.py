"""RF footprint, geometry, identity, and overlap comparisons.

Only independently resolved, matched synthetic observations and existing approved
artifacts are compared. No RF model execution, topology mutation or change action.
"""
from fractions import Fraction
from . import calculation_v043 as prev
from .calculation import _require, _q
from .calculation_v038 import q,m,sustain
from .calculation_v029 import _paired_context
from .calculation_v031 import _joined_bins

FIELDS={c:dict(v) for c,v in prev.FIELDS.items()}
T={**prev.T,'angle':('degree','bounded_numeric_vector'),'signed_angle':('degree','rsrp'),
   'seconds':('s','bounded_numeric_vector'),'fraction':('fraction','fraction_samples'),
   'rate':('Mbit/s','bounded_numeric_vector')}
DEFS={};GROUPS={**prev.GROUPS};G_FIELDS={**prev.G_FIELDS};RULES={**prev.RULES}
NEW_SLUGS=tuple('overshoot undershoot azimuth-mismatch downtilt-mismatch height-mismatch sector-identity-mismatch tx-path-loss branch-imbalance reference-power-shift unavailable-layer dominance-tie excess-overlap insufficient-overlap better-neighbor'.split())
SLUGS=(*prev.SLUGS,*NEW_SLUGS)
CALC_PREFIX=prev.CALC_PREFIX
f=prev.f;flag=prev.flag;bad=prev.bad;control=prev.control;point=prev.point
qualified=prev.qualified;powerpair=prev.powerpair;viablepair=prev.viablepair;candidates=prev.candidates
a=prev.a;eq=prev.eq;share=prev.share;joint=prev.joint;inverse=prev.inverse
ledger=prev.ledger;aligned=prev.aligned;require_matched=prev.require_matched;exclude=prev.exclude

def add(slug,index,fn,**sources):
    op=slug.replace('-','_')+'_'+('observation','corroboration','discriminator')[index-1]
    GROUPS[op]=tuple(sources);RULES[op]=fn;G_FIELDS[op]={}
    for c,fields in sources.items():
        G_FIELDS[op][c]=[]
        for name,kind,desc in [f('id','t','Exact independently reconciled ordered distinct observation population'),*fields]:
            field=op+'_'+name
            _require(field not in DEFS.setdefault(c,{}),'duplicate RF normalization field')
            DEFS[c][field]=(*T[kind],desc);G_FIELDS[op][c].append(field)

def tokens(*names):return [f(name,'t','Independently resolved versioned '+name.replace('_',' ')+' identity') for name in names]
def absolute(r,c,actual,reference):return [x-y for x,y in zip(a(r,c,actual),a(r,c,reference))]
def result(b,mask,details=None):
    p=share(mask);return p>=q(b,'adverse_floor'),{'qualifying_observation_share':m(p),**(details or {})}
def avg(xs,unit):return m(sum(xs)/len(xs),unit)
def verify(r,c,key='qualified'):_require(all(a(r,c,key)),'missing or unqualified actual comparison: '+c+'/'+key)
def bearings(x):_require(all(0<=v<360 for v in x),'bearing outside [0,360)')
def circular(x,y):
    bearings(x);bearings(y)
    return [(u-v+180)%360-180 for u,v in zip(x,y)]
def bounded_tilt(x):_require(all(-90<=v<=90 for v in x),'tilt outside signed angle bounds')
def signed_match(b,actual,expected,tolerance,threshold):
    return result(b,[abs(y)>=threshold and x*y>0 and abs(x-y)<=tolerance for x,y in zip(actual,expected)],
                  {'mean_observed_shift':avg(actual,'degree'),'mean_expected_shift':avg(expected,'degree')})
def extent():return [f('expected_extent','d','Approved direction-specific expected usable footprint extent in metres'),f('observed_extent','d','Measured resolved usable footprint extent in same direction and eligibility context')]
def powerchanges():
    return powerpair('same affected source, matched path and comparison period')+[f('control_reference','p','Qualified unaffected control reference power'),f('control_observed','p','Actual matched unaffected control reference power')]
def stable_control(r,c,b):return [abs(x-y)<=q(b,'survey_tolerance_db') for x,y in zip(a(r,c,'control_observed'),a(r,c,'control_reference'))]
def spatial_extent(b,r,sign):
    require_matched(r);eq(r,'conf','spatial','expected_extent');eq(r,'rf','spatial','observed_extent')
    shift=absolute(r,'spatial','observed_extent','expected_extent')
    mask=[sign*x>=q(b,'footprint_delta_m') for x in shift]
    if 'qualified' in r['rf']:mask=[x and y for x,y in zip(mask,a(r,'rf','qualified'))]
    if 'topo' in r:verify(r,'topo')
    return result(b,mask,{'mean_signed_extent_delta':avg(shift,'m')})

add('overshoot',1,lambda b,r:spatial_extent(b,r,1),conf=[extent()[0]],rf=[extent()[1]]+qualified('Target sector actually serves or has independently confirmed usable strong signal at measured extent'),spatial=extent()+point('Matched approved directional sector footprint and measured positions'),topo=qualified('Target cell/full carrier and sector attribution verified independently'))
def overshoot_overlap(b,r):
    require_matched(r);verify(r,'topo');eq(r,'rf','topo','cell','local_cell','carrier','signal_type')
    _require(r['rf']['cell']!=r['rf']['local_cell'],'target and local identity not distinct')
    v=ledger(r);eq(r,'rf','topo','eligible','assessed','viable')
    margin=absolute(r,'rf','target_power','local_power')
    outside=[x-y>=q(b,'footprint_delta_m') for x,y in zip(a(r,'spatial','observed_extent'),a(r,'spatial','expected_extent'))]
    return result(b,[o and count>=2 and d>=-q(b,'dominance_margin_db') for o,count,d in zip(outside,v,margin)],
                  {'mean_target_local_margin':avg(margin,'dB')})
add('overshoot',2,overshoot_overlap,rf=candidates('target and independently identified eligible local cells in far region')+tokens('cell','local_cell','carrier','signal_type')+[f('target_power','p','Actual target source desired signal on same measurement definition'),f('local_power','p','Actual eligible local source signal on same definition')],spatial=extent()+point('Matched far-field observation points'),topo=candidates('actual target/local path assessment')+tokens('cell','local_cell','carrier','signal_type')+qualified('Identities and local target overlap verified'))
def overshoot_controls(b,r):
    require_matched(r)
    for c in ('asset','conf','topo'):verify(r,c)
    eq(r,'asset','topo','panel','cell','carrier')
    return joint(b,inverse(a(r,'conf','confounder')),inverse(a(r,'spatial','confounder')),inverse(a(r,'asset','confounder')))
add('overshoot',3,overshoot_controls,asset=tokens('panel','cell','carrier')+qualified('As-built physical orientation/geometry independently verified')+control('Physical geometry contradicts source attribution'),conf=qualified('Approved footprint intent applicable')+control('Far serving region is intentionally covered'),spatial=point('Far observation positions and geometry matched')+control('Propagation context contradicts attribution'),topo=tokens('panel','cell','carrier')+qualified('Authoritative resolved cell and panel association'))

add('undershoot',1,lambda b,r:spatial_extent(b,r,-1),conf=[extent()[0]],rf=[extent()[1]]+qualified('Resolved actual usable target sector footprint measurement, not absence of observations'),spatial=extent()+point('Same intended spatial extent and target direction compared'))
def undershoot_service(b,r):
    require_matched(r);v=ledger(r,'topo')
    _require(all(x>0 for x in a(r,'topo','eligible')),'no independently eligible candidate population')
    return joint(b,a(r,'service','bad'),[x==0 for x in v],a(r,'spatial','intended'))
add('undershoot',2,undershoot_service,service=bad('Independent actual poor eligible service at intended target location'),spatial=point('Matched intended target observation locations')+[flag('intended','Location lies within approved expected footprint')],topo=candidates('all eligible alternate paths in intended region'))
def undershoot_controls(b,r):
    require_matched(r);verify(r,'measurement')
    shift=absolute(r,'spatial','expected_extent','observed_extent')
    return joint(b,[d>=q(b,'footprint_delta_m') for d in shift],a(r,'availability','qualified'))
add('undershoot',3,undershoot_controls,availability=qualified('Relevant carrier operational throughout comparison'),measurement=qualified('Comparable actual same-signal measurement opportunity, eligibility and direction'),spatial=extent()+point('Qualified repeated direction and extent'))

def orientation(kind):
    typ='angle' if kind=='azimuth' else 'signed_angle'
    return [f('planned',typ,'Approved planned '+kind+' in degrees'),f('actual',typ,'Independently verified as-built/effective '+kind+' in degrees'),
            f('uncertainty','angle','Conservative combined orientation comparison uncertainty in degrees'),*tokens('design','panel')]
def angular_delta(r,c,kind,actual='actual',planned='planned'):
    x,y=a(r,c,actual),a(r,c,planned)
    if kind=='azimuth':return circular(x,y)
    bounded_tilt(x);bounded_tilt(y);return [u-v for u,v in zip(x,y)]
def orientation_mismatch(b,r,kind):
    eq(r,'asset','conf','planned','actual','uncertainty','design','panel')
    x=angular_delta(r,'asset',kind);u=a(r,'asset','uncertainty')
    _require(all(v<=180 for v in u),'orientation uncertainty outside meaningful bound')
    return result(b,[abs(v)-e>=q(b,'angle_delta_deg') for v,e in zip(x,u)],{'mean_signed_geometry_delta':avg(x,'degree')})
def displacement(kind):
    typ='angle' if kind=='azimuth' else 'signed_angle'
    return [f('reference_heading',typ,'Matched approved/reference footprint bearing or elevation pattern angle'),
            f('observed_heading',typ,'Measured footprint bearing or elevation pattern angle'),*tokens('design','panel')]
def shift_geometry(b,r,kind):
    require_matched(r);eq(r,'rf','spatial','reference_heading','observed_heading','design','panel')
    observed=angular_delta(r,'rf',kind,'observed_heading','reference_heading')
    expected=angular_delta(r,'spatial',kind)
    return signed_match(b,observed,expected,q(b,'angular_match_deg'),q(b,'angle_delta_deg'))
def azimuth_controls(b,r):
    require_matched(r);eq(r,'asset','topo','panel','cell','carrier')
    verify(r,'asset');verify(r,'topo')
    return joint(b,inverse(a(r,'spatial','confounder')))
def tilt_controls(b,r):
    azimuth_controls(b,r)
    return joint(b,inverse(a(r,'spatial','confounder')),inverse(a(r,'conf','confounder')),inverse(a(r,'asset','confounder')))
for slug,kind in [('azimuth-mismatch','azimuth'),('downtilt-mismatch','tilt')]:
    add(slug,1,lambda b,r,k=kind:orientation_mismatch(b,r,k),asset=orientation(kind),conf=orientation(kind))
    # Spatial source carries verified documented as-built vs planned geometry
    # and a separate actual matched measured footprint comparison.
    orient=[x for x in orientation(kind) if x[0] in ('planned','actual')]
    add(slug,2,lambda b,r,k=kind:shift_geometry(b,r,k),rf=displacement(kind),spatial=displacement(kind)+orient+point('Independent geometry and matched measured footprint, locations and semantics'))
add('azimuth-mismatch',3,azimuth_controls,asset=tokens('panel','cell','carrier')+qualified('As-built panel identity verified'),spatial=point('Spatial comparison matched')+control('Obstruction or propagation change explains horizontal displacement'),topo=tokens('panel','cell','carrier')+qualified('Independent full cell-panel association verified'))
add('downtilt-mismatch',3,tilt_controls,asset=tokens('panel','cell','carrier')+qualified('Independent panel identity')+control('Changed azimuth explains elevation footprint'),conf=control('Changed applicable reference-signal power or azimuth explains discrepancy'),spatial=point('Matched independent near/far or height observations')+control('Changed path obstruction accounts for discrepancy'),topo=tokens('panel','cell','carrier')+qualified('Verified source attribution'))

def heights():
    return [f('modeled_height','d','Approved modeled antenna elevation in common datum in metres'),
            f('actual_height','d','Independently verified as-built antenna elevation in same datum'),
            f('uncertainty_m','d','Conservative combined surveyed/model elevation uncertainty'),*tokens('datum','panel','artifact')]
def height_mismatch(b,r):
    eq(r,'asset','spatial','modeled_height','actual_height','uncertainty_m','datum','panel','artifact')
    d=absolute(r,'asset','actual_height','modeled_height')
    return result(b,[abs(x)-u>=q(b,'geometry_delta_m') for x,u in zip(d,a(r,'asset','uncertainty_m'))],{'mean_signed_height_delta':avg(d,'m')})
add('height-mismatch',1,height_mismatch,asset=heights(),spatial=heights())
def residual_fields():
    return [f('measured','p','Actual held-out observed desired signal on matched locations'),f('original_prediction','p','Existing authorized calibrated comparison with original geometry'),f('corrected_prediction','p','Existing authorized calibrated comparison with only verified height corrected'),*tokens('artifact','panel','datum')]
def height_residual(b,r):
    eq(r,'asset','model','artifact','panel','datum');eq(r,'model','spatial','measured','original_prediction','corrected_prediction','artifact','panel','datum')
    verify(r,'asset');verify(r,'model');require_matched(r)
    x=r['model'];old=[abs(i-j) for i,j in zip(x['measured'],x['original_prediction'])];new=[abs(i-j) for i,j in zip(x['measured'],x['corrected_prediction'])]
    d=[i-j for i,j in zip(old,new)]
    return result(b,[v>=q(b,'residual_improvement_db') for v in d],{'original_mean_absolute_residual':avg(old,'dB'),'corrected_mean_absolute_residual':avg(new,'dB'),'mean_residual_improvement':avg(d,'dB')})
add('height-mismatch',2,height_residual,asset=tokens('artifact','panel','datum')+qualified('Verified corrected geometry and identical non-height inputs'),model=residual_fields()+qualified('Existing authorized calibrated held-out comparison; correction limited to height'),spatial=residual_fields()+point('Held-out measurement locations, time and signal definition matched'))
def height_datum(b,r):
    require_matched(r);eq(r,'asset','spatial','datum','panel');eq(r,'asset','topo','datum','panel')
    return joint(b,a(r,'asset','qualified'),a(r,'topo','qualified'))
add('height-mismatch',3,height_datum,asset=tokens('datum','panel')+qualified('Verified physical antenna identity and survey datum'),spatial=tokens('datum','panel')+point('Verified coordinate datum and location interpretation'),topo=tokens('datum','panel')+qualified('Independent coordinate datum and panel identity reconciliation'))

def mapping():return tokens('cell_a','cell_b','carrier','expected_a','expected_b','actual_a','actual_b')
def mapping_ok(r,c):
    x=r[c];_require(x['cell_a']!=x['cell_b'] and x['expected_a']!=x['expected_b'] and x['actual_a']!=x['actual_b'],'identity mapping not a distinct two-cell/two-panel association')
    return x['actual_a']!=x['expected_a'] and x['actual_b']!=x['expected_b'] and {x['actual_a'],x['actual_b']}=={x['expected_a'],x['expected_b']}
def identity_mapping(b,r):
    eq(r,'asset','topo',*(x[0] for x in mapping()))
    verify(r,'asset');verify(r,'topo')
    return result(b,[mapping_ok(r,'asset')]*aligned(r))
add('sector-identity-mismatch',1,identity_mapping,asset=mapping()+qualified('Authorized commissioning/as-built mapping independently verified'),topo=mapping()+qualified('Independently resolved expected and actual cell-to-panel mapping'))
def signature():
    return [f(k,'angle',d) for k,d in [('signature_a','Observed cell A spatial signature bearing'),('signature_b','Observed cell B spatial signature bearing'),('design_a','Expected original cell A panel bearing'),('design_b','Expected original cell B panel bearing'),('alternate_a','Verified alternative cell A panel bearing'),('alternate_b','Verified alternative cell B panel bearing')]]+tokens('cell_a','cell_b','carrier')
def identity_signature(b,r):
    require_matched(r);eq(r,'rf','spatial',*(x[0] for x in signature()))
    eq(r,'rf','topo','cell_a','cell_b','carrier');_require(r['rf']['cell_a']!=r['rf']['cell_b'],'same identity')
    eq(r,'spatial','topo','design_a','design_b','alternate_a','alternate_b')
    x=r['rf'];old=[abs(u)+abs(v) for u,v in zip(circular(x['signature_a'],x['design_a']),circular(x['signature_b'],x['design_b']))]
    new=[abs(u)+abs(v) for u,v in zip(circular(x['signature_a'],x['alternate_a']),circular(x['signature_b'],x['alternate_b']))]
    return result(b,[o-n>=2*q(b,'angle_delta_deg') and n<=2*q(b,'angular_match_deg') for o,n in zip(old,new)],{'old_mean_combined_signature_error':avg(old,'degree'),'alternative_mean_combined_signature_error':avg(new,'degree')})
add('sector-identity-mismatch',2,identity_signature,rf=signature(),spatial=signature()+point('Matched independent spatial signature observations'),topo=[x for x in signature() if x[0] not in ('signature_a','signature_b')])
def full_identity(b,r):
    eq(r,'measurement','topo','cell_a','cell_b','carrier');_require(r['topo']['cell_a']!=r['topo']['cell_b'],'distinct global identities unresolved')
    return joint(b,a(r,'measurement','qualified'),a(r,'topo','qualified'))
add('sector-identity-mismatch',3,full_identity,measurement=tokens('cell_a','cell_b','carrier')+qualified('Resolved full identities and carrier, no PCI-only join'),topo=tokens('cell_a','cell_b','carrier')+qualified('Independent globally resolved association'))

def pathloss():return [f('expected_loss','db','Approved applicable calibrated transmit-path insertion loss in dB'),f('actual_loss','db','Actual calibrated transmit-path loss from independent inspection/telemetry'),*tokens('path','calibration')]
def txloss(b,r):
    eq(r,'asset','rf','expected_loss','actual_loss','path','calibration')
    x=r['rf'];_require(all(v>=0 for v in x['expected_loss']+x['actual_loss']),'negative physical insertion loss')
    d=absolute(r,'rf','actual_loss','expected_loss')
    return result(b,[v>=q(b,'loss_delta_db') for v in d],{'mean_excess_path_loss':avg(d,'dB')})
add('tx-path-loss',1,txloss,asset=pathloss(),rf=pathloss())
def tx_footprint(b,r):
    require_matched(r);drop=prev.drops(r)
    return joint(b,[v>=q(b,'decrement_db') for v in drop],stable_control(r,'rf',b))
add('tx-path-loss',2,tx_footprint,rf=powerchanges(),spatial=point('Matched comparable source paths and unaffected reference cohort'))
add('tx-path-loss',3,exclude,availability=control('Actual unrelated outage explains power decline'),conf=control('Applicable configured/reference-signal power change explains decline'),spatial=control('Common propagation/environmental shift accounts for decline'))

def branch():
    return [f('branch_a_power','p','Calibrated actual branch A power'),f('branch_b_power','p','Calibrated actual branch B power'),
            f('expected_branch_delta','db','Approved signed A minus B power difference reflecting intended weighting'),*tokens('branch_a','branch_b','calibration')]
def branch_residual(b,r):
    x=r['rf'];_require(x['branch_a']!=x['branch_b'],'same branch identity')
    return [a-b-e for a,b,e in zip(x['branch_a_power'],x['branch_b_power'],x['expected_branch_delta'])]
def branch_asymmetry(b,r):
    eq(r,'rf','asset',*(v[0] for v in branch()))
    d=branch_residual(b,r)
    return result(b,[abs(x)>=q(b,'loss_delta_db') for x in d],{'mean_signed_branch_residual':avg(d,'dB')})
add('branch-imbalance',1,branch_asymmetry,asset=branch(),rf=branch())
def branch_quality(b,r):
    eq(r,'asset','rf',*(v[0] for v in branch()))
    eq(r,'rf','beam','branch_a','branch_b','calibration','a_quality_delta','b_quality_delta')
    verify(r,'beam')
    d=branch_residual(b,r);x=r['rf']
    return joint(b,[p>=q(b,'loss_delta_db') and z<=-q(b,'quality_delta_db') and abs(y)<=q(b,'survey_tolerance_db') or p<=-q(b,'loss_delta_db') and y<=-q(b,'quality_delta_db') and abs(z)<=q(b,'survey_tolerance_db') for p,y,z in zip(d,x['a_quality_delta'],x['b_quality_delta'])])
quality=[f('a_quality_delta','db','Actual branch-A matched link quality change in dB'),f('b_quality_delta','db','Actual branch-B matched link quality change in dB')]
add('branch-imbalance',2,branch_quality,asset=branch(),rf=branch()+quality,beam=tokens('branch_a','branch_b','calibration')+quality+qualified('Actual beam/resource association identifies affected branch'))
def branch_controls(b,r):
    eq(r,'asset','conf','branch_a','branch_b','expected_branch_delta','calibration','direction_id')
    eq(r,'asset','measurement','branch_a','branch_b','expected_branch_delta','calibration','direction_id')
    _require(r['asset']['branch_a']!=r['asset']['branch_b'],'same branch')
    return joint(b,a(r,'asset','qualified'),a(r,'conf','qualified'),a(r,'measurement','qualified'))
branch_control=[f('expected_branch_delta','db','Approved weighting-specific expected A-B difference')]+tokens('branch_a','branch_b','calibration','direction_id')
add('branch-imbalance',3,branch_controls,asset=branch_control+qualified('Verified actual branch configuration and independent calibration'),conf=branch_control+qualified('Intended weighting and direction applicable'),measurement=branch_control+qualified('Branch-level calibration and semantics, not whole-cell average'))

def ref_config():
    return [f('configured_before','p','Documented applicable reference-signal transmit power before effective change'),f('configured_after','p','Documented applicable reference-signal transmit power after effective change'),*tokens('change','signal_type','cell')]+qualified('Applicable effective change time bracketed by actual matched comparison')
def reference_change(b,r):
    verify(r,'conf');d=absolute(r,'conf','configured_after','configured_before')
    return result(b,[abs(x)>=q(b,'power_change_db') for x in d],{'mean_configured_power_shift':avg(d,'dB')})
add('reference-power-shift',1,reference_change,conf=ref_config())
def reference_response(b,r):
    verify(r,'conf');eq(r,'conf','rf','change','signal_type','cell')
    d=absolute(r,'conf','configured_after','configured_before');p=absolute(r,'rf','observed','reference')
    return result(b,[abs(y)>=q(b,'power_change_db') and x*y>0 and abs(x-y)<=q(b,'survey_tolerance_db') and s for x,y,s in zip(p,d,stable_control(r,'rf',b))],{'mean_measured_power_shift':avg(p,'dB'),'mean_configured_power_shift':avg(d,'dB')})
add('reference-power-shift',2,reference_response,conf=ref_config(),rf=powerchanges()+tokens('change','cell'))
def reference_service(b,r):
    x=r['rate'];_require(all(v>0 for v in x['reference_rate']),'zero applicable reference rate')
    rate=[abs(y-x)/x<=q(b,'service_stability_fraction') for x,y in zip(x['reference_rate'],x['observed_rate'])]
    ctrl=[abs(x-y)<=q(b,'survey_tolerance_db') for x,y in zip(a(r,'ctrl','quality_before'),a(r,'ctrl','quality_after'))]
    eq(r,'rate','service','reference_viable','observed_viable')
    return joint(b,rate,ctrl,a(r,'service','reference_viable'),a(r,'service','observed_viable'))
add('reference-power-shift',3,reference_service,ctrl=[f('quality_before','db','Independent actual comparable control quality before change'),f('quality_after','db','Actual matched control quality after change')],rate=[f('reference_rate','rate','Actual normalized delivered rate in matched baseline'),f('observed_rate','rate','Actual matched normalized delivered rate')]+viablepair('independent data service before/after'),service=viablepair('actual before/after eligible service'))

def interval(label):
    return [f(label+'_start','seconds','Actual resolved '+label+' interval start offset within observation bin'),f(label+'_end','seconds','Actual resolved '+label+' interval end offset within observation bin')]
def duration(b,r,c,label):
    x,y=a(r,c,label+'_start'),a(r,c,label+'_end')
    _require(all(0<=u<=v<=b.criteria['bin_seconds'] for u,v in zip(x,y)),'actual event interval outside qualified bin')
    return [v-u for u,v in zip(x,y)]
def unavailable(b,r):
    x=duration(b,r,'availability','outage');verify(r,'availability')
    return result(b,[v/b.criteria['bin_seconds']>=q(b,'outage_fraction') for v in x],{'mean_resolved_outage_duration':avg(x,'s')})
add('unavailable-layer',1,unavailable,availability=interval('outage')+qualified('Authoritative actual cell/carrier availability history, resolved not inferred from missing measurements'))
def disappeared(b,r):
    require_matched(r);v=ledger(r,'topo')
    eq(r,'rf','service','reference_viable','observed_viable')
    moved=a(r,'service','moved');lost=a(r,'service','no_service')
    _require(all(not (x and y) for x,y in zip(moved,lost)),'mutually exclusive resolved path outcomes overlap')
    _require(all(not x or count>0 for x,count in zip(moved,v)) and all(not x or count==0 for x,count in zip(lost,v)),'observed path outcome contradicts resolved alternate assessment')
    return joint(b,a(r,'rf','reference_viable'),inverse(a(r,'rf','observed_viable')),[x or y for x,y in zip(moved,lost)])
add('unavailable-layer',2,disappeared,rf=viablepair('previously useful identified target source vs current actual resolved target availability'),service=viablepair('independently tracked same useful target path')+[flag('moved','Actual service moved to verified viable alternate after target path loss'),flag('no_service','Actual independently observed no usable service after target loss')],spatial=point('Same affected locations and source eligibility'),topo=candidates('resolved alternatives after target loss'))
def timing(b,r):
    verify(r,'measurement');eq(r,'availability','paths','cell','carrier')
    x=duration(b,r,'availability','outage');y=duration(b,r,'paths','impact')
    s,t=a(r,'availability','outage_start'),a(r,'availability','outage_end');u,v=a(r,'paths','impact_start'),a(r,'paths','impact_end')
    p=[max(0,min(b,d)-max(a,c))/z if z else Fraction(0) for a,b,c,d,z in zip(s,t,u,v,y)]
    return result(b,[dx>0 and dy>0 and k>=q(b,'adverse_floor') and good for dx,dy,k,good in zip(x,y,p,a(r,'paths','qualified'))],{'mean_impact_overlap_fraction':avg(p,'fraction')})
add('unavailable-layer',3,timing,availability=interval('outage')+tokens('cell','carrier'),measurement=qualified('Matched timing, identity, and unchanged inventory/measurement semantics'),paths=interval('impact')+tokens('cell','carrier')+qualified('Actual prior service path contribution independently verified'))

def neighbor_power():
    return [f('serving_power','p','Actual matched serving/primary reference power'),f('alternate_power','p','Actual matched distinct eligible alternate reference power'),*tokens('cell','alternate','carrier','signal_type')]
def identities(b,r):
    eq(r,'rf','topo','cell','alternate','carrier','signal_type');_require(r['rf']['cell']!=r['rf']['alternate'],'distinct eligible source identities unresolved')
    verify(r,'topo')
def margin(r):return absolute(r,'rf','alternate_power','serving_power')
def tie(b,r):
    require_matched(r);identities(b,r);d=margin(r)
    return result(b,[abs(x)<=q(b,'dominance_margin_db') for x in d],{'mean_signed_alternate_margin':avg(d,'dB')})
identity_fields=tokens('cell','alternate','carrier','signal_type')+qualified('Both independently resolved eligible same-frequency/source reference identities')
add('dominance-tie',1,tie,rf=neighbor_power(),spatial=point('Matched spatial/time/reference context'),topo=identity_fields)
def repeat_tie(b,r):
    require_matched(r);identities(b,r);d=margin(r);e=absolute(r,'rf','repeat_alternate','repeat_serving')
    return result(b,[abs(x)<=q(b,'dominance_margin_db') and abs(y)<=q(b,'dominance_margin_db') for x,y in zip(d,e)],{'mean_repeat_margin':avg(e,'dB')})
add('dominance-tie',2,repeat_tie,rf=neighbor_power()+[f('repeat_serving','p','Independent qualified repeat serving power sample'),f('repeat_alternate','p','Independent repeat alternate power sample')],spatial=point('Repeated matched spatial/time locations and distinct qualified measurement opportunities'),topo=identity_fields)
def detrimental_tie(b,r):
    _require(r['rf']['cell']!=r['rf']['alternate'],'same candidate identity');eq(r,'rf','mob','cell','alternate','carrier')
    return joint(b,[abs(x)<=q(b,'dominance_margin_db') for x in margin(r)],a(r,'mob','bad'),a(r,'service','bad'))
add('dominance-tie',3,detrimental_tie,rf=neighbor_power(),mob=tokens('cell','alternate','carrier')+bad('Observed detrimental serving instability or ambiguity'),service=bad('Independent actual adverse service in same tie opportunities'))

def overlap(b,r):
    require_matched(r);eq(r,'rf','topo','eligible','assessed','viable')
    v=ledger(r);ledger(r,'topo')
    eq(r,'spatial','topo','approved_max')
    return result(b,[x>=2 and x>y for x,y in zip(v,a(r,'spatial','approved_max'))],{'mean_actual_viable_sources':avg(v,'count')})
design_max=[f('approved_max','n','Approved comparative maximum viable co-channel contributors for observed region; not a universal design limit')]
add('excess-overlap',1,overlap,rf=candidates('distinct co-channel viable sources at each eligible point'),spatial=design_max+point('Matched region and approved overlap context'),topo=candidates('resolved actual co-channel candidates')+design_max)
def overlap_effect(b,r):
    v=ledger(r)
    return joint(b,[x>=2 for x in v],a(r,'rf','qualified'),a(r,'mob','bad'),a(r,'service','bad'))
add('excess-overlap',2,overlap_effect,rf=candidates('co-channel paths')+qualified('Best desired source already viable; weak best source excluded'),mob=bad('Observed undesirable serving instability during excess overlap'),service=bad('Actual adverse quality or service during overlap'))
def overlap_controls(b,r):
    eq(r,'conf','topo','approved_max');eq(r,'mob','service','required_overlap')
    o=a(r,'sched','resource_overlap')
    return joint(b,[x>=q(b,'resource_overlap_floor') for x in o],[x<=y for x,y in zip(a(r,'mob','required_overlap'),a(r,'conf','approved_max'))],inverse(a(r,'service','confounder')),a(r,'topo','qualified'))
required_overlap=[f('required_overlap','n','Independently qualified minimum contributor count required for mobility/redundancy')]
add('excess-overlap',3,overlap_controls,conf=design_max,mob=required_overlap,sched=[f('resource_overlap','fraction','Actual reconciled overlapping relevant co-channel resource exposure fraction')],service=required_overlap+control('Intentional redundancy/transition requirement explains overlap'),topo=design_max+qualified('Distinct relevant eligible co-channel source identities'))

def narrow_overlap(b,r):
    require_matched(r);eq(r,'rf','topo','eligible','assessed','viable');v=ledger(r);ledger(r,'topo')
    d=a(r,'spatial','distance');_require(all(0<y-x<=q(b,'max_sampling_gap_m') for x,y in zip(d,d[1:])),'unordered, duplicate, or skipped transition samples')
    verify(r,'topo');required=a(r,'topo','required_extent');_require(len(set(required))==1 and required[0]>0,'inconsistent approved transition extent')
    # The longest actually observed contiguous two-viable interval; do not
    # bridge missing positions or infer a route from a single isolated point.
    longest=Fraction(0);start=None
    for i,x in enumerate(v):
        if x>=2:
            if start is None:start=i
            longest=max(longest,d[i]-d[start])
        else:start=None
    return longest<required[0],{'observed_two_viable_extent':m(longest,'m'),'approved_min_extent':m(required[0],'m')}
add('insufficient-overlap',1,narrow_overlap,rf=candidates('distinct eligible viable transition paths'),spatial=prev.route(),topo=candidates('resolved eligible transition paths')+[f('required_extent','d','Approved locally applicable minimum two-viable transition interval')]+qualified('Distinct bounding sectors and applicable actual transition route verified'))
add('insufficient-overlap',2,lambda b,r:(require_matched(r) or joint(b,a(r,'spatial','qualified'),a(r,'mob','bad'),a(r,'service','bad'))),mob=bad('Actual adverse transition or fallback occurrence'),service=bad('Actual service/redundancy deficit during matched transition'),spatial=point('Same transition and location/time population')+qualified('Actual affected locations in independently observed narrow overlap'))
add('insufficient-overlap',3,lambda b,r:joint(b,a(r,'conf','qualified'),a(r,'measurement','qualified'),a(r,'mob','qualified'),a(r,'topo','qualified')),conf=qualified('Approved intended transition coverage and deployment context'),measurement=qualified('Actual representative alternate measurement opportunity'),mob=qualified('Applicable actual mobility state and transition eligibility'),topo=qualified('Independent full identities and deployed eligible candidates'))

def better(b,r):
    require_matched(r);identities(b,r);d=margin(r)
    return result(b,[x>=q(b,'better_margin_db') and v for x,v in zip(d,a(r,'rf','qualified'))],{'mean_alternate_advantage':avg(d,'dB')})
add('better-neighbor',1,better,rf=neighbor_power()+qualified('Actual alternate confirmed viable in same opportunity'),spatial=point('Matched actual alternate and serving measurement reference'),topo=identity_fields)
def better_service(b,r):
    require_matched(r);_require(r['rf']['cell']!=r['rf']['alternate'],'same candidate identity')
    return joint(b,[x>=q(b,'better_margin_db') for x in margin(r)],a(r,'rf','qualified'),a(r,'service','bad'))
add('better-neighbor',2,better_service,rf=neighbor_power()+qualified('Actual verified viable comparable alternate remains available'),service=bad('Actual serving service/quality poor during verified alternate opportunity'),spatial=point('Matched serving and alternate opportunities'))
def better_policy(b,r):
    eq(r,'cap','topo','cell','alternate','carrier');eq(r,'conf','topo','cell','alternate','carrier');eq(r,'mob','topo','cell','alternate','carrier')
    _require(r['topo']['cell']!=r['topo']['alternate'],'same resolved candidate identity')
    return joint(b,a(r,'cap','qualified'),a(r,'conf','qualified'),a(r,'mob','bad'),a(r,'topo','qualified'))
candidate_ids=tokens('cell','alternate','carrier')
add('better-neighbor',3,better_policy,cap=candidate_ids+qualified('Actual UE/feature eligibility for alternate'),conf=candidate_ids+qualified('Applicable configuration and selection policy permits alternate; no intended hold'),mob=candidate_ids+bad('Observed selection persists during impairment and candidate opportunity'),topo=candidate_ids+qualified('Independently resolved globally distinct eligible candidate'))

for c,fields in DEFS.items():FIELDS.setdefault(c,{}).update({k:v[:2] for k,v in fields.items()})
for op,codes in GROUPS.items():
    if op in prev.GROUPS:continue
    for c in codes:FIELDS[c].update({op+'_context':('token','token'),op+'_lineage':('token','token'),op+'_complete':('flag','bool')})
TARGETS={**prev.TARGETS,**{('nr.rf.'+s,e):'anomaly' if e=='symptom' else s.replace('-','_')+'_'+k for s in NEW_SLUGS for e,k in [('symptom',''),('e1','observation'),('e2','corroboration'),('e3','discriminator')]}}
REQUIRED={op:{'ctx',*codes} for op,codes in GROUPS.items()}
METRICS={op:'rf_anomaly_observed' if op=='anomaly' else 'rf_'+op for op in GROUPS}
# Preserve the prior family byte-for-byte; new operations read only contracted
# source kinds, and reconcile cross-predicate identifiers where present.
def rows(b,op):
    if op.startswith(('tx_path_loss_','reference_power_shift_')):
        _require(b.scope['direction']=='DL','requires matched DL sector transmit/reference-power scope')
    b.context('current');codes=GROUPS[op];seen=set()
    _paired_context(b,*[(c,op+'_context') for c in codes],phases=('current',))
    fields={c:list(G_FIELDS[op][c]) for c in codes}
    checks={}
    for c in codes:
        checks[c]=[]
        for other in GROUPS:
            if other!=op and other.rsplit('_',1)[0]==op.rsplit('_',1)[0] and c in GROUPS[other]:
                # Same-source identity and physical/comparison inputs with the
                # same semantic name must not contradict between predicates.
                for key in ('id','cell','cell_a','cell_b','local_cell','alternate','carrier','panel','datum','artifact','design','signal_type','branch_a','branch_b','calibration','expected_branch_delta','expected_extent','observed_extent','approved_max','change','configured_before','configured_after','outage_start','outage_end'):
                    if op+'_'+key in G_FIELDS[op][c] and other+'_'+key in G_FIELDS[other][c]:
                        fields[c].append(other+'_'+key);checks[c].append((op+'_'+key,other+'_'+key))
    for row in _joined_bins(b,'current',codes,op,fields,seen):
        for c,vals in row.items():
            _require(all(vals[x]==vals[y] for x,y in checks[c]),'same-source cross-predicate identity or accounting conflicts')
        r={c:{k.removeprefix(op+'_'):list(map(_q,v)) if isinstance(v,list) else v for k,v in vals.items() if k in G_FIELDS[op][c]} for c,vals in row.items()}
        _require(aligned(r)>=b.criteria['min_events'],'insufficient matched qualified observations')
        yield r
def calculate(b,op):
    out=[RULES[op](b,r) for r in rows(b,op)]
    return sustain(b,[x[0] for x in out],[x[1] for x in out])
CALCULATORS={**prev.CALCULATORS,**{op:(lambda b,op=op:calculate(b,op)) for op in GROUPS if op not in prev.GROUPS}}
assert set(CALCULATORS)==set(REQUIRED)==set(METRICS)
FAMILY=dict(prev.FAMILY,definition_version='0.17.0',definition_schema='calculation-definition-v044',snapshot_schema='calculation-snapshot-v044',target_map=TARGETS,required_map=REQUIRED,metrics=METRICS,fields=FIELDS,calculators=CALCULATORS)

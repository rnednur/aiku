"""Measurement validity, sampling, spatial change and model residuals.

Compare qualified observations and existing offline model artifacts only.
No spatial inference from RF power, model execution or network action.
"""
from fractions import Fraction
from . import calculation_v046 as prev
from .calculation import _require,_q
from .calculation_v038 import q,m,sustain
from .calculation_v029 import _paired_context
from .calculation_v031 import _joined_bins

FIELDS={c:dict(v) for c,v in prev.FIELDS.items()}
T=dict(prev.T)
DEFS={};GROUPS={**prev.GROUPS};G_FIELDS={**prev.G_FIELDS};RULES={**prev.RULES}
NEW_SLUGS=tuple('measurement-scope sampling-gap cohort-selection location-error spatial-deterioration prediction-power-residual prediction-quality-residual model-miscalibration'.split())
SLUGS=(*prev.SLUGS,*NEW_SLUGS);CALC_PREFIX=prev.CALC_PREFIX
f=prev.f;flag=prev.flag;qualified=prev.qualified;control=prev.control;point=prev.point;tokens=prev.tokens
a=prev.a;eq=prev.eq;share=prev.share;joint=prev.joint;inverse=prev.inverse;aligned=prev.aligned
verify=prev.verify;result=prev.result;avg=prev.avg;require_matched=prev.require_matched
pair=prev.pair;diff=prev.diff;stable=prev.stable;energy=prev.energy

def add(slug,index,fn,**sources):
    op=slug.replace('-','_')+'_'+('observation','corroboration','discriminator')[index-1]
    GROUPS[op]=tuple(sources);RULES[op]=fn;G_FIELDS[op]={}
    for c,fields in sources.items():
        G_FIELDS[op][c]=[]
        for name,kind,desc in [f('id','t','Exact independently reconciled ordered distinct observation population'),*fields]:
            k=op+'_'+name
            _require(k not in DEFS.setdefault(c,{}),'duplicate RF normalization field')
            DEFS[c][k]=(*T[kind],desc);G_FIELDS[op][c].append(k)
def names(fs):return [x[0] for x in fs]
def count_fields(*items):return [f(k,'n',desc) for k,desc in items]
# Recorded original context identities, not comparisons between unlike units.
def scope_ids():return tokens('resource','population','signal_reference','signal_observed','unit_reference','unit_observed','aggregation_reference','aggregation_observed','direction_reference','direction_observed')
def scope_mismatch(b,r):
    verify(r,'measurement');x=r['measurement']
    differing=[k for k in ('signal','unit','aggregation','direction') if x[k+'_reference']!=x[k+'_observed']]
    return bool(differing),{'mismatched_definition_dimensions':m(len(differing),'count')}
add('measurement-scope',1,scope_mismatch,measurement=scope_ids()+qualified('Actual original measurement definition fingerprints independently resolved'))

def counts_bad():
    return tokens('resource','population','corrected_definition')+count_fields(
        ('eligible','Distinct eligible original and corrected classification opportunities'),
        ('original_bad','Distinct original classifications reporting an adverse discrepancy; not unlike-unit arithmetic'),
        ('corrected_bad','Distinct recomputed adverse classifications using matched definition'),
        ('resolved','Distinct original opportunities resolved in the recomputation'))+qualified('Complete original and corrected classification ledger for identical population')
def corrected_scope(b,r):
    for c in ('measurement','rf'):verify(r,c)
    eq(r,'measurement','rf',*(k for k in names(counts_bad()) if k!='qualified'))
    x=r['measurement'];_require(all(n>0 and n==k and 0<=a<=n and 0<=z<=k for n,a,z,k in zip(x['eligible'],x['original_bad'],x['corrected_bad'],x['resolved'])),'recomputation drops or miscounts original opportunities')
    d=[(a-z)/n for n,a,z in zip(x['eligible'],x['original_bad'],x['corrected_bad'])]
    return result(b,[x>=q(b,'classification_shift_fraction') for x in d],{'mean_corrected_adverse_share_reduction':avg(d,'fraction')})
add('measurement-scope',2,corrected_scope,measurement=counts_bad(),rf=counts_bad())
def residual_quality():
    return tokens('resource','population','corrected_definition')+[f('quality','db','Actual quality measured under matched definition'),f('quality_floor','db','Qualified applicable quality criterion')]+qualified('Actual independently observed corrected resource and quality definition')
def scope_residual(b,r):
    for c in ('rf','service','survey'):verify(r,c);eq(r,'rf',c,'resource','population','corrected_definition')
    eq(r,'rf','survey','quality_floor')
    x=r['rf'];s=r['survey'];v=r['service']
    agree=[abs(i-j)<=q(b,'survey_tolerance_db') and (i<t)==(j<t) for i,j,t in zip(x['quality'],s['quality'],x['quality_floor'])]
    _require(all(agree),'independent matched corrected quality measurements disagree')
    _require(all(t>0 for t in v['rate_floor']),'invalid actual service criterion')
    return True,{'remaining_quality_defect_share':m(share([i<t for i,t in zip(x['quality'],x['quality_floor'])])),
                 'remaining_service_defect_share':m(share([i<t for i,t in zip(v['delivered_rate'],v['rate_floor'])]))}
add('measurement-scope',3,scope_residual,rf=residual_quality(),survey=residual_quality(),
    service=tokens('resource','population','corrected_definition')+[f('delivered_rate','rate','Actual matched eligible service delivery'),f('rate_floor','rate','Applicable positive service criterion')]+qualified('Actual matched service observation independent of original classification'))

# Complete explicit opportunity ledgers: observed no service is never absence.
def sample_ledger():
    return tokens('resource','area','population')+count_fields(
        ('eligible','Distinct eligible spatial sampling opportunities under declared area population'),
        ('required','Locally approved representative sampling opportunity minimum'),
        ('assessed','Distinct opportunities with an actual resolved observation'),
        ('representative','Distinct resolved observations satisfying representative criteria'))+qualified('Complete applicable sampling opportunity inventory and actual observation availability')
def sampling_check(r,c):
    verify(r,c);x=r[c]
    _require(all(0<k<=n and 0<=v<=a<=n for n,k,a,v in zip(x['eligible'],x['required'],x['assessed'],x['representative'])),'sampling inventory missing or counts inconsistent')
    return [(k-v)/k for k,v in zip(x['required'],x['representative'])]
def sampling_gap(b,r):
    eq(r,'measurement','spatial',*(k for k in names(sample_ledger()) if k!='qualified'))
    d=sampling_check(r,'measurement');sampling_check(r,'spatial')
    return result(b,[x>0 and v for x,v in zip(d,a(r,'spatial','classified_weak'))],{'mean_representative_shortfall':avg([max(0,x) for x in d],'fraction')})
add('sampling-gap',1,sampling_gap,measurement=sample_ledger(),spatial=sample_ledger()+[flag('classified_weak','Original map actually classified area as weak despite incomplete sampling')])
def independent_sampling(b,r):
    d=sampling_check(r,'measurement');sampling_check(r,'survey');eq(r,'measurement','survey','resource','area','population','eligible','required')
    x=r['survey']
    return joint(b,[v>0 for v in d],inverse(a(r,'measurement','uncertainty_encoded')),a(r,'survey','uncertainty_verified'),[v>0 for v in x['assessed']])
add('sampling-gap',2,independent_sampling,measurement=sample_ledger()+[flag('uncertainty_encoded','Original classification explicitly represents sampling uncertainty')],survey=sample_ledger()+[flag('uncertainty_verified','Independent actual survey validates original sampling uncertainty in this area')])
def censor_ledger():
    return tokens('resource','area','population')+count_fields(
        ('eligible','Distinct applicable original opportunities'),('assessed','Distinct actually observed service or no-service opportunities'),
        ('service_observed','Distinct observed eligible opportunities with actual service'),
        ('no_service_observed','Distinct independently verified actual no-service observations'),
        ('unobserved','Distinct eligible opportunities explicitly known unobserved/censored'))+qualified('Complete distinct access/measurement opportunity and observation status ledger')
# Report actual separate quantities, not a fabricated coverage estimate.
def censoring(b,r):
    for c in ('access','measurement'):verify(r,c)
    eq(r,'access','measurement',*(k for k in names(censor_ledger()) if k!='qualified'))
    x=r['access'];_require(all(n>0 and a==s+z and n==a+u for n,a,s,z,u in zip(x['eligible'],x['assessed'],x['service_observed'],x['no_service_observed'],x['unobserved'])),'observed service, observed no-service and unobserved partitions must conserve')
    return result(b,[u>0 and d and s for u,d,s in zip(x['unobserved'],a(r,'measurement','censoring_documented'),a(r,'access','separate'))],
        {'mean_unobserved_share':avg([u/n for u,n in zip(x['unobserved'],x['eligible'])],'fraction'),
         'mean_observed_no_service_share':avg([u/a if a else Fraction(0) for u,a in zip(x['no_service_observed'],x['assessed'])],'fraction')} if all(x['assessed']) else
        {'mean_unobserved_share':avg([u/n for u,n in zip(x['unobserved'],x['eligible'])],'fraction')})
add('sampling-gap',3,censoring,measurement=censor_ledger()+[flag('censoring_documented','Actual known reason for unobserved/censored opportunities documented')],access=censor_ledger()+[flag('separate','Actual access status explicitly distinguishes no-service from no-observation')])

# Two exhaustive stable strata. Standardize adverse *shares*, not mean dBm.
def mix_counts():
    return tokens('resource','population','stratum_a','stratum_b')+count_fields(*[(p+'_'+s,'Distinct qualified '+p+' '+s+' opportunity count') for p in ('total','count_a','count_b') for s in ('reference','observed')])+qualified('Actual exhaustive two-stratum stable population identity and independently reconciled counts')
def mix_values(b,r,c):
    verify(r,c);x=r[c];_require(x['stratum_a']!=x['stratum_b'],'stratum identities must be distinct')
    out=[]
    for s in ('reference','observed'):
        t,u,v=(x[k+'_'+s] for k in ('total','count_a','count_b'))
        _require(all(a+c==n and min(a,c)>=q(b,'min_stratum_count') for n,a,c in zip(t,u,v)),'unresolved, sparse or nonconserving strata')
        out.append([a/n for a,n in zip(u,t)])
    return out
def mix_shift(b,r):
    for c in ('measurement','spatial','cap'):verify(r,c);eq(r,'measurement',c,*(k for k in names(mix_counts()) if k!='qualified'))
    p0,p1=mix_values(b,r,'measurement')
    d=[abs(x-y) for x,y in zip(p0,p1)]
    return result(b,[x>=q(b,'composition_shift_fraction') for x in d],{'mean_total_variation_mix':avg(d,'fraction')})
add('cohort-selection',1,mix_shift,measurement=mix_counts(),spatial=mix_counts(),cap=mix_counts())
def strata():
    return mix_counts()+count_fields(*[(p+'_'+s,'Distinct actual adversely classified '+p+' '+s+' opportunities with stable quality criterion') for p in ('bad_a','bad_b') for s in ('reference','observed')])
def standardized(b,r,c):
    w0,w1=mix_values(b,r,c);x=r[c];rate=[]
    for s in ('reference','observed'):
        a0,b0=x['bad_a_'+s],x['bad_b_'+s];a1,b1=x['count_a_'+s],x['count_b_'+s]
        _require(all(u<=v and i<=j for u,v,i,j in zip(a0,a1,b0,b1)),'stratum adverse count exceeds eligible denominator')
        rate.append(([u/v for u,v in zip(a0,a1)],[u/v for u,v in zip(b0,b1)]))
    a0,b0=rate[0];a1,b1=rate[1]
    raw=[(w*a+(1-w)*b)-(v*c+(1-v)*d) for w,a,b,v,c,d in zip(w1,a1,b1,w0,a0,b0)]
    fixed=[w*(a-c)+(1-w)*(b-d) for w,a,c,b,d in zip(w0,a1,a0,b1,b0)]
    stable=[max(abs(a-c),abs(v-d))<=q(b,'within_stratum_tolerance') for a,c,v,d in zip(a1,a0,b1,b0)]
    return raw,fixed,stable
def reweight(b,r):
    for c in ('measurement','rf','spatial'):verify(r,c)
    eq(r,'measurement','rf',*(k for k in names(strata()) if k!='qualified'));eq(r,'measurement','spatial',*(k for k in names(mix_counts()) if k!='qualified'))
    raw,fixed,stable=standardized(b,r,'rf');composition=[v-u for v,u in zip(raw,fixed)]
    return result(b,[v>=q(b,'classification_shift_fraction') and x>=q(b,'classification_shift_fraction') and abs(u)<=q(b,'within_stratum_tolerance') and h for v,u,x,h in zip(raw,fixed,composition,stable)],
        {'mean_raw_adverse_share_change':avg(raw,'fraction'),'mean_fixed_mix_residual':avg(fixed,'fraction'),'mean_composition_component':avg(composition,'fraction')})
add('cohort-selection',2,reweight,measurement=strata(),rf=strata(),spatial=mix_counts())
def mix_controls(b,r):
    for c in ('measurement','rf','survey'):verify(r,c)
    eq(r,'measurement','rf',*(k for k in names(strata()) if k!='qualified'))
    eq(r,'rf','survey','resource','population','stratum_a','stratum_b')
    raw,fixed,_=standardized(b,r,'rf');other,other_fixed,_=standardized(b,r,'survey')
    _require(all(abs(u-v)<=q(b,'within_stratum_tolerance') and abs(i-j)<=q(b,'within_stratum_tolerance') for u,v,i,j in zip(raw,other,fixed,other_fixed)),'independent cohort comparison does not reconcile')
    return True,{'mean_fixed_mix_residual':avg(fixed,'fraction'),'mean_independent_fixed_mix_residual':avg(other_fixed,'fraction')}
add('cohort-selection',3,mix_controls,measurement=strata(),rf=strata(),survey=strata())

# Independently recorded coordinates in an approved local metric frame.
def loc_ids():return tokens('resource','area','population','coordinate_frame')
def location():
    return loc_ids()+[f(k,'d',d) for k,d in [('reported_x','Original recorded local x coordinate'),('reported_y','Original recorded local y coordinate'),('verified_x','Independently verified local x coordinate'),('verified_y','Independently verified local y coordinate'),('uncertainty','Original qualified location uncertainty radius'),('feature_size','Actual proposed spatial feature characteristic size')]]+qualified('Actual independently established coordinate lineage and common nonnegative metric frame')
def displacement(b,r,c):
    verify(r,c);x=r[c];_require(all(v>0 for v in x['feature_size']),'invalid actual feature scale')
    d=[(i-u)**2+(j-v)**2 for i,j,u,v in zip(x['reported_x'],x['reported_y'],x['verified_x'],x['verified_y'])]
    t=[max(q(b,'location_displacement_m'),s*q(b,'location_feature_fraction')) for s in x['feature_size']]
    return d,t
def location_observation(b,r):
    eq(r,'measurement','spatial',*(k for k in names(location()) if k!='qualified'));verify(r,'spatial')
    d,t=displacement(b,r,'measurement')
    return result(b,[u>=v**2 or w>=v for u,v,w in zip(d,t,a(r,'measurement','uncertainty'))],{'mean_squared_location_displacement':avg(d,'m2')})
add('location-error',1,location_observation,measurement=location(),spatial=location())
def location_partition():
    return loc_ids()+count_fields(('total','Distinct original spatial classification records'),('original_in','Original records inside affected feature'),('original_out','Original records outside affected feature'),('original_unresolved','Original unresolved positions'),('corrected_in','Verified-location records inside affected feature'),('corrected_out','Verified-location records outside affected feature'),('corrected_unresolved','Corrected independently known unresolved positions'))+qualified('Actual original and corrected spatial attribution partitions of same records')
def location_change(b,r):
    for c in ('measurement','rf','spatial'):verify(r,c);eq(r,'measurement',c,*(k for k in names(location_partition()) if k!='qualified'))
    x=r['measurement'];delta=[]
    for n,a0,b0,c0,a1,b1,c1 in zip(*(x[k] for k in ('total','original_in','original_out','original_unresolved','corrected_in','corrected_out','corrected_unresolved'))):
        _require(n>0 and a0+b0+c0==a1+b1+c1==n and (a1+b1)/n>=q(b,'min_resolved_fraction'),'spatial attribution incomplete, sparse or nonconserving')
        delta.append(abs(a0-a1)/n)
    return result(b,[v>=q(b,'classification_shift_fraction') for v in delta],{'mean_affected_feature_share_change':avg(delta,'fraction')})
add('location-error',2,location_change,measurement=location_partition(),rf=location_partition(),spatial=location_partition())
def independent_location(b,r):
    eq(r,'spatial','survey',*names(loc_ids()),'reported_x','reported_y','feature_size')
    d,t=displacement(b,r,'spatial');e,_=displacement(b,r,'survey')
    x=r['spatial'];y=r['survey']
    _require(all((u-v)**2+(i-j)**2<=q(b,'location_agreement_m')**2 for u,v,i,j in zip(x['verified_x'],y['verified_x'],x['verified_y'],y['verified_y'])),'independent verified location positions disagree')
    return result(b,[u>=v**2 and w>=v**2 for u,v,w in zip(d,t,e)],{'mean_independent_squared_displacement':avg(e,'m2')})
add('location-error',3,independent_location,spatial=location(),survey=location())

# Actual longitudinal matched RF and service comparison, no causal attribution.
def spatial_ids():return tokens('resource','area','population','measurement_definition')
def spatial_rf():
    return spatial_ids()+pair('power','p','actual matched reference power')+pair('quality','db','actual matched RF quality')+qualified('Actual same qualified spatial/time comparison population and signal definition')
def spatial_decline(b,r):
    verify(r,'rf');verify(r,'spatial');eq(r,'rf','spatial',*names(spatial_ids()))
    p=diff(r,'rf','power');qv=diff(r,'rf','quality')
    return result(b,[x<=-q(b,'decrement_db') or y<=-q(b,'quality_delta_db') for x,y in zip(p,qv)],
        {'mean_power_change':avg(p,'dB'),'mean_quality_change':avg(qv,'dB')})
add('spatial-deterioration',1,spatial_decline,rf=spatial_rf(),spatial=spatial_ids()+qualified('Actual matched same spatial cells/route segments and eligible cohort'))
def spatial_service(b,r):
    for c in ('rf','spatial','service'):verify(r,c);eq(r,'rf',c,*names(spatial_ids()))
    x=r['service'];_require(all(t>0 and n>0 and a<=t and z<=n for t,n,a,z in zip(x['eligible_reference'],x['eligible_observed'],x['bad_reference'],x['bad_observed'])),'incomplete actual eligible service opportunity ledger')
    s=[z/n-a/t for t,n,a,z in zip(x['eligible_reference'],x['eligible_observed'],x['bad_reference'],x['bad_observed'])]
    return result(b,[v<=-q(b,'quality_delta_db') and w>=q(b,'classification_shift_fraction') for v,w in zip(diff(r,'rf','quality'),s)],{'mean_service_adverse_share_increase':avg(s,'fraction')})
add('spatial-deterioration',2,spatial_service,rf=spatial_rf(),spatial=spatial_ids()+qualified('Actual matched spatial cohort'),service=spatial_ids()+count_fields(*[(k+'_'+s,'Actual distinct '+k+' service opportunities '+s) for k in ('eligible','bad') for s in ('reference','observed')])+qualified('Actual independently acquired matched service cohort'))
def spatial_controls(b,r):
    for c in ('availability','conf','measurement','spatial'):verify(r,c);eq(r,'measurement',c,*names(spatial_ids()))
    comparable=a(r,'measurement','same_semantics')
    return result(b,comparable,{'availability_change_share':m(share(a(r,'availability','state_change'))),
        'configuration_change_share':m(share(a(r,'conf','config_change'))),'environment_change_share':m(share(a(r,'spatial','environment_change')))})
add('spatial-deterioration',3,spatial_controls,
    availability=spatial_ids()+qualified('Actual independently compared site state')+[flag('state_change','Actual availability/site-state change observed')],
    conf=spatial_ids()+qualified('Actual independently compared configuration state')+[flag('config_change','Actual relevant configuration change observed')],
    measurement=spatial_ids()+qualified('Actual independently compared source observation and definitions')+[flag('same_semantics','Actual source and measurement semantics comparable')],
    spatial=spatial_ids()+qualified('Actual independently compared known environment context')+[flag('environment_change','Actual relevant environment change observed')])

# Existing model result pin and uncertainty; signed residual is measured minus predicted.
def model_ids():return tokens('resource','population','measurement_definition','model_artifact','input_version')
# Explicit unit for nonnegative dB uncertainty, not distances.
T['uncertainty']=('dB','bounded_numeric_vector')
def prediction(kind):return model_ids()+[f('predicted',kind,'Actual pinned existing offline model prediction'),f('measured',kind,'Actual matched independent measured quantity'),f('uncertainty','uncertainty','Validated conservative combined prediction/measurement uncertainty bound in dB')]+qualified('Actual matched comparable measured and existing modeled quantity and validated uncertainty')
def residuals(b,r,c):
    verify(r,c);x=r[c]
    _require(all(u>0 for u in x['uncertainty']),'local validated uncertainty bound missing or nonpositive')
    d=[a-p for a,p in zip(x['measured'],x['predicted'])]
    t=[u+q(b,'residual_margin_db') for u in x['uncertainty']]
    return d,t
def coherent(b,d,t,extra=None):
    if extra is None:extra=[True]*len(d)
    p=share([v>=u and a for v,u,a in zip(d,t,extra)]);n=share([v<=-u and a for v,u,a in zip(d,t,extra)])
    return (p>=q(b,'adverse_floor'))!=(n>=q(b,'adverse_floor')),{'mean_signed_residual':avg(d,'dB'),'positive_residual_share':m(p),'negative_residual_share':m(n)}
def prediction_observation(b,r):
    eq(r,'model','rf',*(k for k in names(prediction('p')) if k!='qualified'));verify(r,'model')
    return coherent(b,*residuals(b,r,'rf'))
for slug,kind in (('prediction-power-residual','p'),('prediction-quality-residual','db')):
    add(slug,1,prediction_observation,model=prediction(kind),rf=prediction(kind))
def power_survey(b,r):
    for c in ('rf','spatial','survey'):verify(r,c);eq(r,'rf',c,*names(model_ids()))
    eq(r,'rf','survey','predicted','uncertainty')
    d,t=residuals(b,r,'rf');e,_=residuals(b,r,'survey')
    _require(all(abs(v-w)<=q(b,'survey_tolerance_db') for v,w in zip(d,e)),'independent measured residual does not reconcile')
    return coherent(b,d,t,[(v>=u and w>=u) or (v<=-u and w<=-u) for v,w,u in zip(d,e,t)])
add('prediction-power-residual',2,power_survey,rf=prediction('p'),survey=prediction('p'),spatial=model_ids()+qualified('Actual independent matched geometry and cohort'))
def model_timing():
    return model_ids()+[f('model_offset_ms','ms','Model input time offset in actual reconciled bin'),f('measurement_offset_ms','ms','Actual measurement time offset in same reconciled bin'),flag('inputs_match','Known model input and actual context verified comparable')]+qualified('Actual independently verified model input lineage, measurement semantics and timing')
def timing_check(b,r,c):
    verify(r,c);x=r[c];_require(all(v<=b.criteria['bin_seconds']*1000 for v in x['model_offset_ms']+x['measurement_offset_ms']),'model/measurement timing outside comparison bin')
    return [abs(v-u)<=q(b,'model_time_tolerance_ms') and k for v,u,k in zip(x['model_offset_ms'],x['measurement_offset_ms'],x['inputs_match'])]
def power_controls(b,r):
    eq(r,'measurement','model',*(k for k in names(model_timing()) if k!='qualified'));verify(r,'model')
    prev.prev.align_clock(b,r);eq(r,'measurement','sync','resource')
    return result(b,timing_check(b,r,'measurement'))
add('prediction-power-residual',3,power_controls,model=model_timing(),measurement=model_timing(),sync=prev.prev.clock())
def input_activity():return model_ids()+pair('activity','fraction','actual/model matched normalized activity on eligible common resource population')+qualified('Actual independent applicable resource activity context')
def quality_controls(b,r):
    for c in ('rf','interf','sched'):verify(r,c);eq(r,'rf',c,*names(model_ids()))
    d,t=residuals(b,r,'rf');p=[abs(x)<=q(b,'survey_tolerance_db') for x in diff(r,'rf','wanted')]
    energy_ok=stable(b,r,'interf','undesired');activity_ok=[abs(x)<=q(b,'activity_tolerance_fraction') for x in diff(r,'sched','activity')]
    return coherent(b,d,t,[a and c and e for a,c,e in zip(p,energy_ok,activity_ok)])
add('prediction-quality-residual',2,quality_controls,rf=prediction('db')+pair('wanted','p','predicted and actual independently associated wanted power'),
    interf=model_ids()+pair('undesired','p','matched modeled and independently measured undesired receiver energy')+tokens('calibration','bandwidth')+qualified('Actual calibrated interference with matching bandwidth'),sched=input_activity())
def beam_context():
    return model_ids()+tokens('actual_beam','model_beam','actual_signal','model_signal')+qualified('Actual directly observed applicable beam and signal resource association, not inferred from SSB')
def quality_context(b,r):
    for c in ('beam','measurement','model','sched'):verify(r,c);eq(r,'model',c,*names(model_ids()))
    eq(r,'measurement','model',*(k for k in names(model_timing()) if k!='qualified'))
    eq(r,'beam','model','actual_beam','model_beam','actual_signal','model_signal')
    eq(r,'sched','model','activity_reference','activity_observed')
    x=r['beam'];_require(all(x[k] for k in ('actual_beam','model_beam','actual_signal','model_signal')),'actual beam/resource identity missing')
    return joint(b,timing_check(b,r,'measurement'),[x['actual_beam']==x['model_beam'] and x['actual_signal']==x['model_signal']]*len(a(r,'sched','activity_observed')),
        [abs(v)<=q(b,'activity_tolerance_fraction') for v in diff(r,'sched','activity')])
add('prediction-quality-residual',3,quality_context,beam=beam_context(),measurement=model_timing(),model=model_timing()+tokens('actual_beam','model_beam','actual_signal','model_signal')+pair('activity','fraction','actual and modeled aligned activity'),sched=input_activity())

# One concrete documented geometry-input discrepancy; existing authorized
# offline held-out artifacts only. No inference of a specific cause from residual.
def calibration_observation(b,r):
    for c in ('rf','model','measurement'):verify(r,c);eq(r,'model',c,*names(model_ids()))
    eq(r,'model','rf',*(k for k in names(prediction('p')) if k!='qualified'))
    return coherent(b,*residuals(b,r,'rf'),a(r,'measurement','same_semantics'))
add('model-miscalibration',1,calibration_observation,model=prediction('p'),rf=prediction('p'),measurement=model_ids()+qualified('Actual consistent valid measurement scope')+[flag('same_semantics','Actual independently validated measured and predicted reference definition matches')])
def model_geometry():
    return model_ids()+tokens('antenna','vertical_datum')+[f('model_height','d','Actual antenna height input in existing model artifact'),f('verified_height','d','Actual independently verified antenna height above same datum')]+qualified('Actual independently resolved antenna geometry and model input with common datum')
def geometry_mismatch(b,r):
    for c in ('asset','model','spatial'):verify(r,c);eq(r,'model',c,*names(model_ids()),'antenna','vertical_datum','model_height')
    x=r['asset'];y=r['spatial'];z=r['model']
    _require(all(abs(u-v)<=q(b,'location_agreement_m') and abs(u-w)<=q(b,'location_agreement_m') for u,v,w in zip(x['verified_height'],y['verified_height'],z['verified_height'])),'independent actual geometry evidence disagrees')
    d=[abs(u-v) for u,v in zip(z['model_height'],x['verified_height'])]
    return result(b,[u>=q(b,'geometry_delta_m') for u in d],{'mean_geometry_input_discrepancy':avg(d,'m')})
add('model-miscalibration',2,geometry_mismatch,asset=model_geometry(),model=model_geometry(),spatial=model_geometry())
def holdout():
    return model_ids()+tokens('calibration_population','holdout_population','revised_artifact')+[f('prior_prediction','p','Existing original model prediction on actual held-out samples'),f('revised_prediction','p','Existing offline revised prediction on identical held-out samples'),f('holdout_measured','p','Actual independent held-out measured power'),f('holdout_uncertainty','uncertainty','Actual qualified held-out residual uncertainty')]+qualified('Actual authorized independently verified offline holdout artifact and measurement lineage')
def holdout_check(b,r):
    for c in ('model','rf','measurement'):verify(r,c);eq(r,'model',c,*names(model_ids()))
    eq(r,'model','rf',*(k for k in names(holdout()) if k!='qualified'))
    eq(r,'model','measurement','calibration_population','holdout_population','revised_artifact')
    x=r['model'];_require(x['calibration_population']!=x['holdout_population'] and x['model_artifact']!=x['revised_artifact'],'held-out data/artifact not distinct')
    _require(all(a(r,'measurement','authorized')) and all(a(r,'measurement','disjoint')),'offline evaluation not authorized or held-out independence unverified')
    _require(all(u>0 for u in x['holdout_uncertainty']),'invalid held-out uncertainty')
    before=[m-p for m,p in zip(x['holdout_measured'],x['prior_prediction'])]
    after=[m-p for m,p in zip(x['holdout_measured'],x['revised_prediction'])]
    delta=[abs(u)-abs(v) for u,v in zip(before,after)]
    stable_net=stable(b,r,'rf','network_power')
    t=[u+q(b,'residual_margin_db') for u in x['holdout_uncertainty']]
    improved=[u>=q(b,'holdout_improvement_db') and h for u,h in zip(delta,stable_net)]
    repeat_pos=[u>=v and w>=v and h for u,w,v,h in zip(before,after,t,stable_net)]
    repeat_neg=[u<=-v and w<=-v and h for u,w,v,h in zip(before,after,t,stable_net)]
    return max(share(improved),share(repeat_pos),share(repeat_neg))>=q(b,'adverse_floor'),{'prior_holdout_mae':avg([abs(v) for v in before],'dB'),'revised_holdout_mae':avg([abs(v) for v in after],'dB'),'mean_holdout_mae_improvement':avg(delta,'dB'),'repeat_positive_share':m(share(repeat_pos)),'repeat_negative_share':m(share(repeat_neg))}
add('model-miscalibration',3,holdout_check,model=holdout(),rf=holdout()+pair('network_power','p','actual independent matched network power before and after offline evaluation'),
    measurement=model_ids()+tokens('calibration_population','holdout_population','revised_artifact')+qualified('Actual independent offline artifact provenance')+
    [flag('authorized','Actual offline evaluation authorization independently verified'),flag('disjoint','Actual held-out sample population proven disjoint from calibration data')])

for c,fields in DEFS.items():FIELDS.setdefault(c,{}).update({k:v[:2] for k,v in fields.items()})
for op,codes in GROUPS.items():
    if op in prev.GROUPS:continue
    for c in codes:FIELDS[c].update({op+'_context':('token','token'),op+'_lineage':('token','token'),op+'_complete':('flag','bool')})
TARGETS={**prev.TARGETS,**{('nr.rf.'+s,e):'anomaly' if e=='symptom' else s.replace('-','_')+'_'+k for s in NEW_SLUGS for e,k in [('symptom',''),('e1','observation'),('e2','corroboration'),('e3','discriminator')]}}
REQUIRED={op:{'ctx',*codes} for op,codes in GROUPS.items()}
METRICS={op:'rf_anomaly_observed' if op=='anomaly' else 'rf_'+op for op in GROUPS}
def rows(b,op):
    b.context('current');codes=GROUPS[op];seen=set()
    _paired_context(b,*[(c,op+'_context') for c in codes],phases=('current',))
    fields={c:list(G_FIELDS[op][c]) for c in codes};checks={c:[] for c in codes}
    for c in codes:
        for other in GROUPS:
            if other!=op and other.rsplit('_',1)[0]==op.rsplit('_',1)[0] and c in GROUPS[other]:
                for k in G_FIELDS[op][c]:
                    key=k.removeprefix(op+'_');v=other+'_'+key
                    if v in G_FIELDS[other][c] and key not in ('qualified','confounder','bad'):
                        fields[c].append(v);checks[c].append((k,v))
    for row in _joined_bins(b,'current',codes,op,fields,seen):
        for c,vals in row.items():
            _require(all(vals[x]==vals[y] for x,y in checks[c]),'same-source cross-predicate observation or identity mismatch')
        r={c:{k.removeprefix(op+'_'):list(map(_q,v)) if isinstance(v,list) else v for k,v in vals.items() if k in G_FIELDS[op][c]} for c,vals in row.items()}
        _require(aligned(r)>=b.criteria['min_events'],'insufficient distinct resolved matched observations')
        yield r
def calculate(b,op):
    out=[RULES[op](b,r) for r in rows(b,op)]
    # A coherent signed residual may not reverse in qualified adverse bins.
    signs=set()
    for supported,metrics in out:
        if supported and 'positive_residual_share' in metrics:
            p,n=(metrics[k] for k in ('positive_residual_share','negative_residual_share'))
            signs.add(1 if Fraction(p['numerator'],p['denominator'])>Fraction(n['numerator'],n['denominator']) else -1)
    return sustain(b,[v[0] and len(signs)<=1 for v in out],[v[1] for v in out])
CALCULATORS={**prev.CALCULATORS,**{op:(lambda b,op=op:calculate(b,op)) for op in GROUPS if op not in prev.GROUPS}}
assert set(CALCULATORS)==set(REQUIRED)==set(METRICS)
FAMILY=dict(prev.FAMILY,definition_version='0.20.0',definition_schema='calculation-definition-v047',snapshot_schema='calculation-snapshot-v047',target_map=TARGETS,required_map=REQUIRED,metrics=METRICS,fields=FIELDS,calculators=CALCULATORS)

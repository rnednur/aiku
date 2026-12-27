"""PCI identity, actual beam association, recovery and evidence age.

Independently qualified synthetic observations only. No inference of CSI,
beam events, candidate absence or identity from missing logs or SSB alone.
"""
from fractions import Fraction
from . import calculation_v045 as prev
from .calculation import _require,_q
from .calculation_v038 import q,m,sustain
from .calculation_v029 import _paired_context
from .calculation_v031 import _joined_bins

FIELDS={c:dict(v) for c,v in prev.FIELDS.items()}
T={**prev.T,'ms':('ms','bounded_numeric_vector'),'speed':('m/s','bounded_numeric_vector'),'code':('identity_code','direction_vector')}
DEFS={};GROUPS={**prev.GROUPS};G_FIELDS={**prev.G_FIELDS};RULES={**prev.RULES}
NEW_SLUGS=tuple('pci-collision pci-confusion pci-alias data-beam-mismatch beam-coverage-hole beam-selection beam-switch-instability sudden-blockage beam-failure recovery-no-candidate recovery-attempt-failure csi-aging srs-beam-quality'.split())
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
def same_ids(r,c,d,keys):eq(r,c,d,*keys)
def relation_ids():return tokens('cell_a','cell_b','resource')
def pci_pair():
    return relation_ids()+[f('pci_a','n','Actual independently resolved PCI of cell A'),f('pci_b','n','Actual independently resolved PCI of cell B'),
        f('frequency_a','khz','Actual NR frequency of resolved cell A'),f('frequency_b','khz','Actual NR frequency of resolved cell B')]+qualified('Authoritative independently resolved full identities, PCI, and exact carrier/frequency context')
def pci_equal(r,c):
    x=r[c];verify(r,c);_require(x['cell_a']!=x['cell_b'],'distinct full global identities unresolved')
    _require(all(0<=v<=1007 for v in x['pci_a']+x['pci_b']) and all(v>0 for v in x['frequency_a']+x['frequency_b']),'invalid qualified PCI or frequency')
    return [p==s and u==v for p,s,u,v in zip(x['pci_a'],x['pci_b'],x['frequency_a'],x['frequency_b'])]
add('pci-collision',1,lambda b,r:result(b,pci_equal(r,'topo')),topo=pci_pair())
def footprint():
    return relation_ids()+[flag('observable_a','Actual eligible independently identified cell A observable in matched resource/location'),flag('observable_b','Actual eligible independently identified cell B observable in matched resource/location')]+qualified('Actual measurement opportunity and full identity resolved, not PCI-only')
def pci_overlap(b,r):
    require_matched(r);verify(r,'rf');eq(r,'rf','topo','cell_a','cell_b','resource');eq(r,'rf','spatial','observable_a','observable_b','cell_a','cell_b','resource')
    return joint(b,pci_equal(r,'topo'),a(r,'rf','observable_a'),a(r,'rf','observable_b'))
add('pci-collision',2,pci_overlap,rf=footprint(),spatial=footprint()+point('Matched independently verified overlap locations and times'),topo=pci_pair())
def collision_effect(b,r):
    verify(r,'rf')
    for c in ('access','measurement','service'):verify(r,c);eq(r,'rf',c,'cell_a','cell_b','resource')
    return joint(b,a(r,'rf','observable_a'),a(r,'rf','observable_b'),
                 [x or y or z for x,y,z in zip(a(r,'measurement','ambiguity'),a(r,'access','bad'),a(r,'service','bad'))])
add('pci-collision',3,collision_effect,access=relation_ids()+qualified('Actual complete matched access procedure outcome')+[flag('bad','Independently observed access/identity impact in overlap')],measurement=relation_ids()+qualified('Actual independent resolved observation context')+[flag('ambiguity','Actual observed measurement/identity ambiguity, not missing record')],rf=footprint(),service=relation_ids()+qualified('Actual complete independent eligible service observation')+[flag('bad','Observed eligible service quality impact in overlap')])

def confusion_candidates():return pci_pair()+tokens('source_cell')+[flag('applicable_a','Actual candidate A applicable to verified source-specific target context'),flag('applicable_b','Actual candidate B applicable to source-specific target context')]
def confusion_context(b,r):
    eq(r,'conf','topo',*(k for k in names(confusion_candidates()) if k!='qualified'));verify(r,'conf')
    _require(r['topo']['source_cell'] not in (r['topo']['cell_a'],r['topo']['cell_b']),'source and candidate identities not distinct')
    return joint(b,pci_equal(r,'topo'),a(r,'topo','applicable_a'),a(r,'topo','applicable_b'))
add('pci-confusion',1,confusion_context,conf=confusion_candidates(),topo=confusion_candidates())
def resolution():
    return relation_ids()+tokens('source_cell')+[f('intended_target','code','Actually recorded intended candidate code (1 cell A, 2 cell B)'),f('resolved_target','code','Actual recorded resolution (0 verified ambiguous, 1 A, 2 B—not missing capture)')]+qualified('Complete independent actual target-resolution observation')
def target_mismatch(r,c):
    x=r[c];verify(r,c)
    _require(len({x['source_cell'],x['cell_a'],x['cell_b']})==3 and all(v in (1,2) for v in x['intended_target']),'invalid exact intended target identity')
    return [v!=u for u,v in zip(x['intended_target'],x['resolved_target'])]
def confusion_resolution(b,r):
    eq(r,'measurement','mob',*(x for x in names(resolution()) if x!='qualified'))
    eq(r,'measurement','topo','source_cell','cell_a','cell_b','resource');verify(r,'topo');verify(r,'mob')
    return result(b,target_mismatch(r,'measurement'))
add('pci-confusion',2,confusion_resolution,measurement=resolution(),mob=resolution(),topo=relation_ids()+tokens('source_cell')+qualified('Actual applicable globally resolved neighbor candidates'))
def confusion_effect(b,r):
    verify(r,'access');verify(r,'rf');eq(r,'mob','access','source_cell','cell_a','cell_b','resource');eq(r,'mob','rf','source_cell','cell_a','cell_b','resource')
    return joint(b,target_mismatch(r,'mob'),a(r,'mob','bad'),a(r,'access','bad'),a(r,'rf','qualified_radio'))
add('pci-confusion',3,confusion_effect,access=relation_ids()+tokens('source_cell')+qualified('Actual observed access procedure capture')+[flag('bad','Observed access failure associated with actual target ambiguity')],mob=resolution()+[flag('bad','Actual mobility procedure impact during target ambiguity')],rf=relation_ids()+tokens('source_cell')+qualified('Independent actual matched radio measurements')+[flag('qualified_radio','Relevant desired radio path independently viable, unrelated radio failure excluded')])

def join_counts():
    return relation_ids()+count_fields(('match_count','Distinct actual inventory rows matched by observed insufficient identity join'),('lookup_count','Distinct independently resolved eligible candidate count for those actual lookup keys'))+qualified('Actual complete lookup and authoritative identity inventory')
def alias_observation(b,r):
    verify(r,'measurement');verify(r,'topo');eq(r,'measurement','topo','cell_a','cell_b','resource','match_count','lookup_count')
    x=r['measurement'];_require(x['cell_a']!=x['cell_b'] and all(u<=v for u,v in zip(x['match_count'],x['lookup_count'])),'unresolved or inconsistent original join accounting')
    return joint(b,[v>=2 for v in x['match_count']],x['insufficient_key'])
add('pci-alias',1,alias_observation,measurement=join_counts()+[flag('insufficient_key','Actual lookup uses PCI without sufficient carrier/global identity keys')],topo=join_counts())
def partition():
    return relation_ids()+count_fields(('total','Actual distinct records in matched spatial/identity cohort'),('raw_a','Original matched records attributed to A'),('raw_b','Original matched records attributed to B'),('raw_unresolved','Original distinct unresolved records'),('resolved_a','Reconciled records attributed to full A identity'),('resolved_b','Reconciled records attributed to full B identity'),('unresolved','Reconciled records independently known unresolved, excluded from attribution'))+qualified('Complete independently reconciled original and corrected attribution partitions')
def partition_check(r,c):
    verify(r,c);x=r[c];_require(x['cell_a']!=x['cell_b'],'same global cell identity')
    _require(all(t>0 and u+v+w==t and i+j+k==t for t,u,v,w,i,j,k in zip(*(x[k] for k in ('total','raw_a','raw_b','raw_unresolved','resolved_a','resolved_b','unresolved')))),'identity record counts do not conserve')
    return x
def alias_change(b,r):
    require_matched(r);eq(r,'spatial','topo',*(k for k in names(partition()) if k!='qualified'))
    x=partition_check(r,'spatial');partition_check(r,'topo')
    d=[(abs(u-i)+abs(v-j)+abs(w-k))/(2*t) for t,u,v,w,i,j,k in zip(*(x[k] for k in ('total','raw_a','raw_b','raw_unresolved','resolved_a','resolved_b','unresolved')))]
    return result(b,[v>=q(b,'identity_shift_fraction') for v in d],{'mean_minimum_reassigned_fraction':avg(d,'fraction')})
add('pci-alias',2,alias_change,spatial=partition()+point('Actual matched spatial region and record population'),topo=partition())
def stable_partition():
    return relation_ids()+count_fields(('total','Distinct original record population'),('resolved_a','Distinct records independently resolved to full A identity'),('resolved_b','Distinct records independently resolved to full B identity'),('unresolved','Distinct records explicitly unresolved and excluded'))+qualified('Actual complete stable identity reconciliation')
def alias_recompute(b,r):
    for c in ('measurement','rf','topo'):verify(r,c)
    for c in ('rf','topo'):eq(r,'measurement',c,*(k for k in names(stable_partition()) if k!='qualified'))
    x=r['measurement'];_require(x['cell_a']!=x['cell_b'],'distinct full identities required')
    _require(all(t>0 and i+j+k==t and n==i+j for t,i,j,k,n in zip(x['total'],x['resolved_a'],x['resolved_b'],x['unresolved'],a(r,'rf','quality_count'))),'unresolved rows incorrectly allocated or recomputed quality denominator mismatch')
    return joint(b,x['stable_key'],a(r,'rf','stable_key'),a(r,'measurement','unresolved_excluded'))
add('pci-alias',3,alias_recompute,measurement=stable_partition()+[flag('stable_key','Recomputation actually joins by resolved global identity and carrier'),flag('unresolved_excluded','Unresolved rows explicitly excluded from per-cell result')],rf=stable_partition()+count_fields(('quality_count','Actual count of distinct matched resolved records contributing to recomputed RF quality'))+[flag('stable_key','RF recomputation uses actual stable full identity')],topo=stable_partition())

# SSB and scheduled data evidence have separate signal definitions and
# applicable quality criteria. A viable SSB must not stand in for data CSI.
def assoc():return tokens('cell','ssb_resource','data_resource','ssb_beam','data_beam')
def data_quality():
    return assoc()+[f('ssb_quality','db','Actual observed SSB quality under its documented measurement definition'),f('ssb_floor','db','Applicable independently approved SSB viability criterion'),
        f('data_quality','db','Actual associated scheduled data-resource quality'),f('data_floor','db','Applicable independently approved data-resource viability criterion')]+qualified('Actual separately measured SSB and associated data resource, with matched time and UE')
def data_mismatch(b,r):
    verify(r,'rf');verify(r,'beam');verify(r,'rate')
    eq(r,'rf','beam',*(k for k in names(data_quality()) if k!='qualified'));eq(r,'rf','rate','cell','data_resource','data_beam')
    return joint(b,[x>=y and u<v for x,y,u,v in zip(*(a(r,'rf',k) for k in ('ssb_quality','ssb_floor','data_quality','data_floor')))],[x<y for x,y in zip(a(r,'rate','delivered_rate'),a(r,'rate','rate_floor'))])
add('data-beam-mismatch',1,data_mismatch,beam=data_quality(),rf=data_quality(),rate=tokens('cell','data_resource','data_beam')+[f('delivered_rate','rate','Actual matched delivered scheduled-resource rate'),f('rate_floor','rate','Qualified matched service requirement')]+qualified('Independent actual data delivery and demand opportunity'))
def data_association(b,r):
    for c in ('beam','conf','topo'):verify(r,c)
    for c in ('conf','topo'):eq(r,'beam',c,*names(assoc()))
    x=r['beam'];_require(x['ssb_resource']!=x['data_resource'],'distinct SSB and actual data resource context unverified')
    return joint(b,x['different_context'],a(r,'conf','different_context'),a(r,'topo','different_context'))
assoc_ctx=assoc()+[flag('different_context','Actual independently observed SSB vs scheduled data resource spatial/beam association differs')]+qualified('Actual applicable resource-to-beam association, independently resolved')
add('data-beam-mismatch',2,data_association,beam=assoc_ctx,conf=assoc_ctx,topo=assoc_ctx)
def data_controls(b,r):
    for c in ('demand','interf','measurement','sched'):verify(r,c);eq(r,'measurement',c,'resource')
    allocation=a(r,'sched','allocation_observed');baseline=a(r,'sched','allocation_reference')
    _require(all(x>0 and y>0 for x,y in zip(allocation,baseline)),'no actual scheduled data resource opportunity')
    return joint(b,a(r,'demand','active'),stable(b,r,'interf','undesired'),[abs(x-y)/y<=q(b,'service_stability_fraction') for x,y in zip(allocation,baseline)],inverse(a(r,'measurement','confounder')))
add('data-beam-mismatch',3,data_controls,demand=tokens('resource')+qualified('Matched actual positive offered service demand')+[flag('active','Actual demand active and sufficient during compared service opportunity')],interf=prev.calibrated('undesired','actual matched relevant interference'),measurement=tokens('resource')+qualified('Separate actual SSB and scheduled data measurement semantics resolved')+control('Measurement mismatch alone explains apparent discrepancy'),sched=tokens('resource')+pair('allocation','n','actual comparable scheduled data allocation opportunity')+qualified('Actual applicable scheduling/load context comparable'))

# Coherent hole: no viable measured alternatives only after complete actual
# eligible candidate assessment, with observed good bounding locations.
def candidate_set():
    return tokens('resource','cell','candidate_set')+count_fields(('configured','Distinct applicable configured candidate resources'),('eligible','Distinct configured eligible candidates'),('assessed','Distinct eligible candidates with resolved actual evaluation'),('usable','Distinct assessed candidates confirmed viable'))+qualified('Actual complete applicable candidate ledger, not inferred from absence')
def candidate_ledger(r,c,require_eligible=False):
    verify(r,c);x=r[c]
    _require(all(0<=u<=h==e<=g and g>0 for g,e,h,u in zip(*(x[k] for k in ('configured','eligible','assessed','usable')))),'incomplete or impossible candidate resource accounting')
    if require_eligible:_require(all(v>0 for v in x['eligible']),'no actual measurable eligible candidate opportunity')
    return x['usable']
def gap_positions():
    return [f('distance','d','Actual ordered distinct sampling location distance along a qualified local route')]+point('Matched actual route locations and complete sampling opportunities')+tokens('resource','cell','candidate_set')
def hole(b,r):
    require_matched(r);eq(r,'beam','rf',*(k for k in names(candidate_set()) if k!='qualified'));eq(r,'beam','spatial','resource','cell','candidate_set')
    v=candidate_ledger(r,'beam',True);candidate_ledger(r,'rf',True)
    d=a(r,'spatial','distance');_require(all(0<y-x<=q(b,'max_sampling_gap_m') for x,y in zip(d,d[1:])),'unordered, duplicate or skipped spatial observations')
    # Count only actual bounded zero-viable runs between measured viable locations.
    longest=Fraction(0);start=None
    for i,u in enumerate(v):
        if u==0:
            if start is None:start=i
        elif start is not None:
            if start>0:longest=max(longest,d[i-1]-d[start])
            start=None
    return longest>=q(b,'min_gap_m') and share([x==0 for x in v])>=q(b,'adverse_floor'),{'bounded_zero_viable_extent':m(longest,'m'),'zero_viable_share':m(share([x==0 for x in v]))}
add('beam-coverage-hole',1,hole,beam=candidate_set(),rf=candidate_set(),spatial=gap_positions())
def hole_corroboration(b,r):
    ok,metrics=hole(b,r)
    eq(r,'beam','rf','alternate_assessed','alternate_usable')
    x=r['rf']
    _require(all(a==e-1 and 0<=u<=a and 0<=v-u<=1 for a,e,u,v in zip(x['alternate_assessed'],x['eligible'],x['alternate_usable'],x['usable'])),'incomplete distinct alternate candidate accounting')
    _require(all(a>0 for a in x['alternate_assessed']),'no actual alternate candidate evaluation opportunity')
    return ok,metrics
alternates=count_fields(('alternate_assessed','Actual distinct assessed eligible alternate resources other than primary'),('alternate_usable','Actual distinct viable alternate resources'))
add('beam-coverage-hole',2,hole_corroboration,beam=candidate_set()+alternates,rf=candidate_set()+alternates,spatial=gap_positions())
def hole_controls(b,r):
    require_matched(r)
    for c in ('asset','measurement'):verify(r,c);eq(r,'beam',c,'resource','cell','candidate_set','configured','eligible')
    eq(r,'beam','spatial','resource','cell','candidate_set');candidate_ledger(r,'beam',True)
    _require(a(r,'measurement','assessed')==a(r,'beam','assessed'),'actual independent measurement opportunity count mismatch')
    return joint(b,a(r,'asset','intended'),a(r,'measurement','opportunity'))
candidate_config=tokens('resource','cell','candidate_set')+count_fields(('configured','Distinct verified configured candidate resources'),('eligible','Distinct verified eligible candidates'))+qualified('Actual independently verified candidate set and qualification')
add('beam-coverage-hole',3,hole_controls,asset=candidate_config+[flag('intended','Verified actual antenna/deployment geometry supports applicable intended beam coverage context')],beam=candidate_set(),measurement=candidate_config+count_fields(('assessed','Distinct actual resolved beam measurement opportunities'))+[flag('opportunity','Actual verified measurement opportunity, not unobserved candidates')],spatial=gap_positions())

def beam_ids():return tokens('cell','resource','serving_beam','candidate_beam','signal_type')
def beam_compare():
    return beam_ids()+[f('serving_quality','db','Actual serving data/reference beam quality under same applicable measurement'),f('candidate_quality','db','Actual independently observed eligible candidate quality'),f('serving_floor','db','Qualified applicable serving-quality criterion')]+qualified('Actual distinct matched eligible beam resources and signal type')
def beam_choice(b,r):
    verify(r,'beam');verify(r,'rf');eq(r,'beam','rf',*(k for k in names(beam_compare()) if k!='qualified'))
    x=r['rf'];_require(x['serving_beam']!=x['candidate_beam'],'candidate and serving beam identities not distinct')
    d=[u-v for u,v in zip(x['candidate_quality'],x['serving_quality'])]
    return result(b,[u>=q(b,'beam_margin_db') and s<x for u,s,x in zip(d,x['serving_quality'],x['serving_floor'])],{'mean_candidate_quality_advantage':avg(d,'dB')})
add('beam-selection',1,beam_choice,beam=beam_compare(),rf=beam_compare())
def selection_persistence(b,r):
    verify(r,'beam');verify(r,'conf');eq(r,'beam','conf',*names(beam_ids()))
    _require(r['beam']['serving_beam']!=r['beam']['candidate_beam'],'candidate not distinct')
    x=r['beam'];_require(all(0<=d<=v for d,v in zip(x['serving_persist_ms'],x['candidate_available_ms'])),'actual persistence exceeds observed candidate availability')
    return joint(b,[x>=q(b,'beam_persist_ms') for x in x['serving_persist_ms']],a(r,'conf','eligible'),a(r,'beam','impaired'))
add('beam-selection',2,selection_persistence,beam=beam_ids()+[f('serving_persist_ms','ms','Observed serving choice persisted during actual candidate availability'),f('candidate_available_ms','ms','Actual eligible alternate availability exposure in same interval'),flag('impaired','Actual impaired service persisted')]+qualified('Actual tracked serving choice and candidate availability'),conf=beam_ids()+[flag('eligible','Applicable configuration and actual eligible candidate verified')]+qualified('Actual independent configured/eligible beam association'))
def selection_outcome(b,r):
    for c in ('beam','rf','rate','service'):verify(r,c);eq(r,'beam',c,*names(beam_ids()))
    eq(r,'beam','rf','serving_quality','candidate_quality','serving_floor')
    x=r['rate'];_require(all(v>0 for v in x['candidate_rate']),'no actual observed comparable alternate delivery opportunity')
    d=[u-v for u,v in zip(x['candidate_rate'],x['serving_rate'])]
    return joint(b,[u-v>=q(b,'beam_margin_db') for u,v in zip(a(r,'rf','candidate_quality'),a(r,'rf','serving_quality'))],[v/u>=q(b,'service_stability_fraction') for v,u in zip(d,x['candidate_rate'])],a(r,'service','serving_bad'),a(r,'service','candidate_good'))
add('beam-selection',3,selection_outcome,beam=beam_compare(),rate=beam_ids()+[f('serving_rate','rate','Actual serving beam matched delivered rate'),f('candidate_rate','rate','Actual eligible alternate observed delivered rate in comparable service opportunity')]+qualified('Actual independently observed comparable data delivery, not hypothetical'),rf=beam_compare(),service=beam_ids()+[flag('serving_bad','Actual observed serving service poor'),flag('candidate_good','Actual independently observed comparable alternate service viable')]+qualified('Actual matched alternate service outcome and timing relevant to impairment'))

# Recurring state changes, independent motion/channel conditions and actual
# event-to-impact interval intersections.
def switch_counts():
    return tokens('cell','resource')+pair('switch_count','n','actual distinct beam-state transitions in qualified interval')+pair('exposure','ms','actual matched eligible observation duration')+qualified('Actual independently resolved beam-state transition capture')
def motion():return tokens('cell','resource')+pair('speed','speed','actual independently observed motion speed')+qualified('Comparable verified motion/trajectory cohort')
def variation():return tokens('cell','resource')+pair('variation','db','actual matched radio channel variation statistic')+qualified('Comparable actual channel variation measurement context')
def stable_motion(b,r,c):return [abs(v)<=q(b,'motion_delta_mps') for v in diff(r,c,'speed')]
def switches(b,r):
    for c in ('beam','mob','rf'):verify(r,c);eq(r,'beam',c,'cell','resource')
    x=r['beam'];_require(all(0<v<=b.criteria['bin_seconds']*1000 for v in x['exposure_reference']+x['exposure_observed']),'invalid matched beam observation exposure')
    ref=[1000*n/t for n,t in zip(x['switch_count_reference'],x['exposure_reference'])]
    cur=[1000*n/t for n,t in zip(x['switch_count_observed'],x['exposure_observed'])]
    delta=[v-u for u,v in zip(ref,cur)]
    return result(b,[v>=q(b,'switch_rate_delta') and n>=b.criteria['min_episodes'] and a and z for v,n,a,z in zip(delta,x['switch_count_observed'],stable_motion(b,r,'mob'),stable(b,r,'rf','variation'))],{'mean_switch_rate_increase':avg(delta,'events/s')})
add('beam-switch-instability',1,switches,beam=switch_counts(),mob=motion(),rf=variation())
def interval(label):
    return [f(label+'_start','ms','Actual resolved '+label+' interval start offset in qualified bin'),f(label+'_end','ms','Actual resolved '+label+' interval end offset in qualified bin')]
def interval_values(b,r,c,label):
    x,y=a(r,c,label+'_start'),a(r,c,label+'_end')
    _require(all(0<=u<=v<=b.criteria['bin_seconds']*1000 for u,v in zip(x,y)),'actual interval outside qualified bin or reversed')
    return x,y
def intersection(b,r,c,la,d,lb):
    x,y=interval_values(b,r,c,la);u,v=interval_values(b,r,d,lb)
    return [max(0,min(j,l)-max(i,k))/(l-k) if l>k else Fraction(0) for i,j,k,l in zip(x,y,u,v)]
def switching_impact(b,r):
    for c in ('beam','ctrl','rate'):verify(r,c);eq(r,'beam',c,'cell','resource')
    u=intersection(b,r,'beam','transition','ctrl','control_gap');v=intersection(b,r,'beam','transition','rate','data_gap')
    return result(b,[max(x,y)>=q(b,'adverse_floor') for x,y in zip(u,v)],{'mean_control_gap_overlap':avg(u,'fraction'),'mean_data_gap_overlap':avg(v,'fraction')})
add('beam-switch-instability',2,switching_impact,beam=tokens('cell','resource')+interval('transition')+qualified('Actual independently resolved beam transition interval'),ctrl=tokens('cell','resource')+interval('control_gap')+qualified('Actual independent control-quality gap interval; zero-duration means resolved no gap'),rate=tokens('cell','resource')+interval('data_gap')+qualified('Actual independent payload delay/degradation gap interval'))
def switching_controls(b,r):
    for c in ('mob','rf','spatial'):verify(r,c);eq(r,'mob',c,'cell','resource')
    return joint(b,stable_motion(b,r,'mob'),stable(b,r,'rf','variation'),inverse(a(r,'spatial','confounder')))
add('beam-switch-instability',3,switching_controls,mob=motion(),rf=variation(),spatial=tokens('cell','resource')+qualified('Independent verified trajectory/geometry context')+control('Actual trajectory change or normal adaptation explains observed switching'))

# Abrupt blockage requires actually observed drop and subsequent recovery
# within bounded sampling intervals, not a modeled beam or absent report.
def path_trace():
    return tokens('cell','resource','path','signal_type')+[f('sample_time','seconds','Ordered distinct actual power sample time within qualified bin'),f('path_power','p','Actual measured desired beam/reference power on resolved same path')]+qualified('Actual complete calibrated path measurements')
def blocked(b,r):
    verify(r,'beam');verify(r,'rf');eq(r,'beam','rf',*(k for k in names(path_trace()) if k!='qualified'))
    x=r['rf'];t=x['sample_time'];v=x['path_power']
    _require(all(0<=k<b.criteria['bin_seconds'] for k in t) and all(0<y-x<=q(b,'max_episode_gap_s') for x,y in zip(t,t[1:])),'unordered, duplicate or skipped path measurements')
    falls=[u-w for u,w in zip(v,v[1:])]
    abrupt=[i for i,z in enumerate(falls) if z>=q(b,'decrement_db') and any(abs(k-v[i])<=q(b,'survey_tolerance_db') for k in v[i+2:])]
    return len(abrupt)>=1,{'bounded_drop_recovery_count':m(len(abrupt),'count'),'largest_adjacent_drop':m(max(0,max(falls)),'dB')}
add('sudden-blockage',1,blocked,beam=path_trace(),rf=path_trace())
def blockage_geometry(b,r):
    require_matched(r)
    for c in ('asset','beam'):verify(r,c)
    eq(r,'asset','beam','cell','resource','path','obstruction');eq(r,'asset','spatial','cell','resource','path','obstruction')
    return joint(b,a(r,'asset','obstruction'))
path_context=tokens('cell','resource','path')+[flag('obstruction','Actual independently established transient relevant path obstruction or observed alternate-path evidence in matched time')]+qualified('Actual resolved path geometry/evidence and timing')
add('sudden-blockage',2,blockage_geometry,asset=path_context,beam=path_context,spatial=path_context+point('Actual independently matched location and obstruction timing'))
def blockage_controls(b,r):
    verify(r,'interf');verify(r,'measurement');eq(r,'interf','measurement','resource')
    return joint(b,stable(b,r,'interf','undesired'),[v>=q(b,'decrement_db') for v in [-x for x in diff(r,'measurement','desired')]],inverse(a(r,'measurement','confounder')))
add('sudden-blockage',3,blockage_controls,interf=prev.calibrated('undesired','actual matched undesired receiver energy'),measurement=tokens('resource')+energy('desired','independent actual desired path power before/during observed blockage')+qualified('Actual matched calibrated beam/resource context')+control('Actual changed measurement semantics accounts for apparent drop'))

# Recovery and failure ledgers require positive actual monitored opportunities.
def failure_counts():
    return tokens('cell','resource','event_context')+count_fields(('monitored','Distinct applicable monitored beam failure opportunities'),('detected','Distinct actual observed beam failure detections'),('triggered','Distinct actual observed applicable recovery triggers associated with detections'))+qualified('Complete authorized actual trace capture of applicable events')
def failure_mask(r,c):
    verify(r,c);x=r[c]
    _require(all(0<=t<=d<=n and n>0 for n,d,t in zip(x['monitored'],x['detected'],x['triggered'])),'unresolved or inconsistent beam failure/trigger accounting')
    return [v>0 for v in x['detected']]
def failure(b,r):
    eq(r,'beam','ctrl',*(k for k in names(failure_counts()) if k!='qualified'));verify(r,'ctrl')
    return result(b,failure_mask(r,'beam'))
add('beam-failure',1,failure,beam=failure_counts(),ctrl=failure_counts())
def failure_impact(b,r):
    for c in ('beam','ctrl','rate','service'):verify(r,c);eq(r,'beam',c,'cell','resource','event_context')
    e=failure_mask(r,'beam')
    u=intersection(b,r,'beam','failure','ctrl','control_gap');v=intersection(b,r,'beam','failure','rate','data_gap');w=intersection(b,r,'beam','failure','service','service_gap')
    return result(b,[a and max(x,y)>=q(b,'adverse_floor') and z>=q(b,'adverse_floor') for a,x,y,z in zip(e,u,v,w)],{'mean_service_gap_overlap':avg(w,'fraction')})
add('beam-failure',2,failure_impact,beam=failure_counts()+interval('failure'),ctrl=tokens('cell','resource','event_context')+interval('control_gap')+qualified('Actual independent control service gap'),rate=tokens('cell','resource','event_context')+interval('data_gap')+qualified('Actual independent data service gap'),service=tokens('cell','resource','event_context')+interval('service_gap')+qualified('Actual independent service impact interval'))
def failure_controls(b,r):
    for c in ('beam','conf','ctrl','mob','rf'):verify(r,c);eq(r,'beam',c,'cell','resource','event_context')
    eq(r,'beam','ctrl',*(k for k in names(failure_counts()) if k!='qualified'))
    return joint(b,failure_mask(r,'beam'),a(r,'conf','applicable'),[x<y for x,y in zip(a(r,'rf','link_quality'),a(r,'rf','link_floor'))],inverse(a(r,'mob','confounder')))
event_ids=tokens('cell','resource','event_context')
add('beam-failure',3,failure_controls,beam=failure_counts(),conf=event_ids+[flag('applicable','Actual monitored resource configuration applicable to observed failure')]+qualified('Independent actual monitored-resource configuration'),ctrl=failure_counts(),mob=event_ids+qualified('Actual independent mobility/RLF event context')+control('Independent RLF or ordinary adaptation/report explains event'),rf=event_ids+[f('link_quality','db','Actual monitored beam link quality'),f('link_floor','db','Applicable independently documented quality criterion')]+qualified('Actual qualified monitored resource measurement'))

def recovery_event():return [flag('recovery','Actual authorized independently verified applicable recovery event')]+tokens('event_context')
def no_candidate(b,r):
    verify(r,'ctrl');eq(r,'beam','ctrl','resource','cell','candidate_set','event_context','recovery')
    v=candidate_ledger(r,'beam')
    return joint(b,a(r,'beam','recovery'),[x==0 for x in v])
add('recovery-no-candidate',1,no_candidate,beam=candidate_set()+recovery_event(),ctrl=tokens('resource','cell','candidate_set')+recovery_event()+qualified('Actual complete authorized recovery event trace'))
def no_candidate_measure(b,r):
    eq(r,'beam','rf',*(k for k in names(candidate_set()) if k!='qualified'));v=candidate_ledger(r,'beam',True);candidate_ledger(r,'rf',True)
    return joint(b,[x==0 for x in v])
add('recovery-no-candidate',2,no_candidate_measure,beam=candidate_set(),rf=candidate_set())
def candidate_eligibility(b,r):
    for c in ('cap','conf'):verify(r,c);eq(r,'beam',c,'resource','cell','candidate_set','configured','eligible')
    candidate_ledger(r,'beam')
    return joint(b,a(r,'cap','applicable'),a(r,'conf','applicable'))
add('recovery-no-candidate',3,candidate_eligibility,beam=candidate_set(),cap=candidate_config+[flag('applicable','Actual UE candidate/feature eligibility evaluated')],conf=candidate_config+[flag('applicable','Actual applicable configured monitored candidate set verified')])

def attempt_counts():
    return tokens('resource','cell','candidate_set','event_context')+count_fields(('attempts','Distinct actual applicable recovery attempts'),('completed','Distinct actual completed attempts'),('failed','Distinct actual resolved failed attempts including qualified elapsed missing completion'),('pending','Distinct attempts not yet resolved before qualified deadline'),('unresolved','Distinct attempts with incomplete capture/unknown outcome'))+qualified('Actual complete authorized applicable recovery trace with documented deadline')
def attempt_rate(r,c):
    verify(r,c);x=r[c]
    _require(all(n==u+v+w+k and w==k==0 for n,u,v,w,k in zip(*(x[k] for k in ('attempts','completed','failed','pending','unresolved')))),'unresolved, pending or inconsistent recovery outcomes')
    return [v/n if n else Fraction(0) for n,v in zip(x['attempts'],x['failed'])]
def usable_attempt(b,r):
    for c in ('conf','ctrl'):verify(r,c);eq(r,'beam',c,'resource','cell','candidate_set','event_context')
    eq(r,'beam','conf','configured','eligible');eq(r,'beam','ctrl','attempts')
    v=candidate_ledger(r,'beam',True)
    return joint(b,[x>0 for x in v],[x>0 for x in a(r,'beam','attempts')])
add('recovery-attempt-failure',1,usable_attempt,beam=candidate_set()+tokens('event_context')+count_fields(('attempts','Distinct actual applicable recovery attempts')),conf=candidate_config+tokens('event_context'),ctrl=tokens('resource','cell','candidate_set','event_context')+count_fields(('attempts','Distinct actual independently verified recovery attempts'))+qualified('Actual complete applicable attempt trace'))
def unsuccessful_attempt(b,r):
    eq(r,'beam','ctrl',*(k for k in names(attempt_counts()) if k!='qualified'));attempt_rate(r,'beam')
    v=attempt_rate(r,'ctrl')
    return result(b,[x>=q(b,'adverse_floor') for x in v],{'mean_resolved_attempt_failure_share':avg(v,'fraction')})
add('recovery-attempt-failure',2,unsuccessful_attempt,beam=attempt_counts(),ctrl=attempt_counts())
def attempt_controls(b,r):
    for c in ('measurement','sched'):verify(r,c);eq(r,'ctrl',c,'resource','cell','candidate_set','event_context','attempts')
    prev.align_clock(b,r);eq(r,'ctrl','sync','resource')
    x=attempt_rate(r,'ctrl');start,end=interval_values(b,r,'ctrl','attempt')
    _require(all(n==0 or v-u>=deadline>0 for n,u,v,deadline in zip(a(r,'ctrl','attempts'),start,end,a(r,'ctrl','deadline_ms'))),'attempt capture did not extend through applicable completion deadline')
    return joint(b,[v>=q(b,'adverse_floor') for v in x],a(r,'sched','opportunity'),a(r,'measurement','candidate_usable'))
attempt_identity=tokens('resource','cell','candidate_set','event_context')+count_fields(('attempts','Distinct actual matched recovery attempts'))+qualified('Complete independent actual attempt context and capture')
add('recovery-attempt-failure',3,attempt_controls,ctrl=attempt_counts()+interval('attempt')+[f('deadline_ms','ms','Actual documented applicable elapsed completion deadline for observed attempt')],measurement=attempt_identity+[flag('candidate_usable','Actual usable applicable candidate independently verified')],sched=attempt_identity+[flag('opportunity','Actual applicable UL/control/recovery resource opportunity observed')],sync=prev.clock())

# CSI age is only evaluable with direct evidence-to-use timestamps/lineage.
def ages():
    return tokens('resource','cell','report_context')+[f(k,'ms',desc) for k,desc in [
        ('measure_reference','Actual matched reference evidence measurement time'),('report_reference','Actual matched reference report time'),('use_reference','Actual matched reference use time'),
        ('measure_observed','Actual affected evidence measurement time'),('report_observed','Actual affected report time'),('use_observed','Actual affected use time')]]+qualified('Actual independently resolved CSI/evidence report-to-use lineage')
def age_values(b,r,c):
    verify(r,c);x=r[c];out=[]
    for s in ('reference','observed'):
        a0,a1,a2=(x[k+'_'+s] for k in ('measure','report','use'))
        _require(all(0<=u<=v<=w<=b.criteria['bin_seconds']*1000 for u,v,w in zip(a0,a1,a2)),'invalid actual measurement/report/use ordering or interval')
        out.append([w-u for u,w in zip(a0,a2)])
    return out
def age_delta(b,r,c):
    ref,obs=age_values(b,r,c);return [v-u for u,v in zip(ref,obs)]
def csi_age(b,r):
    eq(r,'rf','sched',*(k for k in names(ages()) if k!='qualified'));age_values(b,r,'sched')
    d=age_delta(b,r,'rf')
    return result(b,[v>=q(b,'csi_age_delta_ms') for v in d],{'mean_evidence_age_increase':avg(d,'ms')})
add('csi-aging',1,csi_age,rf=ages(),sched=ages())
def age_quality(b,r):
    eq(r,'rf','sched',*(k for k in names(ages()) if k!='qualified'));eq(r,'beam','rf','resource','cell','report_context','error_reference','error_observed');verify(r,'beam')
    d=age_delta(b,r,'rf');age_values(b,r,'sched')
    x=r['rf'];_require(all(v>=0 for v in x['error_reference']+x['error_observed']),'invalid absolute observed quality/prediction error')
    return joint(b,[v>=q(b,'csi_age_delta_ms') for v in d],[v>=q(b,'quality_delta_db') for v in diff(r,'rf','error')],stable(b,r,'beam','variation'))
error_fields=pair('error','db','actual absolute matched quality/prediction discrepancy')
add('csi-aging',2,age_quality,beam=tokens('resource','cell','report_context')+error_fields+pair('variation','db','actual matched channel variation')+qualified('Actual associated beam/resource quality error and comparable variability'),rf=ages()+error_fields,sched=ages())
def age_controls(b,r):
    for c in ('measurement','interf','mob'):verify(r,c);eq(r,'measurement',c,'resource')
    prev.align_clock(b,r);eq(r,'measurement','sync','resource')
    d=age_delta(b,r,'measurement')
    return joint(b,[v>=q(b,'csi_age_delta_ms') for v in d],stable_motion(b,r,'mob'),stable(b,r,'interf','undesired'),inverse(a(r,'measurement','confounder')))
add('csi-aging',3,age_controls,interf=prev.calibrated('undesired','actual matched receiver interference'),measurement=ages()+control('Actual time/definition mismatch invalidates CSI age comparison'),mob=motion(),sync=prev.clock())

# Sounding-to-data requires actual applicable SRS opportunity ledger and
# separately qualified SRS/PUSCH metrics, never a nominal configuration alone.
def sound_counts():
    return tokens('resource','cell','srs_resource')+count_fields(('expected','Actual applicable configured eligible SRS receive opportunities'),('observed','Distinct actual observed valid sounding receive opportunities'),('verified_missing','Distinct independently verified absent sounding receives on actual monitored opportunities'),('degraded','Distinct actual observed degraded/nonrepresentative sounding receives'))+qualified('Actual complete applicable sounding monitoring')
def sounding_ledger(r,c):
    verify(r,c);x=r[c];_require(all(e>0 and n+k==e and d<=n for e,n,k,d in zip(x['expected'],x['observed'],x['verified_missing'],x['degraded'])),'incomplete or inconsistent sounding opportunity accounting')
    return [(k+d)/e for e,k,d in zip(x['expected'],x['verified_missing'],x['degraded'])]
def sounding(b,r):
    verify(r,'conf');eq(r,'conf','sound','resource','cell','srs_resource','expected')
    p=sounding_ledger(r,'sound')
    return result(b,[v>=q(b,'adverse_floor') for v in p],{'mean_verified_sounding_deficit':avg(p,'fraction')})
add('srs-beam-quality',1,sounding,conf=tokens('resource','cell','srs_resource')+count_fields(('expected','Actual applicable configured eligible SRS opportunity count'))+qualified('Actual independently verified SRS resource applicability'),sound=sound_counts())
def sound_data():
    return tokens('resource','cell','srs_resource','pusch_resource','beam_context')+[f('srs_quality','db','Actual measured SRS receive quality'),f('srs_floor','db','Qualified actual SRS reference criterion'),f('pusch_quality','db','Actual matched PUSCH receive quality'),f('pusch_floor','db','Qualified actual PUSCH criterion')]+qualified('Actual independently measured and associated SRS and PUSCH resource/beam context')
def sounding_discrepancy(b,r):
    for c in ('sound','beam','rf','sched'):verify(r,c);eq(r,'sound',c,'resource','cell','srs_resource','pusch_resource','beam_context')
    for c in ('beam','rf'):eq(r,'sound',c,'srs_quality','srs_floor','pusch_quality','pusch_floor')
    _require(r['sound']['srs_resource']!=r['sound']['pusch_resource'],'distinct actual SRS/PUSCH context unverified')
    x=r['sound'];d=[p-q-(s-t) for s,t,p,q in zip(x['srs_quality'],x['srs_floor'],x['pusch_quality'],x['pusch_floor'])]
    return result(b,[abs(v)>=q(b,'quality_delta_db') and ((s<t and p>=u) or (p<u and s>=t)) for v,s,t,p,u in zip(d,x['srs_quality'],x['srs_floor'],x['pusch_quality'],x['pusch_floor'])],{'mean_conditioned_quality_margin_difference':avg(d,'dB')})
add('srs-beam-quality',2,sounding_discrepancy,beam=sound_data(),rf=sound_data(),sound=sound_data(),sched=tokens('resource','cell','srs_resource','pusch_resource','beam_context')+qualified('Actual matched SRS and PUSCH scheduling/resource association'))
def sounding_controls(b,r):
    for c in ('interf','power','sched'):verify(r,c);eq(r,'sched',c,'resource')
    prev.align_clock(b,r);eq(r,'sync','sched','resource')
    x=r['power'];_require(all(v<=u for v,u in zip(x['tx_power'],x['tx_limit'])),'observed UE transmit power exceeds applicable limit')
    margins=[u-v for v,u in zip(x['tx_power'],x['tx_limit'])]
    return joint(b,stable(b,r,'interf','undesired'),[v>=q(b,'ul_power_margin_db') and p>=q(b,'ul_power_margin_db') for v,p in zip(margins,x['phr'])],a(r,'sched','opportunity'))
add('srs-beam-quality',3,sounding_controls,interf=prev.calibrated('undesired','actual matched receive interference'),power=tokens('resource')+[f('tx_power','p','Actual matched UE transmit power'),f('tx_limit','p','Actual applicable transmit limit'),f('phr','db','Actual applicable UE power headroom')]+qualified('Actual matched independently resolved UE power context'),sched=tokens('resource')+qualified('Actual matched SRS and data resource timing opportunity')+[flag('opportunity','Actual applicable resource opportunity verified')],sync=prev.clock())

for c,fields in DEFS.items():FIELDS.setdefault(c,{}).update({k:v[:2] for k,v in fields.items()})
for op,codes in GROUPS.items():
    if op in prev.GROUPS:continue
    for c in codes:FIELDS[c].update({op+'_context':('token','token'),op+'_lineage':('token','token'),op+'_complete':('flag','bool')})
TARGETS={**prev.TARGETS,**{('nr.rf.'+s,e):'anomaly' if e=='symptom' else s.replace('-','_')+'_'+k for s in NEW_SLUGS for e,k in [('symptom',''),('e1','observation'),('e2','corroboration'),('e3','discriminator')]}}
REQUIRED={op:{'ctx',*codes} for op,codes in GROUPS.items()}
METRICS={op:'rf_anomaly_observed' if op=='anomaly' else 'rf_'+op for op in GROUPS}
def rows(b,op):
    if op.startswith(('data_beam_mismatch_','csi_aging_')):_require(b.scope['direction']=='DL','requires actual affected DL SSB/data or CSI evidence scope')
    if op.startswith('srs_beam_quality_'):_require(b.scope['direction']=='UL','requires actual affected UL sounding/data scope')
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
    return sustain(b,[v[0] for v in out],[v[1] for v in out])
CALCULATORS={**prev.CALCULATORS,**{op:(lambda b,op=op:calculate(b,op)) for op in GROUPS if op not in prev.GROUPS}}
assert set(CALCULATORS)==set(REQUIRED)==set(METRICS)
FAMILY=dict(prev.FAMILY,definition_version='0.19.0',definition_schema='calculation-definition-v046',snapshot_schema='calculation-snapshot-v046',target_map=TARGETS,required_map=REQUIRED,metrics=METRICS,fields=FIELDS,calculators=CALCULATORS)

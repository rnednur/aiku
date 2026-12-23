"""Qualified synthetic UL receiver, control and temporal evidence.

Distinct populations and complete resolved outcomes are upstream inputs;
no raw event joining, timer inference, operational actions or causal claims.
"""
from . import calculation_v035 as prev
from .calculation import _require, _ratio, _q
from .calculation_v029 import _paired_context
from .calculation_v031 import _joined_bins

FIELDS={k:dict(v) for k,v in prev.FIELDS.items()}
CALC_PREFIX=prev.CALC_PREFIX
# op: (exact sources, outcome source, observation population, adverse outcome,
#     comparison mode). In comparisons A is affected and B is matched control.
SPECS={
 'branch_asymmetry':(('asset','beam','rf'),'rf','distinct paired calibrated receive branch occasions under identical beam and UE geometry','verified abnormal branch-relative quality beyond independently approved applicable calibration limit','share'),
 'combining_loss_align':(('asset','beam','rf','sched'),'sched','distinct matched transmissions under affected branch and independent healthy branch strata, with calibrated combining gain and matched format, geometry and interference','confirmed failed decode under the qualified combining-gain comparison','contrast'),
 'sul_expected_unused':(('cap','conf','sched'),'sched','distinct eligible opportunities with actual supported, applicable and intended SUL selection under affected link conditions','confirmed SUL not selected or used despite independently established intended selection','share'),
 'sul_link_comparison':(('cap','paths','power','rf'),'paths','distinct actual comparable transmissions on selected and alternative SUL paths, with independently calibrated UL received quality, effective power margin and exact supported configuration','confirmed failed useful UL delivery on the matched path','contrast'),
 'secondary_leg_event':(('mob','paths','rate'),'rate','distinct eligible observation intervals containing verified secondary-leg loss or routing cessation versus matched retained-leg intervals','confirmed missing useful UL delivery with complete follow-up','contrast'),
 'cg_opportunity_gap':(('conf','demand','sched'),'sched','distinct independently expected applicable configured-grant occasions with actual new UL backlog, effective activation and eligibility resolved','confirmed unusable or unavailable configured-grant occasion','share'),
 'cg_demand_alignment':(('conf','demand','rate','sched'),'rate','distinct matched backlogged intervals with unavailable versus usable configured grant, actual activation and dynamic fallback grants accounted for','confirmed missing useful payload delivery despite backlog and all fallback grants accounted for','contrast'),
 'control_pressure':(('ctrl','sched'),'ctrl','distinct relevant UL scheduling requests with independently resolved applicable PDCCH search-space, candidate and aggregation requirements','confirmed inability to allocate a suitable control candidate under actual resource occupancy','share'),
 'grant_control_deferral':(('ctrl','demand','sched'),'sched','distinct matched backlogged dynamic scheduling opportunities with scarce versus available applicable control resources','confirmed grant deferral after actual scheduler follow-up with resource eligibility resolved','contrast'),
 'monitoring_gap_align':(('ctrl','demand'),'ctrl','distinct independently verified pending dynamic-UL-demand opportunities under actual applicable monitoring state and active-time rules','confirmed unavailable relevant PDCCH monitoring occasion','share'),
 'burst_resume_monitoring':(('ctrl','demand','rate','sched'),'rate','distinct matched bursts with continuous backlog during unavailable versus restored monitoring, actual dynamic grants and unchanged queue arrival accounted for','confirmed absent useful dynamically scheduled delivery','contrast'),
 'meas_gap_overlap':(('conf','ctrl','sched'),'sched','distinct otherwise usable serving UL opportunities with resolved effective configured and actual applicable measurement-gap timing','confirmed unavailable because of an overlapping actual applicable measurement gap','share'),
 'meas_gap_cost':(('ctrl','demand','rate','sched'),'rate','distinct matched backlogged serving-UL intervals inside versus outside actual applicable measurement gaps, with other scheduling constraints matched','confirmed missing useful payload delivery','contrast'),
 'mobility_gap':(('mob','rate','sched'),'sched','distinct matched eligible transmission opportunities during verified mobility procedure versus non-procedure intervals','confirmed missing actual eligible UL opportunity with complete follow-up','contrast'),
 'interruption_cost':(('demand','mob','rate'),'rate','distinct equal-duration matched continuously backlogged intervals during verified mobility interruption versus non-interrupted delivery','unique useful payload bytes at the matched delivery boundary','payload'),
 'harq_process_occupancy':(('demand','harq'),'harq','distinct applicable HARQ scheduling opportunities with independently verified available new UL payload and resolved process state','confirmed all applicable new-data process resources occupied by outstanding work','share'),
 'new_data_process_block':(('harq','sched'),'sched','distinct matched eligible new-data scheduling opportunities with all applicable HARQ processes occupied versus with a usable process','confirmed deferred new-data scheduling with actual follow-up and matched remaining constraints','contrast'),
}
GROUPS={op:s[0] for op,s in SPECS.items()}
GROUPS['secondary_leg_prior_payload']=('paths','rate')
DEFS={}
def _field(code,name,unit,kind,desc):
    DEFS.setdefault(code,{})[name]=(unit,kind,desc)
for op,(codes,outcome,population,adverse,mode) in SPECS.items():
    strata=('a',) if mode=='share' else ('a','b')
    for code in codes:
        for stratum in strata:
            _field(code,op+'_'+stratum+'_eligible','count','int',
                   'Independent reconciled count of '+population+'; '+('affected stratum' if stratum=='a' else 'matched control stratum')+'. Actual identity, applicability and completeness qualified.')
    for stratum in strata:
        for suffix,description in (('adverse',adverse),('other','All other resolved distinct eligible outcomes'),('unresolved','Unresolved or ambiguous distinct eligible outcomes')):
            _field(outcome,op+'_'+stratum+'_'+suffix,'count','int',
                   description+'; '+population+'.' if mode!='payload' or suffix!='adverse' else 'Distinct eligible intervals with observed delivery outcome, including confirmed zero.')
        if mode=='payload':
            _field(outcome,op+'_'+stratum+'_bytes','byte','int','Unique useful payload bytes over the exact independently matched equal-duration eligible intervals, including observed zero; no duplicate bytes.')
    if mode=='payload':
        for code in codes:
            _field(code,op+'_interval_ms','ms','num','Identical independently reconciled actual positive duration per matched eligible interval, with qualified exposure and complete delivery follow-up.')
# Numeric corroboration of branch and link comparisons, not merely a flag.
for code,name,desc in (
 ('rf','branch_asymmetry_difference_db','Calibrated absolute pairwise receive branch disparity, after independent geometry and beam matching.'),
 ('rf','combining_loss_align_a_gain_db','Calibrated actual effective combining gain on affected branch context.'),
 ('rf','combining_loss_align_b_gain_db','Calibrated actual effective combining gain on independently matched healthy branch context.'),
 ('rf','sul_link_comparison_a_sinr_db','Calibrated actual selected UL path received SINR, matched to observed transmissions.'),
 ('rf','sul_link_comparison_b_sinr_db','Calibrated actual alternative SUL received SINR, same matched comparison convention.'),
 ('power','sul_link_comparison_a_margin_db','Actual effective selected-path TX power margin, not stale PHR.'),
 ('power','sul_link_comparison_b_margin_db','Actual effective alternative SUL TX power margin, independently qualified.')):
    _field(code,name,'dB','rsrp',desc)
# Separate reconciliation for loss of a material prior leg contribution.
for code in ('paths','rate'):
    for name,unit,kind,desc in (
      ('leg_identity','token','token','Exact previously contributing lost secondary UL data path identity, verified routing boundary.'),
      ('leg_seconds','s','num','Equal positive actual matched baseline/current active exposure seconds.'),
      ('leg_total_bytes','byte','int','Distinct total useful payload bytes across all UL paths, deduplicated at same delivery boundary.'),
      ('leg_secondary_bytes','byte','int','Distinct useful payload bytes contributed by exact secondary leg, without double counting.'),
      ('leg_surviving_bytes','byte','int','Distinct useful payload contribution of surviving path(s).'),
      ('leg_unresolved_bytes','byte','int','Unresolved or ambiguous payload attribution bytes.')):
        _field(code,'secondary_'+name,unit,kind,desc)
for code,fields in DEFS.items():
    FIELDS.setdefault(code,{}).update({k:v[:2] for k,v in fields.items()})
for group,codes in GROUPS.items():
    for code in codes:
        FIELDS[code].update({group+'_context':('token','token'),group+'_lineage':('token','token'),group+'_complete':('flag','bool')})
BY_UNIT={
 'receiver-branch':('branch_asymmetry','combining_loss_align','demand_present'),
 'supplementary-uplink':('sul_expected_unused','sul_link_comparison','demand_present'),
 'secondary-leg-loss':('secondary_leg_event','secondary_leg_prior_payload','demand_present'),
 'configured-grant-gap':('cg_opportunity_gap','cg_demand_alignment','actual_ue_backlog'),
 'pdcch-pressure':('control_pressure','grant_control_deferral','actual_ue_backlog','prb_headroom'),
 'drx-monitoring':('monitoring_gap_align','burst_resume_monitoring','actual_ue_backlog'),
 'measurement-gap':('meas_gap_overlap','meas_gap_cost','actual_ue_backlog'),
 'mobility-interruption':('mobility_gap','interruption_cost','demand_present'),
 'harq-process-stall':('harq_process_occupancy','new_data_process_block','actual_ue_backlog'),
}
TARGETS={**prev.TARGETS,**{('nr.ul.'+slug,'symptom' if i==0 else 'e'+str(i)):op
 for slug,ops in BY_UNIT.items() for i,op in enumerate(('throughput_drop',*ops))}}
REQUIRED={**prev.REQUIRED,**{op:{'ctx',*codes} for op,codes in GROUPS.items()}}
METRICS={**prev.METRICS,**{op:'ul_'+op for op in GROUPS}}

def _group(b,name,fields,phases=('current',)):
    codes=GROUPS[name]
    b.context(*phases,baseline_normal='baseline' in phases)
    _paired_context(b,*[(c,name+'_context') for c in codes],phases=phases)
    seen=set()
    return [list(_joined_bins(b,p,codes,name,fields,seen)) for p in phases]

def _population(b,op):
    codes,outcome,population,adverse,mode=SPECS[op]
    fields={c:list(DEFS[c].keys() & {f for f in DEFS[c] if f.startswith(op+'_')}) for c in codes}
    # Sort required field names for deterministic diagnostics.
    fields={c:sorted(v) for c,v in fields.items()}
    strata=('a',) if mode=='share' else ('a','b')
    flags=[];details=[]
    for row in _group(b,op,fields)[0]:
        values=[];exposures=[]
        for s in strata:
            prefix=op+'_'+s+'_'
            n=row[outcome][prefix+'eligible']
            _require(n>=b.criteria['min_events_per_bin'] and all(row[c][prefix+'eligible']==n for c in codes),
                     op+' independent eligible population mismatch or insufficient observations')
            r=row[outcome];bad,other,unknown=(r[prefix+k] for k in ('adverse','other','unresolved'))
            _require(unknown==0 and bad+other==n,op+' incomplete or inconsistent distinct outcome partition')
            if mode=='payload':
                interval=row[outcome][op+'_interval_ms']
                _require(interval>0 and all(row[c][op+'_interval_ms']==interval for c in codes) and bad==n,
                         op+' interval duration or delivery outcome coverage unresolved')
                exposure=n*interval;exposures.append(exposure)
                values.append(_ratio(8000*r[prefix+'bytes'],exposure,'matched active delivery duration'))
            else:
                values.append(_ratio(bad,n,op+' resolved adverse share',bounded=True))
        if mode=='share':
            score=values[0];limit=_q(b.criteria['temporal_adverse_share_floor'])
            detail={'affected_adverse_share':prev._m(score)}
        elif mode=='contrast':
            score=values[0]-values[1];limit=_q(b.criteria['temporal_adverse_excess_floor'])
            detail={'affected_adverse_share':prev._m(values[0]),'control_adverse_share':prev._m(values[1]),'adverse_excess':prev._m(score)}
        else:
            _require(exposures[0]==exposures[1] and values[1]>0,op+' unequal matched exposure or zero reference delivery')
            score=_ratio(values[1]-values[0],values[1],'matched control delivery rate')
            limit=_q(b.criteria['temporal_payload_drop_floor'])
            detail={'affected_rate':prev._m(values[0],'bit/s'),'control_rate':prev._m(values[1],'bit/s'),'relative_payload_rate_drop':prev._m(score)}
        corroborates=True
        if op=='branch_asymmetry':
            v=row['rf'][op+'_difference_db'];prev._vec(b,v)
            _require(len(v)==row[outcome][op+'_a_eligible'] and all(x>=0 for x in v),
                     'branch disparity sample population or calibration convention mismatch')
            measured=sum(_q(x)>=_q(b.criteria['branch_disparity_db']) for x in v)
            _require(measured==row[outcome][op+'_a_adverse'],'branch numeric disparity and adverse partition mismatch')
        elif op in ('combining_loss_align','sul_link_comparison'):
            suffix='gain_db' if op=='combining_loss_align' else 'sinr_db'
            a,c=(row['rf'][op+'_'+s+'_'+suffix] for s in ('a','b'));prev._vec(b,a,c)
            _require(len(a)==row[outcome][op+'_a_eligible'] and len(c)==row[outcome][op+'_b_eligible'],
                     'numeric corroboration and observation population mismatch')
            delta=prev._med(c)-prev._med(a)
            corroborates=delta>=_q(b.criteria['temporal_link_difference_db'])
            detail['matched_quality_improvement']=prev._m(delta,'dB')
            if op=='sul_link_comparison':
                p,q=(row['power'][op+'_'+s+'_margin_db'] for s in ('a','b'));prev._vec(b,p,q,a,c)
                corroborates=corroborates and prev._med(q)>=prev._med(p)
                detail['matched_power_margin_change']=prev._m(prev._med(q)-prev._med(p),'dB')
        flags.append(score>=limit and corroborates);details.append(detail)
    return prev._sustain(b,flags,details,'qualified_population_comparison')

def _secondary(b):
    op='secondary_leg_prior_payload';fields={c:sorted(k for k in DEFS[c] if k.startswith('secondary_leg_')) for c in GROUPS[op]}
    current,baseline=_group(b,op,fields,prev.PHASES)
    flags=[];details=[];ident=set()
    for cur,base in zip(current,baseline):
        totals=[]
        for row in (cur,base):
            p,r=row['paths'],row['rate']
            _require(all(p[k]==r[k] for k in fields['paths']),'independent leg payload accounting mismatch')
            ident.add(p['secondary_leg_identity'])
            sec,total,leg,surv,unknown=(p['secondary_leg_'+k] for k in ('seconds','total_bytes','secondary_bytes','surviving_bytes','unresolved_bytes'))
            _require(sec>0 and unknown==0 and total==leg+surv,'secondary path payload partition or exposure unresolved')
            totals.append((sec,total,leg,surv))
        cs,ct,cl,cv=totals[0];bs,bt,bl,bv=totals[1]
        _require(cs==bs and bt>0,'matched leg active duration or baseline payload unresolved')
        prior=_ratio(bl,bt,'prior secondary leg payload share',bounded=True)
        _require(bl>0,'no positive reference secondary payload')
        uncompensated=_ratio(bt-ct,bl,'uncompensated prior leg contribution')
        flags.append(prior>=_q(b.criteria['secondary_prior_share_floor']) and cl==0 and uncompensated>=_q(b.criteria['secondary_uncompensated_floor']))
        details.append({'prior_secondary_share':prev._m(prior),'current_secondary_bytes':prev._m(cl,'byte'),'uncompensated_prior_contribution':prev._m(uncompensated)})
    _require(len(ident)==1,'secondary path identity changed')
    return prev._sustain(b,flags,details,'secondary_leg_payload_accounting')

CALCULATORS={**prev.CALCULATORS,**{op:(lambda b,op=op:_population(b,op)) for op in SPECS},'secondary_leg_prior_payload':_secondary}
FAMILY=dict(prev.FAMILY,definition_version='0.9.0',definition_schema='calculation-definition-v036',snapshot_schema='calculation-snapshot-v036',
            target_map=TARGETS,required_map=REQUIRED,metrics=METRICS,fields=FIELDS,calculators=CALCULATORS)

"""Transport, policy, offered load and measurement-quality evidence.

Only prequalified synthetic normalized observations are accepted. No probes,
policy enforcement, raw packet joins, or operational authorization are executed.
"""
from statistics import median

from . import calculation as base
from . import calculation_v029 as shared
from . import calculation_v031 as prev
from .calculation import _require, _q, _ratio, _metric, _fraction_true
from .calculation_v029 import _paired_context, _compare, PHASES

FIELDS={k:dict(v) for k,v in prev.FIELDS.items()}
# Each group has independent cross-source join identities and qualification.
GROUPS={
    'nru':('flow','paths'),
    'transport_loss':('flow','paths','transport'),
    'feedback':('demand','flow'),
    'underfeed':('demand','flow','sched'),
    'policy':('flow','paths','qos','rate'),
    'upstream':('app','demand','flow','paths','transport'),
    'ordinary':('ctx','app','demand'),
    'transfer':('ctx','app','paths','rate','rf','demand','sched'),
    'reported_kpi':('measurement','rate'),
    'independent_kpi':('measurement','rate'),
    'cohort':('cap','demand','rate','rf'),
}
for prefix,codes in GROUPS.items():
    for code in codes:
        FIELDS.setdefault(code,{}).update({prefix+'_context':('token','token'),prefix+'_lineage':('token','token'),
                                           prefix+'_complete':('flag','bool')})
FIELDS['flow'].update({
    'nru_sent':('count','int'),'nru_received':('count','int'),'nru_confirmed_lost':('count','int'),
    'nru_unresolved':('count','int'),
    'transport_loss_sent':('count','int'),'transport_loss_confirmed':('count','int'),
    'feedback_requested_bps':('bit/s','num'),'feedback_eligible_samples':('count','int'),
    'feedback_rate_field_valid':('flag','bool'),
    'underfed_backlogged_seconds':('s','num'),
    'policy_offered_bytes':('bytes','int'),'policy_admitted_bytes':('bytes','int'),
    'policy_observed_seconds':('s','num'),'policy_limited_seconds':('s','num'),
    'upstream_arrived_bytes':('bytes','int'),'upstream_observed_seconds':('s','num'),
})
FIELDS['transport'].update({
    'transport_sent':('count','int'),'transport_received':('count','int'),
    'transport_confirmed_lost':('count','int'),'transport_unresolved':('count','int'),
    'upstream_delay_ms':('ms','ms_samples'),'upstream_sent_packets':('count','int'),
    'upstream_received_packets':('count','int'),'upstream_lost_packets':('count','int'),
    'upstream_unresolved_packets':('count','int'),
})
FIELDS['paths'].update({
    'nru_effective_path':('flag','bool'),'transport_effective_path':('flag','bool'),
    'policy_flow_class':('token','token'),'policy_scope_member':('flag','bool'),
    'upstream_nonradio_path':('flag','bool'),
    'transfer_same_path':('flag','bool'),
})
FIELDS['demand'].update({
    'feedback_expected_bps':('bit/s','num'),
    'underfeed_upstream_backlogged_seconds':('s','num'),
    'upstream_offered_bytes':('bytes','int'),'upstream_observed_seconds':('s','num'),
    'ordinary_offered_bytes':('bytes','int'),'ordinary_eligible_seconds':('s','num'),
    'ordinary_backlogged_seconds':('s','num'),
    'transfer_eligible_seconds':('s','num'),'transfer_backlogged_seconds':('s','num'),
    'cohort_active_seconds':('s','bounded_numeric_vector'),
})
FIELDS['sched'].update({
    'underfeed_eligible_backlogged_seconds':('s','num'),
    'underfed_with_headroom_seconds':('s','num'),
    'transfer_allocated_prb_symbols':('prb_symbol','int'),'transfer_available_prb_symbols':('prb_symbol','int'),
})
FIELDS['qos'].update({
    'policy_rule_kind':('token','token'),'policy_flow_class':('token','token'),
    'policy_authorized':('flag','bool'),'policy_effective_active':('flag','bool'),
    'policy_rate_bps':('bit/s','num'),
})
FIELDS['app'].update({
    'upstream_controlled_authorized':('flag','bool'),'upstream_sent_bytes':('bytes','int'),
    'upstream_observed_seconds':('s','num'),
    'ordinary_offered_bytes':('bytes','int'),'ordinary_eligible_seconds':('s','num'),
    'transfer_authorized_recorded':('flag','bool'),'transfer_delivered_bytes':('bytes','int'),
    'transfer_observed_seconds':('s','num'),
})
FIELDS['rate'].update({
    'policy_admitted_bytes':('bytes','int'),'policy_observed_seconds':('s','num'),
    'transfer_delivered_bytes':('bytes','int'),'transfer_observed_seconds':('s','num'),
    'transfer_eligible_samples':('count','int'),
    'independent_payload_definition':('token','token'),'independent_time_definition':('token','token'),
    'independent_bytes':('bytes','int'),'independent_seconds':('s','num'),'independent_samples':('count','int'),
    'cohort_bytes':('bytes','bounded_numeric_vector'),'cohort_seconds':('s','bounded_numeric_vector'),
    'cohort_samples':('count','integer_vector'),
})
FIELDS['rf'].update({'transfer_rf_matched':('flag','bool'),'cohort_radio_matched':('flag','bool')})
FIELDS['cap'].update({'cohort_definition_matched':('flag','bool')})
FIELDS['measurement'].update({
    'reported_payload_definition':('token','token'),'reported_time_definition':('token','token'),
    'reported_filter_definition':('token','token'),'reported_aggregation_definition':('token','token'),
    'reported_reset_definition':('token','token'),'reported_granularity_seconds':('s','num'),
    'independent_payload_definition':('token','token'),'independent_time_definition':('token','token'),
    'independent_method_distinct':('flag','bool'),
})
NEW_BY_UNIT={
    'transport-loss':('throughput_drop','nru_sequence_loss','transport_loss_high','sustained_demand'),
    'transport-flow-control':('throughput_drop','nru_feedback_rate_low','du_buffer_underfed','prb_headroom','sustained_demand'),
    'qos-ambr':('throughput_drop','qos_rate_cap_active','non_gbr_flow','prb_headroom','sustained_demand'),
    'qos-mfbr':('throughput_drop','gbr_mfbr_active','gbr_flow','prb_headroom','sustained_demand'),
    'upstream-bottleneck':('throughput_drop','upstream_arrivals_low','upstream_path_impairment','prb_headroom','sustained_demand'),
    'application-limited':('throughput_drop','offered_load_low','controlled_transfer_normal','application_prb_headroom'),
    'measurement-artifact':('throughput_drop','counter_definition_changed','independent_kpi_normal'),
    'cohort-mix':('throughput_drop','cohort_mix_changed','within_cohort_stable'),
}
TARGETS=dict(prev.TARGETS)
for slug,ops in NEW_BY_UNIT.items():
    for i,op in enumerate(ops):
        TARGETS['nr.dl.'+slug,'symptom' if not i else f'e{i}']=op
REQUIRED={**prev.REQUIRED,
    'nru_sequence_loss':{'ctx','flow','paths'},'transport_loss_high':{'ctx','flow','paths','transport'},
    'nru_feedback_rate_low':{'ctx','demand','flow'},'du_buffer_underfed':{'ctx','demand','flow','sched'},
    'qos_rate_cap_active':{'ctx','flow','qos','rate'},'gbr_mfbr_active':{'ctx','flow','qos','rate'},
    'non_gbr_flow':{'ctx','paths','qos'},'gbr_flow':{'ctx','paths','qos'},
    'upstream_arrivals_low':{'app','ctx','demand','flow','paths'},'upstream_path_impairment':{'app','ctx','paths','transport'},
    'offered_load_low':{'app','ctx','demand'},'controlled_transfer_normal':{'app','ctx','paths','rate','rf'},
    'application_prb_headroom':{'ctx','demand','sched'},'counter_definition_changed':{'ctx','measurement'},
    'independent_kpi_normal':{'ctx','measurement','rate'},
    'cohort_mix_changed':{'cap','ctx','demand','rate','rf'},'within_cohort_stable':{'cap','ctx','demand','rate','rf'},
}
METRICS={**prev.METRICS,**{key:key for key in REQUIRED if key not in prev.REQUIRED},
         'application_prb_headroom':'prb_headroom'}


def _group(b,phase,prefix,codes,fields,seen,phases=PHASES):
    """Pinned source group only. Complete input and unique per-bin join identity."""
    _paired_context(b,*[(c,prefix+'_context') for c in codes],phases=phases)
    return prev._joined_bins(b,phase,codes,prefix,fields,seen)


def _loss_counts(sent,received,lost,unresolved,minimum):
    _require(sent>=minimum and unresolved==0 and sent==received+lost,
             'incomplete, insufficient or unreconciled distinct packet outcomes')
    return sent,lost


def _loss_change(b,values,key,floor_key):
    cur,ref=values
    increased,details=_compare(cur,ref,_q(b.criteria[key]))
    floor=_q(b.criteria[floor_key])
    # Qualified negative evidence needs both a non-elevated and non-material result.
    material=cur>=floor
    _require(increased==material,'absolute loss level and matched-reference increase disagree')
    return increased and material,{**details,'current_loss_floor':_metric(floor,'fraction')}


def _nru_loss(b):
    b.context(*PHASES,baseline_normal=True)
    fields={'flow':['nru_sent','nru_received','nru_confirmed_lost','nru_unresolved'],
            'paths':['nru_effective_path']}
    seen=set();rates=[]
    for p in PHASES:
        sent=lost=0
        for row in _group(b,p,'nru',('flow','paths'),fields,seen):
            f=row['flow'];_require(row['paths']['nru_effective_path'],'actual NR-U leg unresolved')
            n,k=_loss_counts(f['nru_sent'],f['nru_received'],f['nru_confirmed_lost'],f['nru_unresolved'],
                             b.criteria['min_events_per_bin'])
            sent+=n;lost+=k
        rates.append(_ratio(lost,sent,'qualified distinct NR-U sequence transmissions',bounded=True))
    return _loss_change(b,rates,'nru_loss_increase','nru_loss_floor')


def _transport_loss(b):
    b.context(*PHASES,baseline_normal=True)
    fields={'flow':['transport_loss_sent','transport_loss_confirmed'],'paths':['transport_effective_path'],
            'transport':['transport_sent','transport_received','transport_confirmed_lost','transport_unresolved']}
    seen=set();rates=[]
    for p in PHASES:
        sent=lost=0
        for row in _group(b,p,'transport_loss',('flow','paths','transport'),fields,seen):
            f,t=row['flow'],row['transport']
            _require(row['paths']['transport_effective_path'] and f['transport_loss_sent']==t['transport_sent'] and
                     f['transport_loss_confirmed']==t['transport_confirmed_lost'],
                     'transport path or independent distinct packet identities/outcomes do not reconcile')
            n,k=_loss_counts(t['transport_sent'],t['transport_received'],t['transport_confirmed_lost'],
                             t['transport_unresolved'],b.criteria['min_events_per_bin'])
            sent+=n;lost+=k
        rates.append(_ratio(lost,sent,'qualified distinct transport packets',bounded=True))
    return _loss_change(b,rates,'transport_loss_increase','transport_loss_floor')


def _feedback_low(b):
    b.context('current')
    _,_,backlogged=base._backlog(b)
    _require(_fraction_true(backlogged)>=_q(b.criteria['sustained_bin_fraction']),'insufficient independently qualified backlog')
    fields={'demand':['feedback_expected_bps'],'flow':['feedback_requested_bps','feedback_eligible_samples','feedback_rate_field_valid']}
    deficits=[];threshold=_q(b.criteria['feedback_deficit'])
    for row in _group(b,'current','feedback',('demand','flow'),fields,set(),('current',)):
        f=row['flow'];d=row['demand']
        _require(f['feedback_rate_field_valid'] and f['feedback_eligible_samples']>=b.criteria['min_events_per_bin'] and
                 d['feedback_expected_bps']>0,'actual requested rate or approved expected backlogged rate unavailable')
        deficits.append(1-_ratio(f['feedback_requested_bps'],d['feedback_expected_bps'],'expected rate'))
    fraction=_fraction_true([active and v>=threshold for active,v in zip(backlogged,deficits)])
    return fraction>=_q(b.criteria['sustained_bin_fraction']),{'per_bin_rate_deficit':[_metric(v,'fraction') for v in deficits],
        'qualified_low_feedback_bin_fraction':_metric(fraction,'fraction')}


def _du_underfed(b):
    b.context('current')
    b.matched('sched',['resource_definition'],('current',))
    _,_,backlogged=base._backlog(b)
    _require(_fraction_true(backlogged)>=_q(b.criteria['sustained_bin_fraction']),'insufficient independently qualified backlog')
    fields={'demand':['underfeed_upstream_backlogged_seconds','backlogged_bearer_seconds'],
            'flow':['underfed_backlogged_seconds'],
            'sched':['underfeed_eligible_backlogged_seconds','underfed_with_headroom_seconds',
                     'available_prb_symbols','allocated_prb_symbols']}
    fractions=[]
    for row in _group(b,'current','underfeed',('demand','flow','sched'),fields,set(),('current',)):
        d,f,s=row['demand'],row['flow'],row['sched'];den=d['underfeed_upstream_backlogged_seconds']
        _require(0<den<=d['backlogged_bearer_seconds'] and den==s['underfeed_eligible_backlogged_seconds'] and
                 s['underfed_with_headroom_seconds']<=f['underfed_backlogged_seconds']<=den,
                 'DU underfeed, upstream backlog or simultaneous radio opportunity accounting conflicts')
        headroom=1-_ratio(s['allocated_prb_symbols'],s['available_prb_symbols'],'eligible DL resources',bounded=True)
        ratio=_ratio(s['underfed_with_headroom_seconds'],den,'upstream backlog exposure',bounded=True)
        fractions.append((ratio,headroom))
    fraction=_fraction_true([active and f>=_q(b.criteria['underfeed_fraction_floor']) and h>=_q(b.criteria['prb_headroom_floor'])
                             for active,(f,h) in zip(backlogged,fractions)])
    return fraction>=_q(b.criteria['sustained_bin_fraction']),{
        'per_bin_underfed_with_headroom_fraction':[_metric(f,'fraction') for f,h in fractions],
        'qualified_underfed_bin_fraction':_metric(fraction,'fraction')}


AMBR={'synthetic-session-ambr','synthetic-ue-ambr'}
MFBR={'synthetic-flow-mfbr'}
CLASS={'synthetic-non-gbr','synthetic-gbr'}


def _policy_metadata(b):
    q=b.matched('qos',['policy_rule_kind','policy_flow_class','policy_authorized',
                       'policy_effective_active','policy_rate_bps'],('current',))
    _require(q['policy_rule_kind'] in AMBR|MFBR|{'synthetic-no-cap'} and q['policy_flow_class'] in CLASS,
             'applicable policy kind or flow class not decoded')
    kind=q['policy_rule_kind'];active=q['policy_effective_active'];rate=q['policy_rate_bps']
    _require((kind!='synthetic-no-cap' or (not active and rate==0)) and (not active or rate>0),
             'effective rule and provisioned rate inconsistent')
    _require(not active or q['policy_authorized'],'active rule authorization not established')
    _require((kind not in AMBR or q['policy_flow_class']=='synthetic-non-gbr') and
             (kind not in MFBR or q['policy_flow_class']=='synthetic-gbr'),
             'rule type contradicts applicable QoS class')
    return q


def _cap_active(b,kinds):
    b.context('current')
    q=_policy_metadata(b)
    fields={'flow':['policy_offered_bytes','policy_admitted_bytes','policy_observed_seconds','policy_limited_seconds'],
            'rate':['policy_admitted_bytes','policy_observed_seconds'],'qos':[]}
    eligible=q['policy_rule_kind'] in kinds and q['policy_effective_active']
    fraction=[];admitted=[];limited=[]
    for row in _group(b,'current','policy',('flow','qos','rate'),fields,set(),('current',)):
        f,r=row['flow'],row['rate'];seconds=f['policy_observed_seconds']
        _require(seconds>=_q(b.criteria['policy_min_observed_seconds']) and seconds==r['policy_observed_seconds'] and
                 f['policy_admitted_bytes']==r['policy_admitted_bytes']<=f['policy_offered_bytes'] and
                 f['policy_limited_seconds']<=seconds,'independent same-boundary policy enforcement accounting disagrees')
        _require(q['policy_effective_active'] or f['policy_limited_seconds']==0,
                 'enforcement engagement reported without effective rule')
        offered=_ratio(8*f['policy_offered_bytes'],seconds,'offered policy scope time')
        actual=_ratio(8*f['policy_admitted_bytes'],seconds,'admitted policy scope time')
        engaged=_ratio(f['policy_limited_seconds'],seconds,'qualified enforcement exposure',bounded=True)
        admitted.append(actual);limited.append(engaged)
        cap=q['policy_rate_bps']
        # An applicable active rule alone is not proof that it constrained traffic.
        fraction.append(eligible and offered>=cap*(1+_q(b.criteria['policy_offered_margin'])) and
            abs(actual-cap)<=cap*_q(b.criteria['policy_plateau_tolerance']) and engaged>=_q(b.criteria['policy_engaged_fraction_floor']))
    sustained=_fraction_true(fraction)
    return sustained>=_q(b.criteria['sustained_bin_fraction']),{
        'rule_kind':q['policy_rule_kind'],'effective_active':q['policy_effective_active'],
        'policy_rate':_metric(q['policy_rate_bps'],'bit/s'),'admitted_bps_per_bin':[_metric(v,'bit/s') for v in admitted],
        'engaged_fraction_per_bin':[_metric(v,'fraction') for v in limited],
        'qualified_enforcement_bin_fraction':_metric(sustained,'fraction')}


def _policy_class(b,kinds,flow_class):
    b.context('current')
    q=_policy_metadata(b);matches=[]
    fields={'paths':['policy_flow_class','policy_scope_member'],'qos':[]}
    for row in _group(b,'current','policy',('paths','qos'),fields,set(),('current',)):
        p=row['paths']
        _require(p['policy_flow_class']==q['policy_flow_class'],'effective flow and policy class disagree')
        matches.append(p['policy_scope_member'] and p['policy_flow_class']==flow_class and
                       q['policy_rule_kind'] in kinds and q['policy_authorized'] and q['policy_rate_bps']>0)
    return all(matches),{'qualified_scope_membership':all(matches),'rule_kind':q['policy_rule_kind']}


def _upstream_arrivals(b):
    b.context('current')
    fields={'app':['upstream_controlled_authorized','upstream_sent_bytes','upstream_observed_seconds'],
            'demand':['upstream_offered_bytes','upstream_observed_seconds'],
            'flow':['upstream_arrived_bytes','upstream_observed_seconds'],'paths':['upstream_nonradio_path']}
    _,_,backlogged=base._backlog(b)
    _require(_fraction_true(backlogged)>=_q(b.criteria['sustained_bin_fraction']),'independent sustained demand not established')
    deficits=[]
    for row in _group(b,'current','upstream',('app','demand','flow','paths'),fields,set(),('current',)):
        a,d,f,p=(row[k] for k in ('app','demand','flow','paths'))
        _require(a['upstream_controlled_authorized'] and p['upstream_nonradio_path'] and
                 0<a['upstream_observed_seconds']==d['upstream_observed_seconds']==f['upstream_observed_seconds'] and
                 0<a['upstream_sent_bytes']==d['upstream_offered_bytes']>=f['upstream_arrived_bytes'],
                 'sender and ingress eligible unique payload intervals/path not reconciled')
        deficits.append(1-_ratio(f['upstream_arrived_bytes'],a['upstream_sent_bytes'],'sender offered distinct payload',bounded=True))
    fraction=_fraction_true([active and v>=_q(b.criteria['upstream_arrival_deficit']) for active,v in zip(backlogged,deficits)])
    return fraction>=_q(b.criteria['sustained_bin_fraction']),{'per_bin_arrival_deficit':[_metric(v,'fraction') for v in deficits],
        'qualified_deficit_bin_fraction':_metric(fraction,'fraction')}


def _upstream_impairment(b):
    b.context(*PHASES,baseline_normal=True)
    fields={'app':['upstream_controlled_authorized'],'paths':['upstream_nonradio_path'],
            'transport':['upstream_delay_ms','upstream_sent_packets','upstream_received_packets',
                         'upstream_lost_packets','upstream_unresolved_packets']}
    medians=[];rates=[];seen=set()
    for p in PHASES:
        samples=[];sent=lost=0
        for row in _group(b,p,'upstream',('app','paths','transport'),fields,seen):
            t=row['transport'];d=t['upstream_delay_ms']
            _require(row['app']['upstream_controlled_authorized'] and row['paths']['upstream_nonradio_path'] and
                     len(d)>=b.criteria['min_wait_samples_per_bin'],'qualified sender-to-RAN nonradio latency observations unavailable')
            n,k=_loss_counts(t['upstream_sent_packets'],t['upstream_received_packets'],t['upstream_lost_packets'],
                t['upstream_unresolved_packets'],b.criteria['min_events_per_bin'])
            _require(len(d)<=t['upstream_received_packets'],'delay sample count exceeds eligible delivered packets')
            sent+=n;lost+=k;samples.extend(map(_q,d))
        medians.append(median(samples));rates.append(_ratio(lost,sent,'upstream transport packets',bounded=True))
    delay,dd=_compare(*medians,_q(b.criteria['upstream_delay_increase_ms']),'ms')
    loss,ld=_compare(*rates,_q(b.criteria['upstream_loss_increase']))
    return delay or loss,{'delay':dd,'loss':ld}


def _offered_low(b):
    b.context(*PHASES,baseline_normal=True)
    fields={'app':['ordinary_offered_bytes','ordinary_eligible_seconds'],
            'demand':['ordinary_offered_bytes','ordinary_eligible_seconds','ordinary_backlogged_seconds']}
    rates=[];low=[];seen=set()
    for p in PHASES:
        byte=seconds=0
        for row in _group(b,p,'ordinary',('ctx','app','demand'),fields,seen):
            a,d=row['app'],row['demand']
            _require(a['ordinary_offered_bytes']==d['ordinary_offered_bytes'] and
                0<a['ordinary_eligible_seconds']==d['ordinary_eligible_seconds'] and
                d['ordinary_backlogged_seconds']<=d['ordinary_eligible_seconds'],
                'ordinary offered load and backlog exposure disagree')
            byte+=a['ordinary_offered_bytes'];seconds+=a['ordinary_eligible_seconds']
            if p=='current':
                low.append(_ratio(d['ordinary_backlogged_seconds'],d['ordinary_eligible_seconds'],'ordinary backlog',bounded=True)
                    <=_q(b.criteria['ordinary_backlog_max']))
        rates.append(_ratio(8*byte,seconds,'ordinary exposure')/10**6)
    down,details=_compare(*rates,_q(b.criteria['offered_load_drop']),'Mbit/s',decrease=True,relative=True)
    quiet=_fraction_true(low)
    return down and quiet>=_q(b.criteria['sustained_bin_fraction']),{**details,'qualified_low_backlog_bin_fraction':_metric(quiet,'fraction')}


def _transfer_normal(b):
    b.context(*PHASES,baseline_normal=True)
    fields={'ctx':['ordinary_lineage','ordinary_complete'],
            'app':['transfer_authorized_recorded','transfer_delivered_bytes','transfer_observed_seconds'],
            'paths':['transfer_same_path'],'rate':['transfer_delivered_bytes','transfer_observed_seconds','transfer_eligible_samples'],
            'rf':['transfer_rf_matched']}
    rates=[];seen=set()
    for p in PHASES:
        byte=seconds=0
        for row in _group(b,p,'transfer',('ctx','app','paths','rate','rf'),fields,seen):
            a,r=row['app'],row['rate'];_distinct_transfer(row['ctx'])
            _require(a['transfer_authorized_recorded'] and row['paths']['transfer_same_path'] and row['rf']['transfer_rf_matched'] and
               a['transfer_delivered_bytes']==r['transfer_delivered_bytes'] and
               0<a['transfer_observed_seconds']==r['transfer_observed_seconds'] and
               r['transfer_eligible_samples']>=b.criteria['min_eligible_samples_per_bin'],
               'prior authorized comparable controlled transfer not independently qualified')
            byte+=r['transfer_delivered_bytes'];seconds+=r['transfer_observed_seconds']
        rates.append(_ratio(8*byte,seconds,'controlled transfer exposure')/10**6)
    drop=_ratio(rates[1]-rates[0],rates[1],'controlled transfer reference')
    return drop<=_q(b.criteria['transfer_normal_drop_max']),{'current_goodput':_metric(rates[0],'Mbit/s'),
        'baseline_goodput':_metric(rates[1],'Mbit/s'),'relative_drop':_metric(drop,'fraction')}


def _distinct_transfer(c):
    _require(c['ordinary_complete'] and c['ordinary_lineage']!=c['transfer_lineage'],
             'ordinary and controlled transfer observations not explicitly disjoint')


def _application_headroom(b):
    b.context('current')
    b.matched('sched',['resource_definition'],('current',))
    fields={'ctx':['ordinary_lineage','ordinary_complete'],
            'demand':['transfer_eligible_seconds','transfer_backlogged_seconds'],
            'sched':['transfer_allocated_prb_symbols','transfer_available_prb_symbols']}
    fractions=[];active=[]
    for row in _group(b,'current','transfer',('ctx','demand','sched'),fields,set(),('current',)):
        d,s=row['demand'],row['sched'];_distinct_transfer(row['ctx'])
        active.append(_ratio(d['transfer_backlogged_seconds'],d['transfer_eligible_seconds'],
                             'controlled transfer eligible backlog',bounded=True)>=_q(b.criteria['backlog_time_fraction_floor']))
        fractions.append(_ratio(s['transfer_allocated_prb_symbols'],s['transfer_available_prb_symbols'],
                                'controlled transfer resource eligibility',bounded=True))
    _require(_fraction_true(active)>=_q(b.criteria['sustained_bin_fraction']),'insufficient qualified controlled-transfer backlog')
    return shared._headroom(b,fractions,'prb_headroom_floor',active)


REPORTED=['reported_payload_definition','reported_time_definition','reported_filter_definition',
          'reported_aggregation_definition','reported_reset_definition','reported_granularity_seconds']


def _counter_change(b):
    b.context(*PHASES,baseline_normal=True)
    b.matched('measurement',['reported_kpi_context'])
    definitions=[];seen=set()
    for p in PHASES:
        rows=b.values('measurement',p,['reported_kpi_lineage','reported_kpi_complete',*REPORTED])
        for row in rows:
            _require(row['reported_kpi_complete'] and row['reported_kpi_lineage'] not in seen and
                     row['reported_granularity_seconds']>0,'incomplete/duplicated KPI metadata or invalid granularity')
            seen.add(row['reported_kpi_lineage'])
        definitions.append(b.matched('measurement',REPORTED,(p,)))
    changed=[field for field in REPORTED if definitions[0][field]!=definitions[1][field]]
    return bool(changed),{'changed_metadata_fields':changed}


def _independent_normal(b):
    b.context(*PHASES,baseline_normal=True)
    # The reported ratio here is an apparent numeric comparison only. The
    # shared throughput symptom still rejects incompatible definitions.
    _paired_context(b,('measurement','independent_kpi_context'),('rate','independent_kpi_context'))
    _paired_context(b,('measurement','reported_kpi_context'),('rate','reported_kpi_context'))
    fields=['independent_payload_definition','independent_time_definition']
    for c in ('measurement','rate'):
        b.matched(c,fields)
    _require(b.matched('measurement',fields)==b.matched('rate',fields),'independent KPI semantics differ across sources')
    apparent=[];independent=[];seen_report=set();seen_independent=set()
    for p in PHASES:
        meta=b.values('measurement',p,['reported_payload_definition','reported_time_definition',
             'independent_method_distinct','reported_kpi_lineage','reported_kpi_complete',
             'independent_kpi_lineage','independent_kpi_complete'])
        rate=b.values('rate',p,['payload_definition','time_definition','reported_kpi_lineage','reported_kpi_complete',
             'independent_kpi_lineage','independent_kpi_complete','independent_bytes','independent_seconds','independent_samples'])
        byte=seconds=0
        for m,r in zip(meta,rate):
            for prefix,seen in [('reported_kpi',seen_report),('independent_kpi',seen_independent)]:
                line=m[prefix+'_lineage']
                _require(line==r[prefix+'_lineage'] and line not in seen and m[prefix+'_complete'] and r[prefix+'_complete'],
                         'KPI lineage or capture completeness mismatch')
                seen.add(line)
            _require(m['independent_method_distinct'] and m['reported_payload_definition']==r['payload_definition'] and
                m['reported_time_definition']==r['time_definition'] and r['independent_seconds']>0 and
                r['independent_samples']>=b.criteria['min_eligible_samples_per_bin'],
                'independent KPI method or scope/denominator qualification missing')
            byte+=r['independent_bytes'];seconds+=r['independent_seconds']
        apparent.append(base._paired_rate(b,p)/10**6)
        independent.append(_ratio(8*byte,seconds,'independently measured active time')/10**6)
    _require(not (seen_report&seen_independent),'reported and independent observations reuse the same lineage')
    apparent_drop=_ratio(apparent[1]-apparent[0],apparent[1],'apparent reported reference')
    independent_drop=_ratio(independent[1]-independent[0],independent[1],'independent qualified reference')
    return apparent_drop>=_q(b.criteria['throughput_drop_fraction']) and abs(independent_drop)<=_q(b.criteria['independent_kpi_stability']),{
        'apparent_current':_metric(apparent[0],'Mbit/s'),'apparent_reference':_metric(apparent[1],'Mbit/s'),
        'apparent_relative_drop':_metric(apparent_drop,'fraction'),'independent_current':_metric(independent[0],'Mbit/s'),
        'independent_reference':_metric(independent[1],'Mbit/s'),'independent_relative_drop':_metric(independent_drop,'fraction')}


def _cohort_vectors(b):
    b.context(*PHASES,baseline_normal=True)
    b.matched('rate',['payload_definition','time_definition'])
    fields={'cap':['cohort_definition_matched'],'rf':['cohort_radio_matched'],'demand':['cohort_active_seconds'],
        'rate':['cohort_bytes','cohort_seconds','cohort_samples','unique_payload_bytes','eligible_active_seconds','eligible_samples']}
    result=[];seen=set();width=None
    for p in PHASES:
        byte=seconds=None
        for row in _group(b,p,'cohort',('cap','demand','rate','rf'),fields,seen):
            r,d=row['rate'],row['demand']
            by=list(map(_q,r['cohort_bytes']));sec=list(map(_q,r['cohort_seconds']));n=r['cohort_samples']
            _require(row['cap']['cohort_definition_matched'] and row['rf']['cohort_radio_matched'] and
                len(by)==len(sec)==len(n)==len(d['cohort_active_seconds'])>=2 and
                (width is None or len(by)==width) and
                sec==list(map(_q,d['cohort_active_seconds'])) and all(s>0 for s in sec) and
                all(x>=b.criteria['min_cohort_samples_per_bin'] for x in n) and
                all(x.denominator==1 for x in by) and sum(by)==r['unique_payload_bytes'] and
                sum(sec)==r['eligible_active_seconds'] and sum(n)==r['eligible_samples'],
                'cohort strata, exposure/sample support or aggregate reconciliation invalid')
            width=len(by)
            if byte is None:byte=[0]*width;seconds=[0]*width
            byte=[a+c for a,c in zip(byte,by)];seconds=[a+c for a,c in zip(seconds,sec)]
        weights=[_ratio(s,sum(seconds),'disjoint cohort exposure',bounded=True) for s in seconds]
        rates=[_ratio(8*v,s,'cohort active time')/10**6 for v,s in zip(byte,seconds)]
        result.append((weights,rates))
    return result


def _cohort_mix(b):
    (wc,rc),(wr,rr)=_cohort_vectors(b)
    tv=sum(abs(a-c) for a,c in zip(wc,wr))/2
    return tv>=_q(b.criteria['cohort_mix_tv_floor']),{
        'total_variation':_metric(tv,'fraction'),'current_weights':[_metric(v,'fraction') for v in wc],
        'baseline_weights':[_metric(v,'fraction') for v in wr]}


def _within_cohort(b):
    (wc,rc),(wr,rr)=_cohort_vectors(b)
    drops=[_ratio(r-c,r,'positive baseline stratum rate') for c,r in zip(rc,rr)]
    # The mixture counterfactual fixes baseline cohort rates and uses current composition.
    current=sum(w*r for w,r in zip(wc,rc));baseline=sum(w*r for w,r in zip(wr,rr))
    counterfactual=sum(w*r for w,r in zip(wc,rr))
    mix_drop=_ratio(baseline-counterfactual,baseline,'baseline aggregate rate')
    actual_drop=_ratio(baseline-current,baseline,'baseline aggregate rate')
    residual=actual_drop-mix_drop
    stable=all(abs(v)<=_q(b.criteria['within_cohort_stability']) for v in drops)
    return stable,{'current_rates':[_metric(v,'Mbit/s') for v in rc],'baseline_rates':[_metric(v,'Mbit/s') for v in rr],
        'within_cohort_relative_drops':[_metric(v,'fraction') for v in drops],
        'mix_only_counterfactual':_metric(counterfactual,'Mbit/s'),'actual_current':_metric(current,'Mbit/s'),
        'actual_drop':_metric(actual_drop,'fraction'),'mix_only_drop':_metric(mix_drop,'fraction'),
        'within_rate_residual':_metric(residual,'fraction')}


CALCULATORS={**prev.CALCULATORS,'nru_sequence_loss':_nru_loss,'transport_loss_high':_transport_loss,
    'nru_feedback_rate_low':_feedback_low,'du_buffer_underfed':_du_underfed,
    'qos_rate_cap_active':lambda b:_cap_active(b,AMBR),'gbr_mfbr_active':lambda b:_cap_active(b,MFBR),
    'non_gbr_flow':lambda b:_policy_class(b,AMBR,'synthetic-non-gbr'),
    'gbr_flow':lambda b:_policy_class(b,MFBR,'synthetic-gbr'),
    'upstream_arrivals_low':_upstream_arrivals,'upstream_path_impairment':_upstream_impairment,
    'offered_load_low':_offered_low,'controlled_transfer_normal':_transfer_normal,
    'application_prb_headroom':_application_headroom,'counter_definition_changed':_counter_change,
    'independent_kpi_normal':_independent_normal,'cohort_mix_changed':_cohort_mix,'within_cohort_stable':_within_cohort}
FAMILY={'definition_version':'0.5.0','definition_schema':'calculation-definition-v032',
        'snapshot_schema':'calculation-snapshot-v032','target_map':TARGETS,'required_map':REQUIRED,'metrics':METRICS,
        'fields':FIELDS,'calculators':CALCULATORS}

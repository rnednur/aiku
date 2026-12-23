"""Complete UL throughput route coverage: bearer, path, QoS and measurement evidence.

All measurements are normalized, independently qualified synthetic observations.
This module does not decode protocol traces, reconstruct schedulers or access networks.
"""
from . import calculation_v036 as prev
from .calculation import _require,_ratio,_q,_paired_rate
from .calculation_v029 import _paired_context
from .calculation_v031 import _joined_bins

FIELDS={c:dict(v) for c,v in prev.FIELDS.items()}
CALC_PREFIX=prev.CALC_PREFIX
PHASES=prev.prev.PHASES
DEFS={}; GROUPS={}; G_FIELDS={}
TYPES={'b':('byte','int'),'n':('count','int'),'s':('s','num'),'ms':('ms','num'),
       'r':('bit/s','num'),'t':('token','token'),'f':('flag','bool'),
       'm':('ms','ms_samples'),'bv':('byte','bounded_numeric_vector'),'sv':('s','bounded_numeric_vector')}
def group(op,**sources):
    GROUPS[op]=tuple(sources); G_FIELDS[op]={}
    for c,fields in sources.items():
        G_FIELDS[op][c]=[]
        for name,typ,desc in fields:
            field=op+'_'+name
            DEFS.setdefault(c,{})[field]=(*TYPES[typ],desc)
            G_FIELDS[op][c].append(field)

def spec(name,kind,description):return (name,kind,description)
def partition(meaning,unit='n'):
    return [spec(k,unit,d+'; '+meaning) for k,d in (
       ('total','All distinct eligible observed units'),('bad','Confirmed adverse resolved subset'),
       ('good','All other resolved units'),('unknown','Unresolved or ambiguous units'))]
def shared_pop(meaning):return [spec('total','n','Independently reconciled distinct eligible observations; '+meaning)]
def bytes_time(meaning):return [spec('bytes','b','Distinct useful bytes at exact '+meaning),spec('seconds','s','Qualified actual matched active seconds at '+meaning)]
def identity(desc):return [spec('id','t',desc)]
group('lch_backlog_disparity',
      demand=[spec('eligible','s','Eligible scoped logical-channel scheduling exposure'),spec('backlogged','s','Actual new-byte-backlogged affected logical channel exposure')],
      sched=[spec('eligible','s','Independent matching scheduling exposure'),spec('grant','b','Total eligible logical-channel grant payload bytes'),spec('affected','b','Actual payload bytes allocated to affected logical channel'),spec('other','b','Actual distinct other-channel payload allocation'),spec('unknown','b','Ambiguous allocation bytes')])
group('lch_policy_match',
      conf=identity('Exact actual effective logical-channel policy and affected channel identity')+[spec('applicable','f','Authorized decoded actual effective prioritization and restrictions applicable to compared state')],
      qos=identity('Independent same effective logical-channel policy and channel identity')+[spec('applicable','f','Independent resolved applicable QoS/traffic classification')],
      demand=shared_pop('Affected channel actually backlogged with competing eligible channels'),
      sched=partition('Actual qualified affected-channel deferrals versus other resolved scheduling decisions, independently checked against effective policy')+identity('Actual scheduler-observed applicable policy and channel identity'))
group('rlc_am_retx_high',rlc=partition('RLC AM on-air transmitted bytes, including repeated bytes; adverse is actual RLC AM retransmitted bytes, not HARQ','b')+
      identity('Exact actual AM entity, direction, and transmitted-byte definition')+[spec('am','f','Actual applicable AM operation independently decoded')])
group('rlc_new_payload_loss',
      rlc=partition('RLC AM transmitted bytes including actual RLC retransmission overhead','b')+
      [spec('am','f','Actual applicable AM operation established'),spec('delivered','b','Distinct useful delivered bytes at independently matched delivery boundary')],
      rate=bytes_time('matched upper-layer delivered boundary'),
      sched=[spec('resources','n','Actual allocated eligible PRB-symbols for the matched RLC traffic'),spec('rlc_total','b','Independently reconciled RLC transmitted-byte accounting')])
for op,source,meaning in (
 ('rlc_rx_segment_gap','rlc','Receiving UL RLC distinct eligible reassembly groups; adverse means verified missing/incomplete segments'),
 ('pdcp_sequence_gap','pdcp','Receiving UL PDCP distinct eligible sequence observations; adverse means verified earlier missing sequence positions while later data arrives'),
 ('pdcp_age_discard','pdcp','Sending UL PDCP distinct eligible SDUs; adverse means confirmed age-associated discard after complete disposition follow-up')):
    group(op,**{source:partition(meaning)+identity('Exact applicable actual bearer entity, direction and observation definition')})
for op,source,meaning in (
 ('rlc_reassembly_delay','rlc','Matched actual RLC gap and no-gap reassembly groups with upper-layer delay/expiry follow-up'),
 ('pdcp_delivery_wait','pdcp','Matched actual PDCP sequence-gap and no-gap groups with delivery-wait follow-up')):
    group(op,**{source:[spec('a_n','n','Gap-stratum distinct eligible groups; '+meaning),spec('b_n','n','No-gap-stratum distinct eligible groups; '+meaning),
                        spec('a_delay','m','Observed actual time to delivery or resolved expiry for affected groups'),spec('b_delay','m','Observed actual time to delivery or resolved expiry for matched control groups')],
                'rate':[spec('a_n','n','Independent matched complete gap-stratum upper-layer outcome population'),spec('b_n','n','Independent matched complete no-gap upper-layer outcome population'),
                        spec('a_delay','m','Independent matched actual end-to-end delivery or resolved expiry time in gap stratum'),spec('b_delay','m','Independent matched actual end-to-end delivery or resolved expiry time in no-gap stratum')]})
group('pdcp_queue_age_high',
      conf=identity('Exact actual effective sending PDCP bearer and applicable discard configuration')+[spec('limit','ms','Actual applicable configured age limit, independently decoded, not a recommendation')],
      pdcp=identity('Exact sending bearer and applicable discard configuration')+
      [spec('discard_age','m','Actual queue age immediately before resolved age-associated SDU disposition'),spec('retained_age','m','Matched retained SDU queue age on same bearer/state'),
       spec('discard_n','n','Distinct eligible age-discard observations with complete follow-up'),spec('retained_n','n','Distinct matched retained observations')])
group('radio_delivery_normal',
      demand=bytes_time('matched offered new UL data boundary'),
      flow=bytes_time('actual successful distinct useful UL radio exit boundary')+[spec('offered','b','Independently reconciled offered distinct UL bytes')],
      rate=bytes_time('actual successful distinct useful UL radio exit boundary'))
group('post_radio_loss',
      flow=partition('Distinct packets on exact matched post-radio segment, independently reconciled outcomes')+identity('Exact actual post-radio segment and direction'),
      paths=identity('Verified actual post-radio segment identity, direction and matched endpoints'),
      transport=partition('Actual distinct segment packet transmission outcomes, excluding duplicate observations')+identity('Exact actual post-radio segment and direction'))
group('post_radio_queue',
      flow=bytes_time('input to affected post-radio segment')+identity('Actual selected post-radio segment'),
      paths=identity('Verified actual post-radio segment and endpoint pair'),
      transport=identity('Actual post-radio segment')+[spec('arrival','b','Actual distinct input bytes'),spec('departure','b','Actual distinct delivered bytes'),spec('discard','b','Confirmed discarded bytes'),spec('buffer_start','b','Actual queue bytes at start'),spec('buffer_end','b','Actual queue bytes at end'),spec('seconds','s','Independent positive matched exposure'),spec('paced','s','Observed actual rate-limited or pacing exposure with complete follow-up')])
group('downstream_rate_disparity',
      app=bytes_time('matched receiving application delivered boundary'),
      flow=bytes_time('radio exit delivered boundary')+[spec('downstream','b','Distinct useful same-payload delivered bytes after identified downstream path')]+identity('Actual downstream segment'),
      paths=identity('Actual matched post-radio path endpoints and direction'),
      rate=bytes_time('matched receiving application delivered boundary'))
for kind in ('ambr','mfbr'):
    meaning='actual applicable directional '+kind.upper()+' rule and exact aggregate/flow identity'
    metadata=identity(meaning)+[spec('cap','r','Authorized effective UL maximum rate for '+meaning),spec('active','f','Actual decoded rule applicable and active'),spec('class','t','Actual resolved QoS class (non-GBR for AMBR; GBR for MFBR)')]
    group(kind+'_enforcement',qos=metadata,flow=identity(meaning)+[
        spec('offered','b','Distinct offered payload bytes for exact rule scope'),spec('admitted','b','Distinct admitted payload bytes for exact rule scope'),
        spec('seconds','s','Positive qualified enforcement observation exposure'),spec('limited','s','Actual observed enforced limiting exposure with complete follow-up')])
    group(kind+'_plateau',qos=metadata,demand=bytes_time('matched offered data for exact directional policy scope')+identity(meaning),
          rate=bytes_time('matched admitted useful payload for exact directional policy scope')+identity(meaning))
group('offered_load_low',
      app=bytes_time('independent application offered distinct new UL data'),
      demand=bytes_time('independent UE offered distinct new UL data')+[spec('backlogged','s','Actual new payload backlog exposure'),spec('capacity','r','Independently approved comparable achievable useful UL rate')])
group('controlled_transfer_normal',
      app=bytes_time('existing authorized comparable active transfer')+[spec('authorized','f','Existing authorized comparable observation, no new transfer initiated'),spec('ordinary_lineage','t','Ordinary affected observation lineage, distinct from controlled transfer')],
      paths=identity('Actual matched controlled transfer endpoints, scope and direction'),
      rate=bytes_time('existing authorized comparable active transfer')+[spec('ordinary_lineage','t','Independent ordinary affected observation lineage, distinct from controlled transfer')],
      rf=[spec('matched','f','Independent actual controlled-transfer comparable calibrated RF, device, configuration and cohort conditions')])
META=[spec(k,'t','Actual documented reported KPI '+k+' semantics') for k in ('payload','duration','aggregation','filter','direction')]
group('kpi_semantics_shift',measurement=META)
group('recomputed_rate_normal',
      measurement=META+[spec('method','t','Independent validated same-boundary recomputation definition'),spec('reported_lineage','t','Actual reported observation lineage distinct from independent reconstruction')]+bytes_time('independent validated recomputation boundary'),
      rate=[spec('method','t','Independent same validated recomputation definition'),spec('reported_lineage','t','Actual reported observation lineage distinct from independent reconstruction')]+bytes_time('independent validated recomputation boundary'))
for op in ('cohort_mix_changed','within_cohort_stable'):
    population=[spec('definition','t','Fixed ordered disjoint comparable cohort definitions and sampling convention'),spec('exposure','sv','Actual eligible active exposure seconds per fixed ordered cohort, independently reconciled')]
    group(op,cap=population,rf=population,demand=population,
          rate=population+[spec('payload','bv','Distinct useful payload bytes per fixed disjoint cohort at same rate boundary')])
for c,fields in DEFS.items():FIELDS.setdefault(c,{}).update({k:v[:2] for k,v in fields.items()})
for op,codes in GROUPS.items():
    for c in codes:FIELDS[c].update({op+'_context':('token','token'),op+'_lineage':('token','token'),op+'_complete':('flag','bool')})
BY_UNIT={
 'logical-channel-priority':('lch_backlog_disparity','lch_policy_match','demand_present'),
 'rlc-retransmission':('rlc_am_retx_high','rlc_new_payload_loss','demand_present'),
 'rlc-reassembly':('rlc_rx_segment_gap','rlc_reassembly_delay','demand_present'),
 'pdcp-reordering':('pdcp_sequence_gap','pdcp_delivery_wait','demand_present'),
 'pdcp-discard':('pdcp_age_discard','pdcp_queue_age_high','demand_present'),
 'transport-loss':('radio_delivery_normal','post_radio_loss','demand_present'),
 'downstream-bottleneck':('post_radio_queue','downstream_rate_disparity','demand_present'),
 'qos-ambr':('ambr_enforcement','ambr_plateau','demand_present'),
 'qos-mfbr':('mfbr_enforcement','mfbr_plateau','demand_present'),
 'application-limited':('offered_load_low','controlled_transfer_normal','prb_headroom'),
 'measurement-artifact':('kpi_semantics_shift','recomputed_rate_normal'),
 'cohort-mix':('cohort_mix_changed','within_cohort_stable'),
}
TARGETS={**prev.TARGETS,**{('nr.ul.'+slug,'symptom' if i==0 else 'e'+str(i)):op for slug,ops in BY_UNIT.items() for i,op in enumerate(('throughput_drop',*ops))}}
REQUIRED={**prev.REQUIRED,**{op:{'ctx',*codes} for op,codes in GROUPS.items()}}
METRICS={**prev.METRICS,**{op:'ul_'+op for op in GROUPS}}

def rows(b,op,phases=('current',),extra=None):
    codes=GROUPS[op];fields={c:[*G_FIELDS[op][c],*(extra or {}).get(c,[])] for c in codes}
    b.context(*phases,baseline_normal='baseline' in phases)
    _paired_context(b,*[(c,op+'_context') for c in codes],phases=phases)
    seen=set()
    return [[{c:{k.removeprefix(op+'_'):v for k,v in vals.items()} for c,vals in row.items()}
             for row in _joined_bins(b,p,codes,op,fields,seen)] for p in phases]
def q(b,k):return _q(b.criteria[k])
def m(x,u='fraction'):return prev.prev._m(x,u)
def sustain(b,flags,details):return prev.prev._sustain(b,flags,details,'qualified_comparison')
def share(r,b,minimum=None):
    n=r['total'];_require(n>=(b.criteria['min_events_per_bin'] if minimum is None else minimum) and r['unknown']==0 and r['good']+r['bad']==n,'distinct eligible outcome partition unresolved')
    return _ratio(r['bad'],n,'qualified adverse share',bounded=True)
def same_id(row):
    ids={r['id'] for r in row.values() if 'id' in r};_require(len(ids)==1,'actual policy, bearer or path identity mismatch')
    return next(iter(ids))
def rate(r):return _ratio(8*r['bytes'],r['seconds'],'qualified active seconds')
def drop(a,c):return _ratio(c-a,c,'positive reference')
def compare(b,values,limit,change=False):
    flags=[];details=[]
    for a,c in values:
        score=a-c if change else drop(a,c)
        flags.append(score>=q(b,limit));details.append({'affected':m(a),'reference':m(c),'change':m(score)})
    return sustain(b,flags,details)

def _lch(b):
    flags=[];details=[]
    for row in rows(b,'lch_backlog_disparity')[0]:
        d,s=row['demand'],row['sched']
        _require(d['eligible']==s['eligible'] and s['unknown']==0 and s['grant']==s['affected']+s['other'],'logical-channel grant allocation or exposure mismatch')
        backlog=_ratio(d['backlogged'],d['eligible'],'backlogged channel exposure',bounded=True)
        other=_ratio(s['other'],s['grant'],'eligible grant payload',bounded=True)
        flags.append(backlog>=q(b,'backlog_time_fraction_floor') and other>=q(b,'bearer_adverse_share'))
        details.append({'backlog_share':m(backlog),'other_channel_grant_share':m(other)})
    return sustain(b,flags,details)
def _lch_policy(b):
    flags=[];details=[];ids=set()
    for row in rows(b,'lch_policy_match')[0]:
        ids.add(same_id(row));s=row['sched'];_require(row['demand']['total']==s['total'] and row['conf']['applicable'] and row['qos']['applicable'],'policy applicability or actual backlog population unresolved')
        x=share(s,b);flags.append(x>=q(b,'bearer_adverse_share'));details.append(m(x))
    _require(len(ids)==1,'logical-channel policy identity changes')
    return sustain(b,flags,details)
def _partition(b,op,source,changed=False):
    data=rows(b,op,PHASES if changed else ('current',));vals=[];ids=set()
    for phase in data:
        v=[]
        for row in phase:
            r=row[source];ids.add(same_id(row))
            if 'am' in r:_require(r['am'],'actual AM operation not established')
            v.append(share(r,b))
        vals.append(v)
    _require(len(ids)==1,'applicable bearer or segment identity changes')
    if changed:return compare(b,list(zip(*vals)),'bearer_adverse_excess',True)
    return sustain(b,[v>=q(b,'bearer_adverse_share') for v in vals[0]],[m(v) for v in vals[0]])
def _rlc_payload(b):
    curr,base=rows(b,'rlc_new_payload_loss',PHASES,extra={'rate':['unique_payload_bytes','eligible_active_seconds'],'rlc':['rlc_am_retx_high_'+k for k in ('total','bad','good','unknown','am')]});flags=[];details=[]
    for pair in zip(curr,base):
        stats=[]
        for row in pair:
            l,r,s=(row[k] for k in ('rlc','rate','sched'))
            _require(l['am'] and all(l[k]==l['rlc_am_retx_high_'+k] for k in ('total','bad','good','unknown','am')) and l['delivered']==r['bytes']==r['unique_payload_bytes'] and l['total']==s['rlc_total'] and r['seconds']==r['eligible_active_seconds']>0,'RLC and distinct delivery/resource accounting mismatch')
            stats.append((share(l,b),_ratio(r['bytes'],s['resources'],'eligible allocated resource')))
        (a,x),(c,y)=stats;decrease=drop(x,y);increase=a-c
        flags.append(increase>=q(b,'bearer_adverse_excess') and decrease>=q(b,'bearer_rate_deficit'))
        details.append({'retransmission_share_increase':m(increase),'distinct_payload_efficiency_drop':m(decrease)})
    return sustain(b,flags,details)
def _delay(b,op,source):
    flags=[];details=[]
    for row in rows(b,op)[0]:
        l,r=row[source],row['rate'];values=[]
        for k in ('a','b'):
            count=l[k+'_n'];a,c=l[k+'_delay'],r[k+'_delay']
            _require(count==r[k+'_n']==len(a)==len(c)>=b.criteria['min_events_per_bin'] and a==c,'independent matched delay population or actual outcome mismatch')
            values.append(prev.prev._med(a))
        excess=values[0]-values[1]
        flags.append(excess>=q(b,'bearer_delay_excess_ms'));details.append({'gap_delay':m(values[0],'ms'),'control_delay':m(values[1],'ms'),'delay_excess':m(excess,'ms')})
    return sustain(b,flags,details)
def _age(b):
    flags=[];details=[];ids=set()
    for row in rows(b,'pdcp_queue_age_high')[0]:
        ids.add(same_id(row));c,p=row['conf'],row['pdcp'];limit=c['limit'];a,z=p['discard_age'],p['retained_age']
        _require(limit>0 and len(a)==p['discard_n']>=b.criteria['min_events_per_bin'] and len(z)==p['retained_n']>=b.criteria['min_events_per_bin'],'applicable age criterion or SDU follow-up support unresolved')
        _require(all(_q(x)>=limit for x in a),'age-discard observation contradicts actual applicable age limit')
        x=prev.prev._med(a);y=prev.prev._med(z)
        flags.append(x>=limit and y<limit and x-y>=q(b,'bearer_delay_excess_ms'));details.append({'discard_age':m(x,'ms'),'retained_age':m(y,'ms'),'applicable_limit':m(limit,'ms')})
    _require(len(ids)==1,'discard configuration or bearer identity changes')
    return sustain(b,flags,details)
def _radio(b):
    a,c=rows(b,'radio_delivery_normal',PHASES,extra={'rate':['eligible_active_seconds']});flags=[];details=[]
    for pair in zip(a,c):
        vals=[]
        for row in pair:
            d,f,r=(row[k] for k in ('demand','flow','rate'))
            _require(d['seconds']==f['seconds']==r['seconds']==r['eligible_active_seconds']>0 and d['bytes']==f['offered'] and f['bytes']==r['bytes'],'offered/radio-delivered observations mismatch')
            vals.append((_ratio(f['bytes'],d['bytes'],'matched offered new data',bounded=True),rate(r)))
        (x,ar),(y,cr)=vals
        flags.append(x>=q(b,'bearer_radio_delivery_floor') and abs(drop(ar,cr))<=q(b,'bearer_rate_stability'))
        details.append({'radio_delivery_share':m(x),'radio_rate_drop':m(drop(ar,cr))})
    return sustain(b,flags,details)
def _loss(b):
    vals=[];ids=set()
    for phase in rows(b,'post_radio_loss',PHASES):
        v=[]
        for row in phase:
            ids.add(same_id(row));f,t=row['flow'],row['transport']
            _require(all(f[k]==t[k] for k in ('total','bad','good','unknown')),'independent distinct path outcomes conflict')
            v.append(share(t,b))
        vals.append(v)
    _require(len(ids)==1,'post-radio path changed')
    return compare(b,list(zip(*vals)),'bearer_adverse_excess',True)
def _queue(b):
    flags=[];details=[];ids=set()
    for row in rows(b,'post_radio_queue')[0]:
        ids.add(same_id(row));f,t=row['flow'],row['transport'];a=t['arrival'];d=t['departure']
        _require(f['bytes']==a and f['seconds']==t['seconds']>0 and t['buffer_start']+a==d+t['discard']+t['buffer_end'],'post-radio queue conservation or independent exposure mismatch')
        deficit=drop(d,a);growth=t['buffer_end']-t['buffer_start'];paced=_ratio(t['paced'],t['seconds'],'actual paced exposure',bounded=True)
        flags.append(deficit>=q(b,'bearer_rate_deficit') and (growth>=b.criteria['queue_growth_bytes'] or paced>=q(b,'bearer_adverse_share')))
        details.append({'arrival_departure_deficit':m(deficit),'queue_growth':m(growth,'byte'),'paced_share':m(paced)})
    _require(len(ids)==1,'downstream path identity changed')
    return sustain(b,flags,details)
def _downstream(b):
    flags=[];details=[];ids=set()
    for row in rows(b,'downstream_rate_disparity',extra={'rate':['unique_payload_bytes','eligible_active_seconds']})[0]:
        ids.add(same_id(row));a,f,r=(row[k] for k in ('app','flow','rate'))
        _require(a['seconds']==f['seconds']==r['seconds']==r['eligible_active_seconds']>0 and a['bytes']==f['downstream']==r['bytes']==r['unique_payload_bytes']<=f['bytes'],'independent application, radio-exit and scoped rate accounting conflict')
        x=drop(r['bytes'],f['bytes']);flags.append(x>=q(b,'bearer_rate_deficit'));details.append(m(x))
    _require(len(ids)==1,'downstream path identity changed')
    return sustain(b,flags,details)
def _policy(b,kind,plateau=False):
    op=kind+('_plateau' if plateau else '_enforcement');other=kind+('_enforcement' if plateau else '_plateau');flags=[];details=[];ids=set()
    for row in rows(b,op,extra={'qos':[other+'_'+k for k in ('id','cap','active','class')]})[0]:
        ids.add(same_id(row));p=row['qos'];cap=p['cap']
        _require(all(p[k]==p[other+'_'+k] for k in ('id','cap','active','class')),'same-rule enforcement and plateau metadata disagree')
        expected='synthetic-non-gbr' if kind=='ambr' else 'synthetic-gbr'
        _require(p['class'] in ('synthetic-non-gbr','synthetic-gbr') and (not p['active'] or (cap>0 and p['class']==expected)),'effective rule, class or directional cap unresolved')
        if plateau:
            d,r=row['demand'],row['rate'];_require(d['seconds']==r['seconds']>0 and r['bytes']<=d['bytes'],'offered and admitted same-rule traffic mismatch')
            offered,admitted=rate(d),rate(r);engaged=1
        else:
            f=row['flow'];_require(f['seconds']>0 and f['admitted']<=f['offered'] and (p['active'] or f['limited']==0),'enforcement observations contradict effective rule or offered payload')
            offered=_ratio(8*f['offered'],f['seconds'],'rule exposure');admitted=_ratio(8*f['admitted'],f['seconds'],'rule exposure')
            engaged=_ratio(f['limited'],f['seconds'],'limiting exposure',bounded=True)
        flag=(p['active'] and offered>=cap*(1+q(b,'bearer_rate_deficit')) and abs(admitted-cap)<=cap*q(b,'bearer_rate_stability') and engaged>=q(b,'bearer_adverse_share'))
        flags.append(flag);details.append({'offered':m(offered,'bit/s'),'admitted':m(admitted,'bit/s'),'cap':m(cap,'bit/s'),'engaged_share':m(engaged)})
    _require(len(ids)==1,'effective policy or flow identity changed')
    return sustain(b,flags,details)
def _offered(b):
    flags=[];details=[]
    for row in rows(b,'offered_load_low',extra={'demand':['backlogged_bearer_seconds','eligible_bearer_seconds']})[0]:
        a,d=row['app'],row['demand'];_require(a['bytes']==d['bytes'] and a['seconds']==d['seconds']==d['eligible_bearer_seconds']>0 and d['backlogged']==d['backlogged_bearer_seconds'] and d['capacity']>0,'independent offered load or approved capacity mismatch')
        x=_ratio(rate(d),d['capacity'],'approved capacity');backlog=_ratio(d['backlogged'],d['seconds'],'eligible exposure',bounded=True)
        flags.append(x<=1-q(b,'bearer_rate_deficit') and backlog<q(b,'backlog_time_fraction_floor'));details.append({'offered_to_capacity':m(x),'backlog_share':m(backlog)})
    return sustain(b,flags,details)
def _transfer(b):
    vals=[];ids=set();ordinary=set();controlled=set()
    for phase in rows(b,'controlled_transfer_normal',PHASES):
        v=[]
        for row in phase:
            a,r=row['app'],row['rate'];ids.add(same_id(row));ordinary.add(a['ordinary_lineage']);controlled.add(a['lineage'])
            _require(a['authorized'] and row['rf']['matched'] and a['ordinary_lineage']==r['ordinary_lineage'] and a['bytes']==r['bytes'] and a['seconds']==r['seconds']>0,'prior authorized matched distinct control transfer unresolved')
            v.append(rate(r))
        vals.append(v)
    _require(len(ids)==1 and not ordinary&controlled and len(ordinary)==len(controlled),'path or ordinary/control lineage mismatch')
    x=[abs(drop(a,c)) for a,c in zip(*vals)]
    return sustain(b,[d<=q(b,'bearer_rate_stability') for d in x],[m(d) for d in x])
def _semantics(b):
    a,c=rows(b,'kpi_semantics_shift',PHASES);flags=[];details=[]
    for now,base in zip(a,c):
        keys=[k for k,_,_ in META];changed=[k for k in keys if now['measurement'][k]!=base['measurement'][k]]
        flags.append(bool(changed));details.append(changed)
    return sustain(b,flags,details)
def _recomputed(b):
    vals=[];meta=[];reported=set();independent=set();methods=set()
    for phase in rows(b,'recomputed_rate_normal',PHASES,extra={'measurement':['kpi_semantics_shift_'+k for k,_,_ in META]}):
        v=[];m0=[]
        for row in phase:
            s,r=row['measurement'],row['rate'];reported.add(s['reported_lineage']);independent.add(s['lineage']);methods.add(s['method'])
            _require(all(s[k]==s['kpi_semantics_shift_'+k] for k,_,_ in META) and s['method']==r['method'] and s['reported_lineage']==r['reported_lineage'] and s['bytes']==r['bytes'] and s['seconds']==r['seconds']>0,'independent recomputation method, lineage or measurement conflict')
            v.append(rate(r));m0.append(tuple(s[k] for k,_,_ in META))
        vals.append(v);meta.append(m0)
    _require(len(methods)==1 and not reported&independent and len(reported)==len(independent),'independent recomputation shares or duplicates reported lineage')
    apparent=drop(_paired_rate(b,'current'),_paired_rate(b,'baseline'))
    flags=[];details=[]
    for a,c,x,y in zip(*vals,*meta):
        d=abs(drop(a,c));flags.append(x!=y and apparent>=q(b,'throughput_drop_fraction') and d<=q(b,'bearer_rate_stability'))
        details.append({'apparent_drop':m(apparent),'independent_rate_drop':m(d)})
    return sustain(b,flags,details)
def _cohort(b,stable=False):
    op='within_cohort_stable' if stable else 'cohort_mix_changed';other='cohort_mix_changed' if stable else 'within_cohort_stable';data=[];definitions=set()
    extra={c:[other+'_definition',other+'_exposure'] for c in GROUPS[op]}
    extra['rate'] += ['unique_payload_bytes','eligible_active_seconds',other+'_payload']
    for phase in rows(b,op,PHASES,extra=extra):
        v=[]
        for row in phase:
            r=row['rate'];ex=r['exposure'];payload=r['payload'];definitions.add(r['definition'])
            _require(len(ex)==len(payload)>=2 and all(x>0 for x in ex) and all(x['definition']==r['definition']==x[other+'_definition'] and x['exposure']==ex==x[other+'_exposure'] for x in row.values()) and payload==r[other+'_payload'] and sum(map(_q,ex))==r['eligible_active_seconds'] and sum(map(_q,payload))==r['unique_payload_bytes'],'fixed cohort definitions, eligible exposure or scoped payload partition conflict')
            total=sum(map(_q,ex));weights=[_q(x)/total for x in ex];rates=[8*_q(y)/_q(x) for x,y in zip(ex,payload)]
            v.append((weights,rates))
        data.append(v)
    _require(len(definitions)==1,'cohort ordering/definition changed')
    flags=[];details=[]
    for (w,r),(z,s) in zip(*data):
        _require(len(w)==len(z) and all(x>0 for x in s),'cohort dimension or reference rate unresolved')
        shift=sum(abs(a-c) for a,c in zip(w,z))/2
        current=sum(a*c for a,c in zip(w,r));baseline=sum(a*c for a,c in zip(z,s));reweighted=sum(a*c for a,c in zip(w,s))
        rate_drop=drop(current,baseline);explained=drop(reweighted,baseline)
        if stable:
            within=max(abs(drop(a,c)) for a,c in zip(r,s))
            ok=within<=q(b,'bearer_rate_stability') and rate_drop>=q(b,'throughput_drop_fraction') and abs(rate_drop-explained)<=q(b,'bearer_rate_stability')
        else:ok=shift>=q(b,'bearer_adverse_excess')
        flags.append(ok);details.append({'cohort_weight_shift':m(shift),'aggregate_rate_drop':m(rate_drop),'composition_only_rate_drop':m(explained)})
    return sustain(b,flags,details)
CALCULATORS={**prev.CALCULATORS,
 'lch_backlog_disparity':_lch,'lch_policy_match':_lch_policy,
 'rlc_am_retx_high':lambda b:_partition(b,'rlc_am_retx_high','rlc',True),'rlc_new_payload_loss':_rlc_payload,
 'rlc_rx_segment_gap':lambda b:_partition(b,'rlc_rx_segment_gap','rlc'),'rlc_reassembly_delay':lambda b:_delay(b,'rlc_reassembly_delay','rlc'),
 'pdcp_sequence_gap':lambda b:_partition(b,'pdcp_sequence_gap','pdcp'),'pdcp_delivery_wait':lambda b:_delay(b,'pdcp_delivery_wait','pdcp'),
 'pdcp_age_discard':lambda b:_partition(b,'pdcp_age_discard','pdcp',True),'pdcp_queue_age_high':_age,
 'radio_delivery_normal':_radio,'post_radio_loss':_loss,'post_radio_queue':_queue,'downstream_rate_disparity':_downstream,
 'ambr_enforcement':lambda b:_policy(b,'ambr'),'ambr_plateau':lambda b:_policy(b,'ambr',True),
 'mfbr_enforcement':lambda b:_policy(b,'mfbr'),'mfbr_plateau':lambda b:_policy(b,'mfbr',True),
 'offered_load_low':_offered,'controlled_transfer_normal':_transfer,'kpi_semantics_shift':_semantics,'recomputed_rate_normal':_recomputed,
 'cohort_mix_changed':_cohort,'within_cohort_stable':lambda b:_cohort(b,True)}
FAMILY=dict(prev.FAMILY,definition_version='0.10.0',definition_schema='calculation-definition-v037',snapshot_schema='calculation-snapshot-v037',
            target_map=TARGETS,required_map=REQUIRED,metrics=METRICS,fields=FIELDS,calculators=CALCULATORS)

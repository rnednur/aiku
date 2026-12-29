"""Original session-scoped PDB corroboration/discriminator (no route substitution)."""
from fractions import Fraction
from .calculation import _require,_q
from .calculation_v038 import sustain,m

FIELDS={
    'qos_profiles':{'profile_id':('count','integer_vector'),'budget_ms':('ms','bounded_numeric_vector'),'effective':('flag','binary_vector'),'scope_verified':('flag','binary_vector')},
    'packet_timing':{'send_ms':('ms','bounded_numeric_vector'),'receive_ms':('ms','bounded_numeric_vector'),'one_way':('flag','binary_vector'),'boundary_matched':('flag','binary_vector'),'clock_error_ms':('ms','bounded_numeric_vector'),'app_delay':('flag','binary_vector'),'aggregate_only':('flag','binary_vector')},
    'bearer_inventory':{'profile_id':('count','integer_vector'),'mapping_verified':('flag','binary_vector')},
    'demand':{'eligible':('flag','binary_vector'),'conforming':('flag','binary_vector'),'permitted_exception':('flag','binary_vector')},
    'delivery_outcomes':{'delivered':('flag','binary_vector'),'known_lost':('flag','binary_vector'),'unresolved':('flag','binary_vector')},
    'scheduler_events':{'opportunity_verified':('flag','binary_vector'),'direction_matched':('flag','binary_vector')},
}
for fs in FIELDS.values():
    fs.update(sample_ids=('count','integer_vector'),session=('token','token'),capture_complete=('flag','bool'))
TARGETS={('qos.lat.pdb-exceedance','e2'):'session_pdb_corroboration',('qos.lat.pdb-exceedance','e3'):'session_pdb_discriminator'}

def evaluate(b,discriminator=False):
    columns={src:b.values(src,'current',list(fields)) for src,fields in FIELDS.items()}
    counts=[];details=[];seen=set()
    for group in zip(*columns.values()):
        merged={};ids=group[0]['sample_ids'];n=len(ids)
        _require(n>=b.criteria['min_events'] and all(i>0 for i in ids) and len(set(ids))==n and not seen.intersection(ids),'insufficient or duplicate packet identities')
        seen.update(ids)
        for row in group:
            _require(row['capture_complete'] and row['session']==b.scope['session_token'] and row['sample_ids']==ids,'incomplete or unmatched session packet capture')
            for key,vector in row.items():
                if key in ('sample_ids','session','capture_complete'):continue
                _require(len(vector)==n,'misaligned packet observation vector')
                if key in merged:_require(vector==merged[key],'conflicting effective profile identity')
                else:merged[key]=vector
        known=late=timely=lost=excluded=0
        for i in range(n):
            x={k:_q(v[i]) for k,v in merged.items()}
            _require(x['effective'] and x['scope_verified'] and x['mapping_verified'] and x['profile_id']>0 and x['budget_ms']>0 and x['opportunity_verified'] and x['direction_matched'],'unqualified effective QoS or scheduler mapping')
            _require(x['delivered']+x['known_lost']+x['unresolved']==1,'inconsistent unique packet outcome')
            _require(not x['unresolved'],'unresolved packet disposition')
            excluded_sample=not x['eligible'] or not x['conforming'] or x['permitted_exception'] or not x['one_way'] or not x['boundary_matched'] or x['app_delay'] or x['aggregate_only']
            if excluded_sample:
                excluded+=1;continue
            if x['known_lost']:
                lost+=1;continue
            _require(x['send_ms']<=x['receive_ms']<=b.criteria['bin_seconds']*1000,'invalid directional packet timestamp ordering')
            delay=x['receive_ms']-x['send_ms'];error=x['clock_error_ms']
            _require(error<=b.criteria['timing_tolerance_ms'],'clock uncertainty exceeds illustrative qualification bound')
            _require(delay-error>x['budget_ms'] or delay+error<=x['budget_ms'],'packet budget classification ambiguous under clock uncertainty')
            known+=1
            if delay-error>x['budget_ms']:late+=1
            else:timely+=1
        if discriminator:
            _require(excluded>0 or known>=b.criteria['min_events'],'insufficient known delivered timing samples')
            counts.append(excluded==0)
        else:
            _require(excluded==0 and known>=b.criteria['min_events'],'incomparable demand, time semantics or insufficient known delivered packets')
            counts.append(Fraction(late,known)>=_q(b.criteria['deficit_increase']))
        details.append({'known_delivered':m(Fraction(known),'count'),'over_budget_delivered':m(Fraction(late),'count'),
                        'timely_delivered':m(Fraction(timely),'count'),'known_lost':m(Fraction(lost),'count'),
                        'excluded':m(Fraction(excluded),'count'),**({'delay_exceedance_share':m(Fraction(late,known))} if known else {})})
    return sustain(b,counts,details)

FAMILY=dict(definition_version='0.45.1',definition_schema='calculation-definition-v072',snapshot_schema='calculation-snapshot-v072',
    target_map=TARGETS,required_map={s:set(FIELDS) for s in TARGETS.values()},
    metrics={s:'qos_pdb_exceedance_'+e for s,e in [('session_pdb_corroboration','corroboration'),('session_pdb_discriminator','discriminator')]},
    fields=FIELDS,calculators={'session_pdb_corroboration':evaluate,'session_pdb_discriminator':lambda b:evaluate(b,True)},
    calculator_prefix='synthetic.calculator.qos.',direction=('DL','UL'),source_prefix='synthetic.',comparison=False)

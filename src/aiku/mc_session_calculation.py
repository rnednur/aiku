"""Original SCG session/cell-group calculation: exact leg scope and unique bytes."""
from fractions import Fraction
from .calculation import _require,_q
from .calculation_v038 import sustain,m
FIELDS={
 'bearer_inventory':{'scg_active':('flag','binary_vector'),'scg_eligible':('flag','binary_vector'),'mapping_verified':('flag','binary_vector'),'mcg_only':('flag','binary_vector')},
 'demand':{'eligible_bytes':('bytes','integer_vector')},
 'scheduler_events':{'routed_bytes':('bytes','integer_vector'),'granted_bytes':('bytes','integer_vector'),'intended_deferral':('flag','binary_vector')},
 'delivery_outcomes':{'unique_delivered_bytes':('bytes','integer_vector'),'unresolved_bytes':('bytes','integer_vector'),'duplicate_accounting':('flag','binary_vector')},
}
for fs in FIELDS.values():fs.update(sample_ids=('count','integer_vector'),session=('token','token'),cell_group=('token','token'),capture_complete=('flag','bool'))
TARGETS={('nr.mc.scg-active-no-data','e2'):'session_scg_corroboration',('nr.mc.scg-active-no-data','e3'):'session_scg_discriminator'}
def evaluate(b,discriminator=False):
    rows={s:b.values(s,'current',list(fs)) for s,fs in FIELDS.items()}
    flags=[];details=[];seen=set()
    for group in zip(*rows.values()):
        merged={};ids=group[0]['sample_ids'];n=len(ids)
        _require(n>=b.criteria['min_events'] and all(i>0 for i in ids) and len(set(ids))==n and not seen.intersection(ids),'insufficient unique leg observation identity')
        seen.update(ids)
        for row in group:
            _require(row['capture_complete'] and row['session']==b.scope['session_token'] and row['cell_group']==b.scope['cell_group_id'] and row['sample_ids']==ids,'unmatched SCG session or incomplete capture')
            for k,v in row.items():
                if k in ('sample_ids','session','cell_group','capture_complete'):continue
                _require(len(v)==n and (k not in merged or merged[k]==v),'misaligned or conflicting leg observations');merged[k]=v
        eligible=routed=granted=delivered=excluded=0
        for i in range(n):
            x={k:v[i] for k,v in merged.items()}
            _require(x['mapping_verified'],'unknown bearer-to-leg mapping')
            _require(0<=x['unique_delivered_bytes']<=x['granted_bytes']<=x['routed_bytes']<=x['eligible_bytes'] and not x['unresolved_bytes'],'unresolved or inconsistent unique payload accounting')
            if not x['scg_active'] or not x['scg_eligible'] or not x['eligible_bytes'] or x['mcg_only'] or x['intended_deferral'] or x['duplicate_accounting']:
                excluded+=1;continue
            eligible+=x['eligible_bytes'];routed+=x['routed_bytes'];granted+=x['granted_bytes'];delivered+=x['unique_delivered_bytes']
        if discriminator:
            _require(excluded or eligible>0,'no known eligible payload');flags.append(excluded==0)
        else:
            _require(not excluded and eligible>0,'ineligible, deferred or missing backlog')
            flags.append(Fraction(delivered,eligible)<=1-_q(b.criteria['adverse_floor']))
        details.append({k:m(v,'bytes') for k,v in [('eligible_bytes',eligible),('routed_bytes',routed),('granted_bytes',granted),('unique_delivered_bytes',delivered),('routing_gap_bytes',eligible-routed),('grant_gap_bytes',routed-granted),('delivery_gap_bytes',granted-delivered)]})
    return sustain(b,flags,details)
FAMILY=dict(definition_version='0.60.1',definition_schema='calculation-definition-v087',snapshot_schema='calculation-snapshot-v087',
 target_map=TARGETS,required_map={x:set(FIELDS) for x in TARGETS.values()},
 metrics={'session_scg_corroboration':'mc_scg_active_no_data_corroboration','session_scg_discriminator':'mc_scg_active_no_data_discriminator'},
 fields=FIELDS,calculators={'session_scg_corroboration':evaluate,'session_scg_discriminator':lambda b:evaluate(b,True)},
 calculator_prefix='synthetic.calculator.mc.',direction=('DL','UL'),source_prefix='synthetic.',comparison=False,
 session_scope_fields=('session_token','cell_group_id','window_start','window_end','direction'))

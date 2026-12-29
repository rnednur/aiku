"""Historical spatial contracts on exact zone, model, corridor or dependency scope."""
from fractions import Fraction
from .calculation import _require,_q
from .calculation_v038 import sustain,m
from .reliability_calculation import BASE_CRITERIA
CRITERIA={**BASE_CRITERIA,'rf_drop_db':5}
BASE_SCOPE=('zone_token','window_start','window_end','cell_token','cohort_token','direction')
COMMON={
 'spatial_grid_definitions':'grid_verified',
 'spatial_observation_index':'observation_verified',
 'spatial_service_observations':'service_verified confirmed_failures:n successful:n unresolved:n',
 'spatial_exposure_aggregates':'exposure_verified population:n',
 'spatial_context_inventory':'context_verified confounder',
 'cell_metrics':'cell_context_verified'
}
EXTRA={
 'coverage':{'topology':'candidate_set_verified','configuration':'config_verified','availability':'coverage_state_verified','faults':'fault_context_verified'},
 'corridor':{'spatial_mobility_aggregates':'crossing_verified moving','topology':'candidate_set_verified','configuration':'config_verified','baseline_metrics':'matched_baseline baseline_failures:n'},
 'residual':{'spatial_prediction_snapshots':'prediction_verified predicted_a:p predicted_b:p','configuration':'config_verified','changes':'network_change','baseline_metrics':'matched_baseline baseline_pairs:n baseline_same_sign:n'},
 'outage':{'spatial_dependencies':'dependency_verified dependency_overlap','availability':'availability_verified','faults':'fault_context_verified fault_overlap','topology':'candidate_set_verified','transport_measurements':'path_verified alternate_available','baseline_metrics':'matched_baseline preexisting_failures:n'}
}
SLUGS={'coverage':'confirmed-dead-zone','corridor':'corridor-mobility-gap','residual':'residual-spatial-cluster','outage':'outage-exposure'}
RELEASES={'coverage':101,'corridor':102,'residual':105,'outage':107}
def family(kind):
    specs={**COMMON,**EXTRA[kind]}
    if kind=='coverage':specs['cell_metrics']+=' rf_match no_viable_alternative'
    if kind=='corridor':specs['cell_metrics']+=' rf_match source_target_eligible'
    if kind=='residual':
        specs['spatial_observation_index']+=' adjacent_pair independent_holdout'
        specs['cell_metrics']+=' measured_a:p measured_b:p'
    if kind=='outage':specs.pop('spatial_context_inventory')
    scope_fields=BASE_SCOPE+{'coverage':(),'corridor':('corridor_token',),'residual':('candidate_cell_token','model_token'),'outage':('path_token',)}[kind]
    tokens=tuple(k for k in scope_fields if k not in ('window_start','window_end','direction'))
    fields={}
    for src,ss in specs.items():
        fs={}
        for item in ss.split():
            k,t=item.split(':') if ':' in item else (item,'b')
            fs[k]=('count','integer_vector') if t=='n' else ('dBm','rsrp') if t=='p' else ('flag','binary_vector')
        fs.update(sample_ids=('count','integer_vector'),capture_complete=('flag','bool'),source_qualified=('flag','binary_vector'))
        fs.update({k:('token','token') for k in tokens});fields[src]=fs
    targets={('geo.int.'+SLUGS[kind],'e2'):kind+'_historical_corroboration',('geo.int.'+SLUGS[kind],'e3'):kind+'_historical_discriminator'}
    def evaluate(b,discriminator=False):
        rows={src:b.values(src,'current',list(fs)) for src,fs in fields.items()}
        flags=[];details=[];seen=set();c=b.criteria
        for group in zip(*rows.values()):
            merged={};ids=group[0]['sample_ids'];n=len(ids)
            _require(n>=c['min_events'] and all(i>0 for i in ids) and len(set(ids))==n and not seen.intersection(ids),'duplicate or insufficient spatial observations')
            seen.update(ids)
            for row in group:
                _require(row['capture_complete'] and all(row[k]==b.scope[k] for k in tokens) and row['sample_ids']==ids,'incomplete or mismatched exact spatial scope')
                _require(len(row['source_qualified'])==n and all(row['source_qualified']),'unqualified spatial source observation')
                for k,vec in row.items():
                    if k in (*tokens,'sample_ids','capture_complete','source_qualified'):continue
                    _require(len(vec)==n and (k not in merged or merged[k]==vec),'misaligned or conflicting spatial observation')
                    merged[k]=vec
            eligible=adverse=excluded=0;total_failures=total_population=0
            for i in range(n):
                x={k:vec[i] for k,vec in merged.items()}
                _require(all(v for k,v in x.items() if k.endswith('_verified')),'unverified spatial context')
                _require(x['population']>=c['min_events'] and x['population']==x['confirmed_failures']+x['successful']+x['unresolved'] and not x['unresolved'],'unresolved or impossible eligible population ledger')
                confounded=bool(x.get('confounder',0))
                failures=x['confirmed_failures'];population=x['population']
                if kind=='coverage':
                    confounded|=not(x['rf_match'] and x['no_viable_alternative'])
                    condition=Fraction(failures,population)>=_q(c['deficit_increase'])
                elif kind=='corridor':
                    _require(x['baseline_failures']<=population and x['matched_baseline'],'unmatched baseline crossing ledger')
                    confounded|=not(x['moving'] and x['rf_match'] and x['source_target_eligible'])
                    condition=Fraction(failures-x['baseline_failures'],population)>=_q(c['deficit_increase'])
                elif kind=='residual':
                    _require(x['baseline_pairs']>=c['min_events'] and x['baseline_same_sign']<=x['baseline_pairs'] and x['matched_baseline'],'invalid independent adjacent-pair baseline')
                    confounded|=not(x['adjacent_pair'] and x['independent_holdout']) or bool(x['network_change'])
                    a=x['measured_a']-x['predicted_a'];d=x['measured_b']-x['predicted_b']
                    condition=a*d>0 and min(abs(a),abs(d))>=c['rf_drop_db'] and 1-Fraction(x['baseline_same_sign'],x['baseline_pairs'])>=_q(c['deficit_increase'])
                else:
                    _require(x['preexisting_failures']<=failures and x['matched_baseline'],'unmatched pre-existing exposure ledger')
                    confounded|=not(x['dependency_overlap'] and x['fault_overlap']) or bool(x['alternate_available'])
                    condition=Fraction(failures-x['preexisting_failures'],population)>=_q(c['deficit_increase'])
                if confounded:excluded+=1;continue
                eligible+=1;adverse+=int(condition);total_failures+=failures;total_population+=population
            if discriminator:
                _require(excluded or eligible>=c['min_events'],'insufficient eligible spatial observations');flags.append(excluded==0)
            else:
                _require(not excluded and eligible>=c['min_events'],'confounded or insufficient spatial observations');flags.append(Fraction(adverse,eligible)>=_q(c['adverse_floor']))
            details.append({'eligible_observations':m(eligible,'count'),'adverse_observations':m(adverse,'count'),'excluded_observations':m(excluded,'count'),
                            'confirmed_failures':m(total_failures,'count'),'eligible_population':m(total_population,'count')})
        return sustain(b,flags,details)
    a,d=targets.values();v=RELEASES[kind]
    return dict(definition_version=f'0.{v-27}.1',definition_schema=f'calculation-definition-v{v:03}',snapshot_schema=f'calculation-snapshot-v{v:03}',
      target_map=targets,required_map={x:set(fields) for x in targets.values()},metrics={a:'geo_'+SLUGS[kind].replace('-','_')+'_corroboration',d:'geo_'+SLUGS[kind].replace('-','_')+'_discriminator'},
      fields=fields,calculators={a:evaluate,d:lambda b:evaluate(b,True)},calculator_prefix='synthetic.calculator.geo.',
      direction=('DL','UL'),source_prefix='synthetic.',comparison=False,session_scope_fields=scope_fields)

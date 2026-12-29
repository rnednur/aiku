"""Historical temporal evidence contracts, with exact scope and independently reconciled ledgers."""
from fractions import Fraction
from .calculation import _require,_q
from .core import _stamp
from .calculation_v038 import sustain,m
from .reliability_calculation import BASE_CRITERIA
CRITERIA={**BASE_CRITERIA,'rf_drop_db':5}
BASE_SCOPE=('cell_token','cohort_token','metric_token','window_start','window_end','direction')
BASELINE=('baseline_token','baseline_start','baseline_end')
COMMON={'temporal_metric_series':'series_verified outcome_failed:n outcome_success:n outcome_unknown:n',
        'temporal_collection_metadata':'coverage_verified metric_verified',
        'cell_metrics':'cell_context_verified'}
WITH_BASE={'temporal_baseline_artifacts':'baseline_verified reference_failed:n reference_population:n',
           'temporal_cohort_aggregates':'cohort_verified population:n'}
EXTRA={
 'silent':{'availability':'availability_verified','faults':'fault_coverage_verified matching_alarm','topology':'dependency_verified','changes':'planned_maintenance'},
 'cohort':{'baseline_metrics':'independent_baseline_verified','availability':'availability_verified','faults':'fault_coverage_verified'},
 'change':{'temporal_intervention_ledger':'change_verified effective_change','topology':'dependency_verified','configuration':'configuration_verified','changes':'concurrent_change','baseline_metrics':'independent_baseline_verified control_before_failed:n control_after_failed:n control_population:n','faults':'fault_coverage_verified unrelated_fault'},
 'forecast':{'temporal_forecast_artifacts':'forecast_verified rolling_origin_verified future_feature risk:f reference_risk:f','changes':'out_of_domain','baseline_metrics':'independent_baseline_verified heldout_trials:n heldout_events:n heldout_probability:f'},
 'priority':{'temporal_business_policy_metadata':'policy_verified a_lower:f a_upper:f b_lower:f b_upper:f','topology':'dependency_verified','availability':'availability_verified','faults':'fault_coverage_verified','baseline_metrics':'independent_baseline_verified'},
 'flapping':{'temporal_episode_ledger':'episode_verified eligible_checks:n raises:n clears:n distinct_transitions:n duplicate_notifications:n total_notifications:n','availability':'availability_verified','faults':'fault_coverage_verified','topology':'object_verified'}
}
SLUGS={'silent':'silent-service-degradation','cohort':'chronic-cohort-degradation','flapping':'alarm-flapping','change':'change-regression','forecast':'service-risk-forecast','priority':'priority-uncertainty-gap'}
RELEASES={'silent':109,'cohort':109,'flapping':110,'change':113,'forecast':114,'priority':115}
SCOPE_EXTRA={'silent':BASELINE,'cohort':BASELINE,'change':BASELINE+('change_token','comparison_cohort_token'),
 'forecast':BASELINE+('forecast_token','forecast_origin','target_start','target_end'),'priority':BASELINE+('policy_token',),'flapping':('episode_scope_token',)}
def family(kind):
    specs={**COMMON,**({} if kind=='flapping' else WITH_BASE),**EXTRA[kind]}
    if kind=='flapping':specs['temporal_metric_series']='series_verified population:n outcome_failed:n outcome_success:n outcome_unknown:n'
    else:specs['temporal_cohort_aggregates']+=' composition_changed selective_disappearance'
    if kind=='change':specs['temporal_baseline_artifacts']+=' independent_control_verified'
    if kind=='priority':specs['temporal_business_policy_metadata']+=' unsupported_point_value'
    if kind=='silent':specs['temporal_metric_series']+=' independent_service_verified'
    if kind=='cohort':specs['temporal_metric_series']+=' independent_service_verified repeated_observations'
    scope_fields=BASE_SCOPE+SCOPE_EXTRA[kind];tokens=tuple(k for k in scope_fields if k.endswith('_token'))
    fields={}
    for src,ss in specs.items():
        fs={}
        for item in ss.split():
            k,t=item.split(':') if ':' in item else (item,'b')
            fs[k]=('count','integer_vector') if t=='n' else ('fraction','fraction_samples') if t=='f' else ('flag','binary_vector')
        fs.update(sample_ids=('count','integer_vector'),capture_complete=('flag','bool'),source_qualified=('flag','binary_vector'))
        fs.update({k:('token','token') for k in tokens});fields[src]=fs
    targets={('time.int.'+SLUGS[kind],'e2'):kind+'_historical_corroboration',('time.int.'+SLUGS[kind],'e3'):kind+'_historical_discriminator'}
    def evaluate(b,discriminator=False):
        if kind!='flapping':
            _require(_stamp(b.scope['baseline_start'])<_stamp(b.scope['baseline_end'])<=_stamp(b.scope['window_start']),'invalid historical baseline ordering')
        if kind=='forecast':
            _require(_stamp(b.scope['forecast_origin'])<=b.as_of and _stamp(b.scope['forecast_origin'])<=_stamp(b.scope['target_start'])<_stamp(b.scope['target_end']) and _stamp(b.scope['target_start'])>=b.as_of,'forecast target must be prospective at replay as-of')
        rows={src:b.values(src,'current',list(fs)) for src,fs in fields.items()}
        flags=[];details=[];seen=set();c=b.criteria
        for group in zip(*rows.values()):
            merged={};ids=group[0]['sample_ids'];n=len(ids)
            _require(n>=c['min_events'] and all(i>0 for i in ids) and len(set(ids))==n and not seen.intersection(ids),'duplicate or insufficient historical temporal observations')
            seen.update(ids)
            for row in group:
                _require(row['capture_complete'] and all(row[k]==b.scope[k] for k in tokens) and row['sample_ids']==ids,'incomplete or mismatched exact temporal scope')
                _require(len(row['source_qualified'])==n and all(row['source_qualified']),'unqualified temporal source observation')
                for k,vec in row.items():
                    if k in (*tokens,'sample_ids','capture_complete','source_qualified'):continue
                    _require(len(vec)==n and (k not in merged or merged[k]==vec),'misaligned or conflicting temporal observation')
                    merged[k]=vec
            eligible=adverse=excluded=failed_total=population_total=0
            for i in range(n):
                x={k:vec[i] for k,vec in merged.items()}
                _require(all(v for k,v in x.items() if k.endswith('_verified')),'unverified temporal context')
                population=x['population'];failed=x['outcome_failed']
                _require(population>=c['min_events'] and population==failed+x['outcome_success']+x['outcome_unknown'] and not x['outcome_unknown'],'unresolved or impossible observed outcome partition')
                confounded=bool(x.get('composition_changed',0) or x.get('selective_disappearance',0))
                if kind!='flapping':
                    _require(x['reference_population']>=c['min_events'] and x['reference_failed']<=x['reference_population'],'invalid baseline eligible outcomes')
                    deficit=Fraction(failed,population)-Fraction(x['reference_failed'],x['reference_population'])
                if kind=='silent':
                    confounded|=bool(x['matching_alarm'] or x['planned_maintenance'])
                    condition=deficit>=_q(c['deficit_increase'])
                elif kind=='cohort':
                    confounded|=bool(x['repeated_observations'])
                    condition=deficit>=_q(c['deficit_increase'])
                elif kind=='flapping':
                    _require(x['eligible_checks']>=c['min_events'] and x['distinct_transitions']<=x['eligible_checks'] and x['raises']+x['clears']==x['distinct_transitions'] and abs(x['raises']-x['clears'])<=1 and x['total_notifications']==x['distinct_transitions']+x['duplicate_notifications'],'invalid lifecycle partition')
                    confounded|=bool(x['duplicate_notifications'])
                    condition=min(x['raises'],x['clears'])>=2 and Fraction(x['distinct_transitions'],x['eligible_checks'])>=_q(c['deficit_increase'])
                elif kind=='change':
                    _require(x['control_population']>=c['min_events'] and max(x['control_before_failed'],x['control_after_failed'])<=x['control_population'],'invalid control account')
                    confounded|=not x['effective_change'] or bool(x['concurrent_change'] or x['unrelated_fault'])
                    control_delta=Fraction(x['control_after_failed']-x['control_before_failed'],x['control_population'])
                    condition=deficit-control_delta>=_q(c['deficit_increase'])
                elif kind=='forecast':
                    _require(x['heldout_trials']>=c['min_events'] and x['heldout_events']<=x['heldout_trials'],'invalid matured historical forecast outcomes')
                    confounded|=bool(x['future_feature'] or x['out_of_domain']) or abs(Fraction(x['heldout_events'],x['heldout_trials'])-_q(x['heldout_probability']))>_q(c['deficit_increase'])
                    condition=_q(x['risk'])-_q(x['reference_risk'])>=_q(c['deficit_increase'])
                else:
                    _require(x['a_lower']<=x['a_upper'] and x['b_lower']<=x['b_upper'],'invalid policy score bounds')
                    confounded|=bool(x['unsupported_point_value'])
                    condition=x['a_lower']<x['b_upper'] and x['a_upper']>x['b_lower']
                if confounded:excluded+=1;continue
                eligible+=1;adverse+=int(condition);failed_total+=failed;population_total+=population
            if discriminator:
                _require(excluded or eligible>=c['min_events'],'insufficient qualified temporal support');flags.append(excluded==0)
            else:
                _require(not excluded and eligible>=c['min_events'],'confounded or insufficient qualified temporal support');flags.append(Fraction(adverse,eligible)>=_q(c['adverse_floor']))
            details.append({'eligible_observations':m(eligible,'count'),'adverse_observations':m(adverse,'count'),'excluded_observations':m(excluded,'count'),'observed_failed':m(failed_total,'count'),'observed_population':m(population_total,'count')})
        return sustain(b,flags,details)
    a,d=targets.values();v=RELEASES[kind]
    # Two legacy definitions debut in v0.109; assign separately pinned patch versions.
    patch=2 if kind=='cohort' else 1
    return dict(definition_version=f'0.{v-27}.{patch}',definition_schema=f'calculation-definition-v{v}',snapshot_schema=f'calculation-snapshot-v{v}',
      target_map=targets,required_map={x:set(fields) for x in targets.values()},metrics={a:'temporal_'+SLUGS[kind].replace('-','_')+'_corroboration',d:'temporal_'+SLUGS[kind].replace('-','_')+'_discriminator'},
      fields=fields,calculators={a:evaluate,d:lambda b:evaluate(b,True)},calculator_prefix='synthetic.calculator.temporal.',
      direction=('DL','UL'),source_prefix='synthetic.',comparison=False,session_scope_fields=scope_fields)

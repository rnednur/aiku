"""Exact historical site/cluster energy contracts; no direction assignment or control action."""
from fractions import Fraction
from .calculation import _require,_q
from .core import _stamp
from .calculation_v038 import sustain,m
from .reliability_calculation import BASE_CRITERIA
CRITERIA={**BASE_CRITERIA,'rf_drop_db':5}
BASE=('boundary_token','window_start','window_end')
REF=('baseline_token','baseline_start','baseline_end')
SCENARIO=('scenario_token','forecast_origin','target_start','target_end')
SOURCES={
 'meter':'meter_intervals','asset':'asset_meter_hierarchy','volume':'unique_delivery_aggregates',
 'demand':'resource_demand_aggregates','protected':'protected_service_aggregates',
 'dep':'cluster_dependencies','state':'resource_state_history','environment':'environment_and_auxiliary',
 'comparison':'energy_comparators','population':'active_population_aggregates',
 'policy':'site_decision_context','scenario':'investment_scenario_artifacts'}
# Exact source and scope contract for all four routes of each historical unit.
CONTRACTS={
 'meter-boundary-gap':(116,1,'meter asset comparison',BASE+REF),
 'energy-per-gb':(117,1,'meter asset volume demand protected comparison',BASE+('service_scope_token',)+REF),
 'energy-per-active-user':(117,2,'meter asset population demand protected comparison',BASE+('population_scope_token','service_scope_token')+REF),
 'idle-baseload':(117,3,'meter asset demand state environment protected comparison',BASE+('service_scope_token','asset_scope_token')+REF),
 'cooling-overhead':(117,4,'meter asset environment demand comparison',BASE+('asset_scope_token','service_scope_token')+REF),
 'low-utilization':(118,1,'asset demand protected dep state comparison',BASE+('service_scope_token','cluster_scope_token','asset_scope_token')+REF),
 'coverage-obligation':(118,2,'asset protected dep demand policy comparison',BASE+('service_scope_token','cluster_scope_token','policy_token')+REF),
 'sector-band-imbalance':(118,3,'asset demand protected dep comparison',BASE+('service_scope_token','cluster_scope_token')+REF),
 'sleep-opportunity':(119,1,'meter asset state demand protected dep policy comparison scenario',BASE+('asset_scope_token','service_scope_token','cluster_scope_token','policy_token')+REF+SCENARIO),
 'cluster-energy-comparison':(119,2,'meter asset volume demand protected dep state environment comparison',BASE+('service_scope_token','cluster_scope_token','asset_scope_token')+REF),
 'post-saving-service-gap':(119,3,'meter asset volume demand protected dep state comparison policy',BASE+('service_scope_token','cluster_scope_token','asset_scope_token')+REF+('policy_token',)),
 'investment-priority-gap':(120,1,'asset demand volume protected dep comparison scenario policy',BASE+('service_scope_token','cluster_scope_token')+REF+SCENARIO+('policy_token',))}
# Fields are independently normalized upstream, not vendor counters or actual price inputs.
ROLE_FIELDS={
 'meter':'meter_verified observed_kwh:k independent_observed_kwh:k',
 'asset':'asset_verified comparable_meter_boundary',
 'volume':'delivery_verified delivered_gb:g',
 'demand':'demand_verified occupied_resources:n usable_resources:n denied_demand:n',
 'protected':'protected_scope_verified successes:n failures:n unresolved:n eligible_tests:n',
 'dep':'dependency_verified effective_alternatives_verified',
 'state':'effective_state_verified',
 'environment':'environment_verified',
 'comparison':'reference_verified reference_kwh:k reference_gb:g reference_successes:n reference_eligible:n',
 'population':'population_verified unique_active_users:n independent_unique_users:n',
 'policy':'policy_verified',
 'scenario':'scenario_verified future_feature_used'}
EXTRA={
 'meter-boundary-gap':{'asset':'meter_membership_changed','comparison':'common_scope_current_kwh:k common_scope_reference_kwh:k'},
 'energy-per-gb':{'volume':'unique_delivery_verified independent_delivered_gb:g'},
 'energy-per-active-user':{'population':'dedup_verified activity_definition_matched population_suppressed','comparison':'reference_active_users:n'},
 'idle-baseload':{'state':'controllable_state_known','environment':'fixed_subsystem_kwh:k','comparison':'reference_occupied:n reference_usable:n'},
 'cooling-overhead':{'environment':'matched_weather radio_kwh:k reference_radio_kwh:k cooling_kwh:k reference_cooling_kwh:k'},
 'low-utilization':{'state':'resource_available_verified','dep':'contingency_coverage_verified'},
 'coverage-obligation':{'protected':'unique_protected_tests:n','policy':'obligation_applies'},
 'sector-band-imbalance':{'demand':'other_occupied:n other_usable:n','dep':'overlap_compatibility_present'},
 'sleep-opportunity':{'state':'controllable_state_known','policy':'protected_operations_excluded','scenario':'recipient_required:n recipient_headroom:n wakeup_bound_verified'},
 'cluster-energy-comparison':{'asset':'nonoverlap_meter_hierarchy_verified','volume':'unique_delivery_verified independent_delivered_gb:g','environment':'matched_weather','dep':'members_stable'},
 'post-saving-service-gap':{'state':'documented_state_change','volume':'unique_delivery_verified independent_delivered_gb:g','dep':'members_stable'},
 'investment-priority-gap':{'volume':'unique_delivery_verified independent_delivered_gb:g','scenario':'joint_scenarios_verified a_scenario_one:f b_scenario_one:f a_scenario_two:f b_scenario_two:f'}}
# Normal/positive values and per-kind alternative explanations are exercised by replay.
DEFAULTS=dict(observed_kwh=100,independent_observed_kwh=100,reference_kwh=100,
 delivered_gb=100,independent_delivered_gb=100,reference_gb=100,occupied_resources=20,usable_resources=100,denied_demand=0,
 successes=95,failures=5,unresolved=0,eligible_tests=100,reference_successes=95,reference_eligible=100,
 unique_active_users=100,independent_unique_users=100,reference_active_users=100,
 meter_membership_changed=0,common_scope_current_kwh=100,common_scope_reference_kwh=100,
 population_suppressed=0,future_feature_used=0,fixed_subsystem_kwh=80,reference_occupied=90,reference_usable=100,
 radio_kwh=80,reference_radio_kwh=80,cooling_kwh=20,reference_cooling_kwh=20,
 unique_protected_tests=70,other_occupied=20,other_usable=100,recipient_required=20,recipient_headroom=60,
 a_scenario_one=.8,b_scenario_one=.5,a_scenario_two=.3,b_scenario_two=.6)
POSITIVE={
 'meter-boundary-gap':dict(observed_kwh=140,independent_observed_kwh=140,meter_membership_changed=1),
 'energy-per-gb':dict(observed_kwh=140,independent_observed_kwh=140),
 'energy-per-active-user':dict(observed_kwh=140,independent_observed_kwh=140),
 'idle-baseload':dict(), 'cooling-overhead':dict(observed_kwh=140,independent_observed_kwh=140,cooling_kwh=60),
 'low-utilization':dict(), 'coverage-obligation':dict(),
 'sector-band-imbalance':dict(occupied_resources=90),
 'sleep-opportunity':dict(), 'cluster-energy-comparison':dict(observed_kwh=60,independent_observed_kwh=60),
 'post-saving-service-gap':dict(observed_kwh=60,independent_observed_kwh=60,successes=40,failures=60),
 'investment-priority-gap':dict()}
NORMAL={
 'meter-boundary-gap':dict(observed_kwh=100,independent_observed_kwh=100,meter_membership_changed=0),
 'energy-per-gb':dict(observed_kwh=100,independent_observed_kwh=100),
 'energy-per-active-user':dict(observed_kwh=100,independent_observed_kwh=100),
 'idle-baseload':dict(observed_kwh=30,independent_observed_kwh=30,fixed_subsystem_kwh=20),
 'cooling-overhead':dict(observed_kwh=100,independent_observed_kwh=100,cooling_kwh=20),
 'low-utilization':dict(occupied_resources=80), 'coverage-obligation':dict(unique_protected_tests=0),
 'sector-band-imbalance':dict(occupied_resources=50),
 'sleep-opportunity':dict(occupied_resources=80), 'cluster-energy-comparison':dict(observed_kwh=100,independent_observed_kwh=100),
 'post-saving-service-gap':dict(successes=95,failures=5),
 'investment-priority-gap':dict(a_scenario_two=.8)}
CONFOUNDER={
 'meter-boundary-gap':dict(comparable_meter_boundary=0),
 'energy-per-gb':dict(comparable_meter_boundary=0),
 'energy-per-active-user':dict(activity_definition_matched=0),
 'idle-baseload':dict(denied_demand=10),
 'cooling-overhead':dict(matched_weather=0),
 'low-utilization':dict(denied_demand=10),
 'coverage-obligation':dict(obligation_applies=0),
 'sector-band-imbalance':dict(overlap_compatibility_present=0),
 'sleep-opportunity':dict(protected_operations_excluded=0),
 'cluster-energy-comparison':dict(matched_weather=0),
 'post-saving-service-gap':dict(members_stable=0),
 'investment-priority-gap':dict(future_feature_used=1)}
# All typed fields must be independently scoped and complete; e3 is separate
# from discrepancy support. Known alternatives refute e3, missing state is unknown.
def family(kind):
    release,patch,roles,scope_fields=CONTRACTS[kind];roles=roles.split()
    specs={r:ROLE_FIELDS[r]+(' '+EXTRA[kind][r] if r in EXTRA.get(kind,{}) else '') for r in roles}
    # Remove unrelated reference quantities from scopes where they are not used.
    tokens=tuple(k for k in scope_fields if k.endswith('_token'))
    fields={}
    for role,ss in specs.items():
        fs={}
        for item in ss.split():
            k,t=item.split(':') if ':' in item else (item,'b')
            fs[k]={'n':('count','integer_vector'),'k':('kWh','bounded_numeric_vector'),'g':('GB','bounded_numeric_vector'),'f':('fraction','fraction_samples'),'b':('flag','binary_vector')}[t]
            if k.endswith('_resources') or k in ('reference_occupied','reference_usable','other_occupied','other_usable','recipient_required','recipient_headroom'):
                fs[k]=('prb_symbol','integer_vector')
        fs.update(sample_ids=('count','integer_vector'),capture_complete=('flag','bool'),source_qualified=('flag','binary_vector'))
        fs.update({k:('token','token') for k in tokens});fields['site_energy_'+SOURCES[role]]=fs
    slug=kind.replace('-','_');targets={('site.en.'+kind,e):slug+'_'+suffix for e,suffix in (('symptom','anomaly'),('e1','observation'),('e2','corroboration'),('e3','discriminator'))}
    def evaluate(b,stage):
        _require(_stamp(b.scope['baseline_start'])<_stamp(b.scope['baseline_end'])<=_stamp(b.scope['window_start']) and _stamp(b.scope['baseline_end'])-_stamp(b.scope['baseline_start'])==_stamp(b.scope['window_end'])-_stamp(b.scope['window_start']),'unmatched historical baseline interval')
        if 'scenario' in roles:_require(_stamp(b.scope['forecast_origin'])<=b.as_of<=_stamp(b.scope['target_start'])<_stamp(b.scope['target_end']),'invalid prospective scenario horizon')
        rows={src:b.values(src,'current',list(fs)) for src,fs in fields.items()}
        flags=[];details=[];seen=set();c=b.criteria;d=_q(c['deficit_increase']);af=_q(c['adverse_floor'])
        for group in zip(*rows.values()):
            merged={};ids=group[0]['sample_ids'];n=len(ids)
            _require(n>=c['min_events'] and all(i>0 for i in ids) and len(set(ids))==n and not seen.intersection(ids),'duplicate or insufficient independent energy observations')
            seen.update(ids)
            for row in group:
                _require(row['capture_complete'] and all(row[k]==b.scope[k] for k in tokens) and row['sample_ids']==ids,'incomplete or mismatched directionless site scope')
                _require(len(row['source_qualified'])==n and all(row['source_qualified']),'unqualified meter or service observation')
                for k,vec in row.items():
                    if k in (*tokens,'sample_ids','capture_complete','source_qualified'):continue
                    _require(len(vec)==n and (k not in merged or merged[k]==vec),'misaligned or conflicting energy observation')
                    merged[k]=vec
            qualified=adverse=excluded=0;aggregate={}
            for i in range(n):
                x={k:_q(vec[i]) for k,vec in merged.items()}
                _require(all(v for k,v in x.items() if k.endswith('_verified')),'unverified asset, meter, comparator or service context')
                confound=not x['comparable_meter_boundary']
                if 'demand' in roles:
                    _require(x['usable_resources']>0 and x['occupied_resources']<=x['usable_resources'],'impossible eligible resource account')
                    occupancy=Fraction(x['occupied_resources'],x['usable_resources'])
                    confound|=bool(x['denied_demand'])
                if 'protected' in roles:
                    _require(x['eligible_tests']>=c['min_events'] and x['successes']+x['failures']+x['unresolved']==x['eligible_tests'] and not x['unresolved'] and x['reference_eligible']>=c['min_events'] and x['reference_successes']<=x['reference_eligible'],'unresolved or impossible protected outcome partition')
                    service_delta=Fraction(x['successes'],x['eligible_tests'])-Fraction(x['reference_successes'],x['reference_eligible'])
                if 'meter' in roles:
                    _require(x['reference_kwh']>0,'invalid positive baseline meter total')
                    change=(x['observed_kwh']-x['reference_kwh'])/x['reference_kwh']
                    # Different independent readings are unknown, not an assumed zero or averaged value.
                    if stage in ('corroboration','discriminator'):_require(x['observed_kwh']==x['independent_observed_kwh'],'independent calibrated meter readings conflict')
                if 'volume' in roles:
                    _require(x['delivered_gb']>0 and x['reference_gb']>0,'zero or unqualified unique delivery denominator')
                    _require(x['delivered_gb']==x['independent_delivered_gb'],'independent unique delivery totals conflict')
                if 'scenario' in roles:confound|=bool(x['future_feature_used'])
                if kind=='meter-boundary-gap':
                    _require(x['common_scope_reference_kwh']>0,'invalid reconciled boundary reference')
                    common=(x['common_scope_current_kwh']-x['common_scope_reference_kwh'])/x['common_scope_reference_kwh']
                    condition=abs(change)>=d and abs(common)<d and bool(x['meter_membership_changed'])
                    measures={'reported_energy_change':change,'common_scope_energy_change':common}
                elif kind in ('energy-per-gb','energy-per-active-user'):
                    if kind=='energy-per-gb':den,ref=x['delivered_gb'],x['reference_gb'];unit='kWh/GB'
                    else:
                        _require(not x['population_suppressed'] and x['unique_active_users']>0 and x['reference_active_users']>0 and x['unique_active_users']==x['independent_unique_users'],'unresolved or zero qualified population')
                        den,ref=x['unique_active_users'],x['reference_active_users'];unit='kWh/count';confound|=not x['activity_definition_matched']
                    current=Fraction(x['observed_kwh'])/Fraction(den);reference=Fraction(x['reference_kwh'])/Fraction(ref)
                    condition=(current-reference)/reference>=d
                    confound|=abs(service_delta)>=d
                    measures={'current_intensity':(current,unit),'reference_intensity':(reference,unit)}
                elif kind=='idle-baseload':
                    _require(x['reference_usable']>0 and x['reference_occupied']<=x['reference_usable'] and x['fixed_subsystem_kwh']<=x['observed_kwh'],'invalid fixed-load or demand ledger')
                    condition=occupancy<=1-af and Fraction(x['reference_occupied'],x['reference_usable'])>=af and 1+change>=af and Fraction(x['fixed_subsystem_kwh'])/max(Fraction(1,1000000),Fraction(x['observed_kwh']))>=af
                    measures={'occupied_share':occupancy,'energy_retained_fraction':1+change}
                elif kind=='cooling-overhead':
                    _require(x['radio_kwh']+x['cooling_kwh']<=x['observed_kwh'] and x['reference_radio_kwh']+x['reference_cooling_kwh']<=x['reference_kwh'] and x['reference_radio_kwh']>0,'invalid component energy reconciliation')
                    confound|=not x['matched_weather']
                    condition=change>=d and abs(x['radio_kwh']-x['reference_radio_kwh'])/x['reference_radio_kwh']<d and x['cooling_kwh']-x['reference_cooling_kwh']>=d*x['reference_kwh']
                    measures={'facility_energy_increase':change,'cooling_energy_change':(x['cooling_kwh']-x['reference_cooling_kwh'],'kWh')}
                elif kind=='low-utilization':
                    condition=occupancy<=1-af
                    measures={'occupied_eligible_resource_share':occupancy}
                elif kind=='coverage-obligation':
                    _require(x['unique_protected_tests']<=x['eligible_tests'],'invalid unique protected-service ledger')
                    condition=occupancy<=1-af and Fraction(x['unique_protected_tests'],x['eligible_tests'])>=d
                    confound|=not x['obligation_applies']
                    measures={'occupied_eligible_resource_share':occupancy,'unique_protected_share':Fraction(x['unique_protected_tests'],x['eligible_tests'])}
                elif kind=='sector-band-imbalance':
                    _require(x['other_usable']>0 and x['other_occupied']<=x['other_usable'],'invalid second eligible pool')
                    other=Fraction(x['other_occupied'],x['other_usable']);condition=occupancy>=af and other<=1-af
                    confound|=not x['overlap_compatibility_present']
                    measures={'loaded_pool_share':occupancy,'other_pool_share':other}
                elif kind=='sleep-opportunity':
                    condition=occupancy<=1-af and x['observed_kwh']>=d*x['reference_kwh'] and x['recipient_required']<=x['recipient_headroom']
                    confound|=not x['protected_operations_excluded']
                    measures={'occupied_eligible_resource_share':occupancy,'recipient_headroom_after_displacement':(x['recipient_headroom']-x['recipient_required'],'prb_symbol')}
                elif kind=='cluster-energy-comparison':
                    confound|=not(x['matched_weather'] and x['members_stable']) or abs(service_delta)>=d or abs(x['delivered_gb']-x['reference_gb'])/x['reference_gb']>=d
                    condition=abs(change)>=d
                    measures={'net_cluster_energy_change':(x['observed_kwh']-x['reference_kwh'],'kWh'),'qualified_service_change':service_delta}
                elif kind=='post-saving-service-gap':
                    confound|=not x['members_stable']
                    condition=change<=-d and service_delta<=-d
                    measures={'energy_change':change,'qualified_service_change':service_delta}
                else:
                    one=x['a_scenario_one']-x['b_scenario_one'];two=x['a_scenario_two']-x['b_scenario_two']
                    condition=one*two<0
                    measures={'scenario_one_score_difference':one,'scenario_two_score_difference':two}
                for k,v in measures.items():
                    nval,unit=v if isinstance(v,tuple) else (v,'fraction')
                    aggregate[k]=(aggregate.get(k,(0,unit))[0]+Fraction(nval),unit)
                if confound:excluded+=1
                else:qualified+=1
                # An observed discrepancy can survive a known competing explanation;
                # it does not establish the hypothesized mechanism.
                if condition:adverse+=1
            if stage=='discriminator':flags.append(excluded==0)
            elif stage=='anomaly':flags.append(Fraction(adverse,n)>=af)
            else:
                _require(not excluded and qualified>=c['min_events'],'confounded or insufficient qualified energy evidence')
                flags.append(Fraction(adverse,qualified)>=af)
            details.append({'qualified_observations':m(qualified,'count'),'adverse_observations':m(adverse,'count'),'excluded_observations':m(excluded,'count'),
                            **{k:m(v/n,unit) for k,(v,unit) in aggregate.items()}})
        return sustain(b,flags,details)
    return dict(definition_version=f'0.{release-27}.{patch}',definition_schema=f'calculation-definition-v{release}',snapshot_schema=f'calculation-snapshot-v{release}',
      target_map=targets,required_map={op:set(fields) for op in targets.values()},metrics={op:'site_energy_anomaly_observed' if e=='symptom' else 'site_energy_'+op for (_,e),op in targets.items()},
      fields=fields,calculators={op:(lambda b,stage=op.rsplit('_',1)[1]:evaluate(b,stage)) for op in targets.values()},calculator_prefix='synthetic.calculator.site_energy.',
      direction=None,source_prefix='synthetic.',comparison=False,session_scope_fields=scope_fields)

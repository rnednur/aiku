"""Exact directionless investigation review contracts, using qualified synthetic case records.

No execution, acquisition, queue mutation, approval or private trace payloads.
"""
from fractions import Fraction
from .calculation import _require,_q
from .core import _stamp
from .calculation_v038 import sustain,m
from .reliability_calculation import BASE_CRITERIA
CRITERIA={**BASE_CRITERIA,'rf_drop_db':5}
BASE=('case_token','scope_token','window_start','window_end','episode_token','as_of')
SOURCES={'trigger':'trigger_episodes','case':'case_state','scope':'effective_scope_relationships',
  'impact':'aggregate_impact','policy':'review_policy_snapshot','queue':'review_queue_budget',
  'candidate':'candidate_contracts','evidence':'evidence_quality_lineage','outcome':'reviewed_outcome',
  'trace':'investigation_trace_metadata'}
CONTRACTS={
 'silent-trigger-gap':(121,1,'trigger scope impact evidence',BASE),
 'duplicate-investigation':(121,2,'trigger case scope impact',BASE),
 'contradictory-evidence':(122,1,'case scope evidence candidate',BASE+('candidate_set_token',)),
 'route-access-gap':(122,2,'case scope policy evidence candidate',BASE+('policy_token','candidate_set_token')),
 'budget-exhaustion':(123,1,'case policy queue candidate',BASE+('policy_token','candidate_set_token')),
 'priority-uncertainty':(123,2,'case impact policy queue',BASE+('policy_token',)),
 'protected-scope':(123,3,'case scope impact policy',BASE+('policy_token',)),
 'review-escalation':(123,4,'case scope impact policy evidence candidate',BASE+('policy_token','candidate_set_token')),
 'stop-premature':(123,5,'case scope evidence candidate policy',BASE+('candidate_set_token','policy_token')),
 'feedback-trace-gap':(124,1,'case policy evidence candidate outcome trace',BASE+('policy_token','candidate_set_token','outcome_start','outcome_end','trace_token'))}
# Source-level validation flags verify the observation/metadata, not policy permission.
ROLE_FIELDS={'trigger':'trigger_lineage_verified','case':'case_version_verified','scope':'effective_scope_verified',
 'impact':'aggregate_scope_verified','policy':'policy_metadata_verified','queue':'queue_snapshot_verified',
 'candidate':'candidate_revision_verified','evidence':'evidence_lineage_verified','outcome':'outcome_scope_verified',
 'trace':'trace_inventory_verified'}
EXTRA={
 'silent-trigger-gap':{'trigger':'alarm_capture_complete corresponding_alarm_present planned_maintenance',
   'impact':'confirmed_failed:n successful:n unknown_outcomes:n eligible:n reference_failed:n reference_eligible:n',
   'scope':'matched_cohort','evidence':'independent_service_verified model_only'},
 'duplicate-investigation':{'trigger':'new_trigger_qualified correlation_key_matches materially_new_episode materially_changed_severity',
   'case':'case_open','scope':'effective_overlap_verified new_failure_domain','impact':'new_affected_scope'},
 'contradictory-evidence':{'case':'case_question_matched','scope':'same_window_and_scope',
   'candidate':'same_metric_contract','evidence':'assertion_a:state assertion_b:state independent_lineage stale_or_unmatched'},
 'route-access-gap':{'case':'case_question_matched','scope':'exact_applicability_verified',
   'policy':'access_metadata_present stale_mapping','candidate':'required_predicates:n',
   'evidence':'known_true:n known_false:n unknown_predicates:n missing_route:n access_unresolved:n access_denied:n access_ready:n'},
 'budget-exhaustion':{'case':'case_question_matched','policy':'external_quota_verified quota:n',
   'queue':'planned_requests:n independent_count:n','candidate':'exact_request_routes_verified counts_treated_as_cost'},
 'priority-uncertainty':{'case':'eligible_case_set_matched','impact':'aggregate_exposure_verified criticality_status:state',
   'policy':'approved_policy_context joint_scenarios_verified arbitrary_imputation',
   'queue':'a_scenario_one:f b_scenario_one:f a_scenario_two:f b_scenario_two:f'},
 'protected-scope':{'case':'requested_review_scope_matched','scope':'restricted_intersection_verified',
   'impact':'protected_exposure_known','policy':'authorization_status:state policy_current override_assumed'},
 'review-escalation':{'case':'requested_review_scope_matched','scope':'scope_intersection_known',
   'impact':'criticality_status:state','policy':'policy_status:state escalation_criterion_met override_assumed',
   'evidence':'review_reason_lineage_verified','candidate':'candidate_context_matched'},
 'stop-premature':{'case':'proposed_stop_recorded','scope':'matching_candidate_scope',
   'evidence':'supported_candidates:n refuted_candidates:n unresolved_candidates:n independently_qualified_counts_verified',
   'candidate':'applicable_candidates:n complete_candidate_universe','policy':'causal_closure_claimed'},
 'feedback-trace-gap':{'case':'reviewed_case_matched','policy':'approved_logging_contract',
   'evidence':'material_evidence_inventory_verified','candidate':'decision_context_matched',
   'outcome':'actual_review_outcome_recorded inferred_success_from_closure',
   'trace':'required_material_steps:n recorded_usable_steps:n missing_steps:n failed_steps:n independent_expected_steps:n private_payload_required'}}
DEFAULTS=dict(corresponding_alarm_present=0,planned_maintenance=0,confirmed_failed=70,successful=30,unknown_outcomes=0,
 eligible=100,reference_failed=5,reference_eligible=100,model_only=0,materially_new_episode=0,materially_changed_severity=0,
 new_failure_domain=0,new_affected_scope=0,assertion_a=2,assertion_b=1,stale_or_unmatched=0,
 required_predicates=10,known_true=6,known_false=1,unknown_predicates=3,missing_route=1,access_unresolved=1,access_denied=1,access_ready=0,
 stale_mapping=0,quota=10,planned_requests=14,independent_count=14,counts_treated_as_cost=0,
 criticality_status=2,arbitrary_imputation=0,a_scenario_one=.8,b_scenario_one=.5,a_scenario_two=.3,b_scenario_two=.6,
 authorization_status=0,override_assumed=0,policy_status=2,escalation_criterion_met=1,
 supported_candidates=1,refuted_candidates=1,unresolved_candidates=2,applicable_candidates=4,causal_closure_claimed=0,
 inferred_success_from_closure=0,required_material_steps=10,recorded_usable_steps=6,missing_steps=3,failed_steps=1,
 independent_expected_steps=10,private_payload_required=0)
NORMAL={
 'silent-trigger-gap':dict(confirmed_failed=5,successful=95),
 'duplicate-investigation':dict(case_open=0),
 'contradictory-evidence':dict(assertion_b=2),
 'route-access-gap':dict(known_true=9,known_false=1,unknown_predicates=0,missing_route=0,access_unresolved=0,access_denied=0),
 'budget-exhaustion':dict(planned_requests=8,independent_count=8),
 'priority-uncertainty':dict(a_scenario_two=.8),
 'protected-scope':dict(authorization_status=2),
 'review-escalation':dict(escalation_criterion_met=0),
 'stop-premature':dict(refuted_candidates=3,unresolved_candidates=0),
 'feedback-trace-gap':dict(recorded_usable_steps=10,missing_steps=0,failed_steps=0)}
CONFOUNDER={
 'silent-trigger-gap':dict(planned_maintenance=1),
 'duplicate-investigation':dict(materially_changed_severity=1),
 'contradictory-evidence':dict(independent_lineage=0),
 'route-access-gap':dict(stale_mapping=1),
 'budget-exhaustion':dict(counts_treated_as_cost=1),
 'priority-uncertainty':dict(arbitrary_imputation=1),
 'protected-scope':dict(override_assumed=1),
 'review-escalation':dict(override_assumed=1),
 'stop-premature':dict(causal_closure_claimed=1),
 'feedback-trace-gap':dict(inferred_success_from_closure=1)}
def family(kind):
    release,patch,roles,scope_fields=CONTRACTS[kind];roles=roles.split()
    specs={r:ROLE_FIELDS[r]+' '+EXTRA[kind][r] for r in roles}
    tokens=tuple(k for k in scope_fields if k.endswith('_token'))
    fields={}
    for role,ss in specs.items():
        fs={}
        for item in ss.split():
            k,t=item.split(':') if ':' in item else (item,'b')
            fs[k]={'n':('count','integer_vector'),'b':('flag','binary_vector'),'state':('outcome_code','direction_vector'),'f':('fraction','fraction_samples')}[t]
        fs.update(sample_ids=('count','integer_vector'),capture_complete=('flag','bool'),source_qualified=('flag','binary_vector'))
        fs.update({k:('token','token') for k in tokens});fields['investigation_'+SOURCES[role]]=fs
    slug=kind.replace('-','_');targets={('invest.int.'+kind,e):slug+'_'+suffix for e,suffix in (('symptom','anomaly'),('e1','observation'),('e2','corroboration'),('e3','discriminator'))}
    def evaluate(b,stage):
        _require(_stamp(b.scope['as_of'])==b.as_of,'case metadata as-of differs from exact observation request')
        if 'outcome' in roles:_require(_stamp(b.scope['outcome_start'])<_stamp(b.scope['outcome_end'])<=b.as_of,'outcome window not mature at replay as-of')
        rows={src:b.values(src,'current',list(fs)) for src,fs in fields.items()}
        flags=[];details=[];seen=set();c=b.criteria;d=_q(c['deficit_increase']);af=_q(c['adverse_floor'])
        for group in zip(*rows.values()):
            merged={};ids=group[0]['sample_ids'];n=len(ids)
            _require(n>=c['min_events'] and all(i>0 for i in ids) and len(set(ids))==n and not seen.intersection(ids),'duplicate or insufficient distinct case observations')
            seen.update(ids)
            for row in group:
                _require(row['capture_complete'] and all(row[k]==b.scope[k] for k in tokens) and row['sample_ids']==ids,'incomplete or mismatched exact case scope')
                _require(len(row['source_qualified'])==n and all(row['source_qualified']),'unqualified case metadata')
                for k,vec in row.items():
                    if k in (*tokens,'sample_ids','capture_complete','source_qualified'):continue
                    _require(len(vec)==n and (k not in merged or merged[k]==vec),'misaligned or conflicting investigation observation')
                    merged[k]=vec
            qualified=adverse=excluded=0;aggregate={}
            for i in range(n):
                x={k:_q(vec[i]) for k,vec in merged.items()}
                _require(all(v for k,v in x.items() if k.endswith('_verified')),'unverified observation, contract or review lineage')
                confound=False
                if kind=='silent-trigger-gap':
                    _require(x['alarm_capture_complete'] and x['eligible']>=c['min_events'] and x['reference_eligible']>=c['min_events'] and x['confirmed_failed']+x['successful']+x['unknown_outcomes']==x['eligible'] and not x['unknown_outcomes'] and x['reference_failed']<=x['reference_eligible'],'unknown alarm visibility or invalid outcome partition')
                    delta=Fraction(x['confirmed_failed'],x['eligible'])-Fraction(x['reference_failed'],x['reference_eligible'])
                    condition=delta>=d and not x['corresponding_alarm_present']
                    confound=bool(x['planned_maintenance'] or x['model_only'] or not x['matched_cohort'])
                    measures={'qualified_failure_share_increase':delta}
                elif kind=='duplicate-investigation':
                    condition=bool(x['new_trigger_qualified'] and x['correlation_key_matches'] and x['case_open'])
                    confound=bool(x['materially_new_episode'] or x['materially_changed_severity'] or x['new_failure_domain'] or x['new_affected_scope'])
                    measures={'qualified_open_case_key_match':int(condition)}
                elif kind=='contradictory-evidence':
                    # State codes 0 unknown, 1 qualified false, 2 qualified true.
                    _require(x['assertion_a']!=0 and x['assertion_b']!=0,'unresolved assertion cannot establish contradiction')
                    condition=bool(x['assertion_a']!=x['assertion_b'])
                    confound=not(x['same_window_and_scope'] and x['same_metric_contract'] and x['independent_lineage']) or bool(x['stale_or_unmatched'])
                    measures={'distinct_qualified_assertion_conflict':int(condition)}
                elif kind=='route-access-gap':
                    _require(x['required_predicates']>0 and x['known_true']+x['known_false']+x['unknown_predicates']==x['required_predicates'] and x['missing_route']+x['access_unresolved']+x['access_denied']+x['access_ready']==x['unknown_predicates'],'invalid required predicate or access readiness partition')
                    gap=x['missing_route']+x['access_unresolved']+x['access_denied']
                    condition=gap>0
                    confound=bool(x['stale_mapping'] or not x['access_metadata_present'])
                    measures={'unknown_required_predicates':(x['unknown_predicates'],'count'),'required_route_access_gap':(gap,'count')}
                elif kind=='budget-exhaustion':
                    _require(x['external_quota_verified'] and x['independent_count']==x['planned_requests'],'unresolved quota or request count')
                    gap=x['planned_requests']-x['quota'];condition=gap>0
                    confound=bool(x['counts_treated_as_cost'])
                    measures={'review_request_quota_excess':(gap,'count')}
                elif kind=='priority-uncertainty':
                    one=x['a_scenario_one']-x['b_scenario_one'];two=x['a_scenario_two']-x['b_scenario_two']
                    condition=one*two<0 or x['criticality_status']==0
                    confound=bool(x['arbitrary_imputation'] or not x['approved_policy_context'])
                    measures={'scenario_one_score_difference':one,'scenario_two_score_difference':two,'criticality_unresolved':int(x['criticality_status']==0)}
                elif kind=='protected-scope':
                    # State codes are documented review metadata only:
                    # 0 unknown, 1 explicitly denied, 2 explicitly approved.
                    # None of these output states constitutes operational permission.
                    condition=x['authorization_status']!=2
                    confound=bool(x['override_assumed'] or not x['policy_current'])
                    measures={'authorization_unresolved_or_denied':int(condition)}
                elif kind=='review-escalation':
                    condition=bool(x['escalation_criterion_met'] or x['policy_status']==0 or x['criticality_status']==0)
                    confound=bool(x['override_assumed'])
                    measures={'qualified_review_required':int(condition)}
                elif kind=='stop-premature':
                    _require(x['complete_candidate_universe'] and x['applicable_candidates']>0 and x['supported_candidates']+x['refuted_candidates']+x['unresolved_candidates']==x['applicable_candidates'],'incomplete or impossible candidate partition')
                    condition=bool(x['proposed_stop_recorded'] and x['supported_candidates']>0 and x['unresolved_candidates']>0)
                    confound=bool(x['causal_closure_claimed'])
                    measures={'supported_candidates':(x['supported_candidates'],'count'),'unresolved_candidates':(x['unresolved_candidates'],'count')}
                else:
                    _require(x['required_material_steps']>0 and x['independent_expected_steps']==x['required_material_steps'] and x['recorded_usable_steps']+x['missing_steps']+x['failed_steps']==x['required_material_steps'],'invalid trace step partition')
                    gap=x['missing_steps']+x['failed_steps'];condition=gap>0
                    confound=bool(x['inferred_success_from_closure'] or x['private_payload_required'])
                    measures={'missing_material_trace_steps':(x['missing_steps'],'count'),'failed_steps_without_result':(x['failed_steps'],'count'),'qualified_trace_coverage':Fraction(x['recorded_usable_steps'],x['required_material_steps'])}
                for k,v in measures.items():
                    nval,unit=v if isinstance(v,tuple) else (v,'fraction')
                    aggregate[k]=(aggregate.get(k,(0,unit))[0]+Fraction(nval),unit)
                if confound:excluded+=1
                else:qualified+=1
                if condition:adverse+=1
            if stage=='discriminator':flags.append(excluded==0)
            elif stage=='anomaly':flags.append(Fraction(adverse,n)>=af)
            else:
                _require(not excluded and qualified>=c['min_events'],'confounded or insufficient qualified review evidence')
                flags.append(Fraction(adverse,qualified)>=af)
            details.append({'qualified_observations':m(qualified,'count'),'adverse_observations':m(adverse,'count'),'excluded_observations':m(excluded,'count'),
                            **{k:m(v/n,unit) for k,(v,unit) in aggregate.items()}})
        return sustain(b,flags,details)
    return dict(definition_version=f'0.{release-27}.{patch}',definition_schema=f'calculation-definition-v{release}',snapshot_schema=f'calculation-snapshot-v{release}',
      target_map=targets,required_map={op:set(fields) for op in targets.values()},metrics={op:'investigation_review_gap_observed' if e=='symptom' else 'investigation_'+op for (_,e),op in targets.items()},
      fields=fields,calculators={op:(lambda b,stage=op.rsplit('_',1)[1]:evaluate(b,stage)) for op in targets.values()},calculator_prefix='synthetic.calculator.investigation.',
      direction=None,source_prefix='synthetic.',comparison=False,session_scope_fields=scope_fields)

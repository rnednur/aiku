"""Pure, read-only planning for caller-supplied synthetic investigation cases.

Not a timer, scheduler service, resource reservation, tool executor, causal
classifier or policy authority. All policies and case/observation scopes are
external attestations. Knowledge, data access and execution stay separate.
"""
from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

from .core import PackError, assess, evaluate, read_yaml, validate_data, validate_observation
from .coverage import load_corpus, pinned_bindings

PRIORITY = {'high': 0, 'normal': 1, 'low': 2, 'critical': 0, 'unknown': 3}
NO_DEADLINE = datetime.max.replace(tzinfo=timezone.utc)


def _time(value):
    try:
        dt = datetime.fromisoformat(value.replace('Z', '+00:00').replace('z', '+00:00'))
        if dt.tzinfo is None:
            raise ValueError('timezone required')
        return dt
    except ValueError as exc:
        raise PackError('Invalid investigation timestamp') from exc


def _canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=True, allow_nan=False)


def _dedup_key(case):
    # Deliberately conservative: no fuzzy matching, no merging new observations
    # or different candidate sets, scopes, trigger kind or priority.
    if case['correlation_confirmed'] is not True:
        return None
    return (
        case['scope_token'], case['episode_token'], _time(case['window_start']),
        _time(case['window_end']), _time(case['trigger_at']), case['trigger_kind'],
        case['priority'], case['scope_approved'], case['protected_scope'],
        _time(case['review_by']) if 'review_by' in case else NO_DEADLINE,
        tuple(sorted((r['unit_id'], r['revision']) for r in case['hypotheses'])),
        _canonical(case['observation']),
    )


def plan_investigations(data, packs, units, routes):
    validate_data(data, 'investigation-plan')
    policy = data['policy']
    now = _time(data['as_of'])
    unit_packs = {uid: p for p in packs.values() for uid in p.units}
    seen = set()
    # Validate every input and version before producing any plan.
    for case in data['cases']:
        cid = case['case_id']
        if cid in seen:
            raise PackError(f'Duplicate investigation case ID: {cid}')
        seen.add(cid)
        start, end, trigger = (_time(case[k]) for k in ('window_start','window_end','trigger_at'))
        if not start < end <= now or trigger > now:
            raise PackError(f'Open/inverted observation window or future trigger: {cid}')
        if 'review_by' in case and _time(case['review_by']) < trigger:
            raise PackError(f'Review deadline precedes trigger: {cid}')
        obs = case['observation']
        validate_observation(obs)
        if _time(obs['as_of']) != now:
            raise PackError(f'Observation must share planning as_of: {cid}')
        refs = set()
        for ref in case['hypotheses']:
            uid = ref['unit_id']
            u = units.get(uid)
            if uid in refs or u is None or u['revision'] != ref['revision'] or u['status'] == 'deprecated':
                raise PackError(f'Duplicate, unresolved, stale or deprecated candidate: {cid}/{uid}')
            refs.add(uid)

    active_keys = {}
    for case in sorted(data['cases'], key=lambda c: c['case_id']):
        key = _dedup_key(case)
        if key is not None and case['status'] == 'active':
            active_keys.setdefault(key, case['case_id'])

    ordered = sorted(data['cases'], key=lambda c: (
        PRIORITY[c['priority']], _time(c['review_by']) if 'review_by' in c else NO_DEADLINE,
        _time(c['trigger_at']), c['case_id']))
    result = []
    selected_keys = {}
    remaining = policy['max_requests']
    planned_cases = 0
    for case in ordered:
        cid = case['case_id']
        out = {k: case[k] for k in ('case_id','scope_token','episode_token','window_start',
                                   'window_end','trigger_at','trigger_kind','priority','status')}
        out.update(observation_id=case['observation']['observation_id'],
                   review_by=case.get('review_by'), not_before=case.get('not_before'),
                   attempt_count=case['attempt_count'], decision=None, reasons=[],
                   candidates=[], evidence_requests=[])

        def decide(decision, reason):
            out['decision'] = decision
            out['reasons'].append(reason)
            result.append(out)

        if case['status'] == 'reviewed':
            decide('already_reviewed', 'Supplied case was reviewed; no recovery or causal claim.')
            continue
        # Fail closed on blocked/unknown policy, protection, scope or priority.
        if policy['planning_allowed'] is not True or case['scope_approved'] is not True:
            decide('escalate_policy', 'Planning policy or exact case scope is not explicitly approved.')
            continue
        if case['protected_scope'] is not False or case['priority'] in ('critical','unknown'):
            decide('escalate_protection', 'Protected scope or criticality requires independent human review.')
            continue
        # A current explicit research scope/protection flag can contradict
        # the supplied planning attestation. Unknown flags do not prove
        # collection clearance; this remains metadata-only either way.
        def current_flag(metric):
            return evaluate({'metric':metric,'unit':'flag','op':'eq','value':1,
                             'max_age_seconds':3600},case['observation'])['state']
        if current_flag('research_scope_approved') == 'false':
            decide('escalate_policy', 'Current normalized scope evidence contradicts the planning attestation.')
            continue
        if current_flag('research_critical_operation') == 'true':
            decide('escalate_protection', 'Current normalized evidence indicates a critical operation.')
            continue
        if 'review_by' in case and _time(case['review_by']) <= now:
            decide('escalate_deadline', 'Supplied review deadline has been reached.')
            continue
        if (now-_time(case['trigger_at'])).total_seconds() >= policy['max_wait_seconds']:
            decide('escalate_wait_age', 'Supplied maximum review wait reached; no priority override.')
            continue
        if case['status'] == 'active':
            decide('already_active', 'Caller reports an active case; no duplicate dispatch or request.')
            continue
        if case['attempt_count'] >= policy['max_attempts']:
            decide('escalate_attempts', 'Review attempt limit reached.')
            continue
        if 'not_before' in case and _time(case['not_before']) > now:
            if 'review_by' in case and _time(case['not_before']) >= _time(case['review_by']):
                decide('escalate_deadline', 'Not-before time meets or exceeds the approved deadline.')
            else:
                decide('defer_not_before', 'Caller-provided not-before time has not arrived.')
            continue

        key = _dedup_key(case)
        existing = (active_keys.get(key) or selected_keys.get(key)) if key is not None else None
        if existing is not None:
            out['related_case_id'] = existing
            decide('defer_exact_duplicate', 'Same confirmed episode, scope, window, priority, candidate set and observation as an active or selected case.')
            continue

        candidates = []
        for ref in case['hypotheses']:
            uid = ref['unit_id']
            check = assess(unit_packs[uid], case['observation'], uid)
            required = [e for e in check['evidence'] if e['required']]
            states = {e['id']: e['state'] for e in required}
            if not check['applicable']:
                state = 'incompatible'
            elif 'false' in states.values():
                state = 'refuted_by_supplied_evidence'
            elif all(v=='true' for v in states.values()):
                state = 'supported_by_supplied_evidence'
            else:
                state = 'unresolved'
            bound, unbound = [], []
            if state == 'unresolved':
                for e in required:
                    if e['state'] != 'unknown':
                        continue
                    if e['id'] in routes.get(uid, {}):
                        bound.append(e['id'])
                    else:
                        unbound.append(e['id'])
            info = {'unit_id': uid, 'revision': ref['revision'], 'pack_id': check['pack_id'],
                    'pack_version': check['pack_version'], 'state': state,
                    'fingerprint_score': check['score'], 'fingerprint_coverage': check['coverage'],
                    'required_evidence': [{'evidence_id': e['id'], 'metric': e['metric'],
                                           'state': e['state'], 'reason': e.get('reason')}
                                          for e in required],
                    'bound_unknowns': sorted(bound), 'unbound_unknowns': sorted(unbound),
                    'declared_competing_unit_ids': units[uid]['competing_hypotheses'],
                    'knowledge_status': units[uid]['status']}
            # Establish a symptom before discriminating. Once observed,
            # discriminator then corroboration; no claimed information gain.
            predicate_order = {'symptom': 0, 'e1': 1, 'e3': 2, 'e2': 3}
            candidates.append((info, sorted(bound, key=lambda eid: (predicate_order.get(eid,4),eid))))
        candidates.sort(key=lambda c: (-c[0]['fingerprint_score'], -c[0]['fingerprint_coverage'], c[0]['unit_id']))
        out['candidates'] = [c[0] for c in candidates]
        applicable = [c for c,_ in candidates if c['state'] != 'incompatible']
        unresolved = [c for c in applicable if c['state'] == 'unresolved']
        supported = [c for c in applicable if c['state'] == 'supported_by_supplied_evidence']
        if not applicable:
            decide('review_no_compatible_candidate', 'No compatible supplied candidate; do not infer absence of a network issue.')
        elif not unresolved:
            if supported:
                decide('review_supported_candidates', 'Supplied required flags support one or more listed candidates, not a unique cause; independent review required.')
            else:
                decide('review_listed_candidates_refuted', 'All compatible listed candidates are refuted by supplied flags; candidate set need not be exhaustive.')
        elif not any(bound for _,bound in candidates):
            decide('review_unbound_evidence', 'Unresolved compatible candidate(s) have no pinned missing-evidence route; mapping or independent review required.')
        elif planned_cases >= policy['max_cases'] or remaining == 0:
            decide('defer_budget', 'Snapshot planning case/request quota exhausted.')
        else:
            limit = min(remaining, policy['max_requests_per_case'])
            # Round robin across unresolved candidates; one independent
            # assertion is a budget item, not a tool call or cost estimate.
            queues = [(info, list(bound)) for info,bound in candidates if bound]
            while queues and len(out['evidence_requests']) < limit:
                next_queues = []
                for info, ids in queues:
                    if len(out['evidence_requests']) >= limit:
                        break
                    uid = info['unit_id']
                    eid = ids.pop(0)
                    out['evidence_requests'].append({
                        'unit_id': uid, 'unit_revision': info['revision'], 'evidence_id': eid,
                        'route': dict(routes[uid][eid]),
                        'disposition': 'proposed_metadata_only',
                    })
                    if ids:
                        next_queues.append((info, ids))
                queues = next_queues
            remaining -= len(out['evidence_requests'])
            planned_cases += 1
            if key is not None:
                selected_keys[key] = cid
            decide('propose_evidence_review', 'Bound unknown required evidence selected within supplied quota; resolve scope, access and independence in the harness.')
            out['unselected_bound_unknown_count'] = sum(len(ids) for _,ids in candidates)-len(out['evidence_requests'])
    return {
        'schema_version': '0.1', 'planner_version': '0.19.0',
        'mode': 'synthetic_read_only_planning', 'as_of': data['as_of'],
        'input_sha256': hashlib.sha256(_canonical(data).encode()).hexdigest(),
        'policy_id': policy['policy_id'], 'policy_version': policy['version'],
        'policy_snapshot': dict(policy),
        'counts': dict(Counter(c['decision'] for c in result)),
        'planned_cases': planned_cases,
        'proposed_assertion_requests': policy['max_requests']-remaining,
        'remaining_assertion_quota': remaining,
        'cases': result, 'collection_authorized': False, 'execution_authorized': False,
        'dispatch_performed': False, 'state_mutated': False,
        'note': 'Snapshot suggestions only. External approvals, actual scopes, source readiness, independent evidence, resource arbitration, dispatch, state, closure and review remain harness responsibilities. No calibrated probability, information gain or causal conclusion.',
    }


def plan_files(input_path, pack_root, binding_root, catalog_root):
    packs, units = load_corpus(pack_root)
    routes = pinned_bindings(packs, binding_root, catalog_root, include_contract=True)
    return plan_investigations(read_yaml(Path(input_path)), packs, units, routes)

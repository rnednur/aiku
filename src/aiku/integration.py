"""Synthetic, offline vendor mappings and typed evidence handoff.

Exact version pins are contractual identities, not proof of document accuracy,
connector execution, data entitlement or trace authenticity.
"""
from __future__ import annotations

from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path

from .core import PackError, compatible, evaluate, read_yaml, validate_data, _stamp
from .coverage import load_corpus, pinned_bindings


def _digest(data):
    return sha256(json.dumps(data, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()).hexdigest()


def _key(pin):
    return pin['id'], pin['version']


def _index(rows, key, label):
    result = {}
    for row in rows:
        k = key(row)
        if k in result:
            raise PackError(f'Duplicate {label}: {k}')
        result[k] = row
    return result


def _unit_index(packs):
    return {uid: pack for pack in packs.values() for uid in pack.units}


def validate_overlay(overlay, packs, routes):
    """Reject dangling, mismatched, ambiguous and incompatible mappings."""
    validate_data(overlay, 'vendor-overlay')
    unit_packs = _unit_index(packs)
    docs = _index(overlay['documents'], _key, 'document pin')
    sources = _index(overlay['source_mappings'], lambda s: _key(s['source']), 'source mapping')
    mappings = _index(overlay['evidence_mappings'], lambda m: (m['unit_id'], m['evidence_id']), 'evidence mapping')
    for source in sources.values():
        if _key(source['document']) not in docs:
            raise PackError('Unknown document pin')
        _index(source['native_fields'], lambda f: f['id'], 'native field')
    used = set()
    for (uid, eid), mapping in mappings.items():
        pack = unit_packs.get(uid)
        route = routes.get(uid, {}).get(eid)
        if pack is None or route is None or mapping['route'] != route:
            raise PackError(f'No exact pinned route for {uid}/{eid}')
        unit = pack.units[uid]
        if unit['revision'] != mapping['unit_revision'] or unit['status'] == 'deprecated':
            raise PackError(f'Unit revision mismatch: {uid}')
        if not compatible(pack.manifest['compatibility'], overlay['context']) or not compatible(unit['compatibility'], overlay['context']):
            raise PackError(f'Overlay context incompatible: {uid}')
        condition = next(e['condition'] for e in unit['evidence'] if e['id'] == eid)
        if (condition['unit'], condition['op'], condition['value'], condition['metric']) != ('flag', 'eq', 1, route['output_metric']):
            raise PackError(f'Only affirmative normalized flag predicates supported: {uid}/{eid}')
        required = {_key(s) for s in route['source_contracts']}
        if not required <= sources.keys():
            raise PackError(f'Missing exact source mapping: {uid}/{eid}')
        used |= required
    if used != sources.keys():
        raise PackError('Unused source mappings')
    if {_key(s['document']) for s in sources.values()} != docs.keys():
        raise PackError('Unused document pins')
    return mappings, sources


def _scope(scope, fields, as_of):
    if scope.keys() != {f['id'] for f in fields}:
        raise PackError('Scope fields must exactly match pinned capability')
    for field in fields:
        name, kind = field['id'], field['type']
        value = scope[name]
        if kind == 'opaque_token':
            valid = isinstance(value, str) and value.startswith('synthetic-') and len(value) > 10
        elif kind == 'timestamp':
            valid = isinstance(value, str)
            if valid:
                # Reuse the strict RFC3339 checker used for observations.
                from jsonschema import FormatChecker
                valid = FormatChecker().conforms(value, 'date-time')
                if valid:
                    _stamp(value)
        elif kind == 'direction':
            valid = value in ('DL', 'UL', 'bidirectional', 'not_applicable')
        elif kind == 'integer':
            valid = type(value) is int
        elif kind == 'number':
            valid = type(value) in (int, float)
        else:
            valid = isinstance(value, str) and bool(value.strip())
        if not valid:
            raise PackError(f'Invalid scope field {name} ({kind})')
    for prefix in ('window', 'baseline', 'target'):
        start, end = prefix + '_start', prefix + '_end'
        if start in scope and end in scope:
            if _stamp(scope[start]) >= _stamp(scope[end]):
                raise PackError(f'Invalid {prefix} interval')
            if prefix != 'target' and _stamp(scope[end]) > _stamp(as_of):
                raise PackError(f'{prefix} interval after as_of')


def compile_plan(overlay, request, packs, routes):
    """Compile exact, read-only metadata; group compatible outputs within one unit."""
    mappings, sources = validate_overlay(overlay, packs, routes)
    validate_data(request, 'integration-request')
    if request['overlay'] != {'id': overlay['overlay_id'], 'version': overlay['version']} or request['context'] != overlay['context']:
        raise PackError('Overlay identity or exact equipment context mismatch')
    _stamp(request['as_of'])
    overlay_digest = _digest(overlay)
    unit_packs = _unit_index(packs)
    _index(request['requests'], lambda r: r['request_id'], 'request ID')
    _index(request['requests'], lambda r: (r['unit_id'], r['evidence_id']), 'requested predicate')
    rows = []
    groups = defaultdict(list)
    scopes = {}
    for item in request['requests']:
        uid, eid = item['unit_id'], item['evidence_id']
        mapping = mappings.get((uid, eid))
        if mapping is None or mapping['unit_revision'] != item['unit_revision']:
            raise PackError(f'No exact vendor mapping for {uid}/{eid}')
        route = mapping['route']
        _scope(item['scope'], route['scope_fields'], request['as_of'])
        if uid in scopes and scopes[uid] != item['scope']:
            raise PackError(f'Mixed episode scopes for {uid}')
        scopes[uid] = item['scope']
        pack = unit_packs[uid]
        predicate = next(e for e in pack.units[uid]['evidence'] if e['id'] == eid)
        row = {**item, 'predicate': predicate, 'pack': {'id': pack.manifest['pack_id'], 'version': pack.manifest['version']},
               'route': route, 'harness_recipe': mapping['harness_recipe'],
               'source_mappings': [sources[_key(s)] for s in route['source_contracts']]}
        row['request_digest'] = _digest({'overlay_digest': overlay_digest, 'observation_id': request['observation_id'],
                                         'context': request['context'], 'as_of': request['as_of'], 'row': row})
        rows.append(row)
        # Never group across units or merely because a metric/source name overlaps.
        group_key = {k: route[k] for k in ('catalog_id', 'catalog_version', 'capability_id', 'capability_version',
                                         'recipe_id', 'recipe_version', 'source_contracts')}
        group_key.update(unit_id=uid, unit_revision=item['unit_revision'], scope=item['scope'],
                         harness_recipe=mapping['harness_recipe'], overlay_digest=overlay_digest,
                         context=request['context'], as_of=request['as_of'], observation_id=request['observation_id'])
        groups[_digest(group_key)].append(item['request_id'])
    plan = {'schema_version': '0.1', 'mode': 'synthetic', 'observation_id': request['observation_id'],
            'as_of': request['as_of'], 'context': request['context'], 'overlay': request['overlay'],
            'overlay_digest': overlay_digest, 'requests': rows,
            'collection_groups': [{'group_digest': k, 'request_ids': v} for k, v in sorted(groups.items())],
            'collection_authorized': False, 'execution_authorized': False}
    plan['plan_digest'] = _digest(plan)
    return plan


def replay_results(overlay, request, results, packs, routes):
    """Evaluate independently qualified flags; omitted/unusable results stay unknown."""
    plan = compile_plan(overlay, request, packs, routes)
    validate_data(results, 'evidence-results')
    if results['plan_digest'] != plan['plan_digest']:
        raise PackError('Result envelope is not pinned to the recomputed plan')
    rows = {r['request_id']: r for r in plan['requests']}
    returned = _index(results['results'], lambda r: r['request_id'], 'result request ID')
    if not returned.keys() <= rows.keys():
        raise PackError('Unrequested result')
    unit_packs = _unit_index(packs)
    by_unit = defaultdict(dict)
    for rid, row in rows.items():
        uid, eid = row['unit_id'], row['evidence_id']
        route = row['route']
        condition = row['predicate']['condition']
        result = returned.get(rid)
        entry = {'request_id': rid, 'request_digest': row['request_digest'], 'state': 'unknown',
                 'reason': 'missing result'}
        if result is not None:
            if (result['request_digest'], result['metric'], result['unit']) != (row['request_digest'], route['output_metric'], route['unit']):
                raise PackError(f'Result identity or metric/unit mismatch: {rid}')
            lineage = _index(result['source_evidence'], lambda x: _key(x['source']), 'source evidence')
            expected = {_key(s) for s in route['source_contracts']}
            if not lineage.keys() <= expected or (result['state'] != 'unknown' and lineage.keys() != expected):
                raise PackError(f'Invalid exact source lineage: {rid}')
            entry['returned_result'] = result
            if result['state'] == 'unknown':
                entry['reason'] = result['reason']
            elif 'window_end' in row['scope'] and _stamp(result['observed_at']) < _stamp(row['scope']['window_end']):
                entry['reason'] = 'result predates requested window end'
            else:
                observation = {'as_of': plan['as_of'], 'metrics': {result['metric']: {
                    'value': int(result['state'] == 'supported'), 'unit': result['unit'],
                    'observed_at': result['observed_at'], 'source': result['run_token']}}}
                checked = evaluate(condition, observation)
                entry.update(state=checked['state'], reason=checked.get('reason', 'qualified synthetic assertion'))
        by_unit[uid][eid] = entry
    assessments = []
    for uid, entries in by_unit.items():
        unit = unit_packs[uid].units[uid]
        evidence = [{'id': e['id'], 'required': e['required'], 'metric': e['condition']['metric'],
                     **entries.get(e['id'], {'state': 'unknown', 'reason': 'not requested or no overlay route'})}
                    for e in unit['evidence']]
        assessments.append({'unit_id': uid, 'unit_revision': unit['revision'], 'status': unit['status'],
                            'evidence': evidence,
                            'all_required_supported': all(e['state'] == 'true' for e in evidence if e['required']),
                            'execution_authorized': False})
    return {'mode': 'synthetic', 'plan_digest': plan['plan_digest'], 'assessments': assessments,
            'collection_authorized': False, 'execution_authorized': False}


def integration_files(overlay_path, pack_root, binding_root, catalog_root, request_path=None, results_path=None):
    packs, _ = load_corpus(pack_root)
    routes = pinned_bindings(packs, binding_root, catalog_root, include_contract=True)
    overlay = read_yaml(Path(overlay_path))
    if request_path is None:
        mappings, sources = validate_overlay(overlay, packs, routes)
        return {'valid': True, 'overlay_id': overlay['overlay_id'], 'version': overlay['version'],
                'evidence_mappings': len(mappings), 'source_mappings': len(sources),
                'collection_authorized': False, 'execution_authorized': False}
    request = read_yaml(Path(request_path))
    if results_path is None:
        return compile_plan(overlay, request, packs, routes)
    return replay_results(overlay, request, read_yaml(Path(results_path)), packs, routes)

"""Experimental planning-only bridge to operator-owned evidence recipes.

It resolves symbolic IDs against a synthetic, exact-version overlay. It never
executes recipes, queries sources, derives observations, or grants authorization.
"""
from __future__ import annotations

from pathlib import Path

from .core import Pack, PackError, assess, read_yaml, validate_data
from .data_capabilities import load_capabilities, validate_capability_bindings, describe_dependencies


def load_bindings(path: str | Path, pack: Pack) -> dict:
    data = read_yaml(Path(path))
    validate_data(data, 'evidence-bindings')
    if (data['pack_id'], data['pack_version']) != (
            pack.manifest['pack_id'], pack.manifest['version']):
        raise PackError('Evidence binding pack identity or version mismatch')
    seen = set()
    for binding in data['bindings']:
        uid = binding['unit_id']
        unit = pack.units.get(uid)
        if unit is None:
            raise PackError(f'Unknown evidence binding unit: {uid}')
        if unit['status'] == 'deprecated':
            raise PackError(f'Deprecated evidence binding unit: {uid}')
        if binding['unit_revision'] != unit['revision']:
            raise PackError(f'Evidence binding unit revision mismatch: {uid}')
        eid = binding['evidence_id']
        evidence = next((e for e in unit['evidence'] if e['id'] == eid), None)
        if evidence is None:
            # Policy gates must never be bound to ordinary data recipes.
            raise PackError(f'Unknown investigation evidence ID: {uid}/{eid}')
        predicate = evidence['condition']
        if (binding['metric'], binding['unit']) != (predicate['metric'], predicate['unit']):
            raise PackError(f'Evidence binding metric/unit mismatch: {uid}/{eid}')
        if (uid, eid) in seen:
            raise PackError(f'Duplicate evidence binding: {uid}/{eid}')
        seen.add((uid, eid))
    return data


def evidence_plan(pack: Pack, observation: dict, unit_id: str, *, binding_path: str | Path, capability_path: str | Path | None = None) -> dict:
    """Return an inert list of missing evidence and optional symbolic bindings.

    Explicitly false evidence is kept as refutation, not a request to find a
    favorable result. Unknown evidence remains unknown even when a binding exists.
    """
    data = load_bindings(binding_path, pack)
    catalog = None
    if 'capability_catalog' in data:
        if capability_path is None:
            raise PackError('Pinned evidence binding requires capability catalog')
        catalog = load_capabilities(capability_path)
        validate_capability_bindings(data, catalog)
    elif capability_path is not None:
        raise PackError('Unpinned overlay cannot resolve a capability catalog')
    result = assess(pack, observation, unit_id)
    unit = pack.units[unit_id]
    available = result['applicable'] and unit['status'] != 'deprecated'
    resolved = {(b['unit_id'], b['evidence_id']): b for b in data['bindings']}
    definitions = {e['id']: e['description'] for e in unit['evidence']}
    items = []
    for item in result['evidence']:
        binding = resolved.get((unit_id, item['id']))
        state = item['state']
        # Do not surface actionable route suggestions for incompatible units.
        route = binding if available and state == 'unknown' else None
        if not available:
            disposition = 'incompatible_or_deprecated'
        elif state != 'unknown':
            disposition = 'already_evaluated'
        elif route is None:
            disposition = 'unbound_unknown'
        else:
            disposition = 'bound_unknown'
        items.append({
            'evidence_id': item['id'],
            'description': definitions[item['id']],
            'required': item['required'],
            'metric': item['metric'],
            'predicate': item['predicate'],
            'state': state,
            'reason': item.get('reason'),
            'disposition': disposition,
            'recipe_binding': dict(route) if route is not None else None,
            **({'capability_dependencies': describe_dependencies(catalog, route['capability_id'])} if catalog is not None and route is not None else {}),
        })
    return {
        **{key: result[key] for key in ('pack_id','pack_version','unit_id','unit_revision','observation_id','as_of','applicable')},
        'binding_id': data['binding_id'],
        'binding_version': data['version'],
        **({'capability_catalog': data['capability_catalog'], 'catalog_references_validated': True} if catalog is not None else {}),
        'mode': 'synthetic_planning_only',
        'knowledge_status': unit['status'],
        'evidence': items,
        'collection_authorized': False,
        'execution_authorized': False,
        'note': 'Symbolic suggestions only; the harness must independently resolve versioned recipes, validate source/scope, authorize collection, and establish evidence. No connector was called or status changed.',
    }

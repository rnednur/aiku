"""Versioned *metadata* for reusable synthetic evidence acquisition capabilities.

Validation is structural and referential. Nothing invokes a data source,
collects scope values, checks actual authorization, or evaluates evidence.
"""
from __future__ import annotations

from pathlib import Path
from .core import PackError, read_yaml, validate_data


def _index(rows, kind):
    result = {}
    for row in rows:
        if row['id'] in result:
            raise PackError(f'Duplicate {kind} ID: {row["id"]}')
        result[row['id']] = row
    return result


def _resolve(ref, index, kind):
    item = index.get(ref['id'])
    if item is None or item['version'] != ref['version']:
        raise PackError(f'Unresolved {kind} ID/revision: {ref["id"]}/{ref["version"]}')
    return item


def load_capabilities(path: str | Path) -> dict:
    data = read_yaml(Path(path))
    validate_data(data, 'data-capabilities')
    sources = _index(data['sources'], 'source')
    caps = _index(data['capabilities'], 'capability')
    for cid, cap in caps.items():
        scope = _index(cap['scope'], 'scope field')
        outputs = _index(cap['outputs'], 'output')
        if cap['kind'] == 'primitive' and (cap['depends_on'] or any(o['type'] != 'records' or o['unit'] != 'records' for o in outputs.values())):
            raise PackError(f'{cid}: primitive must have records outputs and no dependencies')
        if cap['kind'] == 'composite' and (not cap['depends_on'] or any(o['type'] != 'flag' or o['unit'] != 'flag' for o in outputs.values())):
            raise PackError(f'{cid}: composite needs dependencies and flag outputs')
        # Exact source contract revision and unambiguous source IDs.
        src = _index(cap['sources'], 'capability source')
        for ref in src.values():
            _resolve(ref, sources, 'source')
        deps = _index(cap['depends_on'], 'capability dependency')
        for ref in deps.values():
            dep = _resolve(ref, caps, 'capability dependency')
            if not all(src.get(s['id']) == s for s in dep['sources']):
                raise PackError(f'{cid}: dependency sources must be included')
            if not all(scope.get(f['id']) == f for f in dep['scope']):
                raise PackError(f'{cid}: dependency scope must be included with matching type')
    # Iterative topological walk, rejecting cycles including self-reference.
    pending = {cid: {r['id'] for r in cap['depends_on']} for cid,cap in caps.items()}
    while pending:
        ready = {cid for cid, deps in pending.items() if not deps}
        if not ready:
            raise PackError('Capability dependency cycle')
        pending = {cid:deps-ready for cid,deps in pending.items() if cid not in ready}
    return data


def validate_capability_bindings(overlay: dict, catalog: dict) -> None:
    """Match exact pinned catalog, capability version, metric/unit, sources and scope."""
    pin = overlay.get('capability_catalog')
    if pin != {'id':catalog['catalog_id'],'version':catalog['version']}:
        raise PackError('Evidence binding capability catalog identity or version mismatch')
    caps = _index(catalog['capabilities'], 'capability')
    for binding in overlay['bindings']:
        cap = _resolve({'id':binding['capability_id'],'version':binding['capability_version']}, caps, 'capability')
        if cap['kind'] != 'composite':
            raise PackError('Evidence binding requires a derived flag capability, not primitive records')
        if not any(o['id'] == binding['metric'] and o['unit'] == binding['unit'] and o['type'] == 'flag' for o in cap['outputs']):
            raise PackError('Capability output metric/unit mismatch')
        if set(binding['source_refs']) != {r['id'] for r in cap['sources']}:
            raise PackError('Capability source references mismatch')
        if set(binding['scope_fields']) != {f['id'] for f in cap['scope']}:
            raise PackError('Capability scope fields mismatch')


def describe_dependencies(catalog: dict, capability_id: str) -> list[dict]:
    """Unique dependency metadata, topological order, never execution instructions."""
    caps = {c['id']:c for c in catalog['capabilities']}
    ordered, seen = [], set()
    # load_capabilities has already validated DAG and references.
    stack = [(capability_id, False)]
    while stack:
        cid, expanded = stack.pop()
        if cid in seen:
            continue
        cap = caps[cid]
        if expanded:
            ordered.append({'id':cid,'version':cap['version'],'kind':cap['kind'],
                            'sources':[dict(r) for r in cap['sources']],
                            'scope':[dict(f) for f in cap['scope']],
                            'outputs':[dict(o) for o in cap['outputs']]})
            seen.add(cid)
        else:
            stack.append((cid,True))
            stack.extend((r['id'],False) for r in reversed(cap['depends_on']))
    return ordered

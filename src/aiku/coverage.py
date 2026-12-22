"""Qualitative coverage reconciliation against a versioned public corpus.

The input is an engineer-authored register, not a classifier. Exact version
checks and summary arithmetic do not validate the semantic judgment, data
availability, field accuracy or production readiness.
"""
from __future__ import annotations
from collections import Counter, defaultdict
from pathlib import Path
from .core import PackError, load_pack, read_yaml, validate_data
from .evidence_bindings import load_bindings
from .data_capabilities import load_capabilities, validate_capability_bindings

SUPPORT = ('direct', 'partial', 'not_covered')


def load_corpus(pack_root):
    packs, units = {}, {}
    for path in sorted(Path(pack_root).glob('*/pack.yaml')):
        pack = load_pack(path.parent)
        if pack.manifest.get('profile') != 'public_research':
            raise PackError('Coverage audit expects public research packs')
        key = (pack.manifest['pack_id'], pack.manifest['version'])
        if key[0] in {k[0] for k in packs}:
            raise PackError(f'Duplicate pack ID: {key[0]}')
        packs[key] = pack
        for uid, unit in pack.units.items():
            if uid in units:
                raise PackError(f'Duplicate corpus unit ID: {uid}')
            units[uid] = unit
    if not packs:
        raise PackError('No public research packs found')
    return packs, units


def resolve_overlay_routes(overlay, catalog, *, include_contract=False):
    """Resolve a validated pack overlay against its exact capability catalog."""
    validate_capability_bindings(overlay, catalog)
    pin = overlay['capability_catalog']
    caps = {c['id']: c for c in catalog['capabilities']}
    routes = defaultdict(dict)
    for row in overlay['bindings']:
        uid, eid = row['unit_id'], row['evidence_id']
        if eid in routes[uid]:
            raise PackError(f'Duplicate pinned route: {uid}/{eid}')
        routes[uid][eid] = {
            'recipe_id': row['recipe_id'], 'recipe_version': row['recipe_version'],
            'capability_id': row['capability_id'], 'capability_version': row['capability_version'],
            'catalog_id': pin['id'], 'catalog_version': pin['version'],
        }
        if include_contract:
            cap = caps[row['capability_id']]
            routes[uid][eid].update({
                'binding_id': overlay['binding_id'], 'binding_version': overlay['version'],
                'output_metric': row['metric'], 'unit': row['unit'],
                'scope_fields': [dict(f) for f in cap['scope']],
                'source_contracts': [dict(r) for r in cap['sources']],
            })
    return dict(routes)


def pinned_bindings(packs, binding_root, catalog_root, *, include_contract=False):
    """Load all pinned overlays and resolve each against its exact catalog.

    Legacy unpinned overlays are not counted; conflicting duplicate pinned
    predicates fail closed. An available route never implies execution access.
    """
    catalogs = {}
    for path in sorted(Path(catalog_root).glob('*.yaml')):
        catalog = load_capabilities(path)
        key = (catalog['catalog_id'], catalog['version'])
        if key in catalogs:
            raise PackError(f'Duplicate catalog identity: {key}')
        catalogs[key] = catalog
    routes = defaultdict(dict)
    for path in sorted(Path(binding_root).glob('*-catalog.yaml')):
        raw = read_yaml(path)
        validate_data(raw, 'evidence-bindings')
        key = (raw['pack_id'], raw['pack_version'])
        if key not in packs:
            raise PackError(f'Binding pack not in corpus: {key}')
        overlay = load_bindings(path, packs[key])
        pin = overlay.get('capability_catalog')
        if not pin:
            raise PackError(f'Catalog overlay without exact pin: {path.name}')
        cat = catalogs.get((pin['id'], pin['version']))
        if cat is None:
            raise PackError(f'Missing pinned catalog: {pin}')
        for uid, predicates in resolve_overlay_routes(overlay, cat, include_contract=include_contract).items():
            for eid, route in predicates.items():
                if eid in routes[uid]:
                    raise PackError(f'Duplicate pinned route: {uid}/{eid}')
                routes[uid][eid] = route
    return dict(routes)


def reconcile(register, packs, units, routes):
    validate_data(register, 'coverage-register')
    expected = {tuple((x['id'], x['version'])) for x in register['pack_versions']}
    if len(expected) != len(register['pack_versions']) or expected != set(packs):
        raise PackError('Register corpus pack versions do not exactly match loaded corpus')
    cases, seen, unit_use = [], set(), Counter()
    for row in register['cases']:
        cid = row['case_id']
        if cid in seen:
            raise PackError(f'Duplicate case ID: {cid}')
        seen.add(cid)
        ids = [ref['unit_id'] for ref in row['units']]
        if len(ids) != len(set(ids)):
            raise PackError(f'Duplicate unit link in case: {cid}')
        if (row['support'] == 'not_covered') != (not ids):
            raise PackError(f'Coverage support/link inconsistency: {cid}')
        links = []
        for ref in row['units']:
            uid = ref['unit_id']
            unit = units.get(uid)
            if unit is None or unit['revision'] != ref['revision'] or unit['status'] == 'deprecated':
                raise PackError(f'Unknown, stale or deprecated unit link: {cid}/{uid}')
            required = {e['id'] for e in unit['evidence'] if e['required']}
            bound = required & set(routes.get(uid, {}))
            unit_use[uid] += 1
            links.append({**ref, 'required_evidence_ids': sorted(required),
                          'bound_required_evidence_ids': sorted(bound),
                          'unbound_required_evidence_ids': sorted(required-bound),
                          'routes': {k: routes[uid][k] for k in sorted(bound)}})
        any_route = any(x['bound_required_evidence_ids'] for x in links)
        full_route = any(x['required_evidence_ids'] and not x['unbound_required_evidence_ids'] for x in links)
        cases.append({**row, 'units': links, 'mapped_unit_count': len(links),
                      'has_pinned_route': any_route, 'has_fully_bound_unit': full_route,
                      'production_validated': False, 'live_data_readiness': 'not_assessed'})

    def summary(items):
        counts = Counter(x['support'] for x in items)
        n = len(items)
        with_support = counts['direct'] + counts['partial']
        return {'cases': n, **{k: counts[k] for k in SUPPORT},
                'some_support': with_support,
                'some_support_fraction': with_support/n if n else None,
                'direct_fraction': counts['direct']/n if n else None,
                'cases_with_pinned_route': sum(x['has_pinned_route'] for x in items),
                'cases_with_fully_bound_unit': sum(x['has_fully_bound_unit'] for x in items)}
    domains = defaultdict(list)
    for case in cases:
        domains[case['domain']].append(case)
    by_domain = {k:summary(v) for k,v in domains.items()}
    return {
        'register_id': register['register_id'], 'register_version': register['version'],
        'pack_versions': register['pack_versions'],
        'corpus_units': len(units), 'pinned_route_units': len(routes),
        'pinned_predicates': sum(len(x) for x in routes.values()),
        'summary': summary(cases), 'domains': by_domain,
        'unique_mapped_units': len(unit_use),
        'mapped_links': sum(unit_use.values()),
        'units_reused_across_cases': sum(v>1 for v in unit_use.values()),
        'unmapped_corpus_units': len(units)-len(unit_use),
        'cases': cases,
        'production_validation_claimed': False,
        'collection_authorized': False, 'execution_authorized': False,
        'note': 'Qualitative draft support assigned by register authors; recipe pins are metadata only. Unmapped units are not necessarily redundant. No live data availability, causal or production accuracy is assessed.'
    }


def audit_coverage(register_path, pack_root, binding_root, catalog_root):
    packs, units = load_corpus(pack_root)
    routes = pinned_bindings(packs, binding_root, catalog_root)
    return reconcile(read_yaml(Path(register_path)), packs, units, routes)


def logical_coverage(packs, units, routes):
    """Count exact logical route coverage independent of physical data access."""
    def summarize(subset):
        required = {uid:{e['id'] for e in unit['evidence'] if e['required']}
                    for uid,unit in subset.items() if unit['status']!='deprecated'}
        bound = {uid:eids & routes.get(uid,{}).keys() for uid,eids in required.items()}
        total = sum(map(len,required.values()))
        pinned = sum(map(len,bound.values()))
        return {'units':len(required),'required_predicates':total,'pinned_required_predicates':pinned,
                'unbound_required_predicates':total-pinned,
                'units_with_pinned_required_predicates':sum(bool(x) for x in bound.values()),
                'fully_bound_units':sum(bool(eids) and eids==bound[uid] for uid,eids in required.items())}
    return {'mode':'synthetic_logical_coverage','totals':summarize(units),
            'packs':[{'pack_id':key[0],'pack_version':key[1],**summarize(pack.units)}
                     for key,pack in sorted(packs.items())],
            'physical_data_readiness':'not_assessed','collection_authorized':False,'execution_authorized':False}

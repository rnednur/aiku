"""AIKU v0.2 catalog overlay: canonical identities, mappings, typed relationships.

This is a read-only discovery API. A graph edge is never authorization or
proof that an intervention works. Routing and gate evaluation remain in core.
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from importlib.resources import files
from pathlib import Path
import json

from .core import Pack, PackError, _check_selectors, _unique, compatible, read_yaml, validate_data


def ontology() -> dict:
    return json.loads(files('aiku').joinpath('schemas', 'ontology.v0.2.json').read_text())


@dataclass(frozen=True)
class Catalog:
    data: dict
    pack: Pack
    nodes: dict[str, dict]
    edges: tuple[dict, ...]


def _value_contract(contract: dict) -> None:
    if contract['type'] in ('number', 'integer'):
        if contract['minimum'] > contract['maximum']:
            raise PackError('Parameter contract minimum exceeds maximum')
        if contract['type'] == 'integer' and any(int(contract[key]) != contract[key] for key in ('minimum', 'maximum')):
            raise PackError('Integer contract requires integer bounds')


def _ref(kind: str, id: str, nested: str | None = None) -> str:
    return f'{kind}:{id}' + (f'/{nested}' if nested is not None else '')


def _check_units(predicate: dict, metrics: dict) -> None:
    metric = metrics.get(predicate['metric'])
    if metric is None:
        raise PackError(f'Unregistered metric: {predicate["metric"]}')
    if metric['unit'] != predicate['unit']:
        raise PackError(f'Canonical unit mismatch for {predicate["metric"]}')


def load_catalog(path: str | Path, pack: Pack) -> Catalog:
    data = read_yaml(Path(path))
    return build_catalog(data, pack)


def build_catalog(data: dict, pack: Pack) -> Catalog:
    validate_data(data, 'catalog')
    if pack.manifest.get('profile') == 'public_research':
        raise PackError('The v0.2 catalog overlay does not yet support public-research packs; use their embedded research metric registry')
    if data['pack'] != {'id': pack.manifest['pack_id'], 'version': pack.manifest['version']}:
        raise PackError('Catalog pack identity/version mismatch')
    vocabulary = ontology()['relationship_types']
    _unique(data['parameters'], 'canonical parameter')
    _unique(data['metrics'], 'canonical metric')
    _unique(data['relationships'], 'relationship')
    params = {p['id']: p for p in data['parameters']}
    metrics = {m['id']: m for m in data['metrics']}
    for parameter in params.values():
        _value_contract(parameter['value_contract'])
        _unique(parameter['mappings'], 'mapping')
        for mapping in parameter['mappings']:
            _check_selectors([mapping['selector']])
            _value_contract(mapping['native_value_contract'])
            if mapping['mapping_kind'] == 'exact_identity' and mapping['native_value_contract'] != parameter['value_contract']:
                raise PackError(f'Identity mapping contract mismatch: {mapping["id"]}')
    expected = {(uid, p['id']) for uid, unit in pack.units.items() for p in unit['parameters']}
    bindings = {}
    for binding in data['bindings']:
        key = (binding['unit_id'], binding['local_parameter_id'])
        if key not in expected or key in bindings or binding['canonical_parameter_id'] not in params:
            raise PackError(f'Invalid or duplicate parameter binding: {key}')
        bindings[key] = binding['canonical_parameter_id']
    if set(bindings) != expected:
        raise PackError('Every pack-local parameter must have exactly one canonical binding')
    nodes = {}
    edges = []
    for kind, records in [('parameter', params), ('metric', metrics)]:
        for id, record in records.items():
            nodes[_ref(kind,id)] = {'kind': kind, 'id': id, 'definition': record}
    for uid, unit in pack.units.items():
        hypothesis = _ref('hypothesis', uid)
        nodes[hypothesis] = {'kind':'hypothesis','id':uid,'unit_revision':unit['revision'],'title':unit['title'],'status':unit['status'],'compatibility':unit['compatibility']}
        for item in unit['evidence']:
            nodes[_ref('evidence',uid,item['id'])] = {'kind':'evidence','id':item['id'],'unit_id':uid,'definition':item,'compatibility':unit['compatibility']}
        for item in unit['interventions']:
            nodes[_ref('intervention',uid,item['id'])] = {'kind':'intervention','id':item['id'],'unit_id':uid,'definition':item,'compatibility':unit['compatibility']}
    def add(edge):
        source, target, kind = edge['source'], edge['target'], edge['type']
        if source not in nodes or target not in nodes:
            raise PackError(f'Unknown relationship endpoint: {source} -> {target}')
        signature = vocabulary[kind]
        if nodes[source]['kind'] not in signature['source'] or nodes[target]['kind'] not in signature['target']:
            raise PackError(f'Invalid endpoint types for {kind}: {source} -> {target}')
        if source == target:
            raise PackError(f'Self relationship: {source}')
        edges.append(edge)
    # Structural edges reference the original v0.1 unit. Never silently promote
    # dependency claims or predictions to causal effects.
    for uid, unit in pack.units.items():
        h = _ref('hypothesis',uid)
        def structural(kind, source, target, detail):
            add({'id':f'{uid}/derived/{len(edges)}','type':kind,'source':source,'target':target,
                 'origin':'pack','unit_id':uid,'unit_revision':unit['revision'],'compatibility':unit['compatibility'],
                 'provenance':unit['provenance'],'assertion_kind':'pack_declaration','detail':detail})
        for item in unit['fingerprint']:
            _check_units(item, metrics)
            structural('fingerprint_uses',h,_ref('metric',item['metric']),item)
        for other in unit['competing_hypotheses']:
            structural('competes_with',h,_ref('hypothesis',other),{})
        for item in unit['evidence']:
            ev = _ref('evidence',uid,item['id'])
            _check_units(item['condition'],metrics)
            structural('tested_by',h,ev,{'required':item['required']})
            structural('measures',ev,_ref('metric',item['condition']['metric']),item['condition'])
        for p in unit['parameters']:
            for dep in p['dependencies']:
                structural(dep['relation'],_ref('parameter',bindings[uid,p['id']]),_ref('parameter',bindings[uid,dep['target']]),{'local_dependency':dep})
        for item in unit['interventions']:
            i = _ref('intervention',uid,item['id'])
            structural('motivates',h,i,{})
            for p in item['parameters']:
                structural('targets',i,_ref('parameter',bindings[uid,p]),{})
            for effect in item['predicted_effects']:
                structural('predicts_effect_on',i,_ref('metric',effect['metric']),effect)
            for kind in ('prerequisites','contraindications','guardrails'):
                for gate in item[kind]:
                    _check_units(gate['condition'],metrics)
                    structural('gated_by_metric',i,_ref('metric',gate['condition']['metric']),{'kind':kind,'gate':gate})
    for claim in data['relationships']:
        _check_selectors(claim['compatibility'])
        if claim['type'] == 'influences':
            if claim['assertion_kind'] == 'declared_dependency' or claim['direction'] == 'not_applicable':
                raise PackError('Influence requires an effect/association claim and direction')
        elif claim['assertion_kind'] != 'declared_dependency' or claim['direction'] != 'not_applicable':
            raise PackError('Dependency edges must not imply directional causal effects')
        if claim['assertion_kind'] == 'validated_causal_effect' and not any(p['evidence_class'] == 'validated_experiment' for p in claim['provenance']):
            raise PackError('Validated causal-effect claim requires experiment provenance (assertion, not verification)')
        add({**claim,'id':f'catalog/{claim["id"]}','origin':'catalog'})
    return Catalog(data,pack,nodes,tuple(edges))


def _node_matches(catalog: Catalog, ref: str, context: dict) -> bool:
    node = catalog.nodes[ref]
    owner = node.get('unit_id', node['id'] if node['kind']=='hypothesis' else None)
    return (owner is None or catalog.pack.units[owner]['status'] != 'deprecated') and (
        'compatibility' not in node or compatible(node['compatibility'],context))


def resolve_parameter(catalog: Catalog, parameter_id: str, context: dict) -> dict:
    """Resolve a mapping without executable commands or value conversion."""
    node = catalog.nodes.get(_ref('parameter',parameter_id))
    if node is None:
        raise PackError(f'Unknown canonical parameter: {parameter_id}')
    base = {'catalog_id':catalog.data['catalog_id'],'catalog_version':catalog.data['version'],'pack':catalog.data['pack'],
            'parameter_id':parameter_id,'context':context,'execution_authorized':False}
    if not compatible(catalog.pack.manifest['compatibility'],context):
        return {**base,'status':'incompatible_pack','mapping':None}
    matches = [m for m in node['definition']['mappings'] if compatible([m['selector']],context)]
    if len(matches) != 1:
        return {**base,'status':'ambiguous' if matches else 'unmapped','mapping':None,'candidate_mapping_ids':[m['id'] for m in matches]}
    mapping = matches[0]
    # The same native endpoint mapped to more than one canonical meaning is ambiguous.
    for ref, other in catalog.nodes.items():
        if other['kind'] != 'parameter' or ref == _ref('parameter',parameter_id):
            continue
        for candidate in other['definition']['mappings']:
            if compatible([candidate['selector']],context) and all(candidate[key]==mapping[key] for key in ('managed_object','native_identifier')):
                return {**base,'status':'ambiguous_native_identity','mapping':None}
    return {**base,'status':'resolved' if mapping['mapping_kind']=='exact_identity' else 'reference_only','mapping':mapping}


def traverse(catalog: Catalog, start: str, context: dict, depth: int = 2, direction: str = 'both') -> dict:
    """Traverse only declared, compatible edges. Does not compute causal closure."""
    if start not in catalog.nodes:
        raise PackError(f'Unknown graph node: {start}')
    if not 0 <= depth <= 8 or direction not in ('out','in','both'):
        raise PackError('Depth must be 0–8; direction must be out, in or both')
    result = {'catalog_id':catalog.data['catalog_id'],'catalog_version':catalog.data['version'],'pack':catalog.data['pack'],
              'start':start,'context':context,'nodes':{},'edges':[],'causal_inference_performed':False,'execution_authorized':False}
    if not compatible(catalog.pack.manifest['compatibility'],context) or not _node_matches(catalog,start,context):
        return result
    adjacency = {key:[] for key in catalog.nodes}
    for edge in catalog.edges:
        a,b = edge['source'],edge['target']
        if not compatible(edge['compatibility'],context) or not _node_matches(catalog,a,context) or not _node_matches(catalog,b,context):
            continue
        if edge.get('unit_id') and catalog.pack.units[edge['unit_id']]['status']=='deprecated':
            continue
        if direction in ('out','both'): adjacency[a].append((b,edge))
        if direction in ('in','both'): adjacency[b].append((a,edge))
    distance = {start:0}
    frontier = deque([start]); seen_edges=set()
    while frontier:
        current=frontier.popleft()
        if distance[current] >= depth: continue
        for other,edge in adjacency[current]:
            if edge['id'] not in seen_edges:
                seen_edges.add(edge['id']); result['edges'].append(edge)
            if other not in distance:
                distance[other]=distance[current]+1; frontier.append(other)
    result['nodes'] = {ref:{'distance':level,**catalog.nodes[ref]} for ref,level in sorted(distance.items(), key=lambda x:(x[1],x[0]))}
    result['edges'].sort(key=lambda x:x['id'])
    return result

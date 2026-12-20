"""Validation, compatibility and fail-closed evidence evaluation."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from importlib.resources import files
from pathlib import Path
from typing import Any
import json
import math
import operator

import yaml
from jsonschema import Draft202012Validator, FormatChecker
from packaging.specifiers import InvalidSpecifier, SpecifierSet
from packaging.version import InvalidVersion, Version


class PackError(ValueError):
    """Invalid knowledge pack or observation."""


class UniqueLoader(yaml.SafeLoader):
    """Reject duplicate mapping keys rather than silently overwriting."""


def _unique_mapping(loader, node):
    mapping = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node)
        if not isinstance(key, str):
            raise PackError("YAML keys must be strings")
        if key in mapping:
            raise PackError(f"Duplicate YAML key: {key}")
        mapping[key] = loader.construct_object(value_node)
    return mapping


UniqueLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _unique_mapping)
# Treat date/time strings as strings: enforce ISO timestamp format at schema validation.
UniqueLoader.yaml_implicit_resolvers = {
    key: [(tag, regex) for tag, regex in resolvers if tag != 'tag:yaml.org,2002:timestamp']
    for key, resolvers in UniqueLoader.yaml_implicit_resolvers.items()
}


def validate_data(data: Any, kind: str) -> None:
    schema = json.loads(files('aiku').joinpath('schemas', f'{kind}.schema.json').read_text())
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    errors = sorted(validator.iter_errors(data), key=lambda e: str(list(e.absolute_path)))
    if errors:
        raise PackError('; '.join(f'{kind}:{"/".join(map(str, e.absolute_path))}: {e.message}' for e in errors))
    _finite(data)


def _finite(value: Any, active: set[int] | None = None) -> None:
    active = set() if active is None else active
    if isinstance(value, float) and not math.isfinite(value):
        raise PackError('Non-finite numbers are prohibited')
    if isinstance(value, (list, dict)):
        if id(value) in active:
            raise PackError('Recursive YAML aliases are prohibited')
        active.add(id(value))
        for child in (value.values() if isinstance(value, dict) else value):
            _finite(child, active)
        active.remove(id(value))


def read_yaml(path: Path) -> Any:
    try:
        data = yaml.load(path.read_text(encoding='utf-8'), Loader=UniqueLoader)
        _finite(data)
        return data
    except (OSError, yaml.YAMLError, UnicodeError, RecursionError) as e:
        raise PackError(f'{path}: {e}') from e


def _unique(records: list[dict], kind: str) -> set[str]:
    ids = [record['id'] for record in records]
    if len(ids) != len(set(ids)):
        raise PackError(f'Duplicate {kind} ID')
    return set(ids)


def _check_selectors(selectors: list[dict]) -> None:
    for selector in selectors:
        try:
            if not selector['software'].strip():
                raise InvalidSpecifier('empty release specifier')
            SpecifierSet(selector['software'])
        except InvalidSpecifier as e:
            raise PackError(f'Invalid release specifier: {selector["software"]}') from e


@dataclass(frozen=True)
class Pack:
    manifest: dict
    units: dict[str, dict]


def load_pack(root: str | Path) -> Pack:
    root = Path(root).resolve()
    manifest = read_yaml(root / 'pack.yaml')
    validate_data(manifest, 'pack')
    _check_selectors(manifest['compatibility'])
    units = {}
    seen_paths = set()
    for file in manifest['units']:
        rel = Path(file)
        candidate = (root / rel).resolve()
        if rel.is_absolute() or '..' in rel.parts or not candidate.is_relative_to(root) or candidate.suffix not in ('.yaml', '.yml'):
            raise PackError(f'Unsafe unit path: {file}')
        if candidate in seen_paths:
            raise PackError(f'Duplicate unit path: {file}')
        seen_paths.add(candidate)
        unit = read_yaml(candidate)
        validate_data(unit, 'unit')
        _check_selectors(unit['compatibility'])
        if unit['id'] in units:
            raise PackError(f'Duplicate unit ID: {unit["id"]}')
        _unique(unit['evidence'], 'evidence')
        if not any(e['required'] for e in unit['evidence']):
            raise PackError(f'{unit["id"]}: at least one evidence item must be required')
        param_ids = _unique(unit['parameters'], 'parameter')
        _unique(unit['interventions'], 'intervention')
        for parameter in unit['parameters']:
            for dependency in parameter['dependencies']:
                if dependency['target'] not in param_ids:
                    raise PackError(f'Unknown parameter dependency: {dependency["target"]}')
        for intervention in unit['interventions']:
            if not set(intervention['parameters']) <= param_ids:
                raise PackError(f'Unknown intervention parameter in {intervention["id"]}')
            _unique(intervention['prerequisites'] + intervention['contraindications'] + intervention['guardrails'], 'gate')
        units[unit['id']] = unit
    for uid, unit in units.items():
        if uid in unit['competing_hypotheses'] or not set(unit['competing_hypotheses']) <= units.keys():
            raise PackError(f'{uid}: invalid competing hypothesis reference')
    return Pack(manifest, units)


def _stamp(value: str) -> datetime:
    dt = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if dt.tzinfo is None:
        raise PackError('Timezone required')
    return dt


def load_observation(path: str | Path) -> dict:
    data = read_yaml(Path(path))
    validate_observation(data)
    return data


def validate_observation(data: dict) -> None:
    validate_data(data, 'observation')
    try:
        Version(data['context']['software'])
        _stamp(data['as_of'])
        for metric in data['metrics'].values():
            _stamp(metric['observed_at'])
    except (ValueError, InvalidVersion) as e:
        raise PackError(f'Invalid observation version or timestamp: {e}') from e


def compatible(selectors: list[dict], context: dict) -> bool:
    try:
        release = Version(context['software'])
    except (KeyError, InvalidVersion):
        return False
    return any(all(context.get(key) == value for key, value in s.items() if key != 'software')
               and SpecifierSet(s['software']).contains(release) for s in selectors)


OPS = {'eq': operator.eq, 'ne': operator.ne, 'gt': operator.gt, 'gte': operator.ge, 'lt': operator.lt, 'lte': operator.le}


def evaluate(predicate: dict, observation: dict) -> dict:
    metric = observation['metrics'].get(predicate['metric'])
    result = {'metric': predicate['metric'], 'predicate': {k: predicate[k] for k in ('unit','op','value','max_age_seconds')}, 'state': 'unknown'}
    if metric is None:
        return {**result, 'reason': 'missing metric'}
    result['observation'] = metric.copy()
    if metric['unit'] != predicate['unit']:
        return {**result, 'reason': 'unit mismatch'}
    age = (_stamp(observation['as_of']) - _stamp(metric['observed_at'])).total_seconds()
    if age < 0 or age > predicate['max_age_seconds']:
        return {**result, 'reason': 'future observation' if age < 0 else 'stale observation'}
    return {**result, 'state': 'true' if OPS[predicate['op']](metric['value'], predicate['value']) else 'false'}


def _identity(pack: Pack, unit: dict, obs: dict) -> dict:
    return {'pack_id': pack.manifest['pack_id'], 'pack_version': pack.manifest['version'], 'unit_id': unit['id'], 'unit_revision': unit['revision'], 'observation_id': obs['observation_id'], 'as_of': obs['as_of']}


def _applies(pack: Pack, unit: dict, obs: dict) -> bool:
    return compatible(pack.manifest['compatibility'], obs['context']) and compatible(unit['compatibility'], obs['context'])


def _fingerprint(unit: dict, obs: dict) -> dict:
    results = [{**evaluate(p, obs), 'weight': p['weight']} for p in unit['fingerprint']]
    # Scale weights before adding, to avoid overflowing with large finite input weights.
    scale = max(r['weight'] for r in results)
    total = sum(r['weight'] / scale for r in results)
    return {'score': sum(r['weight'] / scale for r in results if r['state'] == 'true') / total,
            'coverage': sum(r['weight'] / scale for r in results if r['state'] != 'unknown') / total,
            'fingerprint_results': results}


def search(pack: Pack, obs: dict, top_k: int = 20) -> list[dict]:
    validate_observation(obs)
    if top_k < 1:
        raise PackError('top_k must be positive')
    results = []
    for unit in pack.units.values():
        if unit['status'] == 'deprecated' or not _applies(pack, unit, obs):
            continue
        score = _fingerprint(unit, obs)
        if score['score'] > 0:
            results.append({**_identity(pack, unit, obs), 'title': unit['title'], 'hypothesis': unit['hypothesis'], 'status': unit['status'], 'competing_hypotheses': unit['competing_hypotheses'], **score})
    return sorted(results, key=lambda x: (-x['score'], -x['coverage'], x['unit_id']))[:top_k]


def assess(pack: Pack, obs: dict, unit_id: str) -> dict:
    validate_observation(obs)
    if unit_id not in pack.units:
        raise PackError(f'Unknown unit: {unit_id}')
    unit = pack.units[unit_id]
    applies = _applies(pack, unit, obs)
    fingerprint = _fingerprint(unit, obs)
    evidence = [{'id': e['id'], 'required': e['required'], **evaluate(e['condition'], obs)} for e in unit['evidence']]
    base_blocks = []
    if not applies: base_blocks.append('Incompatible or unknown equipment context')
    if unit['status'] != 'reviewed': base_blocks.append('Unit is not reviewed')
    if fingerprint['score'] <= 0: base_blocks.append('No matching symptom fingerprint')
    for item in evidence:
        if item['required'] and item['state'] != 'true': base_blocks.append(f'Required evidence {item["id"]}: {item["state"]}')
    interventions = []
    for i in unit['interventions']:
        blocks = base_blocks.copy()
        gates = []
        for kind, desired in [('prerequisites','true'), ('contraindications','false'), ('guardrails','true')]:
            for gate in i[kind]:
                result = evaluate(gate['condition'], obs)
                gates.append({'kind': kind, 'id': gate['id'], 'expected': desired, **result})
                if result['state'] != desired: blocks.append(f'{kind}/{gate["id"]}: {result["state"]} (expected {desired})')
        interventions.append({'id': i['id'], 'intent': i['intent'], 'status': 'blocked' if blocks else 'eligible_for_synthetic_review', 'block_reasons': blocks, 'gates': gates, 'predicted_effects': i['predicted_effects'], 'rollback': i['rollback'], 'validation': i['validation']})
    return {**_identity(pack, unit, obs), 'title': unit['title'], 'hypothesis': unit['hypothesis'], 'applicable': applies, 'provenance': unit['provenance'], **fingerprint, 'evidence': evidence, 'interventions': interventions, 'execution_authorized': False}

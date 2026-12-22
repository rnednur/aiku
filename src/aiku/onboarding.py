"""Local, read-only vendor document onboarding. No model, connector or publisher.

Document/excerpt digests anchor provenance, not semantic truth. Reviewers are
caller attestations; they do not grant data access or execution rights.
"""
from __future__ import annotations

from collections import defaultdict
from hashlib import sha256
import json
import os
from pathlib import Path
import re

from .core import PackError, compatible, read_yaml, validate_data
from .coverage import load_corpus, pinned_bindings
from .integration import _digest, _index, _key, validate_overlay


def _outside_git(path):
    path = Path(path).resolve()
    if any((p / '.git').exists() for p in (path, *path.parents)):
        raise PackError('Private inputs and outputs must be outside Git working trees')
    return path


def _safe_document(root, name, private):
    relative = Path(name)
    if relative.is_absolute() or '..' in relative.parts:
        raise PackError('Document path must be relative and contained in document root')
    path = (root / relative).resolve()
    if not path.is_relative_to(root):
        raise PackError('Document escapes document root')
    if private:
        _outside_git(path)
    if not path.is_file():
        raise PackError('Document is not a regular file')
    return path


def _strict_json(line):
    def pairs(items):
        return _index([{'key': k, 'value': v} for k, v in items], lambda r: r['key'], 'JSON key')
    # Duplicate JSON keys must not overwrite silently.
    def hook(items):
        return {k: row['value'] for k, row in pairs(items).items()}
    def invalid(value):
        raise PackError('Non-finite JSON value')
    return json.loads(line, object_pairs_hook=hook, parse_constant=invalid)


def _synthetic_id(value):
    return re.fullmatch(r'synthetic[._-][a-zA-Z0-9_.-]+', value) is not None


def _record_checks(record):
    validate_data(record, 'vendor-native-record')
    deps = _index(record['dependencies'], lambda d: d['target'], 'dependency target')
    if record['native_id'] in deps:
        raise PackError('Self dependency')
    if not record['dependencies_known'] and deps:
        raise PackError('Unknown dependency set cannot assert exact edges')
    if record['kind'] == 'feature' and record['unit'] != 'flag':
        raise PackError('Feature definition must have flag unit')
    if record['kind'] != 'parameter':
        return
    d = record['details']
    kind = d['value_type']
    numeric = kind in ('integer', 'number')
    if ('allowed_values' in d) != (kind == 'enum'):
        raise PackError('Enum parameters need an explicit allowed value set; other types cannot use it')
    if kind == 'enum' and len(set(d['allowed_values'])) != len(d['allowed_values']):
        raise PackError('Duplicate enum value')
    if not numeric and ('minimum' in d or 'maximum' in d):
        raise PackError('Only numeric parameters can have numeric bounds')
    if kind == 'integer' and any(type(d[k]) is not int for k in ('minimum', 'maximum') if k in d):
        raise PackError('Integer bounds must be integer')
    if 'minimum' in d and 'maximum' in d and d['minimum'] > d['maximum']:
        raise PackError('Inverted documented bounds')
    if 'documented_default' in d:
        v = d['documented_default']
        ok = (type(v) is bool if kind == 'boolean' else type(v) is int if kind == 'integer'
              else type(v) in (int, float) if kind == 'number' else isinstance(v, str))
        if not ok or (kind == 'enum' and v not in d['allowed_values']):
            raise PackError('Documented default does not match value domain')
        if numeric and not d.get('minimum', -float('inf')) <= v <= d.get('maximum', float('inf')):
            raise PackError('Documented default outside documented bounds')


def intake(manifest, document_root):
    """Extract exact JSONL records, or anchor externally proposed text claims."""
    validate_data(manifest, 'vendor-intake')
    private = manifest['mode'] == 'private_review'
    root = Path(document_root).resolve()
    if private:
        _outside_git(root)
    if not root.is_dir():
        raise PackError('Document root must be a directory')
    if not private:
        for context in [manifest['context'], *(d['context'] for d in manifest['documents'])]:
            if any(not _synthetic_id(context[k]) for k in ('vendor','product','hardware') if k in context):
                raise PackError('Synthetic mode requires invented equipment identities')
        if not _synthetic_id(manifest['batch_id']):
            raise PackError('Synthetic batch ID required')
    docs = _index(manifest['documents'], _key, 'document pin')
    # Do not allow one ID/revision to have multiple file identities or aliases.
    seen_paths = set()
    lines_by_doc = {}
    candidates = []
    def add(doc, start, end, record, method, excerpt):
        _record_checks(record)
        if not private and (not _synthetic_id(record['native_id']) or
                            any(not _synthetic_id(d['target']) for d in record['dependencies'])):
            raise PackError('Synthetic native identities required')
        applicable = doc['context'] == manifest['context'] and record['software'] == doc['context']['software']
        provenance = {'document': {'id': doc['id'], 'version': doc['version']},
                      'document_sha256': doc['sha256'], 'line_start': start, 'line_end': end,
                      'excerpt_sha256': sha256(excerpt.encode('utf-8')).hexdigest(), 'method': method}
        row = {'record': record, 'provenance': provenance, 'applicable': applicable,
               'document_context': doc['context'], 'semantic_digest': _digest(record)}
        row['candidate_id'] = _digest(row)
        candidates.append(row)
    for pin, doc in docs.items():
        if not private and not _synthetic_id(doc['id']):
            raise PackError('Synthetic document IDs required')
        path = _safe_document(root, doc['path'], private)
        if path in seen_paths:
            raise PackError('One file cannot be registered under multiple pins')
        seen_paths.add(path)
        raw = path.read_bytes()
        if sha256(raw).hexdigest() != doc['sha256']:
            raise PackError('Document byte digest mismatch')
        # UTF-8 only, normalized newline boundaries for excerpt coordinates.
        lines = raw.decode('utf-8').splitlines()
        lines_by_doc[pin] = lines
        if doc['format'] == 'dictionary_jsonl':
            for number,line in enumerate(lines,1):
                if line.strip():
                    add(doc,number,number,_strict_json(line),'structured_dictionary',line)
    for proposal in manifest['proposals']:
        pin = _key(proposal['document'])
        doc = docs.get(pin)
        if doc is None or doc['format'] != 'manual_text':
            raise PackError('Proposal must cite a pinned manual_text document')
        start,end = proposal['line_start'],proposal['line_end']
        lines = lines_by_doc[pin]
        if not 1 <= start <= end <= len(lines):
            raise PackError('Proposed excerpt line range out of bounds')
        excerpt = '\n'.join(lines[start-1:end])
        if excerpt != proposal['quote']:
            raise PackError('Proposed quotation does not match exact local excerpt')
        add(doc,start,end,proposal['record'],'external_proposal',excerpt)
    if not candidates:
        raise PackError('No extracted or proposed records')
    _index(candidates,lambda r:r['candidate_id'],'candidate ID')
    group = defaultdict(set)
    for c in candidates:
        if c['applicable']:
            group[c['record']['native_id']].add(c['semantic_digest'])
    conflicts = sorted(k for k,v in group.items() if len(v)>1)
    report = {'schema_version':'0.1','mode':manifest['mode'],'batch_id':manifest['batch_id'],
              'context':manifest['context'], 'documents':[{k:v for k,v in doc.items() if k!='path'} for doc in docs.values()],
              'candidates':candidates,'conflicting_native_ids':conflicts,
              'collection_authorized':False,'execution_authorized':False}
    report['intake_digest'] = _digest(report)
    validate_data(report, 'vendor-intake-report')
    return report


def review_intake(report, review, packs, units, routes):
    """Propose reviewed draft mappings, with unresolved definitions fail-closed."""
    validate_data(report,'vendor-intake-report')
    if report['intake_digest'] != _digest({k:v for k,v in report.items() if k!='intake_digest'}):
        raise PackError('Intake report digest mismatch')
    validate_data(review,'vendor-intake-review')
    if (review['mode'],review['intake_digest']) != (report['mode'],report['intake_digest']):
        raise PackError('Review does not match recomputed intake')
    candidates = _index(report['candidates'],lambda r:r['candidate_id'],'candidate ID')
    decisions = _index(review['decisions'],lambda r:r['candidate_id'],'review decision')
    if not decisions.keys() <= candidates.keys():
        raise PackError('Review names an unknown candidate')
    states, unresolved, accepted = {}, defaultdict(set), defaultdict(list)
    for cid,c in candidates.items():
        decision = decisions.get(cid,{}).get('decision','needs_info')
        if decision == 'accept' and not c['applicable']:
            raise PackError('Cannot accept a source definition outside exact target release/context')
        states[cid] = {'candidate_id':cid,'native_id':c['record']['native_id'],'decision':decision,
                       'applicable':c['applicable'],'reasons':[]}
        if cid in decisions:
            states[cid]['review'] = decisions[cid]
        if not c['applicable']:
            states[cid]['reasons'].append('inapplicable_document_or_release')
        elif decision == 'reject':
            states[cid]['reasons'].append('rejected_by_reviewer')
        elif decision != 'accept':
            states[cid]['reasons'].append('review_required')
        if c['applicable'] and decision != 'reject':
            unresolved[c['record']['native_id']].add(c['semantic_digest'])
        if decision == 'accept':
            accepted[c['record']['native_id']].append(cid)
    for native,ids in accepted.items():
        for cid in ids:
            record = candidates[cid]['record']
            if len(unresolved[native]) > 1:
                states[cid]['reasons'].append('unresolved_conflicting_definition')
            if not record['dependencies_known']:
                states[cid]['reasons'].append('dependency_set_unknown')
            if record['kind']=='feature' and record['details']['lifecycle'] in ('deprecated','unknown'):
                states[cid]['reasons'].append('feature_lifecycle_unqualified')
    # Dependency target must itself be independently reviewed and unblocked.
    # Detect requires cycles with iterative graph traversal (no recursion limit).
    graph = {native:{d['target'] for cid in ids for d in candidates[cid]['record']['dependencies'] if d['relation']=='requires'}
             for native,ids in accepted.items()}
    for native in graph:
        pending = list(graph[native])
        seen = set()
        while pending:
            node = pending.pop()
            if node == native:
                for cid in accepted[native]:
                    states[cid]['reasons'].append('requires_cycle')
                break
            if node not in seen:
                seen.add(node)
                pending.extend(graph.get(node,()))
    changed = True
    while changed:
        changed = False
        ready = {n for n,ids in accepted.items() if any(not states[i]['reasons'] for i in ids)}
        for native,ids in accepted.items():
            for cid in ids:
                if not states[cid]['reasons'] and any(d['target'] not in ready for d in candidates[cid]['record']['dependencies']):
                    states[cid]['reasons'].append('dependency_definition_not_ready')
                    changed = True
    for state in states.values():
        state['ready_for_draft'] = not state['reasons'] and state['decision']=='accept'
    targets = _index(review['evidence_targets'],lambda r:(r['unit_id'],r['evidence_id']),'evidence target')
    source_inputs = _index(review['source_mappings'],lambda r:_key(r['source']),'source mapping')
    unit_packs = {uid:p for p in packs.values() for uid in p.units}
    target_rows, required = [],set()
    for (uid,eid),target in targets.items():
        unit = units.get(uid)
        route = routes.get(uid,{}).get(eid)
        if (unit is None or route is None or route != target['route'] or
                unit['revision']!=target['unit_revision'] or unit['status']=='deprecated'):
            raise PackError('Evidence target must match an exact current pinned route')
        pack = unit_packs[uid]
        applies = compatible(unit['compatibility'],report['context']) and compatible(pack.manifest['compatibility'],report['context'])
        needed = {_key(s) for s in route['source_contracts']}
        required |= needed
        target_rows.append({**target,'route':route,'required_sources':[list(s) for s in sorted(needed)],'applicable':applies})
    if not source_inputs.keys() <= required:
        raise PackError('Mapping references a source revision not required by any target')
    source_rows = []
    for pin in sorted(required):
        source = source_inputs.get(pin)
        row = {'source':{'id':pin[0],'version':pin[1]},'reasons':[]}
        if source is None:
            row['reasons'].append('source_mapping_missing')
        else:
            ids = source['candidate_ids']
            if len(set(ids))!=len(ids) or not set(ids)<=candidates.keys():
                raise PackError('Invalid or duplicate candidate mapping references')
            if len({candidates[c]['record']['native_id'] for c in ids})!=len(ids):
                raise PackError('Multiple definitions of the same native field in one source mapping')
            if any(not states[c]['ready_for_draft'] for c in ids):
                row['reasons'].append('candidate_definition_not_ready')
            row.update(candidate_ids=ids,normalization_notes=source['normalization_notes'],reviewer=source['reviewer'],
                       definitions=[candidates[c] for c in ids])
        row['ready_for_draft'] = not row['reasons']
        source_rows.append(row)
    ready_sources = {_key(s['source']) for s in source_rows if s['ready_for_draft']}
    for target in target_rows:
        target['missing_or_blocked_sources'] = [s for s in target['required_sources'] if tuple(s) not in ready_sources]
        target['ready_for_draft'] = target['applicable'] and not target['missing_or_blocked_sources']
    draft = {'schema_version':'0.1','mode':report['mode'],'overlay_id':review['overlay_id'],'version':review['overlay_version'],
             'context':report['context'],'intake_digest':report['intake_digest'],'review_digest':_digest(review),
             'candidate_reviews':list(states.values()),'source_mappings':source_rows,'evidence_targets':target_rows,
             'draft_only':True,'collection_authorized':False,'execution_authorized':False}
    draft['synthetic_overlay'] = None
    draft['synthetic_export_blockers'] = []
    if report['mode']=='synthetic':
        if not target_rows or not all(t['ready_for_draft'] for t in target_rows):
            draft['synthetic_export_blockers'].append('target_routes_not_ready')
        # v0.20 requires a single document pin per logical source, and does not
        # represent feature records. Preserve richer private draft instead.
        if any(s['ready_for_draft'] and (len({_key(c['provenance']['document']) for c in s['definitions']})!=1
                or any(c['record']['kind']=='feature' for c in s['definitions'])) for s in source_rows):
            draft['synthetic_export_blockers'].append('v0.20_single_document_or_field_kind_limit')
        if not draft['synthetic_export_blockers']:
            docs = {_key(d):d for d in report['documents']}
            used = {_key(s['definitions'][0]['provenance']['document']) for s in source_rows}
            overlay = {'schema_version':'0.1','mode':'synthetic','overlay_id':review['overlay_id'],'version':review['overlay_version'],
                       'context':report['context'],
                       'documents':[{'id':k[0],'version':k[1],'title':docs[k]['title'],'access':'synthetic_fixture'} for k in sorted(used)],
                       'source_mappings':[], 'evidence_mappings':[]}
            for source in source_rows:
                definitions = source['definitions']
                overlay['source_mappings'].append({'source':source['source'],'document':definitions[0]['provenance']['document'],
                    'locator':'; '.join(f"lines {c['provenance']['line_start']}-{c['provenance']['line_end']} ({c['provenance']['excerpt_sha256']})" for c in definitions),
                    'native_fields':[{'id':c['record']['native_id'],'kind':c['record']['kind'],'unit':c['record']['unit'],
                                      'semantics':c['record']['definition']} for c in definitions],
                    'normalization_notes':source['normalization_notes']})
            overlay['evidence_mappings'] = [{k:t[k] for k in ('unit_id','unit_revision','evidence_id','route','harness_recipe')} for t in target_rows]
            try:
                validate_overlay(overlay,packs,routes)
            except PackError:
                draft['synthetic_export_blockers'].append('v0.20_projection_failed_validation')
            else:
                draft['synthetic_overlay'] = overlay
    else:
        draft['synthetic_export_blockers'].append('private_review_never_exports_runtime_overlay')
    draft['draft_digest'] = _digest(draft)
    validate_data(draft, 'vendor-draft-overlay')
    return draft


def _write_new(path, data, private):
    path = Path(path).resolve()
    if private:
        _outside_git(path)
    # Exclusive creation prevents accidentally overwriting a source/decision file.
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, 'w', encoding='utf-8') as stream:
        json.dump(data, stream, indent=2, allow_nan=False)
        stream.write('\n')


def onboarding_files(manifest_path, document_root, output_path, review_path=None,
                     pack_root=None, binding_root=None, catalog_root=None, overlay_output=None):
    # The CLI catches errors without printing potentially proprietary input values.
    manifest = read_yaml(Path(manifest_path))
    private = manifest.get('mode') == 'private_review'
    if private:
        for path in (manifest_path, document_root, output_path, review_path):
            if path is not None:
                _outside_git(path)
        if overlay_output is not None:
            raise PackError('Private review cannot export runtime overlays')
    if overlay_output is not None and review_path is None:
        raise PackError('Overlay export requires review')
    report = intake(manifest,document_root)
    if review_path is None:
        result = report
    else:
        review = read_yaml(Path(review_path))
        packs, units = load_corpus(pack_root)
        routes = pinned_bindings(packs,binding_root,catalog_root,include_contract=True)
        result = review_intake(report,review,packs,units,routes)
        if overlay_output is not None and result['synthetic_overlay'] is None:
            raise PackError('Synthetic overlay export is blocked')
    if overlay_output is not None and Path(overlay_output).resolve()==Path(output_path).resolve():
        raise PackError('Output paths must be distinct')
    # Do not print any document titles, field definitions or excerpt text.
    _write_new(output_path,result,private)
    if overlay_output is not None:
        _write_new(overlay_output,result['synthetic_overlay'],False)
    return {'written':True,'mode':manifest['mode'],'collection_authorized':False,'execution_authorized':False,
            'candidates':len(report['candidates']),
            'ready_evidence_targets':sum(t['ready_for_draft'] for t in result.get('evidence_targets',[]))}

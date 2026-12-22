"""Local metadata-only source discovery; no queries, SQL, runtime binding or execution.

Semantic tags, grain uniqueness and declared joins are caller attestations.
Structural compatibility is not evidence that data exists or is correctly measured.
"""
from __future__ import annotations

from collections import defaultdict
from pathlib import Path
import re

from .core import PackError, compatible, read_yaml, validate_data, _stamp
from .coverage import load_corpus, pinned_bindings
from .data_capabilities import load_capabilities
from .integration import _digest, _index, _key
from .onboarding import _outside_git, _write_new, _synthetic_id


def _pin(row):
    return {'id': row['id'], 'version': row['version']}


def _normalized(text):
    return re.sub(r'[^a-z0-9]', '', text.casefold())


def source_contracts(catalog_root):
    """Collect immutable logical source definitions across catalog revisions."""
    out = {}
    for path in sorted(Path(catalog_root).glob('*.yaml')):
        cat = load_capabilities(path)
        for source in cat['sources']:
            key = _key(source)
            if key in out and out[key] != source:
                raise PackError('Logical source changed without revision bump')
            out[key] = source
    return out


def _table_context(table, inventory, request):
    reasons = []
    if table['context'] != request['context']:
        reasons.append('equipment_context_mismatch')
    if table['state'] != 'active':
        reasons.append('table_not_active')
    observed = _stamp(table['observed_at'])
    age = (_stamp(request['as_of']) - observed).total_seconds()
    if age < 0 or observed > _stamp(inventory['captured_at']):
        reasons.append('metadata_time_invalid')
    elif age > request['max_metadata_age_seconds']:
        reasons.append('metadata_stale')
    if not table['unique_grain_declared']:
        reasons.append('grain_uniqueness_not_declared')
    if table['time_basis'] == 'unknown':
        reasons.append('unknown_time_basis')
    return reasons


def _inventory(inventory, request):
    validate_data(inventory, 'source-metadata-inventory')
    if inventory['mode'] != request['mode'] or inventory['context'] != request['context']:
        raise PackError('Snapshot context or mode mismatch')
    if _digest(inventory) != request['inventory_digest']:
        raise PackError('Snapshot digest mismatch')
    if _stamp(inventory['captured_at']) > _stamp(request['as_of']):
        raise PackError('Inventory captured after as_of')
    tables = _index(inventory['tables'], _key, 'table pin')
    _index(inventory['tables'], lambda t:t['id'], 'table ID within snapshot')
    _index(inventory['joins'], _key, 'join pin')
    _index(inventory['joins'], lambda j:j['id'], 'join ID within snapshot')
    columns, blockers, grains = {}, {}, {}
    if request['mode'] == 'synthetic':
        for c in [inventory['context'], *(t['context'] for t in tables.values())]:
            if any(not _synthetic_id(c[k]) for k in ('vendor','product','hardware') if k in c):
                raise PackError('Synthetic context required')
        if not _synthetic_id(inventory['inventory_id']) or not _synthetic_id(request['request_id']):
            raise PackError('Synthetic snapshot and request IDs required')
    for key,t in tables.items():
        cols = _index(t['columns'],lambda c:c['name'],'column name')
        if len(set(t['grain_columns'])) != len(t['grain_columns']) or not set(t['grain_columns']) <= cols.keys():
            raise PackError('Unknown or duplicate declared grain columns')
        if request['mode']=='synthetic' and (not _synthetic_id(t['id']) or
                any('native_id' in c and not _synthetic_id(c['native_id']) for c in cols.values())):
            raise PackError('Synthetic table and native IDs required')
        columns[key] = cols
        role_list = [cols[c].get('semantic_role') for c in t['grain_columns']]
        grains[key] = set(role_list)
        blockers[key] = _table_context(t,inventory,request)
        if None in grains[key] or len(grains[key]) != len(role_list) or any(cols[c]['nullable'] for c in t['grain_columns']):
            blockers[key].append('grain_roles_missing_duplicate_or_nullable')
    good, rejected = {}, []
    for join in inventory['joins']:
        key,l,r = _key(join),_key(join['left']),_key(join['right'])
        if request['mode']=='synthetic' and not _synthetic_id(join['id']):
            raise PackError('Synthetic join ID required')
        if l not in tables or r not in tables or l == r:
            raise PackError('Join references missing or same table')
        pairs = join['key_pairs']
        left = _index(pairs,lambda p:p['left_column'],'join left key')
        right = _index(pairs,lambda p:p['right_column'],'join right key')
        if not left.keys() <= columns[l].keys() or not right.keys() <= columns[r].keys():
            raise PackError('Join references missing column')
        reasons = []
        if join['basis'] != 'declared_relationship' or join['cardinality'] != 'one_to_one':
            reasons.append('relationship_or_cardinality_unqualified')
        if blockers[l] or blockers[r]:
            reasons.append('join_table_unqualified')
        if left.keys()!=set(tables[l]['grain_columns']) or right.keys()!=set(tables[r]['grain_columns']):
            reasons.append('join_does_not_cover_exact_unique_grain')
        if tables[l]['time_basis']!=tables[r]['time_basis'] or grains[l]!=grains[r]:
            reasons.append('join_time_or_grain_mismatch')
        for pair in pairs:
            a,b = columns[l][pair['left_column']],columns[r][pair['right_column']]
            if (a.get('semantic_role'),a['type'],a['unit'],a['aggregation']) != (b.get('semantic_role'),b['type'],b['unit'],b['aggregation']):
                reasons.append('join_key_semantics_mismatch')
                break
        if reasons:
            rejected.append({'join':_pin(join),'reasons':reasons})
        else:
            good[key] = join
    return tables, columns, blockers, grains, good, rejected


def _vendor_definitions(request, draft):
    if draft is None:
        if 'vendor_draft_digest' in request:
            raise PackError('Pinned vendor draft missing')
        return {}
    validate_data(draft,'vendor-draft-overlay')
    if (draft['draft_digest'] != _digest({k:v for k,v in draft.items() if k!='draft_digest'})
            or request.get('vendor_draft_digest') != draft['draft_digest']
            or draft['mode'] != request['mode'] or draft['context'] != request['context']):
        raise PackError('Vendor draft digest, mode or context mismatch')
    out = {}
    for source in draft['source_mappings']:
        if source['ready_for_draft']:
            out[_key(source['source'])] = {
                c['record']['native_id']: {'record':c['record'],'candidate_id':c['candidate_id']}
                for c in source['definitions']}
    return out


def _profile(profile, contracts):
    key = _key(profile['source'])
    if key not in contracts or _digest(contracts[key]) != profile['source_contract_digest']:
        raise PackError('Source profile does not match exact logical contract')
    fields = _index(profile['fields'],lambda f:f['role'],'required role')
    if len(set(profile['grain_roles'])) != len(profile['grain_roles']) or not set(profile['grain_roles']) <= fields.keys():
        raise PackError('Profile grain roles missing or duplicate')
    if set(fields)==set(profile['grain_roles']):
        raise PackError('Source profile must specify non-grain evidence fields')
    bindings = _index(profile['scope_bindings'],lambda b:b['scope_field'],'scope binding')
    if len({b['role'] for b in bindings.values()}) != len(bindings) or not {b['role'] for b in bindings.values()} <= set(profile['grain_roles']):
        raise PackError('Scope bindings must refer to distinct grain roles')
    if profile['time_basis']=='unknown':
        raise PackError('Profile cannot require unknown time basis')
    return fields


def _native_compatible(record, field):
    if record['unit'] != field['unit']:
        return False
    if record['kind'] in ('counter','aggregate'):
        return record['details']['aggregation'] == field['aggregation']
    if record['kind'] == 'parameter':
        return field['type'] == {'boolean':'boolean','integer':'integer','number':'number','enum':'string','text':'string'}[record['details']['value_type']]
    if record['kind'] == 'feature':
        return field['type']=='boolean' and field['unit']=='flag'
    return True


def _match_source(profile, fields, tables, columns, blockers, grains, good, native):
    key = _key(profile['source'])
    hits, match = [],defaultdict(dict)
    for tkey,t in tables.items():
        table_reasons = list(blockers[tkey])
        if grains[tkey] != set(profile['grain_roles']):
            table_reasons.append('grain_mismatch')
        if t['time_basis'] != profile['time_basis']:
            table_reasons.append('time_basis_mismatch')
        for role,f in fields.items():
            aliases = {_normalized(a) for a in [role,*f['aliases']] if _normalized(a)}
            valid = []
            for c in columns[tkey].values():
                sem = c.get('semantic_role') == role
                lexical = _normalized(c['name']) in aliases
                native_hit = 'native_id' in f and c.get('native_id')==f['native_id']
                if not sem and not lexical and not native_hit:
                    continue
                reasons = table_reasons.copy()
                if not sem: reasons.append('name_only_requires_semantic_annotation')
                if (c['type'],c['unit'],c['aggregation']) != (f['type'],f['unit'],f['aggregation']):
                    reasons.append('type_unit_or_aggregation_mismatch')
                if c['nullable'] and not f['nullable_allowed']:
                    reasons.append('nullable_column_not_allowed')
                if 'native_id' in f:
                    definition = native.get(key,{}).get(f['native_id'])
                    if (c.get('native_id') != f['native_id'] or definition is None or
                            not _native_compatible(definition['record'],f)):
                        reasons.append('native_definition_unreviewed_or_mismatched')
                if role in profile['grain_roles'] and c['name'] not in t['grain_columns']:
                    reasons.append('grain_role_not_key_column')
                hits.append({'table':_pin(t),'column':c['name'],'role':role,
                             'match':'semantic_role' if sem else 'name_only' if lexical else 'native_id_only','blockers':reasons})
                if not reasons:valid.append(c['name'])
            if valid:
                match[tkey][role] = valid
    candidates = []
    def build(table_keys, mappings, joins):
        if set(mappings)!=fields.keys() or any(len(v)!=1 for v in mappings.values()):
            return
        rows = [{'table':_pin(tables[t]),'column':c,'role':role} for role,[(t,c)] in sorted(mappings.items())]
        for row in rows:
            f=fields[row['role']]
            if 'native_id' in f:
                row.update(native_id=f['native_id'],vendor_candidate_id=native[key][f['native_id']]['candidate_id'])
        if len({(_key(x['table']),x['column']) for x in rows}) != len(rows):
            return
        candidate = {'source':profile['source'],'tables':[_pin(tables[t]) for t in sorted(table_keys)],
                      'field_mappings':rows,'joins':[_edge(j) for j in joins],
                      'source_contract_digest':profile['source_contract_digest'],'profile_digest':_digest(profile),
                      'scope_bindings':profile['scope_bindings'],'grain_roles':profile['grain_roles'],'time_basis':profile['time_basis']}
        candidate['candidate_id'] = _digest(candidate)
        candidates.append(candidate)
    single_complete = set()
    for t,m in match.items():
        if set(m)==fields.keys() and all(len(v)==1 for v in m.values()):
            build([t],{role:[(t,c) for c in cs] for role,cs in m.items()},[])
            single_complete.add(t)
    # One declared, exact-grain, one-to-one two-table join only. Avoid
    # gratuitous joins when either table is already sufficient.
    for j in good.values():
        l,r = _key(j['left']),_key(j['right'])
        if l in single_complete or r in single_complete or l not in match or r not in match:
            continue
        lm,rm=match[l],match[r]
        if not (set(lm)-set(rm) and set(rm)-set(lm)):
            continue
        merged={}
        for role in fields:
            left,right=lm.get(role,[]),rm.get(role,[])
            if role in profile['grain_roles']:
                # Grain columns are exact declared join pairs; choose left.
                if len(left)==len(right)==1 and any(p['left_column']==left[0] and p['right_column']==right[0] for p in j['key_pairs']):
                    merged[role]=[(l,left[0])]
            else:
                merged[role]=[(l,c) for c in left]+[(r,c) for c in right]
        build([l,r],merged,[j])
    return sorted(candidates,key=lambda c:c['candidate_id']),hits


_SCOPE_TYPE = {'opaque_token':'string','timestamp':'timestamp','direction':'string','integer':'integer',
               'number':'number','enum':'string','text':'string'}


def _edge(join):
    return {'join':_pin(join),'left':join['left'],'right':join['right'],'key_pairs':join['key_pairs']}


def _target_state(target, applicable, source_rows, selected, good, profiles):
    route=target['route']
    out={**target,'required_sources':route['source_contracts'] if route else [],'candidate_ids':[],
         'alignment_joins':[],'blockers':[]}
    def finish(state, reasons=()):
        out['state']=state
        out['blockers']=list(reasons)
        return out
    if not applicable:return finish('incompatible_context',['unit_or_pack_context_mismatch'])
    if route is None:return finish('missing_logical_route',['no_exact_pinned_evidence_route'])
    keys=[_key(s) for s in route['source_contracts']]
    if any(not source_rows[k]['candidates'] for k in keys):
        return finish('missing_source_candidate',['one_or_more_logical_sources_unresolved'])
    if any(k not in selected for k in keys):
        return finish('ambiguous_source_candidates',['reviewer_selection_required'])
    candidates=[selected[k] for k in keys]
    out['candidate_ids']=[c['candidate_id'] for c in candidates]
    scopes={f['id']:f['type'] for f in route['scope_fields']}
    # v0.22 conservative: every source must carry the same exact route scope
    # roles, and all those roles must be declared grain keys.
    bindings=[{b['scope_field']:b['role'] for b in c['scope_bindings']} for c in candidates]
    if any(b.keys()!=scopes.keys() for b in bindings) or any(b!=bindings[0] for b in bindings[1:]):
        return finish('scope_alignment_unresolved',['route_scope_binding_missing_or_inconsistent'])
    if any(set(c['grain_roles'])!=set(candidates[0]['grain_roles']) or c['time_basis']!=candidates[0]['time_basis'] for c in candidates):
        return finish('scope_alignment_unresolved',['source_grain_or_time_basis_mismatch'])
    for key,binding in zip(keys,bindings):
        fields={f['role']:f for f in profiles[key]['fields']}
        if any(fields[role]['type']!=_SCOPE_TYPE.get(scopes[scope]) for scope,role in binding.items()):
            return finish('scope_alignment_unresolved',['route_scope_field_type_mismatch'])
        if any(scopes[scope]=='timestamp' and scope.endswith(('_start','_end')) and
               fields[role]['aggregation']!=('interval_start' if scope.endswith('_start') else 'interval_end')
               for scope,role in binding.items()):
            return finish('scope_alignment_unresolved',['route_time_boundary_semantics_mismatch'])
    all_tables={_key(t) for c in candidates for t in c['tables']}
    seen={min(all_tables)}
    edges=[]
    # Only declared exact-grain relationships, never infer joins by names.
    while seen!=all_tables:
        possible=[j for j in good.values() if {_key(j['left']),_key(j['right'])}<=all_tables
                  and ((_key(j['left']) in seen) != (_key(j['right']) in seen))]
        if not possible:
            return finish('cross_source_join_unresolved',['declared_exact_grain_alignment_missing'])
        j=min(possible,key=lambda j:_key(j))
        seen.update([_key(j['left']),_key(j['right'])])
        edges.append(_edge(j))
    out['alignment_joins']=edges
    return finish('ready_for_review')


def discover(inventory,request,packs,units,routes,contracts,vendor_draft=None):
    validate_data(request,'source-discovery-request')
    tables,columns,blockers,grains,good,rejected=_inventory(inventory,request)
    native=_vendor_definitions(request,vendor_draft)
    profiles=_index(request['profiles'],lambda p:_key(p['source']),'source profile')
    targets=_index(request['targets'],lambda t:(t['unit_id'],t['evidence_id']),'target')
    unit_packs={u:p for p in packs.values() for u in p.units}
    needed=defaultdict(list)
    applies={}
    for (uid,eid),target in targets.items():
        unit=units.get(uid)
        if unit is None or unit['revision']!=target['unit_revision'] or unit['status']=='deprecated' or not any(e['id']==eid for e in unit['evidence']):
            raise PackError('Target unit or evidence revision mismatch')
        actual=routes.get(uid,{}).get(eid)
        if target['route']!=actual:
            raise PackError('Target pinned route mismatch')
        applies[(uid,eid)]=compatible(unit['compatibility'],request['context']) and compatible(unit_packs[uid].manifest['compatibility'],request['context'])
        if actual:
            for s in actual['source_contracts']:
                needed[_key(s)].append({'unit_id':uid,'evidence_id':eid})
    if not profiles.keys()<=needed.keys():
        raise PackError('Unused requirement profile')
    rows={}
    for key,affected in sorted(needed.items()):
        profile=profiles.get(key)
        row={'source':{'id':key[0],'version':key[1]},'affected_targets':affected,'candidates':[],'field_hits':[],'missing_roles':[],'blockers':[]}
        if profile is None:
            row.update(state='missing_profile',blockers=['engineer_authored_profile_missing'])
        else:
            fields=_profile(profile,contracts)
            candidates,hits=_match_source(profile,fields,tables,columns,blockers,grains,good,native)
            row['candidates'],row['field_hits']=candidates,hits
            row['missing_roles']=sorted(set(fields)-{h['role'] for h in hits if not h['blockers']})
            row['state']='unique_candidate' if len(candidates)==1 else 'ambiguous_candidates' if candidates else 'no_candidate'
            if not candidates:row['blockers']=['no_structurally_complete_candidate']
            elif len(candidates)>1:row['blockers']=['reviewer_selection_required']
        rows[key]=row
    unique={k:r['candidates'][0] for k,r in rows.items() if len(r['candidates'])==1}
    target_rows=[_target_state(t,applies[k],rows,unique,good,profiles) for k,t in targets.items()]
    required={uid:{e['id'] for e in u['evidence'] if e['required']} for uid,u in units.items() if u['status']!='deprecated'}
    counts={'units':len(required),'required_predicates':sum(map(len,required.values())),
            'pinned_required_predicates':sum(len(eids & routes.get(uid,{}).keys()) for uid,eids in required.items()),
            'fully_bound_units':sum(bool(eids) and eids<=routes.get(uid,{}).keys() for uid,eids in required.items()),
            'selected_targets':len(target_rows),'ready_for_review':sum(t['state']=='ready_for_review' for t in target_rows)}
    # Source gap priority = number of selected affected predicates, not a business or risk score.
    ordered=sorted(rows.values(),key=lambda r:(r['state']=='unique_candidate',-len(r['affected_targets']),_key(r['source'])))
    report={'schema_version':'0.1','mode':request['mode'],'request_id':request['request_id'],'inventory_digest':request['inventory_digest'],
            'request_digest':_digest(request),'context':request['context'],'as_of':request['as_of'],'counts':counts,'sources':ordered,
            'targets':target_rows,'join_rejections':rejected,'collection_authorized':False,'execution_authorized':False}
    report['discovery_digest']=_digest(report)
    validate_data(report,'source-discovery-report')
    return report


def review_discovery(inventory,request,review,packs,units,routes,contracts,vendor_draft=None):
    report=discover(inventory,request,packs,units,routes,contracts,vendor_draft)
    validate_data(review,'source-discovery-review')
    if (review['mode'],review['discovery_digest'])!=(report['mode'],report['discovery_digest']):
        raise PackError('Review does not match recomputed discovery')
    _,_,_,_,good,_=_inventory(inventory,request)
    sources={_key(s['source']):s for s in report['sources']}
    targets={(t['unit_id'],t['evidence_id']):t for t in report['targets']}
    selections=_index(review['selections'],lambda s:_key(s['source']),'source review')
    target_reviews=_index(review['target_reviews'],lambda t:(t['unit_id'],t['evidence_id']),'target review')
    if not selections.keys()<=sources.keys() or not target_reviews.keys()<=targets.keys():
        raise PackError('Review references unrequested source or target')
    profiles={_key(p['source']):p for p in request['profiles']}
    selected={}
    for k,s in selections.items():
        candidate=next((c for c in sources[k]['candidates'] if c['candidate_id']==s['candidate_id']),None)
        if candidate is None:raise PackError('Review selected unknown or blocked candidate')
        selected[k]=candidate
    reviewed=[]
    for key,r in target_reviews.items():
        t=targets[key]
        target={k:t[k] for k in ('unit_id','unit_revision','evidence_id','route')}
        applicable=t['state']!='incompatible_context'
        evaluated=_target_state(target,applicable,sources,selected,good,profiles)
        if evaluated['state']!='ready_for_review':
            raise PackError('Review cannot advance unresolved target')
        reviewed.append({**evaluated,'review':r})
    draft={'schema_version':'0.1','mode':report['mode'],'discovery_digest':report['discovery_digest'],'review_digest':_digest(review),
           'inventory_digest':report['inventory_digest'],'request_digest':report['request_digest'],
           'context':report['context'],'selected_sources':[{'selection':selections[k],'candidate':c} for k,c in sorted(selected.items())],
           'reviewed_targets':reviewed,'draft_only':True,'collection_authorized':False,'execution_authorized':False}
    draft['draft_digest']=_digest(draft)
    validate_data(draft,'source-binding-draft')
    return draft


def discovery_files(inventory_path,request_path,output_path,pack_root,binding_root,catalog_root,vendor_draft_path=None,review_path=None):
    inventory,request=read_yaml(Path(inventory_path)),read_yaml(Path(request_path))
    private=request['mode']=='private_review'
    if private:
        for path in (inventory_path,request_path,output_path,vendor_draft_path,review_path):
            if path is not None:_outside_git(path)
    vendor=read_yaml(Path(vendor_draft_path)) if vendor_draft_path else None
    packs,units=load_corpus(pack_root)
    routes=pinned_bindings(packs,binding_root,catalog_root,include_contract=True)
    contracts=source_contracts(catalog_root)
    if review_path is None:
        result=discover(inventory,request,packs,units,routes,contracts,vendor)
        count=result['counts']['ready_for_review']
    else:
        result=review_discovery(inventory,request,read_yaml(Path(review_path)),packs,units,routes,contracts,vendor)
        count=len(result['reviewed_targets'])
    _write_new(output_path,result,private)
    return {'written':True,'mode':request['mode'],'ready_targets':count,'collection_authorized':False,'execution_authorized':False}

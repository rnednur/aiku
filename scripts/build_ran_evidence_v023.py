"""Reproducibly compile curated RAN predicate-to-source authoring metadata.

No inference from keywords, model calls, source queries or changes to knowledge
packs. Source assignments are authored explicitly in plan.yaml. Run --check to
verify the committed generated artifacts against the pinned pack revisions.
"""
from __future__ import annotations
import argparse
from collections import defaultdict
from pathlib import Path
import yaml

from aiku.core import PackError, load_pack, read_yaml, validate_data
from aiku.integration import _digest

ROOT=Path(__file__).resolve().parents[1]
EX=ROOT/'examples'
AUTH=EX/'ran-binding-authoring'
VERSION='0.1.0'
SCOPE=[
    ('anchor_token','opaque_token','token','identity','Exact investigation anchor: cell, relation, area or other explicitly resolved entity.'),
    ('cohort_token','opaque_token','token','identity','Qualified eligible cohort definition, not raw subscriber identity.'),
    ('area_token','opaque_token','token','identity','Explicit area or declared not-applicable analysis context.'),
    ('frequency_scope_token','opaque_token','token','identity','Effective band/carrier/resource set and applicable comparison scope.'),
    ('measurement_context_token','opaque_token','token','identity','Exact measurement semantics, resource and observation boundary context.'),
    ('window_start','timestamp','timestamp','interval_start','Start of closed current comparison window.'),
    ('window_end','timestamp','timestamp','interval_end','End of closed current comparison window.'),
    ('baseline_token','opaque_token','token','identity','Qualified reference/comparator identity and provenance.'),
    ('baseline_start','timestamp','timestamp','interval_start','Start of applicable reference window.'),
    ('baseline_end','timestamp','timestamp','interval_end','End of applicable reference window.'),
    ('direction','direction','enum','identity','Primary direction of the investigation; direction-qualified comparison records remain explicit.'),
]
GRAIN='one normalized qualified current/reference comparison per exact anchor, cohort, area, frequency, measurement context, direction and paired closed windows'
DIRECTIONS={'nr-dl-throughput':'dl','nr-ul-throughput':'ul','nr-rf-coverage':'rf'}


def _pin(id):
    return {'id':id,'version':VERSION}


def _source(code):
    return 'synthetic.ran_comparison.'+code


def _primitive(code):
    return 'synthetic.ran_read.'+code


def _field(role,typ,unit,aggregation,description):
    return {'role':role,'type':typ,'unit':unit,'aggregation':aggregation,'nullable_allowed':False,
            'description':description,'aliases':[role]}


def _dump(value):
    return yaml.safe_dump(value,sort_keys=False,allow_unicode=True,width=120)


def build():
    plan=read_yaml(AUTH/'plan.yaml')
    definitions=read_yaml(AUTH/'sources.yaml')
    if plan['schema_version']!='0.1' or plan['mode']!='synthetic' or set(plan['packs'])!=DIRECTIONS.keys():
        raise PackError('Unexpected RAN authoring scope')
    base=read_yaml(EX/'capabilities'/f'telecom-v{plan["catalog_base"].rsplit(".",1)[0]}.yaml')
    if base['version']!=plan['catalog_base']:
        raise PackError('Base catalog version mismatch')
    catalog={**base,'version':plan['catalog_version'],'sources':list(base['sources']),'capabilities':list(base['capabilities'])}
    scope=[{'id':name,'type':typ} for name,typ,*_ in SCOPE]
    keys=[_field(name, 'timestamp' if typ=='timestamp' else 'string',unit,agg,desc) for name,typ,unit,agg,desc in SCOPE]
    profiles=[]
    for code,definition in sorted(definitions.items()):
        field_groups=definition['fields']
        description=f"Synthetic normalized comparison source: {definition['title']}. " + ' '.join(f'{k}: {v}' for k,v in field_groups.items())
        source={**_pin(_source(code)),'description':description}
        catalog['sources'].append(source)
        catalog['capabilities'].append({**_pin(_primitive(code)),'kind':'primitive','description':description,
            'scope':scope,'grain':GRAIN,'sources':[_pin(_source(code))],
            'outputs':[{'id':f'ran_{code}_comparison_records','unit':'records','type':'records',
                        'semantics':description+' Only independently qualified existing evidence; return missingness explicitly.'}],
            'depends_on':[]})
        profiles.append({'source':_pin(_source(code)),'source_contract_digest':_digest(source),
            'description':f"Normalized draft requirement: {definition['title']}. Not a physical table or actual vendor counter definition.",
            'grain_roles':[f['id'] for f in scope],'time_basis':'closed_interval',
            'fields':keys+[_field(role,'record','record','record',desc) for role,desc in field_groups.items()],
            'scope_bindings':[{'scope_field':f['id'],'role':f['id']} for f in scope]})
    # Collect every explicit mapping before grouping outputs; metric reuse is
    # permitted only if exact predicate description matches. Conflicting metric
    # descriptions get independent capability IDs, never an overwritten output.
    rows=[]; semantics=defaultdict(set); used=set()
    packs={}
    for name,auth in plan['packs'].items():
        pack=load_pack(ROOT/'knowledge/packs'/name);packs[name]=pack
        if pack.manifest['version']!=auth['version']:
            raise PackError('Authoring pack revision mismatch')
        by_name={uid.rsplit('.',1)[-1]:u for uid,u in pack.units.items()}
        if by_name.keys()!=auth['units'].keys():
            raise PackError('Authoring must cover exact pack unit inventory')
        for slug,groups in sorted(auth['units'].items()):
            unit=by_name[slug]
            evidence=unit['evidence']
            if (unit['status']!='draft' or unit['revision']!=auth['version']
                    or [e['id'] for e in evidence]!=['symptom']+[f'e{i}' for i in range(1,len(groups)+1)]):
                raise PackError('Authoring unit/evidence revision or ordered predicate IDs mismatch')
            for e,group in zip(evidence,[auth['symptom'],*groups]):
                condition=e['condition']
                if not e['required'] or (condition['unit'],condition['op'],condition['value'])!=('flag','eq',1):
                    raise PackError('Only required affirmative flag predicates supported')
                codes=tuple(sorted({'ctx',*group.split()}))
                if not set(codes)<=definitions.keys() or len(codes)<2:
                    raise PackError('Unknown or empty authored evidence source group')
                used.update(codes)
                family=(DIRECTIONS[name],codes)
                semantics[(family,condition['metric'])].add(e['description'])
                rows.append((name,unit,e,family))
    if used!=definitions.keys():
        raise PackError('Unused source definitions')
    composite={}; overlays={}
    for name,unit,e,family in rows:
        direction,codes=family
        cond=e['condition'];metric=cond['metric']; description=e['description']
        variant=('_'+_digest([metric,description])[:12]) if len(semantics[(family,metric)])>1 else ''
        group='.'.join((direction,'_'.join(codes)))+variant
        cid='synthetic.ran_assert.'+group
        recipe='synthetic.ran_comparison_recipe.'+direction
        sources=[_pin(_source(code)) for code in codes]
        # All sources are actual inputs. A missing source cannot be replaced with
        # a generic symptom or asserted flag; every output is independent.
        if cid not in composite:
            composite[cid]={**_pin(cid),'kind':'composite',
                'description':f'Independent draft {direction.upper()} assertions requiring the exact qualified source family {", ".join(codes)}. No data execution.',
                'scope':scope,'grain':GRAIN+'; independent predicate flags by unit and condition',
                'sources':sources,'outputs':{},'depends_on':[_pin(_primitive(code)) for code in codes]}
        flag={'id':metric,'unit':'flag','type':'flag',
              'semantics':f'1 only if this exact predicate is independently supported; 0 only if explicitly refuted; otherwise omitted. {description}'}
        old=composite[cid]['outputs'].setdefault(metric,flag)
        if old!=flag:
            raise PackError('Inconsistent output semantics in composite')
        pack=packs[name]
        if name not in overlays:
            overlays[name]={'schema_version':'0.1','binding_id':f'synthetic.ran.{direction}.comparison.binding',
                'version':VERSION,'mode':'synthetic','pack_id':pack.manifest['pack_id'],'pack_version':pack.manifest['version'],
                'capability_catalog':{'id':catalog['catalog_id'],'version':catalog['version']},'bindings':[]}
        overlays[name]['bindings'].append({'unit_id':unit['id'],'unit_revision':unit['revision'],'evidence_id':e['id'],
            'metric':metric,'unit':'flag','recipe_id':recipe,'recipe_version':VERSION,'capability_id':cid,'capability_version':VERSION,
            'source_refs':[s['id'] for s in sources],'scope_fields':[f['id'] for f in scope]})
    for cid,cap in sorted(composite.items()):
        catalog['capabilities'].append({**cap,'outputs':[f for _,f in sorted(cap['outputs'].items())]})
    profiles_doc={'schema_version':'0.1','mode':'synthetic','library_id':'synthetic.ran.comparison.source-profiles',
        'version':VERSION,'capability_catalog':{'id':catalog['catalog_id'],'version':catalog['version']},
        'scope':scope,'profiles':profiles}
    validate_data(catalog,'data-capabilities')
    validate_data(profiles_doc,'source-profile-library')
    result={EX/'capabilities'/'telecom-v0.9.yaml':catalog,EX/'source-profiles'/'ran-v0.23.yaml':profiles_doc}
    for name,overlay in overlays.items():
        validate_data(overlay,'evidence-bindings')
        result[EX/'evidence-bindings'/f'{name}-v023-catalog.yaml']=overlay
    return result


def main(argv=None):
    parser=argparse.ArgumentParser()
    parser.add_argument('--check',action='store_true',help='Compare generated outputs; never write files')
    args=parser.parse_args(argv)
    outputs=build()
    for path,data in outputs.items():
        generated=_dump(data)
        if args.check:
            if path.read_text(encoding='utf-8')!=generated:
                raise PackError(f'Stale generated artifact: {path.relative_to(ROOT)}')
        else:
            path.write_text(generated,encoding='utf-8')
    print('RAN evidence authoring artifacts reproducible:',len(outputs))
    return 0


if __name__=='__main__':
    raise SystemExit(main())

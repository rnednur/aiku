"""Command-line interface for AIKU's deliberately read-only MVP."""
import argparse
import json
import sys
from .core import PackError, load_pack, load_observation, search, assess, read_yaml
from pathlib import Path
from .energy_accounting import calculate_energy_accounting
from .calculation import calculation_files
from .catalog import load_catalog, resolve_parameter, traverse, ontology
from .evidence_bindings import evidence_plan
from .data_capabilities import load_capabilities
from .coverage import audit_coverage, load_corpus, pinned_bindings, logical_coverage
from .evaluation import score_files
from .investigation import plan_files
from .integration import integration_files
from .onboarding import onboarding_files
from .discovery import discovery_files


def main(argv=None):
    parser = argparse.ArgumentParser(prog='aiku')
    commands = parser.add_subparsers(dest='command', required=True)
    validate = commands.add_parser('validate', help='Validate a knowledge pack')
    validate.add_argument('pack')
    retrieve = commands.add_parser('search', help='Retrieve ranked candidate hypotheses')
    retrieve.add_argument('pack')
    retrieve.add_argument('--observation', required=True)
    retrieve.add_argument('--top-k', type=int, default=20)
    check = commands.add_parser('assess', help='Assess evidence and intervention prerequisites')
    check.add_argument('pack')
    check.add_argument('--observation', required=True)
    check.add_argument('--unit', required=True)
    plan = commands.add_parser('evidence-plan', help='Plan missing evidence from a synthetic recipe binding overlay (no execution)')
    plan.add_argument('pack')
    plan.add_argument('--observation', required=True)
    plan.add_argument('--unit', required=True)
    plan.add_argument('--bindings', required=True)
    plan.add_argument('--capabilities', help='Exact-pinned synthetic capability catalog (optional for legacy overlays)')
    capcheck = commands.add_parser('validate-capabilities', help='Validate reusable synthetic data capability metadata')
    capcheck.add_argument('--catalog', required=True)
    commands.add_parser('ontology', help='Show machine-readable knowledge taxonomy and edge vocabulary')
    catalog_check = commands.add_parser('validate-catalog', help='Validate canonical registry and relationships against a pack')
    catalog_check.add_argument('pack')
    catalog_check.add_argument('--catalog', required=True)
    resolve = commands.add_parser('resolve-parameter', help='Resolve canonical parameter identity for an equipment context')
    resolve.add_argument('pack')
    resolve.add_argument('--catalog', required=True)
    resolve.add_argument('--observation', required=True)
    resolve.add_argument('--parameter', required=True)
    graph = commands.add_parser('graph', help='Traverse compatible declared relationships')
    graph.add_argument('pack')
    graph.add_argument('--catalog', required=True)
    graph.add_argument('--observation', required=True)
    graph.add_argument('--start', required=True)
    graph.add_argument('--depth', type=int, default=2)
    graph.add_argument('--direction', choices=['in','out','both'], default='both')
    coverage = commands.add_parser('coverage-audit', help='Validate and summarize a qualitative draft use-case audit')
    coverage.add_argument('--register', required=True)
    coverage.add_argument('--packs-root', required=True)
    coverage.add_argument('--bindings-root', required=True)
    coverage.add_argument('--catalog-root', required=True)
    evaluation = commands.add_parser('evaluate-reviewed', help='Score paired independently reviewed benchmark labels (no LLM invocation)')
    evaluation.add_argument('--tasks', required=True)
    evaluation.add_argument('--rubric', required=True)
    evaluation.add_argument('--arm-a', required=True)
    evaluation.add_argument('--arm-b', required=True)
    evaluation.add_argument('--packs-root', required=True)
    energy = commands.add_parser('energy-accounting', help='Compute scoped synthetic energy ratios from qualified aggregates (no data access)')
    energy.add_argument('--input', required=True)
    calculation = commands.add_parser('calculate-evidence', help='Compute and replay pinned synthetic DL or UL evidence (offline only)')
    for flag in ('definition','snapshot','overlay','request','pack','bindings','capabilities'):
        calculation.add_argument('--'+flag, required=True)
    inv = commands.add_parser('investigation-plan', help='Propose a budgeted synthetic investigation review snapshot (no dispatch)')
    inv.add_argument('--input', required=True)
    inv.add_argument('--packs-root', required=True)
    inv.add_argument('--bindings-root', required=True)
    inv.add_argument('--catalog-root', required=True)
    for name, help_text in (
        ('validate-overlay', 'Validate exact-pinned synthetic vendor mappings'),
        ('compile-evidence', 'Compile a synthetic read-only evidence handoff'),
        ('replay-evidence', 'Validate and evaluate a synthetic evidence-result envelope'),
    ):
        integration = commands.add_parser(name, help=help_text)
        integration.add_argument('--overlay', required=True)
        integration.add_argument('--packs-root', required=True)
        integration.add_argument('--bindings-root', required=True)
        integration.add_argument('--catalog-root', required=True)
        if name != 'validate-overlay':
            integration.add_argument('--request', required=True)
        if name == 'replay-evidence':
            integration.add_argument('--results', required=True)
    for name, description in (
        ('vendor-intake', 'Extract a local document dictionary and anchor candidate claims'),
        ('review-vendor-intake', 'Review local source claims and propose draft vendor mappings'),
    ):
        intake_parser = commands.add_parser(name, help=description)
        intake_parser.add_argument('--manifest', required=True)
        intake_parser.add_argument('--documents-root', required=True)
        intake_parser.add_argument('--output', required=True)
        if name == 'review-vendor-intake':
            intake_parser.add_argument('--review', required=True)
            intake_parser.add_argument('--packs-root', required=True)
            intake_parser.add_argument('--bindings-root', required=True)
            intake_parser.add_argument('--catalog-root', required=True)
            intake_parser.add_argument('--synthetic-overlay-output', help='Optional synthetic-only v0.20 overlay export')
    for name, description in (
        ('discover-sources', 'Discover candidate local metadata-only data bindings'),
        ('review-source-discovery', 'Select candidate data bindings for an offline reviewed draft'),
    ):
        discover_parser = commands.add_parser(name, help=description)
        discover_parser.add_argument('--inventory', required=True)
        discover_parser.add_argument('--request', required=True)
        discover_parser.add_argument('--output', required=True)
        discover_parser.add_argument('--packs-root', required=True)
        discover_parser.add_argument('--bindings-root', required=True)
        discover_parser.add_argument('--catalog-root', required=True)
        discover_parser.add_argument('--vendor-draft', help='Optional exact-pinned v0.21 reviewed draft')
        if name == 'review-source-discovery':
            discover_parser.add_argument('--review', required=True)
    logical = commands.add_parser('evidence-coverage', help='Assess corpus-wide logical evidence binding coverage (no data access)')
    logical.add_argument('--packs-root',required=True)
    logical.add_argument('--bindings-root',required=True)
    logical.add_argument('--catalog-root',required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == 'evidence-coverage':
            packs,units=load_corpus(args.packs_root)
            routes=pinned_bindings(packs,args.bindings_root,args.catalog_root)
            print(json.dumps(logical_coverage(packs,units,routes),indent=2))
            return 0
        if args.command in ('discover-sources', 'review-source-discovery'):
            try:
                summary = discovery_files(args.inventory,args.request,args.output,args.packs_root,
                    args.bindings_root,args.catalog_root,args.vendor_draft,getattr(args,'review',None))
            except (PackError, ValueError, OSError, TypeError, KeyError):
                print('AIKU: local metadata discovery failed; check schemas, pins, exact scope, joins, review and output paths. Input values withheld.',file=sys.stderr)
                return 2
            print(json.dumps(summary,indent=2))
            return 0
        if args.command in ('vendor-intake', 'review-vendor-intake'):
            # Do not print errors that may include real document text, names or paths.
            try:
                summary = onboarding_files(args.manifest, args.documents_root, args.output,
                    getattr(args, 'review', None), getattr(args, 'packs_root', None),
                    getattr(args, 'bindings_root', None), getattr(args, 'catalog_root', None),
                    getattr(args, 'synthetic_overlay_output', None))
            except (PackError, ValueError, OSError, TypeError, KeyError):
                print('AIKU: local onboarding failed; check input schemas, file rights, pins, exact excerpts, review and output paths. Input values withheld.', file=sys.stderr)
                return 2
            print(json.dumps(summary, indent=2))
            return 0
        if args.command in ('validate-overlay', 'compile-evidence', 'replay-evidence'):
            print(json.dumps(integration_files(args.overlay, args.packs_root, args.bindings_root,
                args.catalog_root, getattr(args, 'request', None), getattr(args, 'results', None)),
                indent=2, allow_nan=False))
            return 0
        if args.command == 'investigation-plan':
            print(json.dumps(plan_files(args.input,args.packs_root,args.bindings_root,args.catalog_root), indent=2, allow_nan=False))
            return 0
        if args.command == 'calculate-evidence':
            print(json.dumps(calculation_files(args.definition,args.snapshot,args.overlay,args.request,
                args.pack,args.bindings,args.capabilities),indent=2,allow_nan=False))
            return 0
        if args.command == 'energy-accounting':
            print(json.dumps(calculate_energy_accounting(read_yaml(Path(args.input))), indent=2, allow_nan=False))
            return 0
        if args.command == 'coverage-audit':
            print(json.dumps(audit_coverage(args.register,args.packs_root,args.bindings_root,args.catalog_root),indent=2,allow_nan=False))
            return 0
        if args.command == 'evaluate-reviewed':
            _,units=load_corpus(args.packs_root)
            print(json.dumps(score_files(args.tasks,args.rubric,args.arm_a,args.arm_b,units),indent=2,allow_nan=False))
            return 0
        if args.command == 'ontology':
            print(json.dumps(ontology(), indent=2))
            return 0
        if args.command == 'validate-capabilities':
            caps = load_capabilities(args.catalog)
            print(json.dumps({'valid':True,'catalog_id':caps['catalog_id'],'version':caps['version'],
                'sources':len(caps['sources']),'capabilities':len(caps['capabilities']),
                'primitive':sum(c['kind']=='primitive' for c in caps['capabilities']),
                'composite':sum(c['kind']=='composite' for c in caps['capabilities']),
                'collection_authorized':False},indent=2))
            return 0
        pack = load_pack(args.pack)
        if args.command in ('validate-catalog','resolve-parameter','graph'):
            catalog = load_catalog(args.catalog, pack)
            if args.command == 'validate-catalog':
                output = {'valid':True,'catalog_id':catalog.data['catalog_id'],'version':catalog.data['version'],
                          'parameters':len(catalog.data['parameters']),'metrics':len(catalog.data['metrics']),
                          'nodes':len(catalog.nodes),'relationships':len(catalog.edges)}
            else:
                context = load_observation(args.observation)['context']
                output = (resolve_parameter(catalog,args.parameter,context) if args.command=='resolve-parameter'
                          else traverse(catalog,args.start,context,args.depth,args.direction))
        elif args.command == 'validate':
            output = {'valid': True, 'pack_id': pack.manifest['pack_id'], 'version': pack.manifest['version'], 'units': len(pack.units)}
        elif args.command == 'evidence-plan':
            output = evidence_plan(pack, load_observation(args.observation), args.unit, binding_path=args.bindings, capability_path=args.capabilities)
        else:
            obs = load_observation(args.observation)
            output = search(pack, obs, args.top_k) if args.command == 'search' else assess(pack, obs, args.unit)
        print(json.dumps(output, indent=2, allow_nan=False))
        return 0
    except (PackError, ValueError) as e:
        print(f'AIKU: {e}', file=sys.stderr)
        return 2

if __name__ == '__main__':
    raise SystemExit(main())

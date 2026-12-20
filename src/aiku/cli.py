"""Command-line interface for AIKU's deliberately read-only MVP."""
import argparse
import json
import sys
from .core import PackError, load_pack, load_observation, search, assess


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
    args = parser.parse_args(argv)
    try:
        pack = load_pack(args.pack)
        if args.command == 'validate':
            output = {'valid': True, 'pack_id': pack.manifest['pack_id'], 'version': pack.manifest['version'], 'units': len(pack.units)}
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

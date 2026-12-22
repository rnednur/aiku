"""Compile v0.24 RAN predicate routes on the exact v0.23 source/capability base."""
from __future__ import annotations
import argparse
from pathlib import Path
import runpy

from aiku.core import PackError, read_yaml

ROOT=Path(__file__).resolve().parents[1]
AUTH=ROOT/'examples/ran-binding-authoring'
DOMAINS={
    'nr-mobility':'mobility',
    'nr-capacity':'capacity',
    'nr-reliability':'reliability',
    'nr-harq-reliability':'harq',
}
compiler=runpy.run_path(str(ROOT/'scripts/build_ran_evidence_v023.py'))


def build():
    return compiler['compile_expansion'](
        read_yaml(AUTH/'plan-v024.yaml'),
        read_yaml(AUTH/'sources-v024.yaml'),
        DOMAINS,
        prior_profiles=read_yaml(ROOT/'examples/source-profiles/ran-v0.23.yaml'),
        release='024',
    )


def main(argv=None):
    parser=argparse.ArgumentParser()
    parser.add_argument('--check',action='store_true',help='Compare generated outputs; never write files')
    args=parser.parse_args(argv)
    outputs=build()
    for path,data in outputs.items():
        generated=compiler['_dump'](data)
        if args.check:
            if path.read_text(encoding='utf-8')!=generated:
                raise PackError(f'Stale generated artifact: {path.relative_to(ROOT)}')
        else:
            path.write_text(generated,encoding='utf-8')
    print('RAN evidence authoring artifacts reproducible:',len(outputs))
    return 0


if __name__=='__main__':
    raise SystemExit(main())

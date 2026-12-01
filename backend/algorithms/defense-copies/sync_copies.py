"""Copy the defense files byte-for-byte from a Git ref (default: main), or check that they still match.

Owner decision, 1 December 2026: these are read-only copies for the thesis defense; the originals are what runs.
Nothing imports these copies; the hyphenated folder names keep normal import statements from reaching them.

    python -B backend/algorithms/defense-copies/sync_copies.py           # refresh from main
    python -B backend/algorithms/defense-copies/sync_copies.py --check   # exit 1 if any copy differs from main
"""
import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]

# Presentation order: folder -> original files.
GROUPS = {
    '01-routing-prompt-engineering': [
        'backend/bintanong_routing/prompt.py',
        'backend/bintanong_routing/router.py',
        'backend/bintanong_routing/combined.py',
        'backend/bintanong_routing/topic_selection.py',
        'backend/bintanong_routing/validation.py',
        'backend/bintanong_routing/contracts.py',
    ],
    '02-retrieval-rag': [
        'backend/algorithms/similarity.py',
        'backend/algorithms/nearest_neighbors.py',
        'backend/bintanong_retrieval/query.py',
        'backend/bintanong_retrieval/engine.py',
        'backend/bintanong_retrieval/evidence_policy.py',
        'backend/bintanong_retrieval/context.py',
        'supabase/migrations/20261024114711_phase11_supplementary_source_reviews.sql',
    ],
    '03-chunk-neighbors': [
        'backend/bintanong_tools/document_ingest/reviewed_policy_chunks.py',
    ],
    '04-symbolic-prolog': [
        'backend/bintanong_symbolic/authoring.py',
        'backend/bintanong_symbolic/compiler.py',
        'backend/bintanong_symbolic/bundle.py',
        'backend/bintanong_symbolic/runtime.py',
        'backend/bintanong_symbolic/_janus_worker.py',
        'backend/bintanong_symbolic/course_facts.py',
        'backend/algorithms/curriculum_runtime.pl',
    ],
    '05-orchestration': [
        'backend/bintanong_orchestration/orchestrator.py',
        'backend/bintanong_orchestration/integration.py',
    ],
    '06-generation-prompt-validation': [
        'backend/bintanong_generation/prompt.py',
        'backend/bintanong_generation/understanding.py',
        'backend/bintanong_generation/evidence.py',
        'backend/bintanong_generation/generator.py',
        'backend/bintanong_generation/part_answers.py',
        'backend/bintanong_generation/fee_precedence.py',
        'backend/bintanong_generation/validation.py',
    ],
}


def original(ref, path):
    return subprocess.run(['git', 'show', f'{ref}:{path}'], cwd=ROOT, capture_output=True, check=True).stdout


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument('--ref', default='main')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args(argv)
    commit = subprocess.run(['git', 'rev-parse', args.ref], cwd=ROOT, capture_output=True, check=True,
                            text=True).stdout.strip()
    entries, stale = [], []
    for group, paths in GROUPS.items():
        for path in paths:
            data = original(args.ref, path)
            copy = HERE / group / Path(path).name
            if args.check:
                if not copy.exists() or copy.read_bytes() != data:
                    stale.append(str(copy.relative_to(ROOT)))
                continue
            copy.parent.mkdir(exist_ok=True)
            copy.write_bytes(data)
            entries.append(dict(copy=f'{group}/{copy.name}', original=path,
                                sha256=hashlib.sha256(data).hexdigest()))
    if args.check:
        for path in stale:
            print('differs from', args.ref, ':', path)
        print('all copies match' if not stale else f'{len(stale)} stale', args.ref, commit[:8])
        return 1 if stale else 0
    manifest = dict(source_ref=args.ref, source_commit=commit, files=entries)
    (HERE / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
    print(f'copied {len(entries)} files from {args.ref} {commit[:8]}')
    return 0


if __name__ == '__main__':
    sys.exit(main())

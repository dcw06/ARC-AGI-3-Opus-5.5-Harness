"""Build Memory.2 from the standalone harness and the seven frozen policy modules."""
import hashlib
import json
from pathlib import Path
import shutil
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from research.level_brief_v1.evidence_v3.prepare import POLICY, unpack


def build():
    cache = ROOT / '.cache' / 'alternatives'
    cache.mkdir(parents=True, exist_ok=True)
    dest = Path(tempfile.mkdtemp(dir=cache, prefix='v3-memory-2-'))
    unpack(dest)
    pinned = json.loads((HERE / 'source_hashes.json').read_text())
    for src in (HERE / 'policy').glob('*.py'):
        if str(POLICY / src.name) not in pinned:
            raise ValueError(f'Unexpected policy file {src.name}')
        shutil.copyfile(src, dest / POLICY / src.name)
    for name, digest in pinned.items():
        if hashlib.sha256((dest / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f'{name} differs from the Memory.2 run')
    info = dict(arm='v3-memory-2', code_sha256=pinned)
    (dest / 'build.json').write_text(json.dumps(info, indent=2) + '\n')
    return dest


if __name__ == '__main__':
    print(build())

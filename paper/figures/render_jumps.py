"""Render exact 64 by 64 observation matrices, using the archived replay color table."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from struct import pack
from zlib import compress, crc32

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data/december/sc25_frames.json'


def png_chunk(kind, payload):
    return pack('>I', len(payload)) + kind + payload + pack('>I', crc32(kind+payload))


def encode(grid, colors):
    assert len(grid) == 4096 and len(colors) == 16
    palette = b''.join(bytes.fromhex(c) for c in colors)
    pixels = b''.join(b'\0'+bytes(int(c,16) for c in grid[n:n+64]) for n in range(0,4096,64))
    return (b'\x89PNG\r\n\x1a\n' + png_chunk(b'IHDR',pack('>IIBBBBB',64,64,8,3,0,0,0)) +
            png_chunk(b'PLTE',palette) + png_chunk(b'IDAT',compress(pixels,level=0)) + png_chunk(b'IEND',b''))


def extract(replay):
    raw = replay.read_text(encoding='utf8')
    colors = raw.split("const colors=['",1)[1].split("'].map",1)[0].split("','")
    source = raw.rsplit('const items=',1)[1].split(';\nfunction warn(',1)[0]
    recording = json.loads(source.split(', recordings=',1)[1])['updated']
    level = recording['levels'][4]
    assert level['level'] == 5
    turns = level['steps']
    samples = {}
    for i,t in enumerate(turns):
        if t['n'] in [153,177]:
            clicks = [[x['x'],x['y']] for x in turns[i-3:i+1] if x['action']==6]
            assert clicks == [[30,60],[25,50],[30,50],[30,55]]
            samples[str(t['n'])] = dict(clicks=clicks,
                before=recording['frames'][turns[i-1]['frames'][-1]], after=recording['frames'][t['frames'][-1]])
    assert len(samples) == 2
    return dict(source='reports/level_brief_v1/sc25_v5_20261218/replay.html',
                replay_sha256=sha256(replay.read_bytes()).hexdigest(), colors=colors, samples=samples)


def check(write=False, replay=None):
    if replay:
        source = extract(replay)
        if write:
            DATA.write_text(json.dumps(source,indent=2)+'\n',encoding='utf8')
        assert source == json.loads(DATA.read_bytes())
    source = json.loads(DATA.read_bytes())
    for action, record in source['samples'].items():
        for frame in ('before','after'):
            path = ROOT / 'figures/runs' / f'sc25-{action}-{frame}.png'
            png = encode(record[frame],source['colors'])
            if write:
                path.write_bytes(png)
            assert path.read_bytes()==png


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    parser.add_argument('--replay',type=Path,help='verify or extract source observations from the published SC25 comparison')
    a=parser.parse_args()
    check(a.write,a.replay)

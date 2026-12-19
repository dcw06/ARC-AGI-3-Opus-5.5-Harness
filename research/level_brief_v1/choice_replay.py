"""Read-only playback of the game-over choice runs.

    .venv/bin/python -m research.level_brief_v1.choice_replay --port 8910

Only the viewer and the public playback fields are served, never the event files.
"""
import argparse
import gzip
from functools import lru_cache
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from itertools import chain
import json
from pathlib import Path
import re
from threading import Lock
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parents[2]
LOGS = ROOT / '.cache/claude_arc_runs'
REPORT = ROOT / 'reports/level_brief_v1/game_over_choice'
WHOLE = REPORT / '20261213T011531Z'
LEVELS = REPORT / 'levels/20261213T072831Z'
PAGE = Path(__file__).with_suffix('.html')
PALETTE = bytes.maketrans(bytes(range(16)), b'0123456789abcdef')


def read(path):
    return json.loads(path.read_bytes())


@lru_cache(maxsize=2)
def scorecard(path):
    """Each card contains its exact local source and acknowledged action count."""
    rows = []
    for record in read(path)['expected']:
        part = Path(record['source']).name
        if not re.fullmatch(r'whole-[a-z0-9]+-\d{8}T\d{6}Z(?:-c\d+)?', part):
            continue
        log = LOGS / part / 'events.jsonl'
        if not log.is_file():
            continue
        with log.open('rb') as stream:
            cap = json.loads(next(stream))['config']['max_actions_per_game']
        spec = dict(levels=record['levels'], cap=cap)
        row = dict(parts=[part], actions=record['actions'], choices=[], status='done')
        rows.append((record['game'][:4], spec, row))
    return sorted(rows)


def trials():
    """Expose each trial once, from the last continuation with its replayed prefix."""
    seen = set()
    for path in sorted((REPORT / 'levels').glob('*/results.json'), reverse=True):
        planned = read(path.with_name('plan.json'))
        for name, row in read(path)['trials'].items():
            if not row['parts'] or not row['actions']:
                continue
            spec = planned['trials'][name]
            if 'first' in spec:
                spec['last'] = spec.pop('level')
            key = name if name not in seen else name + '-' + path.parent.name
            seen.add(name)
            group = 'recent' if planned.get('policy') == 'StallReviewPolicy' else 'level'
            yield key, group, spec, row
    for path in sorted((REPORT / 'sequences').glob('*/results.json')):
        spec, row = read(path.with_name('plan.json')), read(path)
        if row['parts']:
            yield spec['key'] + '-' + spec['stamp'], 'sequence', spec, row
    for path in sorted(REPORT.glob('*/results.json'), reverse=True):
        planned = read(path.with_name('plan.json'))
        for game, row in read(path)['games'].items():
            if not row['parts'] or not row['actions']:
                continue
            spec = planned['games'][game]
            if 'cap' in row:
                spec['cap'] = row['cap']
            code = game[:4]
            if path.parent == WHOLE:
                group = 'stopped' if row['status'].startswith('stopped') else 'whole'
                key = code + ('-early' if group == 'stopped' else '')
            else:
                group = 'stall' if planned.get('policy') == 'StallReviewPolicy' else 'reflection'
                key = code + '-' + path.parent.name
            yield key, group, spec, row
    for suffix, group in [('', 'card1'), ('_second_run', 'card2')]:
        manifest = REPORT.parent / 'data' / ('scorecard_replay_manifest' + suffix + '.json')
        if manifest.is_file():
            for code, spec, row in scorecard(manifest):
                yield code + '-' + group, group, spec, row


def board(frame):
    """The local ARC palette gives one hexadecimal digit per cell."""
    return bytes(chain.from_iterable(frame)).translate(PALETTE).decode('ascii')


def extract(path, start, target=None, *, limit=None, with_notes=False):
    levels, frames, ids, at, count = [], [], {}, {}, 0

    def save(frame):
        pixels = board(frame)
        if pixels not in ids:
            ids[pixels] = len(frames)
            frames.append(pixels)
        return ids[pixels]

    note = None
    with path.open('rb') as stream:
        for line in stream:
            if not line.endswith(b'\n'):
                break
            if with_notes and count >= start and b'"kind":"model_returned"' in line:
                try:
                    note = json.loads(json.loads(line)['content']).get('thing_check')
                except (ValueError, AttributeError, TypeError):
                    note = None
                continue
            if b'"kind":"game_over_choice"' in line:
                e = json.loads(line)
                if e['after'] in at:
                    at[e['after']]['choice'] = {k: e[k] for k in ('can_change', 'choice', 'reason')}
                continue
            if b'"kind":"transition"' not in line:
                continue
            if limit is not None and count >= start + limit:
                break
            count += 1
            if count <= start:
                continue
            e = json.loads(line)
            before, after, action = e['before'], e['after'], e['action']
            level = before['levels_completed'] + 1
            if target is not None and target != level:
                raise ValueError('Unexpected trial level')
            if not levels or level != levels[-1]['level']:
                levels.append(dict(level=level, initial=save(before['frames'][-1]), steps=[], solved=False))
            current = levels[-1]
            current['solved'] = after['levels_completed'] >= level
            info = action['action_data']
            step = dict(action=action['action_id'], x=info.get('x'), y=info.get('y'),
                        frames=[save(frame) for frame in after['frames']],
                        n=count - start, changed=e['observed']['final_frame_changed'],
                        loss=after['state'] == 'GAME_OVER', solved=current['solved'])
            if action['action_id'] and isinstance(note, str):
                step['note'] = note
            note = None
            current['steps'].append(step)
            at[e['transition_id']] = step
    return levels, frames


def pack(data):
    return gzip.compress(json.dumps(data, separators=(',', ':')).encode(), compresslevel=3)


class Library:
    def __init__(self):
        self.cache = {}
        self.lock = Lock()

    def get(self, key, *, live=False):
        with self.lock:
            catalog = []
            for name, group, spec, row in trials():
                if live and (group != 'recent' or re.search(r'-\d{8}T\d{6}Z$', name)):
                    continue
                if key and name != key:
                    continue
                part = row['parts'][-1]
                if not re.fullmatch(r'(?:choice|whole)-[a-z0-9]+-(?:L\d+(?:-\d+)?-)?\d{8}T\d{6}Z(?:-c\d+)?', part):
                    raise ValueError('Unknown run')
                path = LOGS / part / 'events.jsonl'
                version = (part, row['actions'], len(row['choices']), spec['cap'], row['status'])
                cached = self.cache.get(name)
                # The newest trial inherits the short display name. Only continuations
                # of that same trial can use the previous part while replaying a prefix.
                if cached and re.sub(r'-c\d+$', '', cached[0][0]) != re.sub(r'-c\d+$', '', part):
                    del self.cache[name]
                    cached = None
                if not cached or cached[0] != version:
                    start = spec.get('start', 0)
                    levels, frames = extract(path, start, spec.get('level'),
                                             limit=row['actions'] if group in ('card1', 'card2') else None,
                                             with_notes=group == 'recent')
                    reviews = {int(r['after'][1:]) - start + 1: r for r in row.get('reflections', [])}
                    cues = {r['action']: r['reason'] for r in row.get('stall_prompts', [])}
                    for level in levels:
                        for step in level['steps']:
                            if step['n'] in reviews:
                                review = reviews[step['n']]
                                step['review'] = {k: review[k] for k in ('progress', 'choice', 'reason', 'actions_on_level')}
                            if step['n'] in cues:
                                step['cue'] = cues[step['n']]
                    # While a new part replays old moves, keep the last complete snapshot available.
                    if levels and (not cached or levels[-1]['steps'][-1]['n'] >= cached[1]['actions']):
                        actions = levels[-1]['steps'][-1]['n']
                        status = row['status']
                        if spec.get('levels') is not None and 'first' not in spec:
                            if sum(l['solved'] for l in levels) == spec['levels']:
                                status = 'won'
                            elif actions >= spec['cap']:
                                status = 'cap reached'
                            elif status == 'done' or status.startswith('stopped'):
                                status = 'stopped'
                        elif levels[-1]['solved'] and levels[-1]['level'] == spec.get('last', spec.get('level')):
                            status = 'solved'
                        elif actions >= spec['cap']:
                            status = 'cap reached'
                        thumbnail = frames[levels[0]['initial']]
                        info = dict(id=name, game=name.split('-')[0], group=group, status=status,
                                    actions=actions, cap=spec['cap'], level=spec.get('level'),
                                    first=spec.get('first'), last=spec.get('last'), current=levels[-1]['level'],
                                    total=spec.get('levels'), solved=sum(l['solved'] for l in levels),
                                    thumbnail=thumbnail, revision=f'{part}-{actions}-{len(row["choices"])}-{status}')
                        latest = None
                        if group == 'recent':
                            last = levels[-1]['steps'][-1]
                            latest = dict(id=name, game=info['game'], level=info['current'], first=info['first'],
                                          last=info['last'], status=status, cap=spec['cap'], actions=actions,
                                          level_actions=len(levels[-1]['steps']), board=frames[last['frames'][-1]],
                                          action=last['action'], x=last['x'], y=last['y'], note=last.get('note'),
                                          losses=sum(s['loss'] for l in levels for s in l['steps']),
                                          reminders=len(row.get('reminders', ())), stalls=len(cues))
                        self.cache[name] = version, info, pack(dict(levels=levels, frames=frames)), latest
                if name in self.cache:
                    if key:
                        return self.cache[name][2]
                    catalog.append(self.cache[name][3 if live else 1])
            return None if key else pack(catalog)


class Viewer(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.headers.get('Host', '').split(':')[0].lower() not in ('127.0.0.1', 'localhost'):
            self.send_error(403)
            return
        path = urlsplit(self.path).path
        if path == '/':
            data, mime = PAGE.read_bytes(), 'text/html'
        elif path == '/api/live':
            data, mime = self.server.library.get(None, live=True), 'application/json'
        elif path == '/api/runs' or re.fullmatch(r'/api/run/[a-z0-9A-Z-]+', path):
            key = None if path == '/api/runs' else path.rsplit('/', 1)[1]
            data, mime = self.server.library.get(key), 'application/json'
        else:
            data = None
        if data is None:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header('Content-Type', mime + '; charset=utf-8')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Content-Security-Policy', "default-src 'self'; script-src 'unsafe-inline'; "
                         "style-src 'unsafe-inline'; img-src 'self' data:; frame-ancestors 'none'; base-uri 'none'")
        if mime == 'application/json':
            if 'gzip' in self.headers.get('Accept-Encoding', ''):
                self.send_header('Content-Encoding', 'gzip')
            else:
                data = gzip.decompress(data)
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        if self.command != 'HEAD':
            try:
                self.wfile.write(data)
            except (BrokenPipeError, ConnectionResetError):
                pass

    do_HEAD = do_GET

    def log_request(self, code='-', size='-'):
        if isinstance(code, int) and code >= 400:
            super().log_request(code, size)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=8910)
    args = parser.parse_args()
    with ThreadingHTTPServer(('127.0.0.1', args.port), Viewer) as server:
        server.library = Library()
        server.library.get(None)
        print(f'Ready at http://127.0.0.1:{server.server_port}/', flush=True)
        server.serve_forever()

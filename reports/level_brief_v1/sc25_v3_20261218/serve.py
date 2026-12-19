"""Read-only localhost viewer for the two published comparison replays."""
import argparse
import json
from pathlib import Path
import sys
from threading import Lock

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from research.level_brief_v1 import choice_replay as viewer

SOURCES = {'sc25': HERE / 'replay.html', 'cd82': HERE.parent / 'cd82_v3_20261218/replay.html'}


class Page:
    def read_bytes(self):
        html = template.read_text()
        html = html.replace('Recorded runs', 'SC25 &amp; CD82').replace('Latest trials', 'Runs')
        html = html.replace('All live', 'Overview').replace('Live trials', 'Run overview')
        html = html.replace(' trials · ', ' runs · ').replace('repeat(5,minmax(0,1fr))','repeat(4,minmax(0,1fr))')
        html = html.replace('Shared actions', 'Game actions').replace("run.first?'Shared'", "run.first?'Game'")
        html = html.replace('Reviews','Evidence').replace('Stall prompt','Evidence').replace('┃</span> Stall','┃</span> Evidence')
        html = html.replace('No progress reviews on this level.', 'No evidence cues on this level.')
        i = html.index("make('span','','You '+s.cue")
        j = html.index('      if(s.review)',i)
        html = html[:i]+"make('span','',s.cue));\n"+html[j:]
        i = html.index("+' · '+r.reminders")
        j = html.index('  const action=make(',i)
        html = html[:i]+"+' · '+r.level_actions+' actions on L'+r.level);\n"+html[j:]
        html = html.replace("const [id,l,i]=location.hash.slice(1).split('/');", """const [id,l,i]=location.hash.slice(1).split('/');
  if(!id && catalog[0]?.status==='playing')return openRun(catalog[0].id,null,Infinity,true);""")
        html = html.replace("setInterval(refresh,7000)", "setInterval(refresh,3000)")
        return html.encode()


class Library:
    def __init__(self):
        self.files = {}
        self.lock = Lock()

    def get(self, key, *, live=False):
        with self.lock:
            catalog = []
            for game, file in SOURCES.items():
                stamp = file.stat().st_mtime_ns
                if game not in self.files or self.files[game][0] != stamp:
                    text = file.read_text().rsplit('\nconst items=',1)[1].split(';\nfunction warn(',1)[0]
                    items, recordings = map(json.loads,text.split(', recordings=',1))
                    rows = {}
                    for item in items:
                        replay = recordings[item['id']]
                        name = game + ('-v3' if item['id']=='updated' else '-v2')
                        item['id'] = name
                        if item['status']=='in progress':
                            item['status']='playing'
                        item['revision'] = f"{name}-{item['actions']}-{item['status']}"
                        level = replay['levels'][-1]
                        last = level['steps'][-1]
                        recent = dict(item,level_actions=len(level['steps']),
                            losses=sum(s['loss'] for l in replay['levels'] for s in l['steps']),
                            action=last['action'], x=last['x'], y=last['y'], note=last.get('note'),
                            board=replay['frames'][last['frames'][-1]])
                        rows[name] = (item, recent, viewer.pack(replay))
                    self.files[game] = stamp, rows
                rows = self.files[game][1]
                if key in rows:
                    return rows[key][2]
                catalog.extend(row[int(live)] for row in rows.values())
            return None if key else viewer.pack(catalog)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port',type=int,default=8948)
    args = parser.parse_args()
    template = viewer.PAGE
    viewer.PAGE = Page()
    viewer.PAGE.read_bytes()
    with viewer.ThreadingHTTPServer(('127.0.0.1',args.port),viewer.Viewer) as server:
        server.library = Library()
        server.library.get(None)
        print(f'Ready at http://localhost:{server.server_port}/',flush=True)
        server.serve_forever()

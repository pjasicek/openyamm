"""Serve this checkout on a temporary loopback port for the house viewer tests."""
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
import json
from pathlib import Path
import os, subprocess, sys
from threading import Thread

P = Path(__file__).resolve().parents[1]
repo = P.parents[2]
review = P / 'review'

os.environ['PYTHONDONTWRITEBYTECODE'] = '1'
# Chrome's Unix socket needs a short path. Keep its temporary files inside this project.
scratch = os.open(P/'work', os.O_DIRECTORY)
os.environ['TMPDIR'] = f'/proc/{os.getpid()}/fd/{scratch}'

class Local(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

with ThreadingHTTPServer(('127.0.0.1', 0), partial(Local, directory=str(repo))) as server:
    Thread(target=server.serve_forever, daemon=True).start()
    def capture(*args):
        return subprocess.check_output(['timeout','--kill-after=10s','600s',sys.executable,
                                        repo/'tools/run_creature_review.py','--project',P,
                                        '--port',str(server.server_port),*args], text=True)
    try:
        check = json.loads(capture('check'))
        assert check['switched'] == 112 and not check['failed'] and not check['consoleErrors']
        (review/'viewer_check.json').write_text(json.dumps(check,indent=2)+'\n')
        print('Viewer passed',check['switched'],'switches',flush=True)
        for level in range(4):
            for tier in 'abc':
                shots = [f'{tier}{level}:Standing:0:front:body']
                if level == 0 and tier == 'a':
                    shots += ['hand:Standing:0:right:arms','portrait:Standing:0:quarter:head',
                              'walk:Walking:0.25:quarter:body','jog:Jog:0.267:right:body',
                              'dead:Dead:0:rear:body','fall:Death:1.1667:quarter:body',
                              'idle:Fidget:1:rear:body','wince:Hit:0.25:quarter:body']
                if tier == 'a' and level:
                    shots.append(f'walk{level}:Walking:0.25:quarter:body')
                capture('--tier',f'pman_{tier}_lod{level}','shots',*shots)
        print('Captured review views',flush=True)
    finally:
        server.shutdown()
        os.close(scratch)

"""Serve this checkout on a temporary loopback port for the house viewer tests."""
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
import json
from pathlib import Path
import subprocess, sys
from threading import Thread

P = Path(__file__).resolve().parents[1]
repo = P.parents[2]
review = P / 'review'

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
        light = '--light' in sys.argv
        assert check['switched'] == (96 if light else 24) and not check['failed'] and not check['consoleErrors']
        (review/'viewer_check.json').write_text(json.dumps(check,indent=2)+'\n')
        print('Viewer passed',check['switched'],'switches',flush=True)
        if light:
            raise SystemExit(0)
        capture('shots','standing:Standing:0:quarter:body','clasp:Standing:0:front:arms',
                'portrait:Standing:0:front:head','shoes:Walking:0.3:quarter:feet',
                'run_plant:Running:0:left:body','run_push:Running:0.267:left:body',
                'shoo:Attack:0.5:rear:body','fidget:Fidget:1:rear:body','corpse:Dead:0:quarter:body')
        capture('--tier','pfem_b_astra','shots','brown:Fidget:1.5:front:body')
        capture('--tier','pfem_c_astra','shots','teal:Attack:0.5:quarter:body')
        print('Captured review views',flush=True)
        capture('playback')
        playback = json.loads((review/'playback/playback.json').read_text())
        assert len(playback) == 16 and all(len(row['frames'])==6 for row in playback)
        print('Captured',len(playback),'playbacks',flush=True)
    finally:
        server.shutdown()

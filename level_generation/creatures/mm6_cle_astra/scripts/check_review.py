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

class Local(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

# Chromium's singleton socket needs a short absolute name.
os.chdir(P/'work')
os.environ['TMPDIR']=f'/proc/{os.getpid()}/cwd'
os.environ['SHOT']=str(review/('s5' if 's5' in sys.argv else 's4')/'viewer.png')
with ThreadingHTTPServer(('127.0.0.1', 0), partial(Local, directory=str(repo))) as server:
    Thread(target=server.serve_forever, daemon=True).start()
    def capture(*args):
        return subprocess.check_output(['timeout','--kill-after=10s','600s',sys.executable,
                                        repo/'tools/run_creature_review.py','--project',P,
                                        '--port',str(server.server_port),*args], text=True)
    try:
        check = json.loads(capture('check'))
        assert check['switched'] == 144 and not check['failed'] and not check['consoleErrors']
        (review/'viewer_check.json').write_text(json.dumps(check,indent=2)+'\n')
        print('Viewer passed',check['switched'],'switches',flush=True)
    finally:
        server.shutdown()

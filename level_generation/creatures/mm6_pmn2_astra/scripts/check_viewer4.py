"""Serve this checkout on a temporary loopback port for the house viewer tests."""
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
import json
from pathlib import Path
import os, subprocess, sys, tempfile
from threading import Thread

P = Path(__file__).resolve().parents[1]
repo = P.parents[2]
review = P / 'review'
stage = 's6b' if '--s6b' in sys.argv else 's4'

os.environ['PYTHONDONTWRITEBYTECODE'] = '1'

class Local(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

with ThreadingHTTPServer(('127.0.0.1', 0), partial(Local, directory=str(repo))) as server:
    Thread(target=server.serve_forever, daemon=True).start()
    def capture(*args):
        return subprocess.check_output(['timeout','--kill-after=10s','600s',sys.executable,
                                        repo/'tools/run_creature_review.py','--project',P,
                                        '--port',str(server.server_port),*args], text=True)
    with tempfile.TemporaryDirectory(dir=P/'work'/stage) as profiles:
        fd=os.open(profiles,os.O_DIRECTORY)
        try:
            # Chrome's Unix socket path limit includes the generated profile subdirectory.
            os.environ['TMPDIR']=f'/proc/{os.getpid()}/fd/{fd}'
            os.environ['SHOT']=str(review/stage/'viewer.png')
            check = json.loads(capture('check'))
            assert check['switched'] == 200 and not check['failed'] and not check['consoleErrors']
            (review/stage/'viewer_check.json').write_text(json.dumps(check,indent=2)+'\n')
            print('Viewer passed',check['switched'],'switches',flush=True)
        except subprocess.CalledProcessError as e:
            print(e.stdout,flush=True)
            raise
        finally:
            server.shutdown()
            os.close(fd)

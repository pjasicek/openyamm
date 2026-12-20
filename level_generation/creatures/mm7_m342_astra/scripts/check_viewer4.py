"""Serve this checkout on a temporary loopback port for the house viewer tests."""
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
import json, sys
from pathlib import Path
import os, signal, subprocess, tempfile
from threading import Thread

P = Path(__file__).resolve().parents[1]
repo = P.parents[2]
review = P / 'review'
sys.path.insert(0,str(repo/'tools'))
from run_creature_review import command
stage = sys.argv[1] if sys.argv[1:] in (['s5'],['s6']) else 's4'
(P/'work'/stage).mkdir(exist_ok=True)
(review/stage).mkdir(exist_ok=True)

os.environ['PYTHONDONTWRITEBYTECODE'] = '1'

class Local(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

with ThreadingHTTPServer(('127.0.0.1', 0), partial(Local, directory=str(repo))) as server:
    Thread(target=server.serve_forever, daemon=True).start()
    def capture():
        # Forward cancellation to the shared checker so it can close Chrome before profile removal.
        cmd=command(P,'check',server.server_port,[])+['120']
        with subprocess.Popen(cmd,stdout=subprocess.PIPE,text=True) as child:
            def cancel(signum,frame):
                child.terminate()
            for sig in (signal.SIGINT, signal.SIGHUP, signal.SIGTERM):
                signal.signal(sig,cancel)
            try:
                output,_=child.communicate(timeout=600)
                if child.returncode:
                    raise subprocess.CalledProcessError(child.returncode,cmd,output)
                return output
            finally:
                if child.poll() is None:
                    child.terminate()
                    child.wait()
    with tempfile.TemporaryDirectory(dir=P/'work'/stage) as profiles:
        fd=os.open(profiles,os.O_DIRECTORY)
        try:
            # Chrome's Unix socket path limit includes the generated profile subdirectory.
            os.environ['TMPDIR']=f'/proc/{os.getpid()}/fd/{fd}'
            os.environ['SHOT']=str(review/stage/'viewer.png')
            check = json.loads(capture())
            assert check['switched'] == (392 if stage=='s6' else 320) and not check['failed'] and not check['consoleErrors']
            (review/stage/'viewer_check.json').write_text(json.dumps(check,indent=2)+'\n')
            print('Viewer passed',check['switched'],'switches',flush=True)
        except subprocess.CalledProcessError as e:
            print(e.stdout,flush=True)
            raise
        finally:
            server.shutdown()
            os.close(fd)

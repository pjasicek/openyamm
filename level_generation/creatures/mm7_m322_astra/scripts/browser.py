"""Use a process-local HTTP server on loopback. The house checker owns Chrome and its shutdown."""
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
import json,os,signal,subprocess,sys
from pathlib import Path
from threading import Thread
P=Path(__file__).resolve().parents[1]
repo=P.parents[2]
review=P/('review/s5' if '--s5' in sys.argv else 'review/s4')
class Local(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass

def stop(sig,frame):
    raise SystemExit(128+sig)

for sig in (signal.SIGTERM,signal.SIGINT,signal.SIGHUP):
    signal.signal(sig,stop)

os.environ['SHOT']=str(review/'viewer.png')
with ThreadingHTTPServer(('127.0.0.1',0),partial(Local,directory=str(repo))) as server:
    thread=Thread(target=server.serve_forever,daemon=True)
    thread.start()
    try:
        for mode in (['check'] if '--s5' in sys.argv else sys.argv[1:] or ['check','playback']):
            command=['timeout','--kill-after=12s','600s',sys.executable,
                     repo/'tools/run_creature_review.py','--project',P,'--port',str(server.server_port),mode]
            # Let timeout forward termination to the checker, which owns Chrome's cleanup.
            with subprocess.Popen(command,stdout=subprocess.PIPE,text=True) as worker:
                try:
                    result,_=worker.communicate()
                finally:
                    if worker.poll() is None:
                        status=subprocess.run(['ps','-o','pid,ppid,cmd','-p',str(worker.pid)],text=True,capture_output=True)
                        if 'timeout --kill-after=12s' in status.stdout and str(P) in status.stdout:
                            worker.terminate()
                if worker.returncode:
                    raise subprocess.CalledProcessError(worker.returncode,command,output=result)
            print(result,flush=True)
            if mode=='check':
                check=json.loads(result)
                assert check['switched']==280 and not check['failed'] and not check['consoleErrors']
                (review/'viewer_check.json').write_text(result)
            if mode=='playback':
                clips=json.loads((P/'review/playback/playback.json').read_text())
                assert len(clips)==14 and all(len(c['frames'])==6 for c in clips)
    finally:
        server.shutdown()
        thread.join()

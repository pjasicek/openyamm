"""Serve the local review only on loopback for the duration of the shared viewer test."""
from pathlib import Path
import http.server,os,signal,subprocess,threading,functools,json
P=Path(__file__).resolve().parents[1]
out=P/'review/s4'
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
def stop(*args):
    raise SystemExit(3)
for sig in (signal.SIGTERM,signal.SIGINT,signal.SIGHUP):signal.signal(sig,stop)
with http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(P.parent))) as server:
    thread=threading.Thread(target=server.serve_forever,daemon=True)
    thread.start()
    url=f'http://127.0.0.1:{server.server_port}/{P.name}/review/viewer/'
    cmd=['node',str(P.parent/'claude_shared/check_viewer.mjs'),url,'100']
    try:
        # The shared helper handles all signals and enforces an overall deadline on its Chrome child.
        with (out/'viewer.log').open('w') as stream:
            subprocess.run(['timeout','--foreground','600',*cmd],cwd=P,env=dict(os.environ,TMPDIR='/proc/self/cwd/work',SHOT=str(out/'viewer.png')),
                           stdout=stream,stderr=subprocess.STDOUT,check=True)
    finally:
        server.shutdown()
        thread.join()
print('Viewer passed. Local server closed.')

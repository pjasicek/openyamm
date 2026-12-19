"""One local-only HTTP lifetime for the shared Chrome check, including failure paths."""
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
import os,json,subprocess,threading,signal,sys
from pathlib import Path
P=Path(__file__).resolve().parents[1]
folder=P/'review'/('lods_4d' if '--4d' in sys.argv else 'lods_4c' if '--4c' in sys.argv else 's4')
class Files(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
    def __init__(self,*args,**kwargs):super().__init__(*args,directory=str(P.parent),**kwargs)
def stop(*args):raise SystemExit(1)
for sig in (signal.SIGINT,signal.SIGTERM,signal.SIGHUP):signal.signal(sig,stop)
with ThreadingHTTPServer(('127.0.0.1',0),Files) as server:
    threading.Thread(target=server.serve_forever,daemon=True).start()
    url=f'http://127.0.0.1:{server.server_port}/{P.name}/review/viewer/'
    with (folder/'viewer.json').open('w') as log:
        proc=subprocess.Popen(['node',P.parent/'claude_shared/check_viewer.mjs',url,'120'],
                              env=dict(os.environ,SHOT=str(folder/'viewer.png')),stdout=log)
        try:
            assert proc.wait(timeout=900)==0
        finally:
            if proc.poll() is None:proc.terminate()
            proc.wait(timeout=12)
            server.shutdown()

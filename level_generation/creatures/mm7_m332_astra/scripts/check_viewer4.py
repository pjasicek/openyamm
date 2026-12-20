"""Serve this checkout on a temporary loopback port for the house viewer tests."""
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
import hashlib, json, sys
from pathlib import Path
import os, signal, subprocess, tempfile
from threading import Thread

P = Path(__file__).resolve().parents[1]
repo = P.parents[2]
review = P / 'review'
sys.path.insert(0,str(repo/'tools'))
from run_creature_review import command
stage='s4'
playback=sys.argv[1:]==['playback']
(P/'work'/stage).mkdir(exist_ok=True)
(review/stage).mkdir(exist_ok=True)

os.environ['PYTHONDONTWRITEBYTECODE'] = '1'
viewer=review/'viewer'
manifest=json.loads((viewer/'manifest.json').read_text())
assert manifest['source_sha256']==hashlib.sha256((P/'export/mm7_m332.glb').read_bytes()).hexdigest()
expected={f'm332_{letter}{i}_lod{level}' for letter in 'abc' for i in (1,2,3) for level in range(4)}
expected.update(f'shadow_lod{level}' for level in range(4))
assert len(manifest['models'])==40 and {item['id'] for item in manifest['models']}==expected
for item in manifest['models']:
    assert hashlib.sha256((viewer/(item['id']+'.glb')).read_bytes()).hexdigest()==item['sha256']

class Local(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

with ThreadingHTTPServer(('127.0.0.1', 0), partial(Local, directory=str(repo))) as server:
    Thread(target=server.serve_forever, daemon=True).start()
    def capture():
        # Forward cancellation to the shared checker so it can close Chrome before profile removal.
        if playback:
            cmd=command(P,'playback',server.server_port,[],tier='m332_a3_lod0')
            # Keep Chrome's temporary profile in this project and sample the viewer's actual time.
            # Keep the stage near 780 x 576 so software rendering can resolve the short Hit.
            src=Path(cmd[1]).read_text().replace('width: 1440, height: 1060','width: 1184, height: 800')
            src=src.replace("'/tmp/openyamm-viewer-shots-'", "process.env.TMPDIR+'/play-'")
            src=src.replace("captureRecorder.start();document.getElementById('play').click();",
                            "captureRecorder.start();document.getElementById('loop').checked=false;")
            a=src.index('      let frames=[];')
            b=src.index('      const data=',a)
            test=(P/'scripts/play_frames.js').read_text()
            cmd[1]=str(P/'work/s4/playback.mjs')
            Path(cmd[1]).write_text(src[:a]+test+src[b:])
        else:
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
            if playback:
                print(capture(),flush=True)
                runs=json.loads((review/'playback/playback.json').read_text())
                assert len(runs)==14 and all(len(r['frames'])==6 for r in runs)
                sys.exit(0)
            check = json.loads(capture())
            assert set(check['clips'])==set(manifest['clips']) and check['ready']=='true' and check['errorHidden']
            check['source_sha256']=manifest['source_sha256']
            assert check['switched'] == 280 and not check['failed'] and not check['consoleErrors']
            (review/stage/'viewer_check.json').write_text(json.dumps(check,indent=2)+'\n')
            print('Viewer passed',check['switched'],'switches',flush=True)
        except subprocess.CalledProcessError as e:
            print(e.stdout,flush=True)
            raise
        finally:
            server.shutdown()
            os.close(fd)

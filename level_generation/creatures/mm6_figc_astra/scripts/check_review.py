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

sys.path.insert(0,str(repo/'tools'))
from run_creature_review import command, project_guard
# Chrome's Unix socket names must fit sun_path even in a deeply nested checkout.
os.chdir(P/'work')
os.environ.update(PYTHONDONTWRITEBYTECODE='1',TMPDIR=f'/proc/{os.getpid()}/cwd',XDG_CACHE_HOME=str(P/'work/cache'),
                  XDG_CONFIG_HOME=str(P/'work/config'))

class Local(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

with ThreadingHTTPServer(('127.0.0.1', 0), partial(Local, directory=str(repo))) as server:
    Thread(target=server.serve_forever, daemon=True).start()
    def capture(mode, shots=(), tier=None):
        args = command(P,mode,server.server_port,shots,tier)
        if mode == 'shots':
            # The stock screenshot helper hardcodes /tmp. Run its local copy with a private profile.
            source = Path(args[1]).read_text()
            local = P/'work/viewer_shots.mjs'
            assert "mkdtemp('/tmp/" in source
            local.write_text(source.replace("mkdtemp('/tmp/","mkdtemp(process.env.TMPDIR+'/"))
            args[1] = str(local)
        result = subprocess.run(['timeout','--kill-after=10s','600s',*args],stdout=subprocess.PIPE,text=True)
        if result.returncode:
            print(result.stdout)
            result.check_returncode()
        return result.stdout
    try:
        if 'shots' not in sys.argv:
            check = json.loads(capture('check'))
            assert check['switched'] == 160 and not check['failed'] and not check['consoleErrors']
            (review/'viewer_check.json').write_text(json.dumps(check,indent=2)+'\n')
            print('Viewer passed',check['switched'],'switches',flush=True)
        if 'check' in sys.argv:
            sys.exit(0)
        for level in range(4):
            for tier in 'abc':
                shots = [f'{tier}{level}:Standing:0:front:body']
                if level == 0 and tier == 'a':
                    shots += ['grip:Standing:0:quarter:arms','portrait:Standing:0:quarter:head',
                              'attack:Attack:0.85:right:body','run:Running:0.4:right:body',
                              'walk:Walking:0.25:quarter:body','jog:Jog:0.267:right:body',
                              'sprint:Sprint:0.15:left:body','dead:Dead:0:rear:body',
                              'fall:Death:0.75:quarter:body','idle:Fidget:1:rear:body',
                              'wince:Hit:0.4:quarter:body']
                if tier == 'a' and level:
                    shots.append(f'walk{level}:Walking:0.25:quarter:body')
                with project_guard(P,os.environ.get('CREATURE_3D_TOKEN')):
                    capture('shots',shots,f'figc_{tier}_lod{level}')
                print(tier,level,flush=True)
        print('Captured review views',flush=True)
    finally:
        server.shutdown()

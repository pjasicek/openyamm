#!/usr/bin/env python3
"""Loads the staged publish/ copy in headless Chrome: the viewer on each proposal, and every state, land and unmet mode
of each page; reports script errors and missing files. Screenshots of the viewer go to the folder given.

    python3 -I viewer_check.py <output folder>
"""
import http.server
import subprocess
import sys
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from pathlib import Path

ROOT = Path(__file__).resolve().parent / 'publish'
OUT = Path(sys.argv[1])
MISSING = set()


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send_error(self, code, *args, **kwargs):
        if not self.path.endswith('favicon.ico'):
            MISSING.add(f'{code} {self.path}')
        super().send_error(code, *args, **kwargs)


def load(base, job):
    name, url, size = job
    with tempfile.TemporaryDirectory() as profile:
        run = subprocess.run(['timeout', '-k', '5', '40', 'google-chrome', '--headless=new', '--disable-gpu',
                              '--no-first-run', f'--user-data-dir={profile}', f'--window-size={size}',
                              '--enable-logging=stderr', '--virtual-time-budget=2500',
                              f'--screenshot={OUT / (name + ".png")}', base + url], capture_output=True, text=True)
    return name, run.returncode, [line for line in run.stderr.splitlines() if 'CONSOLE' in line]


def main():
    server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), partial(Handler, directory=str(ROOT)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    jobs = [(f'viewer_{m}', f'index.html?m={m}', '1700,1100') for m in ('d', 'a', 'b', 'c', 'today')]
    jobs.append(('viewer_narrow', 'index.html?m=d', '700,1100'))
    states = 'overview ready active done closed unknown chain search map empty'.split()
    for page in 'abcd':
        queries = [f'state={s}' for s in states]
        queries += [f'land={land}&state={s}' for land in ('Antagarich', 'Enroth', 'Chedian') for s in ('overview', 'unknown', 'map')]
        queries += [f'spoilers={v}&state=unknown' for v in ('count', 'hint')]
        jobs += [(f'{page}_{i}', f'proposal_{page}/index.html?{q}', '1600,900') for i, q in enumerate(queries)]
    bad = 0
    try:
        with ThreadPoolExecutor(6) as pool:
            for name, code, errors in pool.map(partial(load, f'http://127.0.0.1:{server.server_port}/'), jobs):
                if code or errors:
                    bad += 1
                    print('FAIL', name, code, errors)
    finally:
        server.shutdown()
    print(len(jobs), 'pages,', bad, 'with errors, missing files:', sorted(MISSING))
    return 1 if bad or MISSING else 0


if __name__ == '__main__':
    sys.exit(main())

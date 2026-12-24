#!/usr/bin/env python3
"""Captures a mockup's states with headless Chrome and reports page errors, missing files and text that overflows.

    python3 -I capture.py <proposal folder> <name>=<query> [<name>=<query> ...]

<query> is the page's URL query without '?', for example  ready='land=Jadame&state=ready'.  capture=1 is added.
Writes <proposal>/previews/<name>.png at 1600 x 900. The study folder is served on a free port for the run; the server
and every Chrome end with it (normal end, error, signal or the time limit).
"""
import http.server
import signal
import subprocess
import sys
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MISSING = set()


class Handler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send_error(self, code, *args, **kwargs):
        if not self.path.endswith('favicon.ico'):
            MISSING.add(f'{code} {self.path}')
        super().send_error(code, *args, **kwargs)


def shoot(base, folder, job):
    name, _, query = job.partition('=')
    target = folder / 'previews' / f'{name}.png'
    with tempfile.TemporaryDirectory() as profile:
        command = ['timeout', '-k', '5', '40', 'google-chrome', '--headless=new', '--disable-gpu', '--hide-scrollbars',
                   '--no-first-run', f'--user-data-dir={profile}', '--window-size=1600,900', '--enable-logging=stderr',
                   '--virtual-time-budget=2500', f'--screenshot={target}', f'{base}?capture=1&{query}']
        run = subprocess.run(command, capture_output=True, text=True)
    errors = [line for line in run.stderr.splitlines() if 'CONSOLE' in line]
    return name, run.returncode, errors, target


def main():
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(1))
    folder = Path(sys.argv[1]).resolve()
    (folder / 'previews').mkdir(exist_ok=True)
    server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), partial(Handler, directory=str(ROOT)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f'http://127.0.0.1:{server.server_port}/{folder.relative_to(ROOT)}/index.html'
    failed = False
    try:
        with ThreadPoolExecutor(4) as pool:
            for name, code, errors, target in pool.map(partial(shoot, base, folder), sys.argv[2:]):
                print(('ok   ' if code == 0 and not errors else 'FAIL ') + f'{name}: {target}')
                failed |= code != 0 or bool(errors)
                for line in errors:
                    print('     ', line)
    finally:
        server.shutdown()
    for line in sorted(MISSING):
        print('missing', line)
    return 1 if failed or MISSING else 0


if __name__ == '__main__':
    sys.exit(main())

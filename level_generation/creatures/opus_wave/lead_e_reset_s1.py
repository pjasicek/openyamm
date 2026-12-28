#!/usr/bin/env python3
"""Clears round 1 of lead E's five after the failed start of 26 December (Codex login expired); no session had done any work."""
from pathlib import Path
C = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures')
for m in ('mm6_natf', 'mm8_m632', 'mm7_m214', 'mm7_7m452', 'mm7_m302'):
    p = C / f'{m}_astra'
    log = p / 'astra_run_s1.log'
    if not log.exists():
        continue
    assert 'refresh token has expired' in log.read_text() and log.stat().st_size < 60000, m
    for n in ('astra_s1.pid', 'astra_run_s1.log', 'astra_last_message_s1.md', 'work/session_id'):
        (p / n).unlink(missing_ok=True)
    r = p / 'README.md'
    r.write_text('\n'.join('| Codex session | see `work/session_id` (written at the start of round 1) |' if l.startswith('| Codex session') else l.replace('round 1 running: up to STOP A', 'round 1 not started: Codex login expired 26 Dec, 04:36') for l in r.read_text().splitlines()) + '\n')
    print('cleared', m)

"""Lane L: what every tool shares. Paths, the script, the deliveries and their splits, the spending ledger.

Deliveries are folders of `lanes/L/` with a `jobs.yml` (the ElevenLabs tool's workspace: `ledger.json`, `raw/`,
`out/`, `picks.yml` beside it): `vo` (the voice batches), `vo_test` (wave 0's voice tests), `music`, `amb`, `sfx`.
"""
import contextlib
import fcntl
import json
import math
import re
from datetime import date
from pathlib import Path

import yaml

TOOLS = Path(__file__).resolve().parent
LANE_DIR = TOOLS.parent                    # lanes/L
KORE = LANE_DIR.parents[1]                 # level_generation/projects/web_world2/kore
REPO = KORE.parents[3]
SCRIPT = LANE_DIR / 'script.yml'
SOUND_NAMES = LANE_DIR / 'sound_names.yml'
DIRECTIVES = KORE / 'baseline/systems/directives.yml'
SPENDING = KORE / 'SPENDING.md'
SPENDING_LOCK = REPO / 'output/kore/locks/spending.lock'
REVIEW = REPO / 'output/kore/review/L'
LOGS = REPO / 'output/kore/L'
LANE = 'L'
SERVICE = 'ElevenLabs'

# Delivery folder -> (split name in SPENDING.md, the split's cap): PLAN.md section 4, lanes/L.md section 8.
SPLITS = {'voice': 45000, 'music': 24000, 'sound effects': 5000, 'ambience': 4000}
DELIVERY_SPLIT = {'vo': 'voice', 'vo_test': 'voice', 'music': 'music', 'sfx': 'sound effects', 'amb': 'ambience'}

# The ElevenLabs tool's own guard, `budget:` in a delivery's job file (the orchestrator's word, 2026-12-05). The tool
# counts list (docs) prices, about 2.2 times what TTS is charged and 3.6 times what sounds and beds are charged, so
# each guard is its split times that ratio. The real limits stay the splits above, in charged credits, held by
# book.py against SPENDING.md.
TOOL_BUDGETS = {'vo': 99000, 'music': 24000, 'sfx': 18000, 'amb': 14400}


def budget_comment(delivery):
    split = DELIVERY_SPLIT[delivery]
    return (f"the tool's guard at list prices (orchestrator, 2026-12-05); the real limit is PLAN.md section 4's "
            f'{split} split, {SPLITS[split]:,} charged credits, held by book.py against SPENDING.md')


def dump_jobs(path, document, header, delivery):
    """A delivery's jobs.yml with the guard's comment written beside its `budget:` line."""
    dump_yaml(path, document, header)
    text = Path(path).read_text()
    text = re.sub(r'^budget: (\d+)$', lambda m: f'budget: {m.group(1)}  # {budget_comment(delivery)}', text,
                  count=1, flags=re.M)
    temporary = Path(path).with_name(Path(path).name + '.tmp')
    temporary.write_text(text)
    temporary.replace(path)


# The tool's docs rates (tools/audio/elevenlabs_gen.py `estimate`): what a request is booked at before it runs.
SFX_CREDITS_PER_SECOND = 40
MUSIC_CREDITS_PER_MINUTE = 900

B = '<break time="{}s" />'.format


def load_yaml(path):
    return yaml.safe_load(Path(path).read_text())


def dump_yaml(path, data, header=''):
    """Write YAML through a temporary file and a rename (never a half-written file another tool reads)."""
    path = Path(path)
    temporary = path.with_name(path.name + '.tmp')
    temporary.write_text(header + yaml.safe_dump(data, sort_keys=False, width=118, allow_unicode=True))
    temporary.replace(path)


def load_script():
    return load_yaml(SCRIPT)


SCRIPT_HEADER_LINES = 9


def save_script(document):
    """Keep the header comment of script.yml and rewrite the rest."""
    lines = SCRIPT.read_text().splitlines(keepends=True)
    header = ''.join(line for line in lines[:SCRIPT_HEADER_LINES] if line.startswith('#'))
    dump_yaml(SCRIPT, document, header)


def delivery_dir(name):
    path = LANE_DIR / name
    if not (path / 'jobs.yml').exists():
        raise SystemExit(f'{path}/jobs.yml does not exist')
    return path


def estimate(job):
    """The docs-rate cost of one request of a job, as the ElevenLabs tool books it (its `estimate`)."""
    kind = job.get('kind')
    if kind == 'sfx':
        return math.ceil(float(job.get('duration') or 5.0) * SFX_CREDITS_PER_SECOND)
    if kind == 'tts':
        return len(job['prompt'])
    if kind == 'voice_design':
        return len(job['text'])
    if kind == 'music':
        return math.ceil(float(job['duration']) / 60.0 * MUSIC_CREDITS_PER_MINUTE)
    return 0


# What the API charges, from Hesper's ledgers, with a margin: what book.py books a call at before it runs. TTS was
# charged 0.46 a character a take (hh_vo: 7,764 credits for 16,830 characters), sounds about 11 a second (the
# `character-cost` header, tools/audio/README.md); music and voice designs carry no cost header, so the tool records
# the docs rate and that is what is booked. publish.py corrects every booking to what the ledger says was charged.
BOOK_TTS_PER_CHARACTER = 0.6
BOOK_SFX_PER_SECOND = 14


def booking(job):
    kind = job.get('kind')
    if kind == 'tts':
        return math.ceil(BOOK_TTS_PER_CHARACTER * len(job['prompt']))
    if kind == 'sfx':
        return math.ceil(float(job.get('duration') or 5.0) * BOOK_SFX_PER_SECOND)
    return estimate(job)


def words(text):
    text = re.sub(r'<[^>]+>', ' ', text or '')
    return re.sub(r"[^a-z0-9' ]+", ' ', text.lower().replace('-', ' ')).split()


def same_words(a, b):
    return words(a) == words(b)


def normal(text):
    """A line as compared between votes: whitespace squeezed, typographic quotes and dashes made plain."""
    text = (text or '').strip().replace('’', "'").replace('‘', "'").replace('“', '"')
    text = text.replace('”', '"').replace('—', '-').replace('–', '-')
    return re.sub(r'\s+', ' ', text).strip().strip('"').strip()


# --- The spending ledger ----------------------------------------------------------------------------------------
@contextlib.contextmanager
def spending_locked():
    SPENDING_LOCK.parent.mkdir(parents=True, exist_ok=True)
    with SPENDING_LOCK.open('a') as handle:
        fcntl.flock(handle, fcntl.LOCK_EX)
        yield


def ledger_rows():
    """The rows of SPENDING.md's table: dicts of date, lane, service, what, credits (int)."""
    rows = []
    for line in SPENDING.read_text().splitlines():
        if not line.startswith('| 20'):
            continue
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if len(cells) < 7:
            continue
        try:
            credits = int(cells[4].replace(',', ''))
        except ValueError:
            continue
        rows.append({'date': cells[0], 'lane': cells[1], 'service': cells[2], 'what': cells[3], 'credits': credits})
    return rows


def totals(rows=None):
    """Lane L's total, the service's grand total and lane L's total per split, from SPENDING.md."""
    rows = ledger_rows() if rows is None else rows
    eleven = [r for r in rows if r['service'] == SERVICE]
    lane = [r for r in eleven if r['lane'] == LANE]
    split = {name: 0 for name in SPLITS}
    for row in lane:
        name = row['what'].split(':', 1)[0].strip()
        if name in split:
            split[name] += row['credits']
    return sum(r['credits'] for r in lane), sum(r['credits'] for r in eleven), split


def append_rows(entries):
    """Append (what, credits) rows for lane L under the lock, each with the running totals. Returns the totals."""
    with spending_locked():
        lane_total, grand, _ = totals()
        today = date.today().isoformat()
        text = SPENDING.read_text()
        if not text.endswith('\n'):
            text += '\n'
        for what, credits in entries:
            lane_total += credits
            grand += credits
            text += f'| {today} | {LANE} | {SERVICE} | {what} | {credits} | {lane_total} | {grand} |\n'
        temporary = SPENDING.with_name(SPENDING.name + '.tmp')
        temporary.write_text(text)
        temporary.replace(SPENDING)
        return totals()


def request_tag(delivery, job_id, variant, job_hash):
    return f'{delivery}/{job_id} v{variant} ({job_hash})'


def read_ledger(folder):
    path = Path(folder) / 'ledger.json'
    return json.loads(path.read_text())['requests'] if path.exists() else []

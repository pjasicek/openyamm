"""Run the girle doll and portraits through the fitting bench's workshop tabs (local build of oyeditor/paperdoll).

    uv run --with playwright python bench_check.py ../../../output/paperdoll_bench/site

The site (the default when no folder is given) is built from the repository by tools/paperdoll_bench/build_site.py;
the hosted https://oyeditor.jasicek.net/paperdoll/ works in its place.

Uploads the donor girla's own layers (baseline) and then the girle layers onto the female example (doll type 1),
reads the silhouette match for every right/left hand pose, uploads the 56 portraits, and writes screenshots and
review/bench.json. Chrome is closed on every exit path (signals, errors, a 300 s alarm).
"""
import json
import signal
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / 'tools/pc_art'))
from test_site import serve  # noqa: E402

ICONS = HERE.parents[2] / 'assets_dev/engine/icons_x2'
DONOR = {'bod': 'grlabod', 'rhd': 'grlarhd', 'rhu': 'grlarhu', 'rhb': 'grlarhb', 'lho': 'grlalho', 'lhd': 'grlalhd',
         'lhu': 'grlalhu'}
OUT = HERE / 'review'


def interrupt(*_):
    raise SystemExit(1)


def run(page, url):
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.set_default_timeout(15000)
    page.set_viewport_size({'width': 1440, 'height': 1000})
    page.goto(url + '#paperdolls')
    page.wait_for_selector('#workshop:not([inert])')
    page.select_option('#example', '1')
    page.wait_for_selector('#workshop:not([inert])')

    def upload(files):
        page.set_input_files('#files', [dict(name=k, mimeType='image/png', buffer=v) for k, v in files.items()])
        page.wait_for_selector('#workshop:not([inert])')
        page.wait_for_timeout(400)

    def metrics(label):
        found = {}
        for right in ('weapon', 'empty_hand'):
            page.select_option('#right', right)
            for left in ('shield', 'grip', 'left'):
                page.select_option('#left', left)
                page.wait_for_timeout(150)
                found[f'{right}/{left}'] = page.inner_text('#metrics')
        page.select_option('#right', 'empty_hand')
        page.select_option('#left', 'left')
        for mode in ('Assembly', 'Differences'):
            page.select_option('#inspect', mode)
            page.wait_for_timeout(200)
            page.screenshot(path=OUT / f'bench_{label}_{mode.lower()}.png')
        page.select_option('#inspect', 'Assembly')
        return found

    report = {'example': page.inner_text('#example option:checked')}
    upload({f'base{k}.png': (ICONS / f'{v}.png').read_bytes() for k, v in DONOR.items()})
    report['donor_girla'] = metrics('donor')
    page.get_by_role('button', name='Remove all').click() if page.get_by_role('button', name='Remove all').count() \
        else None
    layers = HERE / 'doll/girle/layers'
    upload({p.name: p.read_bytes() for p in sorted(layers.glob('girle*.png'))})
    report['progress'] = page.inner_text('#progress')
    report['girle'] = metrics('girle')
    for slot, item in (('Armor', '94'), ('Helm', '109'), ('Cloak', '122'), ('Boots', '132'), ('Belt', '117')):
        selector = f'#outfit select[data-slot="{slot}"]'
        if page.locator(f'{selector} option[value="{item}"]').count():
            page.select_option(selector, item)
    page.wait_for_load_state('networkidle')
    page.screenshot(path=OUT / 'bench_girle_plate.png')
    page.goto(url + '#portraits')
    page.wait_for_selector('#workshop:not([inert])')
    frames = HERE / 'girle/frames'
    upload({p.name: p.read_bytes() for p in sorted(frames.glob('girle??.png'))})
    report['portraits'] = page.inner_text('#progress')
    page.screenshot(path=OUT / 'bench_portraits.png')
    report['errors'] = errors
    (OUT / 'bench.json').write_text(json.dumps(report, indent=1) + '\n')
    print(json.dumps(report, indent=1))


if __name__ == '__main__':
    for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP, signal.SIGALRM):
        signal.signal(sig, interrupt)
    signal.alarm(300)
    OUT.mkdir(exist_ok=True)
    bench = sys.argv[1] if len(sys.argv) > 1 else str(HERE.parents[2] / 'output/paperdoll_bench/site')
    with serve(bench if bench.startswith('https://') else str(Path(bench).resolve())) as site, sync_playwright() as pw:
        browser = pw.chromium.launch(channel='chrome')
        try:
            run(browser.new_page(), site)
        finally:
            browser.close()

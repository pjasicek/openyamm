"""head_zones.py mark | <shots prefix> ..: what one sees in the viewer, zone by zone. mark: writes one GLB per zone with that zone's texels in flat green and shoots them (front, quarter) -> work/zones/. Then for each prefix (a file set of view_head.py) 5/50/95 % of the brightest channel per zone, view and tier,
the share of the whole figure below 16 and 32, and which zone those pixels belong to."""
import subprocess, sys, shutil; from pathlib import Path; import numpy as np; from PIL import Image
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P / 'scripts')); Z = P / 'work/zones'; REAL = next(p for p in (P, *P.parents) if p.name == 'mm7_m270_opus'); PY = REAL.parent / 'claude_shared/gltf_venv/bin/python'
NAMES = ['hood', 'mouth', 'bar', 'nose', 'coif', 'socket', 'jaw', 'skull', 'wing', 'bodyrest']
if sys.argv[1] == 'mark':
    import raster; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); Z.mkdir(exist_ok=True); M = Z / 'maps'; args = []
    for n in NAMES:
        if M.exists(): shutil.rmtree(M)
        shutil.copytree(P / 'work/maps', M); body = n in ('coif', 'wing', 'bodyrest'); g = np.load(P / f'work/frozen/geo_{"Body" if body else "Head"}.npz'); S = 2048 if body else 1024; R = raster.load('Body' if body else 'Head', S); pn = np.array([str(x) for x in g['parts']])[R['part']]; own = R['part'] >= 0; X = R['pos']; ax = np.abs(X[..., 0]); sw = lambda *a: np.any([np.char.startswith(pn, i) for i in a], 0)
        isbar = (pn == 'Throat') & (ax < .006) & (X[..., 2] > 1.4385); sk = pn == 'Skull'; nose = sk & (ax < .021) & (X[..., 2] > 1.436) & (X[..., 2] < 1.492) & (X[..., 1] > -.104); sock = sk & (ax > .008) & (ax < .055) & (X[..., 2] > 1.468) & (X[..., 2] < 1.522) & (X[..., 1] > -.095) & ~nose
        k = own & dict(hood=sw('Throat') & ~isbar & (ax > .051), mouth=sw('Throat') & ~isbar & (ax <= .051), bar=isbar, nose=nose, socket=sock, jaw=sw('Jaw'), skull=sk & ~nose & ~sock, coif=sw('CoifIn', 'CoifEdge'), wing=sw('Wing', 'Under.wing', 'Trim.wing', 'Niche', 'Fill'), bodyrest=~sw('CoifIn', 'CoifEdge', 'Wing', 'Under.wing', 'Trim.wing', 'Niche', 'Fill'))[n]
        from scipy import ndimage; k = ndimage.binary_dilation(k, iterations=3) & (~own | k); st = 'm270' if body else 'm270_head'; a = np.asarray(Image.open(M / f'{st}_basecolor.png').convert('RGB')).copy(); a[k] = (0, 255, 0); Image.fromarray(a).save(M / f'{st}_basecolor.png'); m = np.asarray(Image.open(M / f'{st}_region_mask.png')).copy(); m[k.reshape(S // 2, 2, S // 2, 2).any((1, 3))] = 0; Image.fromarray(m).save(M / f'{st}_region_mask.png'); f = Z / f'{n}.glb'; subprocess.run([str(PY), str(P / 'scripts/export.py'), str(M), str(f)], check=True, stdout=subprocess.DEVNULL); args.append(f'{n}={f}')
    print(subprocess.run([sys.executable, '-B', str(REAL / 'scripts/view_head.py'), str(Z / 'shots'), *args, 'view=front,quarter', 'tiers=0'], capture_output=True, text=True).stdout)
else:
    I = lambda f: np.asarray(Image.open(f).convert('RGB')).astype(int); bg = None
    for pre in sys.argv[1:]:
        for v in ('front', 'quarter'):
            zone = {n: (lambda a: (a[..., 1] - np.maximum(a[..., 0], a[..., 2]) > 25))(I(Z / f'shots/m270_{n}_{v}0.png')) for n in NAMES}; fig = np.any(list(zone.values()), 0)
            for t in range(3):
                f = Path(f'{pre}_{v}{t}.png')
                if not f.exists(): continue
                m = I(f).max(2); print(f'{f.name:26s} figure <16 {np.mean(m[fig] < 16) * 100:4.2f} % <32 {np.mean(m[fig] < 32) * 100:4.2f} % | ' + ' | '.join(f'{n} {"/".join(str(int(x)) for x in np.percentile(m[z], [5, 50, 95]))}' + (f' [<16 {np.sum(m[z] < 16) / fig.sum() * 100:.2f} <32 {np.sum(m[z] < 32) / fig.sum() * 100:.2f}]') for n, z in zone.items() if z.sum() > 30))

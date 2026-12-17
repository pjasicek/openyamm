"""r5 edits to compose_spider.py (coordinator review 2026-12-11): a larger red mark on the rear underside reaching up
the flanks (seen from the side and below, Maestro xm1203 view 1); C's hair coarser, lighter and with a sheen band
(reads at game distance against B's smooth black); ramps written per model (rob_spider: A; rob_spider_widow: B, C)."""
from pathlib import Path

F = Path(__file__).resolve().parent / 'compose_spider.py'
s = F.read_text()
rep = [
    ("MARK_C = np.array([0.0, ac[1] + 0.30 * (span_y[1] - ac[1]), zr[0]])\n"
     "d = np.linalg.norm((pos - MARK_C) * np.array([1.0, 0.7, 1.0]), axis=-1)\n"
     "mark = abd & (d < 0.035) & (nrm[..., 2] < -0.2)\n"
     "markw = np.clip(1 - (d - 0.025) / 0.012, 0, 1) * abd * (nrm[..., 2] < -0.1)\n",
     "# the mark: the rear half of the underside, up the lower flanks (seen from the side and from below, Maestro\n"
     "# xm1203 view 1); small-mesh units (the big variant scales it with the abdomen)\n"
     "MARK_C = np.array([0.0, ac[1] + 0.45 * (span_y[1] - ac[1]), zr[0] + 0.12 * (zr[1] - zr[0])])\n"
     "d = np.linalg.norm((pos - MARK_C) * np.array([0.85, 0.6, 1.1]), axis=-1)\n"
     "mark = abd & (d < 0.05) & (nrm[..., 2] < 0.15)\n"
     "markw = np.clip(1 - (d - 0.042) / 0.014, 0, 1) * abd * np.clip((0.25 - nrm[..., 2]) / 0.2, 0, 1)\n"),
    ("np.exp(-2 * np.pi ** 2 * ((fx * 0.8) ** 2 + (fy * 9.0) ** 2))",
     "np.exp(-2 * np.pi ** 2 * ((fx * 2.0) ** 2 + (fy * 16.0) ** 2))"),
    ("np.exp(-2 * np.pi ** 2 * ((fx * 6) ** 2 + (fy * 20) ** 2))",
     "np.exp(-2 * np.pi ** 2 * ((fx * 10) ** 2 + (fy * 30) ** 2))"),
    ("hair = np.clip(0.5 + 0.3 * strands + 0.15 * clumps, 0, 1) ** 2.0",
     "hair = np.clip(0.5 + 0.32 * strands + 0.16 * clumps, 0, 1) ** 1.6"),
    ("hair_lum = (0.006 + 0.09 * hair_t) * (0.55 + 0.6 * top)\n",
     "# silver sheen: a broad band where the hair faces up and back (Maestro xm1204's light combed crest)\n"
     "sheen = np.clip(nrm[..., 2] * 0.8 + nrm[..., 1] * 0.3, 0, 1) ** 2\n"
     "hair_lum = (0.01 + 0.10 * hair_t) * (0.5 + 0.5 * top) * (1.0 + 1.2 * sheen)\n"),
    ("      flat_ramp(lumC, regions[2], (10, 10, 12), (176, 172, 178), 0.85),",
     "      flat_ramp(lumC, regions[2], (34, 34, 38), (222, 220, 228), 0.8),"),
    ("json.dump(dict(variants=['spider_a', 'spider_b', 'spider_c'],\n"
     "               materials=[dict(base='SpiderBase', prefix='Spider', mask='spider_region_mask.png',\n"
     "                               regions=['legs', 'cephalothorax', 'abdomen', 'mark'],\n"
     "                               ramps={'spider_a': rB, 'spider_b': rB, 'spider_c': rC})],\n"
     "               note='spider_a ramps are a placeholder: tier_finish.py strips the region extras from Spider_A (A = the '\n"
     "                    'base unchanged) and points Spider_C at spider_c_basecolor.png'),\n"
     "          open(T / 'spider_ramps.json', 'w'), indent=1)\n",
     "# two models: rob_spider (A, the masters' small abdomen) and rob_spider_widow (B, C: the big abdomen)\n"
     "for fname, ramps in (('spider_ramps_a.json', {'spider_a': rB}),\n"
     "                     ('spider_ramps_bc.json', {'spider_b': rB, 'spider_c': rC})):\n"
     "    json.dump(dict(variants=list(ramps),\n"
     "                   materials=[dict(base='SpiderBase', prefix='Spider', mask='spider_region_mask.png',\n"
     "                                   regions=['legs', 'cephalothorax', 'abdomen', 'mark'], ramps=ramps)],\n"
     "                   note='spider_a ramps are a placeholder: tier_finish.py strips the region extras from Spider_A '\n"
     "                        '(A = the base unchanged) and points Spider_C at spider_c_basecolor.png'),\n"
     "              open(T / fname, 'w'), indent=1)\n"),
]
for old, new in rep:
    assert s.count(old) == 1, old[:60]
    s = s.replace(old, new)
F.write_text(s)
print('EDITED', len(rep))

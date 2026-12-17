"""One-off edit: the head build's body finals go to textures/rob_<p>_final1k_* (l6_finalize.py --body-1k), so a head
build (real or dry run) never overwrites the normal build's 2K rob_<p>_final_* that other builds read; l6_add_tiers.py
takes bodyfinal=final1k, l6_build.sh's head mode uses both."""
from pathlib import Path

S = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts')


def edit(name, pairs):
    p = S / name
    t = p.read_text()
    for a, b in pairs:
        assert t.count(a) == 1, (name, a)
        t = t.replace(a, b)
    p.write_text(t)
    print('patched', name)


edit('l6_finalize.py', [
    ("""set exists".
Usage""", """set exists". Those maps are written as textures/rob_<p>_final1k_* (all four kinds), so the normal build's 2K
rob_<p>_final_* stay as they are for any other build.
Usage"""),
    ("""        dst = T / f'rob_{p}_final_{kind}.png'""",
     """        dst = T / f'rob_{p}_{"final1k" if body_1k else "final"}_{kind}.png'"""),
])
edit('l6_add_tiers.py', [
    ("""head_prefix = paints.pop('headprefix', 'rob_head')""",
     """head_prefix = paints.pop('headprefix', 'rob_head')
body_final = paints.pop('bodyfinal', 'final')  # final1k: the head build's 1K body finals (l6_finalize.py --body-1k)"""),
    ("""add_image(HERE / 'textures' / f'rob_{p}_final_{kind}.png', f'rob_{family}_{p}_{kind}')""",
     """add_image(HERE / 'textures' / f'rob_{p}_{body_final}_{kind}.png', f'rob_{family}_{p}_{kind}')"""),
])
edit('l6_build.sh', [
    ("""# for every skin's head paint h; l6_head_paint.sh writes them): the body base colour drops to 1K (l6_finalize.py
# --body-1k); body apply,""", """# for every skin's head paint h; l6_head_paint.sh writes them): the body base colour drops to 1K (l6_finalize.py
# --body-1k writes textures/rob_<p>_final1k_*, the 2K rob_<p>_final_* stay untouched); body apply,"""),
    ("""    python3 apply.py "../work/before_texpass/$stem.glb" "../textures/rob_${PA}_final" "../work/applied_body$TAG.glb" | tail -3""",
     """    python3 apply.py "../work/before_texpass/$stem.glb" "../textures/rob_${PA}_final1k" "../work/applied_body$TAG.glb" | tail -3"""),
    ("""        heads="a:$HA,b:$HB,c:$HC" headprefix="$HP\"""",
     """        heads="a:$HA,b:$HB,c:$HC" headprefix="$HP" bodyfinal=final1k"""),
])

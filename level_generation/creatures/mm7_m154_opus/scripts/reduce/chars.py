"""Per character: world, file, monster ids of the tiers a/b/c, scale, weapon files, frozen moments, views (slot: moment, degrees turned from the camera, tier, corpse)."""
R = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/'
V = dict(sf=('F_Stand', 0, 0, 0), ss=('F_Stand', 90, 0, 0), sb=('F_Stand', 180, 0, 0), wk=('F_Walk', 90, 0, 0), rn=('F_Run', 90, 0, 0), rb=('F_Run', 150, 0, 0), at=('F_Attack', 0, 0, 0), ab=('F_Attack', 180, 0, 0), dh=('F_Death', 90, 0, 0), dd=('F_Dead', 90, 0, 1), bf=('F_Stand', 0, 1, 0), bb=('F_Stand', 180, 1, 0), cf=('F_Stand', 0, 2, 0), cb=('F_Stand', 180, 2, 0), ax=('F_Attack', 90, 0, 0))
CH = {'mm7_m154': dict(world='mm7', actor=142, ids=(202, 203, 204), scale=103.0, dir=R + 'mm7_m154_opus', weapons=('mm7_m154_bow_opus', 'mm7_m154_arrow_opus'), views=V, moments=dict(F_Stand=('Standing', .5), F_Walk=('Walking', .2), F_Run=('Running', .3), F_Attack=('Attack', .7), F_Death=('Death', .6), F_Dead=('Dead', .5)))}
SPOT = {'mm7': ('out08.odm', -18200., 13400., 2400.)}      # flat, x east along the line, camera south of it looking north
# read-only look at the archer woman's bowstring at full draw (output in this project)
CH['mm6_arc1'] = dict(world='mm6', actor=255, ids=(475, 476, 477), scale=106.382287, dir=R + 'mm7_m154_opus', weapons=('mm6_arc1_bow', 'mm6_arc1_arrow'), views=dict(ax=('F_Attack', 90, 0, 0), ay=('F_Attack', 270, 0, 0)), moments=dict(F_Attack=('Attack', .967)))
SPOT['mm6'] = ('oute3.odm', 9000., 2700., 160.)

"""Per character: the row the test rows copy, skins, scale, the frozen frames (clip, second; negative: share of the clip), height of the picture's middle."""
CFG = {
    'mm8_m464': dict(row='Vampire Female Peasant A', skins=['m464_a', 'm464_b', 'm464_c'], scale=127.168, mid=dict(dead=25, death=60), ids=(49, 50, 51),
                     poses=dict(stand=('Standing', 0), walk=('Walking', .3), run=('Running', .2), attack=('Attack', .27), death=('Death', .8), dead=('Dead', 0))),
    'mm8_m620': dict(row='Bedraggled Human (peasant) A', skins=['bedraggled_a', 'bedraggled_b', 'bedraggled_c'], scale=121.6, mid=dict(dead=25, death=70), height=217,
                     poses=dict(stand=('Standing', 0), walk=('Walking', .3), run=('Running', .17), attack=('Attack', .9), death=('Death', .61), dead=('Dead', 0))),
    'mm8_lizardman_peasant': dict(row='Lizardmen Male (Peasant) A', skins=['m400_a', 'm400_b', 'm400_c'], scale=115.3635802632, mid=dict(dead=25, death=60, stand=94, walk=94, run=88, attack=94), height=188,
                     poses=dict(stand=('Standing', 0), walk=('Walk', .26), run=('Run', .12), attack=('Attack', .84), death=('Death', .5), dead=('Dead', 0))),
}

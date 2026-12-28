"""Write the reviewed file list as plain absolute paths for the terminal."""
from pathlib import Path
P=Path(__file__).resolve().parents[1]
D=P/'review/stopB'
out=D/'REPORT4.md'
section='## Picture and evidence index'
intro=out.read_text().split(section)[0].rstrip()
sets={
    'Round 4 shape':['a4_hair.png','a4_head.png','bend4.txt','check4.txt'],
    'Identity and materials':['final/'+k+'.jpg' for k in ['sprite','tiers','full','head_1m','head_3m','hands','sleeve','back','details']],
    'Combat and landing':['final/'+k for k in ['clip_Attack.jpg','victim.jpg','attack.mp4','paths.jpg','clip_Death.jpg','rest.jpg']],
    'Levels and visibility':['final/'+k+'.jpg' for k in ['levels','switch','compare_lod0','compare_lod1','compare_lod2','compare_lod3','visibility']]+['final/diff.txt','final/rays.txt'],
    'Look':['final/'+k for k in ['look.png','look_gaits.jpg','look_actions.jpg']],
    'Game comparisons':['final/'+k+'.jpg' for k in ['day','dungeon','reference','game_approach','game_fight','game_death','game_lod','game_look']]+['game/shadow/02-near.png'],
    'Remaining film strips and every-key hair and wrist checks':[f'final/{i.name}' for i in sorted((D/'final').glob('*.jpg')) if i.name.startswith(('clip_','hair_','wrist_')) and i.name not in ['clip_Attack.jpg','clip_Death.jpg']],
    'Tables and logs':[f'final/{i.name}' for i in sorted((D/'final').glob('*.txt')) if i.name not in ['diff.txt','rays.txt']]+['final/scene.log','frozen.sha256','paint.sha256'],
}
rows=[intro,section]
for name,files in sets.items():
    rows.append('### '+name)
    for f in files:
        assert (D/f).is_file() and (D/f).stat().st_size>0,f
        rows.append(str(D/f))
out.write_text('\n\n'.join(rows)+'\n')

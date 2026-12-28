"""Rows of Merchant A, B, C for the new model (hit at .567 s) in a private copy of actors.yml for the game pictures: work/actors_new.yml, and the difference as a proposal: work/near/actors_rows.patch. Installs nothing."""
from parts import *
import difflib
path='assets_dev/worlds/mm6/models/actors.yml'; text=(P.parents[2]/path).read_text(); a=text.index('- descriptor: Merchant A\n'); e=text.index('\n- descriptor:',text.index('- descriptor: Merchant C\n',a)); rows=text[a:e]
for x,y,n in [('1.7251','1.35',3),('2.0628','1.65',3),('Bip01 Spine1','B_Spine1',3),('Bip01 Neck, Bip01 Head','B_Neck, B_Head',3),('0.321','0.567',9),('mm6_mer1_club.glb','mm6_mer1_club_astra.glb',3)]: assert rows.count(x)==n,(x,rows.count(x)); rows=rows.replace(x,y)
new=text[:a]+rows+text[e:]; (P/'work/actors_new.yml').write_text(new); (P/'work/near').mkdir(exist_ok=True); (P/'work/near/actors_rows.patch').write_text(''.join(difflib.unified_diff(text.splitlines(True),new.splitlines(True),'a/'+path,'b/'+path)))

# levels.sh: the lighter distance levels of 25 December 2026, as settings for lods.py. Source it, then run build.sh (or lods.py itself with LOD_SRC). KEEP: these parts take the triangles of work/lod (the levels of 24 December).
F3='"front":[[[0,[0,3,6]],[3,[0,3,6]]],[[3,[0,3,6]],[5,[0,1,3,5,6]]],[[5,[1,3,5]],[7,[1,2,3,4,5]]],[[7,[2,4]],[8,[2,4]]],[[8,[2,4]],[9,[3]]]]'
F2='"front":[[[0,[0,3,6]],[1,[0,3,6]]],[[1,[0,3,6]],[2,[0,3,6]]],[[2,[0,3,6]],[3,[0,3,6]]],[[3,[0,3,6]],[4,[0,3,6]]],[[4,[0,3,6]],[5,[0,1,3,5,6]]],[[5,[1,3,5]],[6,[1,3,5]]],[[6,[1,3,5]],[7,[1,2,3,4,5]]],[[7,[2,4]],[8,[2,4]]],[[8,[2,4]],[9,[3]]]]'
H=Mask,Eye,Ray0,Ray1,Ray2,Ray3,Collar,Cap,Skin
export LOD_SET=LOD1=3500,LOD2=1595,LOD3=875,S0=1200,S1=1000,S2=600,S3=350 LOD_KEEP="LOD1:$H;LOD2:$H,Bodice,Shoe;LOD3:$H,Shoe" LOD_TWIN=LOD1 LOD_LIKE=LOD3:LOD2:Ray0 LOD_TIPS=LOD2,LOD3,S0,S1,S2,S3 LOD_LIT=LOD1:Skirt LOD_LINED=.52 LOD_GAIN="LOD1:Skirt=1.5;LOD2:Arm=8;LOD3:Arm=6"
export LOD_GRID='{"LOD2":{"rows":[0,3,5,7,10,12],"inner":7,"cuff":[0,2,4,6,8,10],"mantle":[[0,1,3,5,7,9],[0,4,9,14,18,23,28,32]],'$F2'},"LOD3":{"rows":[0,4,7,10,12],"inner":7,"cuff":[0,3,6,9],"mantle":[[0,2,5,9],[0,6,11,16,21,26,32]],'$F3'}}'

"""Paint sets of the wraiths: one part and one view per picture. look = which wraith's outline (torn a/b, whole c). A view is an azimuth (0 = front, 90 = his left side) or (azimuth, elevation)."""
import numpy as np
HEAD=('Skull','Ear','Socket','Nose','Mouth','Throat','Hair','Underhair');FACE=('Skull','Ear','Socket','Nose','Mouth')
S=lambda items,views,look,col:dict(items=items,views={k:x if isinstance(x,tuple) else (x,0) for k,x in views.items()},look=look,col=col)
BROWN=(.46,.39,.31);PALE=(.74,.72,.70);RUST=(.62,.40,.30);WOOLC=(.52,.50,.47)
SIDES=dict(front=0,left=90,back=180,right=-90)
SETS=dict(
    faceAB=S(FACE,dict(front=0,left=90,right=-90,back=(180,10),top=(0,75)),'b',BROWN),
    faceC =S(FACE,dict(front=0,left=90,right=-90,top=(0,75)),'c',PALE),
    chestAB=S(('Throat','Chest'),dict(front=0,left=65,right=-65),'a',RUST),
    chestC=S(('Throat','ChestC'),dict(front=0,left=65,right=-65),'c',PALE),
    neckB =S(('Throat',),dict(back=180),'b',BROWN),
    collarA=S(('CollarA',),dict(front=(0,30),left=(90,40),right=(-90,40),back=(180,45)),'a',(.44,.30,.24)),
    collarB=S(('CollarB','StandB'),dict(front=(0,25),top=(0,80),left=(90,15),right=(-90,15),back=(180,20)),'b',(.42,.42,.70)),
    collarC=S(('CollarC',),dict(front=(0,30),left=(90,45),right=(-90,45),back=(180,50)),'c',(.24,.24,.25)),
    crown =S(('Crown','Stud'),dict(front=(0,8),left=(90,8),right=(-90,8),back=(180,8)),'c',(.50,.52,.55)),
    wrapC =S(('Wrap','VFray'),SIDES,'c',WOOLC),
    sleeveLC=S(('LSleeve','LFray','LCuff','LTails'),dict(front=0,out=90,back=180,inn=-90),'c',WOOLC),
    sleeveRC=S(('RSleeve','RFray','RCuff','RTails'),dict(front=0,out=-90,back=180,inn=90),'c',WOOLC),
    skirtC=S(('Skirt',),SIDES,'c',WOOLC),
    hemC  =S(('Skirt',),SIDES,'c',WOOLC))
CROP=dict(hemC=(-9,.42),skirtC=(.28,9))
BAND=.150                                          # C: height of the brown hem band, m
def brown_c(lab,p):
    """C: brown cloth: sleeves from the elbow down, and the band at the hem. + = brown, metres to the edge"""
    s=np.char.find(np.asarray(lab).astype(str),'Sleeve')>=0;end=np.isin(lab,['LCuff','RCuff','LTails','RTails','LFray','RFray','LInside','RInside']);x,y,z=p[...,0],p[...,1],p[...,2]
    return np.where(end,1.,np.where(s,1.172-.45*y+.006*np.sin(40*y+30*x)-z,np.where(np.isin(lab,['Skirt','Under']),BAND+.004*np.sin(9*np.arctan2(x,-y))-z,-1.)))
def axes(az,el):a,e=np.radians([az,el]);return np.array([np.sin(a)*np.cos(e),-np.cos(a)*np.cos(e),np.sin(e)])

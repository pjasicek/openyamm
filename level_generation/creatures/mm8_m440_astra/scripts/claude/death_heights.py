import sys; sys.path.insert(0,'/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m440_astra/scripts/claude')
from posed import *
d=dict(np.load(P/'work/c/M440.npz',allow_pickle=True)); part=d['parts'].astype(str); G={'head':['Helmet','Crest','Face','Crest stud','Cross band','Band stud','Rim stud'],'horn':['Horn'],'handL':['PalmL']+['DigitL%d'%i for i in range(5)],'handR':['PalmR']+['DigitR%d'%i for i in range(5)],'armL':['ArmL'],'armR':['ArmR'],'pelt':['Bicep pelt'],'skirt':['Skirt'],'belt':['Belt'],'barrel':['Barrel','Hips'],'vest':['Vest'],'legL':['LegL'],'legR':['LegR'],'footL':['FootL','ToesL'],'footR':['FootR','ToesR'],'shin':['Shin pelt'],'greave':['Greave']}
print(sorted(set(part))); print('  k '+' '.join(f'{g:>6s}' for g in G)+'   club')
for i in list(range(28,60,2))+list(range(60,88,3)):
    v=pose(d,'Death',i)[:,1]; print(f'{i:3d} '+' '.join(f'{v[np.isin(part,q)].min():6.0f}' for q in G.values())+f' {club("Death",i)[0][:,1].min():6.0f}')

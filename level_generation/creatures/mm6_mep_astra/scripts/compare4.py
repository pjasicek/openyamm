"""Equal pose, camera and framing. Measure binary silhouettes and common-area RGB error."""
from inputs import *
from clay import bg,plate
w=work/'s4'
o=out/'s4'
poses=['a_pose_Standing_0_0','b_pose_Attack_63_33','c_pose_Walk2_14_-51','a_pose_Cast_60_140']
close=['a_face_0','a_face_-36','a_grip','c_hand','a_feet','c_heel','a_trim','a_nape','a_armed']
def read(name,level,key,px=450):
    im=Image.open(w/f'{name}/lit{level}/{key}.png').convert('RGBA')
    if px!=450:im=im.resize((round(522*px/450),)*2,Image.Resampling.LANCZOS)
    return im
def compare(ref,im):
    a,b=[np.array(x,dtype=float) for x in (ref,im)]
    x,y=a[...,3]>=128,b[...,3]>=128
    return [round(100*(x^y).sum()/(x|y).sum(),4),round(abs(a[x&y,:3]-b[x&y,:3]).mean(),4)]
def measure(names,level=0):
    metrics={}
    for name in names:
        stats={}
        for size in ([450,180,72] if level==0 else [[450],[180],[72]][level-1]):
            e=[compare(read('full' if not level else '10300',0,p,size),read(name,level,p,size)) for p in poses]
            stats[str(size)]=dict(zip(poses,e))
            print(name,level,size,'mean',np.round(np.mean(e,0),3),'worst',np.max(e,0))
        if not level:
            e=[compare(read('full',0,p),read(name,0,p)) for p in close]
            stats['close']=dict(zip(close,e))
            print('close',np.round(np.array(e).T,3))
        metrics[name]=stats
    (o/f'scores{level}.json').write_text(json.dumps(metrics,indent=2))
if __name__=='__main__':
    if 'far' in sys.argv:
        for i in [1,2,3]:measure(['light','standard','final','plus'],i)
    else:measure(['10750','10300','9750'])

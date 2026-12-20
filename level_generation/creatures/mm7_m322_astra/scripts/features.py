"""Hand picks on the supplied 1254 square portraits. _R is her right."""
from clay import *
points={
6:dict(inner=(690,514),outer=(792,493),lid_top=(739,476),lid_low=(739,516),eye=(739,495),
       crease=(739,469),brow_inner=(678,470),brow=(779,430),brow_end=(819,446),bridge=(664,506),
       inner_R=(577,513),outer_R=(474,494),lid_top_R=(527,476),lid_low_R=(528,516),eye_R=(528,495),
       crease_R=(528,470),brow_inner_R=(596,470),brow_R=(491,430),brow_end_R=(446,450),bridge_R=(604,503),
       nose=(634,624),alar=(685,630),alar_R=(583,629),nostril=(657,635),nostril_R=(609,635),
       columella=(635,650),philtrum=(634,671),lip_top=(633,692),cupid=(654,687),cupid_R=(615,687),
       seam=(634,715),lower=(634,739),lip_bottom=(634,754),corner=(706,719),corner_R=(558,719),
       cheek=(792,570),cheek_R=(475,570),jaw=(801,724),jaw_R=(453,724),chin=(633,848),
       ear_top=(982,390),ear_bottom=(841,625),ear_top_R=(272,391),ear_bottom_R=(406,626)),
7:dict(inner_R=(753,471),outer_R=(673,458),lid_top_R=(717,442),lid_low_R=(716,474),eye_R=(717,459),
       crease_R=(715,437),brow_inner_R=(785,433),brow_R=(697,402),brow_end_R=(639,424),
       inner=(834,474),outer=(905,459),lid_top=(868,447),lid_low=(867,478),eye=(868,463),
       brow=(899,406),brow_inner=(839,437),bridge_R=(769,466),root=(792,464),
       nose=(840,556),alar_R=(766,567),nostril_R=(797,570),columella=(814,583),philtrum=(813,599),
       lip_top=(813,618),cupid_R=(800,614),upper=(825,624),seam=(814,636),corner_R=(733,639),
       lip_bottom=(804,667),cheek_R=(678,515),jaw_R=(570,642),chin=(777,745),chin_tip=(816,718),
       ear_top_R=(390,373),ear_bottom_R=(527,574),helix_R=(462,489)),
10:dict(outer_R=(866,454),lid_top_R=(902,440),lid_low_R=(902,475),eye_R=(904,456),
        crease_R=(902,432),brow_inner_R=(963,423),brow_R=(903,390),brow_end_R=(831,415),
        browbone=(986,397),radix=(978,434),root=(970,461),dorsum=(998,510),supratip=(1024,546),
        nose=(1027,561),wing_R=(982,562),alar_R=(940,579),nostril_R=(966,573),columella=(983,596),
        philtrum=(982,617),lip_top=(986,630),upper=(989,639),lower=(978,674),seam=(978,652),
        corner_R=(918,656),lip_bottom=(960,686),sulcus=(955,702),jaw_R=(676,669),
        chin_tip=(958,744),chin=(912,775),jaw_neck=(813,760),ear_top_R=(470,381),
        ear_bottom_R=(633,595),helix_R=(535,493),helix_front_R=(616,436),tragus_R=(631,504),
        antihelix_R=(579,521),fork_R=(600,469))}
heights={6:791,7:643,10:717}

def positions(i):
    q,b=bust(i)
    return {k:q[marks[k],:2] for k in points[i]}

if __name__=='__main__':
    data={}
    for i,targets in points.items():
        seen=positions(i)
        src=master(i)
        base=Image.new('RGB',src.size,(43,51,61))
        base.paste(src,mask=src.getchannel('A'))
        dr=ImageDraw.Draw(base)
        q,b=bust(i)
        # Outline actual mesh material boundaries on the master, including the entire lid margin.
        edges={}
        for tag,tri in zip(tags,T):
            for a,c in zip(tri,tri[[1,2,0]]):
                key=tuple(sorted((a,c)))
                if key in edges and set((tag,edges[key]))&{'Brow','Lash','Eye','Lip','Limbus','Iris'} and tag!=edges[key]:
                    if V[a,1]<-45 and (i!=10 or V[a,0]<=0):
                        dr.line([tuple(x) for x in q[[a,c],:2]],'#fbc04a',2)
                edges[key]=tag
        _,depth=draw(q,T,*src.size,ss=2)
        errors={}
        for k,(x,y) in targets.items():
            a,c=seen[k]
            d=100*np.linalg.norm(seen[k]-[x,y])/heights[i]
            # Require visible surface at the pick, within one output pixel and 1.5 mm depth.
            row,col=round(c*2),round(a*2)
            delta=np.min(abs(depth[row-2:row+2,col-2:col+2]-q[marks[k],2]))
            visible=bool(delta<=1.5)
            errors[k]=dict(visible=visible,master=[x,y],surface=seen[k].round(2).tolist(),error_pct=round(float(d),4))
            if not visible: continue
            dr.line([(x-5,y),(x+5,y)],'#ff5846',3)
            dr.line([(x,y-5),(x,y+5)],'#ff5846',3)
            dr.ellipse((a-5,c-5,a+5,c+5),outline='#19f5d2',width=2)
        print(i,sum(e['visible'] for e in errors.values()),'visible landmarks')
        data[i]=errors
        base.save(out/f'features_{i:02d}.png')
    (out/'landmarks.json').write_text(json.dumps(data,indent=2))

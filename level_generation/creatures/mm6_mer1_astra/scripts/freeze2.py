"""Claude round: UVs for the near model (Blender). freeze2.py -- <Head|Body|Club> -> work/uv2/<set>.npz (v, f, uv v-down, lab part, mat material, ids triangle of the exported mesh, orig vertex, hid).
Hidden surfaces (lining far up, end caps, wrists inside the sleeves, legs under the skirt) get a third of the scale, the face more."""
import sys,bpy,json,numpy as np
from pathlib import Path
P=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(P.parent/'claude_shared'))
import uv_atlas
bpy.ops.wm.read_factory_settings(use_empty=True)
HEAD=['Face','Crop','Cap','LEye','REye']; raw,parts=json.loads((P/'work/mesh.json').read_text())
F_=dict(Face=1.0,LEye=1.25,REye=1.25,Crop=.72,Cap=.62,R_Palm=1.55,L_Palm=1.55,Buckle=1.35,Tail=1.15,Belt=1.05,Purse=1.2,Flap=1.2,Latch=1.35,Stud=1.2,Loop=1.1,Collar=1.1,Binding=1.15,Hidden=.38)
F_['Tab-1']=F_['Tab1']=1.2
import os; ROUNDS=dict(x.split('=') for x in os.environ.get('ROUNDS','').split(',') if x); OUTD=os.environ.get('OUTD','uv2')      # ROUNDS=Head=2: fewer joined charts, they pack better
SIZE=dict(Head=1024,Body=2048,Club=512)
def hidden(k,v,f,m,lens):
    c=v[f].mean(1); h=np.zeros(len(f),bool)
    if k=='Robe': h=(m=='Lining')&(c[:,2]>390)
    elif k.endswith('Boot'): h=(c[:,2]>430)|(c[:,2]<9)
    elif k.endswith('Palm'): h=c[:,2]>945
    elif k=='Doublet': h=lens
    elif k=='Belt':
        r=np.hypot(v[:,0],v[:,1]+27)[f]; n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); h=(n[:,0]*c[:,0]+n[:,1]*(c[:,1]+27))<-.5*np.linalg.norm(n,axis=1)*np.hypot(c[:,0],c[:,1]+27)
    elif k=='Face': h=(c[:,2]<1405)
    elif k in('Collar','Binding'): n=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]); h=(n[:,2]<-.6*np.linalg.norm(n,axis=1))&(c[:,2]<1450)
    return h
PART=uv_atlas._partuv
def face_first(obj,pos,tri,thr):
    """stop C2: the front of the face is ONE chart. The automatic charts ran a border up the middle of the forehead, beside the nose and through the corner of the mouth, and the brows were painted on two sides of it. Borders now: in front of the ears and down the neck below them; nape, ears, band and crown of the cap have their own."""
    res=PART(obj,pos,tri,thr); c=pos[tri].mean(1); g=lambda n:np.array([any(q.group==obj.vertex_groups[n].index for q in v.groups) for v in obj.data.vertices])[tri].all(1)
    sk=g('Face')|(g('Hidden') if 'Hidden' in obj.vertex_groups else False); ch=res['chart'].copy(); old=ch.copy(); ear=np.zeros(len(tri),bool)
    for s in(-1,1): ear|=(c[:,0]*s>.0865)&(c[:,1]>-.040)&(c[:,1]<.030)&(c[:,2]>1.560)&(c[:,2]<1.650)
    n=ch.max()+1; lab=np.full(len(tri),-1); lab[sk]=1; lab[sk&(c[:,1]<-.048)]=0
    for i,s in((2,-1),(3,1)): lab[sk&ear&(c[:,0]*s>0)]=i
    cp=g('Cap'); p_=pos[tri]; nz=np.cross(p_[:,1]-p_[:,0],p_[:,2]-p_[:,0]); nz=nz[:,2]/np.linalg.norm(nz,axis=1); M_=mat; lab[cp]=np.where(M_[cp]=='Cap',5,4); lab[cp&(M_!='Cap')&(nz<-.8)&(np.hypot(c[:,0],c[:,1]+.04)<.075)]=6      # the cap: band as a strip opened at its own joint behind, crown, inside
    for _ in range(6):                                     # ragged single teeth join their neighbours
        E={}
        for f_,t in enumerate(tri):
            for k in range(3): E.setdefault(tuple(sorted((t[k],t[(k+1)%3]))),[]).append(f_)
        nb=[[] for _ in tri]
        for v in E.values():
            if len(v)==2: nb[v[0]].append(v[1]); nb[v[1]].append(v[0])
        for f_ in np.flatnonzero(lab>=0):
            q=[lab[x] for x in nb[f_] if lab[x]>=0 and (lab[x]>3)==(lab[f_]>3)]
            for z in set(q):
                if z!=lab[f_] and q.count(z)>=2: lab[f_]=z
    me=bpy.data.meshes.new('t'); k=np.flatnonzero(lab>=0); u,ix=np.unique(tri[k],return_inverse=True); me.from_pydata(pos[u].tolist(),[],ix.reshape(-1,3).tolist()); ob=bpy.data.objects.new('t',me); bpy.context.scene.collection.objects.link(ob); T=ix.reshape(-1,3); E={}
    for f_,t in enumerate(T):
        for j in range(3): E.setdefault(tuple(sorted((int(t[j]),int(t[(j+1)%3])))),[]).append(f_)
    P3=pos[u]
    for e in me.edges:
        v=E[tuple(sorted(e.vertices))]; a_,b_=(P3[i] for i in e.vertices); back=len(v)==2 and all(lab[k[x]]==1 for x in v) and False; back=back or (len(v)==2 and all(lab[k[x]]==4 for x in v) and max(abs(a_[0]),abs(b_[0]))<2e-3 and min(a_[1],b_[1])>0); e.use_seam=bool(len(v)<2 or lab[k[v[0]]]!=lab[k[v[1]]] or back)
    act=bpy.context.view_layer.objects.active; bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active=ob; ob.select_set(True); me.uv_layers.new(name='U'); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.unwrap(method='MINIMUM_STRETCH',fill_holes=True,correct_aspect=False,margin=0.); bpy.ops.object.mode_set(mode='OBJECT'); uv=np.empty(len(me.loops)*2,'f4'); me.uv_layers['U'].data.foreach_get('uv',uv); uv=uv.reshape(-1,3,2); uvs=res['uv'].copy()
    for z in range(7):
        m=lab[k]==z; q=uv[m].astype(float); p3=pos[tri[k[m]]]; ar=np.linalg.norm(np.cross(p3[:,1]-p3[:,0],p3[:,2]-p3[:,0]),axis=1)/2; q*=np.sqrt(ar.sum()/max(np.abs(uv_atlas._signed(q)).sum(),1e-12)); d,fl=uv_atlas._overlap(q); print('FACE chart',z,'faces',int(m.sum()),'stretch p90',round(float(uv_atlas._stretch_ratio(q,p3,ar)),2),'edge',round(float(uv_atlas._edge_stretch(q,p3)),1),'overlap',round(float(d),4),'flipped',round(float(fl),4),flush=True); uvs[k[m]]=q; ch[k[m]]=n+z
    bpy.data.objects.remove(ob); bpy.context.view_layer.objects.active=act; act.select_set(True); res['uv'],res['chart']=uvs,ch; return res
for key in sys.argv[sys.argv.index('--')+1:]:
    V,F,lab,mat,hid,ids,o,t=[],[],[],[],[],[],0,0
    for k,v,f,m,*_ in (parts[-1:] if key=='Club' else parts[:-1]):
        v,f,m=np.array(v,float),np.array(f,int),np.array(m)
        if key=='Club' or (k in HEAD)==(key=='Head'):
            deg=np.bincount(f.ravel(),minlength=len(v)); fan=np.zeros(len(f),bool)
            if k=='Doublet':
                for i in np.flatnonzero(deg>=12): fan|=(f==i).any(1)&(np.ptp(v[f],axis=1).max(1)>0)&(((v[i,2]<960)&(abs(v[i,0])<200))|(abs(v[i,0])>330)|(v[i,2]>1400))
            V.append(v/1000); F.append(f+o); lab+=[k]*len(f); mat+=list(m); hid.append(hidden(k,v,f,m,fan)); ids+=list(range(t,t+len(f))); o+=len(v)
        t+=len(f)
    V,F,lab,mat,hid=np.vstack(V),np.vstack(F),np.array(lab),np.array(mat),np.concatenate(hid); print(key,'hidden share of triangles',hid.mean().round(3),{k:int(hid[lab==k].sum()) for k in np.unique(lab)})
    if key=='Club':                                        # one long chart fills a quarter of the square: three sections that can lie side by side
        sec=np.digitize(V[F,2].mean(1),[.10,.27]); pr,ix=np.unique(np.c_[F.ravel(),np.repeat(sec,3)],axis=0,return_inverse=True); V=V[pr[:,0]]; F=ix.reshape(-1,3)
    me=bpy.data.meshes.new(key); me.from_pydata(V.tolist(),[],F.tolist()); ob=bpy.data.objects.new(key,me); bpy.context.scene.collection.objects.link(ob); bpy.context.view_layer.objects.active=ob; ob.select_set(True)
    hv=np.zeros(len(V),bool); hv[np.unique(F[hid])]=True; hv[np.unique(F[~hid])]=False; vl=np.empty(len(V),'U12'); vl[F.ravel()]=np.repeat(lab,3); vl[hv]='Hidden'
    if key=='Club': vl[:]='Club'
    for l in np.unique(vl): ob.vertex_groups.new(name=l).add(np.flatnonzero(vl==l).tolist(),1.,'REPLACE')
    uv_atlas._partuv=face_first if key=='Head' and not os.environ.get('AUTO') else PART
    rep=uv_atlas.unwrap(ob,size=SIZE[key],margin_px=2 if key!='Club' else 1,group_factors={l:F_.get(l,1.) for l in np.unique(vl)},cut_closed=True,weld=0,sparrow_runs=3,sparrow_seconds=60,seam_rounds=int(ROUNDS.get(key,6)))
    print(key,'USE',rep['use'],'charts',rep['charts'],'fallbacks',rep['fallbacks'],flush=True)
    assert np.array_equal(F,np.array([p.vertices[:] for p in me.polygons]))
    uv=np.empty(len(me.loops)*2,'f4'); me.uv_layers.active.data.foreach_get('uv',uv); uv=uv.reshape(-1,3,2); uv[:,:,1]=1-uv[:,:,1]; assert np.isfinite(uv).all()
    np.savez(P/f'work/{OUTD}/{key}.npz',v=V,f=F,uv=uv,lab=lab,mat=mat,hid=hid,ids=np.array(ids),size=SIZE[key]); bpy.data.objects.remove(ob)

"""Switch pairs use the same pose, projection and pixel scale on both sides."""
from studio import *
poses=[('Standing',0,0),('Standing',0,-90),('Standing',0,180),('Attack',16,-90),('Jog',10,35),('Death',29,-90)]
chart=[]
for shadow in [False,True]:
    for j in (1,2,3):
        l=j+(4 if shadow else 0)
        px=([256,192,64] if shadow else [500,200,80])[j-1]
        rows=[]
        for i,(c,k,az) in enumerate(poses):
            ortho=np.array(fast.view_axes(az,8))
            near=scene(world(c),k)[0]
            box=near@ortho.T
            at=((box.min(0)+box.max(0))/2)@ortho
            diag=np.linalg.norm(np.ptp(near[:len(body.V)],axis=0))
            size=np.ptp(box[:,:2],axis=0).max()*1.08
            h=int(np.ceil(px*size/diag))
            pair=[]
            for layer in (l-1,l):
                im=view(c,k,layer,az,8,h=h,at=at,size=h*diag/px,row=i,ss=2)
                pair.append(im)
            if not i:
                q=Image.new('RGB',(max(h*2,220),h+30),bg)
                for b,img in enumerate(pair):q.paste(img,(b*h,30))
                chart.append(label(q,f'{"Shadow" if shadow else "LOD"} {j-1} / {j}     {px} px'))
            if not shadow:
                if i%2==0:rows.append([])
                rows[-1].extend([label(view(c,k,q,az,8,h=360,at=at,size=size,row=i),f'{q}   {c}  {k}   /  {439+i}') for q in (l-1,l)])
        if not shadow:
            sheet(rows,f'LOD{l}')
sheet([chart[:3],chart[3:]],'switch')
sheet([[label(view(c,k,q,az,8,h=330),f'Shadow {q-4}') for q in range(4,8)] for c,k,az in [poses[0],poses[3],poses[4],poses[5]]],'shadows')
# Compare the curved knife and the shaft in broadside, separately from the guard.
M=world('Standing')['Sword'][0]
at=C@(M[:3,:3]@[.426,.087,0]+M[:3,3])
for shadow in [False,True]:
    rows=[]
    for j in [1,2,3]:
        l=j+(4 if shadow else 0)
        px=([256,192,64] if shadow else [500,200,80])[j-1]
        nameset='shadow' if shadow else 'LOD'
        row=[]
        for layer in [l-1,l]:
            shot=view(level=layer,at=at,size=1.28,h=580,only='bill')
            row.append(label(shot.crop((0,60,580,520)),f'{nameset} {layer%4}'))
        for layer in [l-1,l]:
            h=int(np.ceil(px*1.28/np.linalg.norm(np.ptp(pv,axis=0))))
            q=Image.new('RGB',(h,460),bg)
            im=view(level=layer,at=at,size=1.28,h=h,only='bill')
            q.paste(im,(0,(460-h)//2))
            row.append(label(q,str(px)))
        rows.append(row)
    sheet(rows,'billShadows' if shadow else 'billLevels')

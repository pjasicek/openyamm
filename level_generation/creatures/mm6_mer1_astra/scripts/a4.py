from boards import *
rows=[]
for role in ['Attack','Hit','Death']:
    M=matrices(role)
    for k in sorted(set(range(0,len(M),5))|set({'Attack':[24,36],'Hit':[7,11],'Death':[]}[role])):
        m=M[k]
        at=(joint(m,'R_UpperArm')+joint(m,'L_UpperArm'))*.0005
        w=scene(m)
        row=Image.new('RGB',(960,202),(26,27,30))
        for i,angle in enumerate([0,35,325]):
            row.paste(pic(draw(w,angle,res=180,ss=1,at=at,wh=320/180,size=.568)),(i*320,22))
            ImageDraw.Draw(row).text((i*320+4,2),f'{role} {k}    {angle}°',font=font(15),fill='wheat')
        rows.append(row)
n=(len(rows)+1)//2
im=Image.new('RGB',(1920,202*n))
for i,row in enumerate(rows):im.paste(row,((i//n)*960,(i%n)*202))
im.save(A/'a4_shoulder.png')
for i in range(0,len(rows),9):
    im=Image.new('RGB',(960,202*min(9,len(rows)-i)))
    for j,row in enumerate(rows[i:i+9]):im.paste(row,(0,202*j))
    im.save(P/f'work/tmp/roll{i}.jpg',quality=93)
im=Image.new('RGB',(1040,780),BG)
for i,angle in enumerate([0,35,90,150]):
    im.paste(pic(rast.view(B*.001,D,wood,az=angle,at=(0,0,.18),size=.59,res=780,ss=2,wh=1/3)).transpose(Image.Transpose.FLIP_TOP_BOTTOM),(i*260,0))
im.save(A/'a4_club.png')

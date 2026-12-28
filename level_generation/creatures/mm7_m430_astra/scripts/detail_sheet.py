from boards import cap,Image,B,P
sheet=Image.new('RGB',(3264,704+29+2*(740+58)+692+58),'#1b222b')
y=0
for row in [(0,1,2,3),(4,5),(6,7),(8,9)]:
    cursor=0
    for i in row:
        for h in (1,0):
            path=P/f'work/film/{i}_{h}.png'
            name=['Front','Right','Profile','Back','Front   /   1 m','45°   /   1 m','Profile   /   1 m','Back   /   1 m','Open hand','Reverse grip'][i]
            image=cap(Image.open(path).convert('RGB'),name+('    /    Sculpt' if h else '    /    GLB'))
            sheet.paste(image,(cursor,y));cursor+=image.width
            path.unlink()
    y+=image.height
assert y==sheet.height
sheet.save(B/'detailed.png')
sheet.crop((0,733,3264,733+2*798)).save(B/'a4_head.png')

source $(dirname $0)/env.sh      # c_dead.sh: the corpse from six sides, close
B strip.py $P/work/tmp/dead1.png zoom=.62,1.9,.22 Dead:left:0,.5 Dead:right:0,.5 Dead:tq:0,.5 | grep -i error; B strip.py $P/work/tmp/dead2.png zoom=.62,1.9,.22 Dead:back:0,.5 Dead:backr:0,.5 Dead:front:0,.5 | grep -i error
python3 - $P <<'E2'
import sys; from PIL import Image
T=sys.argv[1]+'/work/tmp/'; a,b=[Image.open(T+f'dead{i}.png').convert('RGB') for i in (1,2)]; s=Image.new('RGB',(a.width+b.width,max(a.height,b.height))); s.paste(a,(0,0)); s.paste(b,(a.width,0)); s.save(sys.argv[1]+'/review/b_dead.png'); print(s.size)
E2

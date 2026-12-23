# all pictures by the CPU, the boards, and the names of those that are still old
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m190_opus; touch $P/work/tmp/soft.stamp
$P/../opus_wave/heavy3.sh 8 bash $P/scripts/c_soft.sh
cat > $P/work/tmp/holesheet.py <<'PY'
from PIL import Image
P='/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m190_opus/'
o=Image.new('RGB',(2800,1400))
for k in range(8): o.paste(Image.open(P+f'work/tmp/hole_{k}.png').convert('RGB'),(700*(k%4),700*(k//4)))
o.save(P+'review/holes.png')
PY
python3 $P/work/tmp/holesheet.py; cd $P; python3 scripts/compose_a.py; python3 work/tmp/crop1.py
echo "OLD PICTURES:"; find $P/review $P/work/tmp -maxdepth 1 \( -name 'stopa_*.png' -o -name 'hole_?.png' -o -name armpits.png -o -name skirt_check.png -o -name head_high.png -o -name silhouette.png -o -name grip_body.png \) ! -newer $P/work/tmp/soft.stamp
grep -h "rror" $P/work/logs/stopa.log $P/work/logs/skirtview.log | head -4

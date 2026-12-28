# one board per point of review/final/lead_answer_C1b.md, grey model, into review/claude/c2grey
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m440_astra; C=$P/scripts/claude; O=$P/review/claude/c2grey; M=$P/work/c/M440.npz; export OMP_NUM_THREADS=2; mkdir -p $O
S="club=0 size=700x600 cols=4 on=B_Pelvis"
python3 $C/shots.py $M $O/1_nothing_comes_through.png $S width=800 off=0,-90,0 Walking:f8:0 Walking:f22:0 Walking:f22:-60 Walking:f50:0 Sprint:f8:0 Sprint:f14:-30 Sprint:f17:90 Sprint:f30:20 Jog:f10:0 Running:f12:-30 Running:f30:30 Attack:f30:20 Attack:f45:0 Attack:f57:-50:10 Attack:f67:0 Attack:f67:-60 &
python3 $C/shots.py $M $O/2_hem_on_the_thighs.png $S width=740 off=0,-110,0 Standing:f0:0 Standing:f0:35 Standing:f0:-35 Standing:f0:-70 Hit:f17:0 Fidget:f70:0 Walking:f0:0 Death:f20:0 &
python3 $C/shots.py $M $O/3_hips_from_behind.png $S width=900 off=0,-60,0 Standing:f0:180 Standing:f0:150 Standing:f0:-150 Standing:f0:90 Hit:f17:180 Walking:f22:90 Walking:f22:180 Walking:f50:-90 Sprint:f17:90 Sprint:f17:180 Sprint:f36:-90 Attack:f57:90 & wait
python3 $C/shots.py $M $O/4_loincloth.png $S width=800 off=0,-60,0 Standing:f0:0 Walking:f22:0 Walking:f22:90 Attack:f57:0 Death:f22:0 Death:f30:0 Death:f36:-50 Death:f40:50 Death:f44:0 Death:f52:-50:20 Death:f60:20:30 Dead:0:0:40 &
python3 $C/shots.py $M $O/5_helmet_rim_in_the_hit.png club=0 size=700x620 width=560 cols=4 on=B_Neck off=0,40,40 Standing:f0:90 Standing:f0:150 Hit:f9:90 Hit:f9:150 Hit:f11:90 Hit:f11:150 Hit:f11:-150 Hit:f11:180 Hit:f13:90 Hit:f13:150 Hit:f17:90 Hit:f17:150 &
python3 $C/shots.py $M $O/6_death_on_the_floor.png size=900x520 width=1900 cols=3 on=B_Spine2 Death:f34:90 Death:f40:90 Death:f44:90 Death:f48:90 Death:f60:90 Dead:0:90 &
python3 $C/beside.py $O/7_front_beside_the_sprite.png -450,450,0,1480 0 k=.95 & wait

source $(dirname $0)/env.sh      # close films: head and beard, sleeve and shoulder blade, belt and skirt
B strip.py $P/review/f_head.png on=B_Spine1 zoom=.62,.62,.20 Attack:left:.13,.3,.43,.5,.57,.63,.7,.93 Attack:tq:.13,.3,.43,.5,.57,.63,.7,.93 Hit:left:.1,.17,.23,.3,.37,.45,.53,.6 Death:left:.2,.3,.4,.5,.6,.7,.9,1.5 | grep -i error
B strip.py $P/review/f_sleeve.png on=B_Spine1 zoom=.62,.72,.12 Attack:front:.13,.23,.33,.43,.53,.57,.63,.7 Attack:right:.13,.23,.33,.43,.53,.57,.63,.7 Attack:backr:.13,.23,.33,.43,.53,.57,.63,.7 Attack:back:.13,.23,.33,.43,.53,.57,.63,.7 | grep -i error
exit 0

#!/usr/bin/env bash
# stopb.sh: the sheets of review/stopB from the final game pictures in review/ingame
set -e; P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_ske_opus; I=$P/review/ingame; B=$P/review/stopB; T=$P/work/tmp
convert \( $I/before/01-close.png -crop 1500x700+0+200 +repage \) \( $I/day/01-close.png -crop 1500x700+0+200 +repage \) \( $P/review/lead_native/stand.png -resize 1500x \) -append $B/1_day_installed_new_sprite.png
y=(0 245 260 235); for k in 1 2 3; do convert $I/face/0$k-face_$k.png -crop 170x230+718+${y[$k]} +repage -resize 350% $T/s_d$k.png; convert $I/darkface/0$k-face_$k.png -crop 170x230+715+$((y[k]-10)) +repage -resize 350% $T/s_n$k.png; done
convert \( $T/s_d1.png $T/s_d2.png $T/s_d3.png +append \) \( $T/s_n1.png $T/s_n2.png $T/s_n3.png +append \) -append $B/2_heads_1m_day_and_tomb.png
convert $I/look/look_01.png $I/look/look_04.png -append $B/3_attack_in_game.png; cp $I/back/01-close.png $B/4_back.png; cp $I/dark/01-close.png $B/5_tomb.png; cp $I/side/01-close.png $B/6_cutlass_side.png
convert \( $I/eyes_3m/02-face_2.png -crop 1500x330+50+220 +repage \) \( $I/eyes_5m/02-face_2.png -crop 750x165+425+320 +repage -resize 200% \) \( $I/eyes_10m/02-face_2.png -crop 375x83+612+390 +repage -filter point -resize 400% \) -append $B/7_eyes_3_5_10_m.png
[[ -f $B/native_head.png ]] || convert $B/8_head_sprite_size.png -crop 250x352+0+0 +repage $B/native_head.png      # the sprite's head, cut once from the first sheet 8
convert $I/eyes_3m/02-face_2.png -crop 92x101+752+297 +repage $T/s_h.png; convert $B/native_head.png \( $T/s_h.png -filter box -resize 42% -filter point -resize 320x352! \) \( $T/s_h.png -filter point -resize 320x352! \) +append $B/8_head_sprite_size.png

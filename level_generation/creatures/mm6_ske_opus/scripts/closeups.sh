#!/usr/bin/env bash
# closeups.sh <out dir relative to P> [clip:frame]: grip from four sides, free hand, head from six sides, feet -> grip.png hand.png head.png feet.png (MODE=grey by default, MODE= for colour)
D="$(cd "$(dirname "$0")" && pwd)"; P="$D/.."; O="$P/$1"; T="${2:-Standing:0}"; G="$P/work/tools/export/ske.glb"; H="$P/export/mm6_ske_sword_opus.glb=Sword"; S="$P/../opus_wave/leadg_stills.sh"
export MODE=${MODE-grey} SIZE=${SIZE:-640}
"$S" "$G" "$O/c" "$T" "g1=-20:20:B_R_Hand:.24,g2=-110:10:B_R_Hand:.24,g3=70:10:B_R_Hand:.24,g4=180:-20:B_R_Hand:.24,h1=0:0:B_L_Hand:.28,h2=-60:0:B_L_Hand:.28,h3=180:20:B_L_Hand:.28,h4=20:60:B_L_Hand:.28,k1=0:0:B_Head:.27,k2=40:0:B_Head:.27,k3=90:0:B_Head:.27,k4=-90:0:B_Head:.27,k5=180:0:B_Head:.27,k6=0:80:B_Head:.27,k7=30:-35:B_Head:.27,k8=0:-20:B_Head:.27,f1=20:15:B_L_Foot:.32,f2=100:10:B_L_Foot:.32,f3=200:20:B_L_Foot:.32,f4=20:75:B_L_Foot:.32" "$H" || exit 1
for r in g:grip h:hand f:feet; do convert "$O"/c/${r%:*}[1-4].png +append "$O/${r#*:}.png"; done
convert \( "$O"/c/k[1-4].png +append \) \( "$O"/c/k[5-8].png +append \) -append "$O/head.png"

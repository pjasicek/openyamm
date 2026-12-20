# A07 lead review 2B · stage 3

The revised arms in S2B_standing, S2B_spread and S2B_detail are accepted. Freeze the revised master and do
stage 3 of BRIEF.md. Keep the rigged geometry and all animation intact. No install or edits outside P.

Use the existing project claim mm7:m332 and creature_3d_progress.json. CREATURE_3D_TOKEN is inherited
for workspace and Meshy tools. Do not log, print or store it. No release or claim. Balance checked by lead.
Use tools/run_creature_meshy.sh for one 4K Meshy-7 PBR retexture of the body and one for the head, each
10 credits, keeping original UVs. Project limit 60. No repeat submissions. Stop on HTTP 402.
Use only selected HD sources, front/left/back/right body and the available head views per the local
four-head-view method. Verify UV quality per the shared guide before submission, save repro scripts.
Stop and preserve inputs if service fails.

Lead's in-game crops from review/inputs/before_nine.png. Rows by monster id, columns Rec.709 luma / HSV saturation
on sRGB in the morning. Read as targets for stage 4, not as the neutral albedo. Keep the native hue differences.
The old cheek was darker than the neck and white hair nearly clipped. Aim at a more even skin and recover light
detail. The previous model had a denim fly and loud mottled hose. Use quiet woven hose with faint fold grain.
Do not reproduce the old pale hair rim or the old jagged skin boundaries on leather.

    ID   hair      cheek     throat    vest      hose
    340  61/.06    111/.32   151/.26   54/.40    72/.33
    341 143/.62    114/.33   150/.26   44/.50    53/.36
    342 228/.37    118/.36   148/.26   52/.43    43/.52
    343 127/.04    111/.32   151/.26   54/.40    46/.39
    344 153/.43    114/.33   150/.26   44/.50    78/.06
    345 245/.02    118/.36   148/.26   52/.43    72/.40
    346 212/.23    111/.32   151/.26   54/.40    38/.07
    347 169/.27    114/.33   150/.26   44/.50   108/.25
    348 103/.03    118/.36   148/.26   52/.43   121/.05

Texture requirements
1. Keep fine features of raw paint and correct material spill by region. Show raw beside finished. One warm
   skin from cheeks and ear tips to hands and fingers, no visible neck seam. No brow furrow from the HD heads.
   Retain calm eyes, soft lids, individual flowing strands with readable roots through all nine hair ramps.
2. Aged dark brown leather, visible edge stitches and wear, cross lacing distinct against skin, dull warm brass
   studs and buckle (metallic 0). Preserve the single upper-arm band and dark sheath on his right. Avoid yellow
   spots on surrounding skin, stray extra studs or bands. Keep ponytail tie dark. R hose G hair and brow tint.
3. Save editable textured master and compact review sheets. Show all nine against native, 70 px and close-up
   faces, front and back, details of hands and gear, Hit underarms, landing ponytail and bent neck, lineup
   with the finished villagers. Inspect at full size and repair issues before reporting. Give quality numbers
   and receipt totals in review/STAGE3_REPORT.md, then stop before stage 4.

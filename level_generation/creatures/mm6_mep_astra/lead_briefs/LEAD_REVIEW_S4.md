# Final asset and distance levels

In s3/09_contacts the skin on fingers, shins and toes shows a little repeating fabric weave left over from Meshy. Locally soften this high frequency on skin only. Keep head, clothes, fist, anatomy, palettes and painted detail. No more Meshy jobs.
One small paint issue in a_armed and a_feet. The lower trouser roll is hard to distinguish from the leg
of the trousers. Use a little local edge contrast on the existing fold, no painted hard line. Confirm it
reads at the first two levels. Preserve the skin tone through the beard and nape transitions.

Complete stage 4 of BRIEF.md in this round, using the existing pipeline. Target LOD1/2/3 about
4500/1900/1000 triangles, slightly higher if needed for the buttons, grip, sandals and sash.
Keep far colour means within 3% of LOD0. Check the faces at switch distances, guard UV borders.
Retain stage 2B look limits (40/16), timing, stance and measured strides. Lead checked LOD0 shoulder
stretch on the rig candidate in all clips, peak 2.233 in Attack. Keep that deformation.
Test the viewer actually switches the staff, tiers, actions and levels as applicable.
Write the editable master, NOTES, export/mm6_mep.glb, focused review sheets and review/STAGE4_REPORT.md.
Checks and measurements as briefed, no external writes. Use the same lease.
Stop after export. The lead will test with a scratch mount, inspect, back up, install, bind and run the suites.

The actual game camera is review/ingame/before/01-close.png, left to right C B A. Measured
old sRGB luma/saturation (A B C order, patch means) below. Match major cloth within ~10% luma and keep saturation.
Avoid the old crushed shadows on skin. Show warm readable brown on all three with visible eyes at 2 m.
Turban 193/.16 172/.03 121/.33
Cheek 51/.54 58/.49 11/.49 (heavily shadowed C, make it lighter)
Beard 220/.06 213/.06 146/.14
Coat 198/.06 184/.07 194/.14
Sash 83/.73 101/.54 96/.02
Trousers 59/.15 88/.03 64/.33
Forearm 49/.50 49/.46 21/.36 (also lift C)
Use sprites for the target hues. Do not bake light into albedo.

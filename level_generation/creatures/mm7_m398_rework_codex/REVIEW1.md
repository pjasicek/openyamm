# A6 Skeleton Warrior review round 1 of 2

Resume the current A6 candidate from this project, read BRIEF.md plus README.md and the actual
review/gates/gates.json rows grouped in review/metrics/open-gates.tsv. The original source, first candidate,
bindings and open failures are backed up. Implement corrections in project scripts and exports, using the
private staging root for runs. Budget for this round is zero Meshy credits. Run each heavy workload via
output/xeen_model_remake/heavyslot.sh (which invokes heavy.sh), in sequence, headless Blender through the
approved helper at -t 4; game cap 6. No nested workers, git commands, installs in assets_source/assets_dev,
release, or central ledger edits. You own the existing lease via the supplied token.

Resolve all thirteen failing checks recorded below in the asset and rig. Protect grip contacts on every
colour and shadow LOD and restore sword velocity/impact and edge-leading cut. Correct excess arm roll,
steps and acceleration, free hand walking orientation, Sprint contacts, yaw and floor, Standing sole,
Death sword/body contact and over-budget/duplicate far LODs including attachments. Preserve intentional
lodged native arrows. For those arrows prove contact with the designed mounting surface separately from
stray intersections through body, arms or sword; use existing check semantics and document any genuine
validator limitation with focused evidence, no blanket exemptions or hidden failing checks. Protect all
placements/LOD silhouettes and the MM7 native identity including tiers. For staged changes to the props
keep exact provenance and their project-local exports, ready to install together later.

Re-run the complete gate, inspect its full report, fix new regressions and keep before/after numbers. Keep
prior all-clip exact hand-contact, >0.9 attack energy, atlas, deformation, native timings, correct sword and
arrows and staged regressions. Use the existing private staged game assets for actual engine screenshots showing
A, B and C; verify the process mounts this candidate. Follow devdocs/agents/GAME_RUNS.md. Inspect screenshots
and the refreshed same-camera comparison for each tier and Standing/Walking/Attack/Hit, confirm the viewer
check succeeds. Keep the README/reproduction path, per-check outcomes and review images with candidate hash.
Report any unresolved failures honestly; one review round includes iterating on its corrections.
gate	failing_rows	asset	clip	lod	region	worst	comparison	threshold	unit	time_s
angular_acceleration_deg_s2	280	body	Sprint	Skeleton/colour0	B_R_Forearm	78664.72264148323	<=	20000.0	deg/s²	0.0625
blow_speed_fraction	4	Short sword	Attack	colour0		0.7316648557913223	>=	0.8		0.7604166666666666
floor_penetration_mm	32	body	Sprint	Skeleton/colour0	L	6.804303635416767	<=	2.0		0.3333333333333333
foot_yaw_deg	8	body	Sprint	Skeleton/colour0	L	26.415737400953645	<=	10.0		0.35416666666666663
grip_gap_mm	390	body	Running	Skeleton/colour3	Short sword R Bip01 R Index	28.902076184749603	<=	3.0		0.0
lod_ratio	4	Lodged arrows	static	colour3		0.2391304347826087	<=	0.1		
lod_strict_decrease	1	Lodged arrows	static	colour3		0.0	<=	-1	triangles	
palm_thigh_deg	8	body	Walking	Skeleton/colour0	L	69.66532426987997	<=	36.86989764584401	deg	0.8333333333333333
prop_body_penetration_mm	19	body	Hit	Skeleton/shadow1	Lodged arrows	25.829559192061424	<=	2.0		0.35416666666666663
rest_sole_height_mm	1	body	Standing	Skeleton/shadow3	R	10.51654276518489	<=	10.0		0.0
rotation_step_deg	704	body	Sprint	Skeleton/colour0	B_R_Forearm	44.59619616451837	<=	25.0	deg	0.08333333333333333
running_contact_pct	1	body	Sprint	Skeleton/shadow3		75.6944454102604	>=	80.0		
upper_arm_roll_deg	40	body	Attack	Skeleton/colour0	R	142.843475060108	<=	60.0	deg	0.6458333333333333

# Install list, mm7_m214 (elf archer, monsters 247, 248 and 249, three looks)

The lead installs. Nothing here is installed yet. All commands from the repository root; `D=level_generation/creatures/mm7_m214_astra`.

1. Back up into `$D/work/before_install/`: `mm7_m214.glb`, `mm7_m214_bow.glb` and `mm7_m214_arrow.glb` from `assets_source/worlds/mm7/models/` and from `assets_dev/worlds/mm7/models/`, and `assets_dev/worlds/mm7/models/actors.yml`.
2. `sha256sum -c $D/ready/sha256.txt` (absolute paths)
   - `mm7_m214.glb` `e36afca9bd1e0272d6443f989b73e4e9d35472502eae50cadb0c620692fa4cf7`
   - `actors_rows.patch` `6a6ba70f2e4ffbd9edcb4629c9c949b2793f2d48cce1d6d385e7461c112f473a`

   Triangles: Elf 11,971, Elf_LOD1 3,885, Elf_LOD2 1,599, Elf_LOD3 899, Elf_Shadow 1,199, Elf_LOD1_Shadow 1,000, Elf_LOD2_Shadow 599, Elf_LOD3_Shadow 350. 75 joints. Bow, string and arrow are part of the body now.
3. `tools/heavy.sh 8 python3 tools/install_model.py $D/ready/mm7_m214.glb --world mm7`
4. Right after it the three rows (new model and old rows together would show two bows). `assets_dev` files are hard links: `patch --dry-run -p1 < $D/ready/actors_rows.patch` first (clean on 27 December 2026), then write the patched text as a new file and move it over `actors.yml`.
   If the dry run fails, the rows were changed meanwhile: by hand in 247, 248 and 249 strides 1.537 (walk) and 2.341 (run), look limits 15 (pitch) and 30 (yaw) degrees, `attachments` with the bow and the arrow taken out; everything else stays. The shot stays at 1.100 s.
5. Unused after the install: `mm7_m214_bow.glb` and `mm7_m214_arrow.glb`, in `assets_source/worlds/mm7/models/` and in `assets_dev/worlds/mm7/models/`. No row names them any more. They stay where they are; this list removes nothing.
6. After it: `tools/cook_models.py --verify`, the gait gate on the installed model, standing height (LOD0 1.731 m, LOD1 1.729 m, LOD2 1.727 m, LOD3 1.727 m), one look in the game by day and in a dungeon, one shot.

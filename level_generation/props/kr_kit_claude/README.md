# Kore props (lane P, route M) and the Cradle's rows

Lane file: `level_generation/projects/web_world2/kore/lanes/P.md`; state: `lanes/P_STATE.md`; inventory:
`lanes/P_INVENTORY.md` section 3.

- `scripts/`: copied from Hesper's `hh_kit3_claude/scripts/` (and `hh_kit2_claude`'s `finish_chest.sh` /
  `build_chest.py` for the canister). **Adapted so far:** `meshy_job.sh` (logs in Kore's `SPENDING.md` before the job
  under `output/kore/locks/spending.lock`; stops at four fifths of the split, 1,520 credits, until
  `KR_P_MESHY_APPROVED=1`). Still Hesper's inside (adapt before the first wave-1 prop): `kit.py` (concept paths),
  `finish_chest.sh` and `vp_slot.sh` (Hesper's slot: use Kore's `orchestrator/heavy_slot.sh`), `install.sh`,
  `binding.py` (its hint table).
- Meshy workspace: `meshy/` claimed as `kore:kr-kit` (budget 1,150); lease in `work/LEASE.txt`.
- `cradle/`: the Cradle's fifteen rows, first version (Blender, flat colours): `build_cradle.py` (writes
  `export/kr_cradle_*.glb`, `export/kr_typebed_*.glb` and `cradle/rows.json`), `binding_rows.py` (the block in
  `binding.yml`; binding height = each model's extent), `install.sh`. Wave 1 replaces the bed by the Meshy
  `kr_cradle_bed` and the posed arm by an arm part with clips `fold` and `water`, under the same names.

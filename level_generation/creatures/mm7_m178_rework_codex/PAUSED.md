# Resumed on 2026-12-03

The user resumed this first correction under the existing lease. The historical checkpoint below records the earlier pause. The [project README](README.md) and [round review](review/revision1/RESULTS.md) identify the current bytes and their verification.

# Paused · A11 first correction

The user paused production on 2026-12-03. The individual Codex worker was interrupted at 07:25 CET. Its process, slot wrapper and project jobs have exited. Keep the existing lease and the source and runtime backups. Resume only on a new user instruction.

Original session `01a238ec-77cd-7b23-87b0-b1daa7da3e76`, effort `high`. [Original request](BRIEF_REVIEW1.md) · [Worker log](work/review1.log).

The parent candidate is immutable in work/review1-before. The current correction has a staged private source and desktop cook; contact, leg-fit and eye-transfer diagnostics exist. The last cooked-eye script stopped at its assertion requiring more than 20 visible labelled samples. Investigate the camera/projection and labels before interpreting the reduced-eye result. Use review/revision1/contacts.json for the actual remaining hand, foot and gait tests. Finish the 393-row reconciliation, current-source body/arm gates, actual-speed engine shots, private validation and review report from BRIEF_REVIEW1.md. The previous report still describes the parent candidate.

## Checkpoint files

- [export/mm7_m178.glb](export/mm7_m178.glb) · SHA-256 `2cbf03a8126b0f95da3411af44054549df8076bd54a0a94a118fae57a4fbd51d`
- [work/revision1/arms.glb](work/revision1/arms.glb) · SHA-256 `d7286ac5e65aaefe1ad8e1004305f14e4c482ec5ddc66257d0d20c7c62f48fa5`
- [work/revision1/gaits.glb](work/revision1/gaits.glb) · SHA-256 `cf2b76a2ffaa952b3c3700727ab3e1efe3d3d8f4c7dd61b59feb988551b719ce`
- [review/revision1/contacts.json](review/revision1/contacts.json) · SHA-256 `22e02be0c592c024835ed34284a3b05695fedfc8a215c14e65336af31dc8688c`
- [review/revision1/leg-fit.json](review/revision1/leg-fit.json) · SHA-256 `e3333118b3002e7b8406a257fd8b7ea1e4acc4dc14c63695cd5fe72bde790245`
- [review/revision1/eye-transfer.json](review/revision1/eye-transfer.json) · SHA-256 `8803b7b2c4688f26fede81584569c2303d1bf429109686128b2db04bd220918f`

## Resume

From the repository root, after explicit authorization, run the existing session in its own slot. Choose a fresh pair of output paths for any later resume.

```bash
p=level_generation/creatures/mm7_m178_rework_codex
export CREATURE_3D_TOKEN="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["token"])' "$p/work/lease.json")"
level_generation/creatures/claude_shared/codex_slot.sh codex exec --sandbox danger-full-access resume -c 'model_reasoning_effort="high"' -o "$p/work/after-pause-result.md" 01a238ec-77cd-7b23-87b0-b1daa7da3e76 "Continue from $p/PAUSED.md and $p/BRIEF_REVIEW1.md. Keep all work private." > "$p/work/after-pause.log" 2>&1
```

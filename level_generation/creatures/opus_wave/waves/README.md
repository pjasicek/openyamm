# Waves G to J: how they start

Four leads with five monsters each ([rules and list](RULES.md); every monster passes [three reviewers](../REVIEW_PANEL.md) and is then reduced). Each lead is an interactive Claude session on the account of `claude3d` (moved from `claude2d` on 27 December) (Opus 5.6, effort high) in tmux `work`, window `lead-<x>`.

- 26 December 2026, 14:00: the systemd user timer `creature-waves` runs `waves.sh run`. It starts G and H, then looks every minute for `state/done_g.md` and `state/done_h.md`. When both exist it starts I and J.
- It starts a pair only with at least 25 GB free on `/home` and sends a desktop notice while it waits.
- **It cannot see a usage limit or a lead that waits for an answer.** Look into the window if nothing moves.

| Want | Command (in this folder) |
|---|---|
| State | `./waves.sh status`; log `state/waves.log` |
| Cancel before 14:00 | `systemctl --user stop creature-waves.timer` |
| Cancel I and J later | `systemctl --user stop creature-waves.service` (running leads go on) |
| Start one lead now | `./waves.sh start i` |
| After a reboot | resume the leads with `claude3d --resume`; then `systemd-run --user --unit=creature-waves -p KillMode=process $PWD/waves.sh run`. Started leads are not started again; it will report their old windows as gone, which is harmless. |

`state/` is not in git. Prompts: `lead_g.md` to `lead_j.md`.

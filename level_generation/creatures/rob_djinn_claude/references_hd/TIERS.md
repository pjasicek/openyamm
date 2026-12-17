# Djinn tiers (T → R, lane M1, 2026-12-12)

| Tier | Monster | Maestro set | Masters | Why its own masters |
|---|---|---|---|---|
| A | Corrupted Djinn (766) | `xm1067` | `references_hd/` | grey-blue female djinn: cobalt topknot, circlet, red halter, white cloud tail, no beard |
| B | Withered Djinn (767) | `xm1068` | `references_hd/tier_b/` | royal-blue djinn: maroon cap, maroon brocade vest with gold piping, bronze bracers, cyan flame tail |
| C | Fallen Djinn (768) | `xm1069` | `references_hd/tier_c/` | grey-blue djinn: red-orange turban, lilac vest, brown paisley trouser-cloth tail |

Each tier changes the tail's material (cloud, flame, cloth), the head covering and the garment pattern: one master set
per tier on the same mesh, and a head set per tier (face yes).

## Departures from Maestro (shape)

- The base is a bald bearded male with arms out over a spiral tail. Maestro's crossed arms, A's long beaded ponytail,
  B's tall pointed cap, C's turban bulk, C's seated legs and carpet are not reachable on this mesh: A's topknot is
  painted cobalt hair, B's and C's crowns and topknots are painted as cap and turban cloth inside the head's outline,
  and C's trousers become the tail's cloth.
- A is female in Maestro: the beard and moustache are painted as skin; the head set gives the female face on the
  base's head (its jaw and brow shapes stay male).

## Review touch-ups (2026-12-12)

Head fronts registered to the base head's eyes, nose and mouth (`rise_of_baa/scripts/m1_landmarks.py`; Codex drew them low from the body crop). B 35 px and C 30 px low (the cap and turban had pushed the faces down): registered, which raises the cap and turban edge; now 2 and 3 px. A (female face on the bearded base) has no measurable mouth on the base; eyes and nose within 5 px, lips on the base lip line by eye. A's beard mesh: B1's geometry ruling (side-view smear not repainted). B: the wide forearm cuff dark bronze in all five views. Touch-ups by `m1_touchup.py` (plan `m1_touchups.json`, alpha untouched; untouched masters in `raw/pretouch/`, runs in `touchups_applied.json`). A re-run of a finish step must be followed by `m1_heads_finish.sh` (heads) or `m1_touchup.py --fresh` (bodies).

Head A beard (2026-12-12, B1 ruling): A has no beard; the goatee is a separate part hidden on A. In head A's 03_left and 04_right the goatee's area (found on the base head's black beard below the lower lip) is refilled as smooth skin (m1_touchups.json, fill_base); the front already painted a bare chin. B and C keep their beards.

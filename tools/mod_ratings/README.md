# Mod ratings service

**Not deployed.** It ran on the lobby VM for a few hours on 2026-12-20 and was removed the same day (service, Caddy,
iptables rule): the registry shows likes and downloads instead, VCMI style, with no voting in the game
([MOD_REGISTRY.md](../../devdocs/plans/MOD_REGISTRY.md) section 5). The source and its tests are kept in case
in-game ratings are wanted later. The rest of this page describes it as it was.

The server side of package RG4 of the mod registry ([MOD_REGISTRY.md](../../devdocs/plans/MOD_REGISTRY.md),
Decisions "Ratings" and "Ratings host"). Players rate an installed mod 1 to 5 stars from the game; the registry
website and the game's Browse tab read the averages. It runs on the lobby VM `oylobby.jasicek.net` beside the co-op
lobby (`openyamm-lobby`, which it does not touch), see [Two machines](../coop_two_machines/README.md).

## What it is

- [ratings_server.py](ratings_server.py): Python 3 standard library only (http.server, sqlite3), listening on
  `127.0.0.1:8095`. Tests: `python3 -B -m unittest discover -s tools/mod_ratings`.
- [Caddyfile](Caddyfile): Caddy serves `https://oylobby.jasicek.net/mods/*` and passes only that path to the
  service (bodies over 1 KB refused); everything else is 404. Its certificate comes from Let's Encrypt by TLS-ALPN-01
  on port 443 itself, so port 80 stays closed. No access log.
- [openyamm-mod-ratings.service](openyamm-mod-ratings.service): the systemd unit, as the system user
  `openyamm-ratings`, read-only system, its own port only, network only to this machine and GitHub Pages, 64 MB
  (`systemd-analyze security openyamm-mod-ratings`: 1.2).

| Request | Answer |
|---|---|
| `POST /mods/<id>/rating`, body `{"install": "<32-64 hex>", "stars": 1-5}`, `Content-Type: application/json` | `{"ok": true, "mod", "stars", "result": "new" \| "changed" \| "unchanged"}`; 400 bad body, 403 origin not allowed, 404 unknown mod, 411, 413 over 512 bytes, 415, 429 with `Retry-After` |
| `GET /mods/ratings.json` | `{"version": 1, "generated", "score": {prior}, "mods": {"<id>": {"average", "votes", "score"}}}`, rebuilt at most every 5 minutes, `Cache-Control: public, max-age=300`, `Access-Control-Allow-Origin: *` |
| `GET /mods/health` | `{"ok": true, "index": "live" \| "stale" \| "not loaded; ids accepted by pattern", "known_mods"}` |

Rules:

- **One rating per install id and mod**; a new POST changes it. The database holds HMAC-SHA256 of the install id
  with a random salt made when the database was created (kept in its `meta` table), never the id itself, the stars
  and the day of the last change. No IP addresses are stored or logged.
- **Mod ids** must be in the registry index, fetched from `https://pjasicek.github.io/openyamm-mods/index.json`
  every 15 minutes (`--index-url` changes it). The last good copy is kept, also on disk (`index_ids.json`), so a
  GitHub outage changes nothing. Until the index has been seen once (on 2026-12-20 it was not published yet), any id
  matching `^[a-z][a-z0-9_]{0,47}$` is accepted. Index shapes read: `{"mods": [{"id": ...}]}`,
  `{"mods": {"<id>": ...}}` or a top-level list of `{"id": ...}`.
- **Rate limits per client address**, in memory only: 10 ratings a minute and 100 a day per IPv4 address or IPv6
  /64, and 600 a minute for everyone together. The address comes from Caddy's `X-Forwarded-For`, trusted only when
  the connection comes from 127.0.0.1.
- **CORS:** a POST with an `Origin` header is accepted only from `https://pjasicek.github.io` and
  `https://mods.jasicek.net` (the game sends no `Origin`). The read-only GETs allow every origin.
- **Sorting score:** Bayesian average with a prior of 5 votes of 3 stars:
  `(3 * 5 + sum of stars) / (5 + votes)`. One 5-star vote scores 3.33; forty votes averaging 4.5 score 4.33.
- Downloads are not counted here; the registry index carries them.

## Deploy (done 2026-12-20)

From this repository, with `KEY=~/.ssh/id_ecdsa` and `VM=ubuntu@oylobby.jasicek.net`:

```sh
scp -i $KEY tools/mod_ratings/{ratings_server.py,openyamm-mod-ratings.service,Caddyfile} $VM:/tmp/
ssh -i $KEY $VM
sudo apt-get install caddy        # Ubuntu's package (2.6 on 24.04): see the note in the Caddyfile for 2.7 and newer
sudo useradd --system --no-create-home --home-dir /nonexistent --shell /usr/sbin/nologin --user-group openyamm-ratings
sudo install -d -m 0755 /opt/openyamm-mod-ratings
sudo install -m 0644 /tmp/ratings_server.py /opt/openyamm-mod-ratings/
sudo install -m 0644 /tmp/openyamm-mod-ratings.service /etc/systemd/system/
sudo install -m 0644 /tmp/Caddyfile /etc/caddy/Caddyfile
caddy validate --config /etc/caddy/Caddyfile --adapter caddyfile
sudo systemctl daemon-reload
sudo systemctl enable --now openyamm-mod-ratings
sudo systemctl restart caddy
```

Firewalls, both needed for TCP 443:

- The VM's iptables: one rule before the final REJECT of INPUT, saved in `/etc/iptables/rules.v4`:
  `sudo iptables -I INPUT <line of the REJECT> -p tcp -m state --state NEW -m tcp --dport 443 -j ACCEPT`, then
  `sudo netfilter-persistent save` (check first that `iptables-save` matches `rules.v4`).
- Oracle's security list of subnet `lobby-public`: in the console, Networking > Virtual cloud networks >
  `openyamm-lobby` > Security > the security list of `lobby-public` > Add ingress rule: source `0.0.0.0/0`, IP
  protocol TCP, destination port 443. Then on the VM `sudo systemctl restart caddy` so it asks for its certificate
  at once, and check from outside: `curl https://oylobby.jasicek.net/mods/health`. Both were opened on 2026-12-20;
  the first certificate (Let's Encrypt, TLS-ALPN-01) came 6 seconds after that restart, and Caddy renews it itself.

Checks: `systemctl is-active openyamm-mod-ratings caddy openyamm-lobby`, `curl -s http://127.0.0.1:8095/mods/health`
on the VM, `sudo ss -tlnp` (Caddy on 443 and 127.0.0.1:2019, Python on 127.0.0.1:8095, nothing on 80). Memory on
2026-12-20: the service about 21 MB, Caddy about 12 MB at start; about 710 MB of the VM's 952 MB stayed available.

## Update

```sh
scp -i $KEY tools/mod_ratings/ratings_server.py $VM:/tmp/
ssh -i $KEY $VM 'sudo install -m 0644 /tmp/ratings_server.py /opt/openyamm-mod-ratings/ &&
    sudo systemctl restart openyamm-mod-ratings'
```

A new Caddyfile: install it, `caddy validate ...`, then `sudo systemctl reload caddy`. Never restart or change
`openyamm-lobby` or its iptables rules for this service.

## Admin commands

They run as the service's user on the live database (safe while it runs; WAL mode). `ratings.json` shows a change
within five minutes, or at once after `sudo systemctl restart openyamm-mod-ratings`.

```sh
R="sudo -u openyamm-ratings python3 -I -B /opt/openyamm-mod-ratings/ratings_server.py"
$R stats                              # votes, averages and scores per mod
$R reset-mod <mod id>                 # delete every rating of one mod
$R delete-rating <mod id> <install>   # delete one install id's rating of one mod
$R backup /var/lib/openyamm-mod-ratings/backup.sqlite
```

## Back up

The whole state is `/var/lib/openyamm-mod-ratings/ratings.sqlite` (with its salt; without the salt, players can no
longer change their old ratings). A consistent copy while the service runs, then fetch it:

```sh
ssh -i $KEY $VM 'sudo -u openyamm-ratings python3 -I -B /opt/openyamm-mod-ratings/ratings_server.py \
    backup /var/lib/openyamm-mod-ratings/backup.sqlite && sudo cat /var/lib/openyamm-mod-ratings/backup.sqlite' \
    > ratings-$(date +%F).sqlite
```

To restore: stop the service, put the copy in place as `ratings.sqlite` owned by `openyamm-ratings` (mode 0600),
delete `ratings.sqlite-wal` and `-shm` if present, start it.

## Logs

- `sudo journalctl -u openyamm-mod-ratings`: start, registry index changes and fetch failures, errors. No requests.
- `sudo journalctl -u caddy`: certificate renewals and proxy errors.

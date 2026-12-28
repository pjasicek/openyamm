# Mod registry and the in-game mod browser

Asked for by the user on 2026-12-20, as part of finishing [content mods](MODDING_IMPLEMENTATION.md) ([finish
plan](modding_finish/FINISH_PLAN.md)). Players open the Mods screen, press "Check for mods", see a cohesive list
of mods with previews, and install one in a click. Modders share a ZIP without running a server. Installing by
hand (a ZIP or folder dropped into `mods/`) keeps working.

## How others do it

| Project | Index | Files hosted by | Compatibility | Lesson |
|---|---|---|---|---|
| VCMI (open Heroes 3 engine) | a public git repository of JSON entries, one per mod, reviewed by pull request | the modder's GitHub releases | mod declares engine version range | Closest to us: no server of its own, the launcher downloads and installs. |
| Factorio mod portal | its own service with an API | the portal | `factorio_version` per release; breaks on every major | In-game browser done well; breaking every major is what we avoid. |
| Modrinth / Thunderstore | own service, `manifest.json` + icon + README in the package | the service | game versions per release | Presentation data travels inside the package, so every listing looks alike. |
| Homebrew taps, Scoop buckets, Flathub | a git repository of manifests, each with a URL and a SHA-256 | the upstream project | per manifest | A pinned hash makes any HTTPS host safe enough: changed bytes are refused. |

## Design

### 1. The listing lives in the mod

Each mod ships `listing.yml` beside `mod.yml`, plus a `listing/` folder for its images. The game reads it for the
Installed tab, so a mod looks the same whether it was found online or dropped into `mods/`. The registry reads
the same file out of the ZIP, so a listing can't drift from the mod it describes.

```yaml
# listing.yml (schema: openyamm-studio/schema/listing.schema.json)
summary: "A cursed island off Evenmorn, its dungeon and Sister Vela's quest."   # one line, at most 120 characters
description: |                                                                # a few paragraphs, plain text
  ...
adds:                                   # bullet points, at most 12, each at most 100 characters
  - "Bloodmoon Isle: a new outdoor map with a shrine, a cult camp and three chests"
  - "The House of the Blood Moon: a 24-room dungeon"
  - "A quest, two items, the Blood Moon Ghoul family"
tags: [quest, map, dungeon, monsters]   # from a fixed list
preview: listing/preview.png            # 16:9, 1280x720
gallery:                                # at most 8, 16:9, 1920x1080 at most
  - {image: listing/isle.png, caption: "The pier at dusk"}
links: {source: "https://github.com/<author>/<repo>"}
```

Name, version, author, `worlds`, `requires` and `api` stay in `mod.yml`; the listing does not repeat them.
`oymap mod check` checks the listing (fields, sizes, image formats), and `oymap mod pack` writes a starter file.

### 2. The registry: a git repository, a static index

- A public repository, `openyamm-mods`, with one file per mod: `mods/<id>.yml` holds the id, the author's
  contact, and one entry per release: `{version, url, sha256, size}`.
- The rest (name, api, worlds, listing) comes from the ZIP itself.
- **Submitting a mod or a release is a pull request.** CI checks it, and you merge it. The merge is the human
  review step: nothing reaches players without it.
- **CI on each pull request (the package check):** it reads the ZIP as data only and runs nothing from it.
  - downloads the ZIP and checks its size and SHA-256;
  - unpacks it with the game installer's limits (no links, no `..`, the file rules of `engine/ModFileRules.h`:
    known file types, MP3 music only directly in `assets/music/` up to 24 MiB, only Android-cooked `.oytex` under
    `cooked/`; sizes, case clashes), paths read inside the mod's folder with or without the ZIP's top folder;
  - checks the release URL, the repository and the listing's links against the game's address rules
    (`parseHttpsUrl`; shared cases `tests/fixtures/client_urls.json` in the registry);
  - reads `mod.yml` and `listing.yml` (schema, every image a decodable PNG of the right size), a translation
    add-on's file set and target, and the cook rules (`tools/cook_check.py`: a half or stale Android cook is
    refused);
  - compares the mod's id ranges and new map numbers with every other mod in the proposed registry:
    `allocations.json` plus each release in the branch's `mods/` that it does not list yet (merged, not published);
  - checks a review record that the pull request carries against the release it names.
  - CI does **not** run `oymap` or the game: GitHub's runners have neither. The Studio check and the gameplay
    review are the review agent's, on the owner's machine (see Decisions, Review).
- **CI on merge:**
  - refuses to publish when an approved release has no passing review record (`reviews/<id>/<version>.yml`, except
    the releases listed in `reviews/exempt.yml`), before its first public write (the mirror) and again before the
    build; on a pull request a release may still wait for its record (the review adds it after CI passed);
  - refuses an index holding an address the game's reader refuses, or a release not signed yet whose numbers
    overlap another mod's anywhere in the registry;
  - **re-encodes every image** to a fixed format and size, so the game never decodes a modder's raw image file;
  - builds `index.json` with every mod and every release, with its api, worlds, requires, `lua_api`, listing text,
    likes, downloads and image URLs;
  - signs it with a registry ed25519 key: a new key slot, verified with the updater's
    `verifyManifestSignature` (`engine/update/ReleaseManifest.h`);
  - builds the website (see Decisions) and publishes it with `index.json`, its `.sig` and the re-encoded images to
    GitHub Pages under your domain.
- Static files are as safe and as scalable as files get: no upload endpoint, no database, no code running for
  each request.

### 3. Where ZIPs live

- **Recommended: the modder's own GitHub, GitLab or Codeberg release assets.** Their URLs are stable and
  immutable, served from a CDN, free, and need no account with us.
- **Any HTTPS URL works:** the SHA-256 is pinned, so a host that changes the file only produces a refused download.
- Google Drive and Dropbox links are allowed but discouraged. Large files get an interstitial page, and links
  break when the owner moves the file; CI flags a URL that does not return the ZIP directly.
- **Mirror:** on merge, CI attaches the ZIP to a release of the registry repository, named by its hash. `index.json`
  lists the mirror first and the original second. This keeps mods alive when a modder deletes the repository, and
  costs nothing.

### 4. Compatibility

Two numbers, already in `mod.yml`:

- **`api: "<major>.<minor>"`**, the content API the mod is written against (tables, fields, map operations,
  bindings, Lua names).
  - A game reads every API with its own major and a minor at most its own.
  - A **minor** release only adds: a new table, field, operation or Lua name. A mod that declares 1.0 keeps
    working on every 1.x game.
  - A mod that needs 1.3 on a 1.2 game is refused before download, with "needs OpenYAMM <first version with 1.3>".
  - A **major** release is a break, and our policy is to avoid one. When one is unavoidable, the game keeps
    reading the old major through an explicit migration, as saves do, for at least a year of releases.
  - The game publishes its range (`api: 1.0-1.4`) in the update manifest and in `openyamm --version`.
- **The shipped data a mod patches** is already guarded by `expect`: a patch whose expected value changed is
  refused, and the reason names the field. New and appended records are never affected by engine updates.
- `requires` (other mods with versions) and `worlds` are checked as today. The browser chooses the newest release
  of a mod that fits this game and its mounted worlds, and installs what it requires, after asking.
- The game never loads a mod it cannot read. Its listing still shows, with the reason.

### 5. Likes and downloads (no voting in the game)

VCMI's model (checked 2026-12-20: `vcmi/vcmi-mods-repository` lists `githubStars` per mod, no voting anywhere of its
own): popularity is a count people make on GitHub, which CI copies into the list.

- **Likes**: the 👍 reactions on the opening post of each mod's discussion in the registry repository. Visitors give
  them on the mod's web page (the giscus reaction bar, signed in with GitHub) or on GitHub itself. One per account.
- **Downloads**: the mirror's release asset `download_count`, plus the modder's own GitHub release counts where the
  URL is a GitHub release.
- The publish and comments workflows read both with GraphQL (the job's own token) and put `likes` and `downloads`
  into `index.json`. The website and the game's Browse tab show "👍 <likes>" and the downloads on every card. Sort
  options: most liked, newest, most downloaded.
- The game only displays the counts. Nothing runs on our servers for this.

### 6. In the game

The Mods screen (package P of the finish plan) has two tabs.

- **Installed:**
  - every mod in `mods/`, whether it came from the browser, a ZIP or a folder;
  - its listing (preview, summary, bullet points, gallery), on or off, its order, and its problem if any;
  - a ZIP dropped into `mods/` is offered for installation through the same installer;
  - Enable, Disable, Move, Update, Remove.
- **Browse:**
  - **No network until the player presses "Check for mods".** The game still makes no network calls by
    default, as the plan requires.
  - The game fetches `index.json` and its signature over HTTPS. An index with a bad signature is refused whole.
  - It shows cards: preview, name, author, summary, likes, downloads and a compatibility badge (fits, needs a newer
    game, needs world X). A card expands to the description, the bullet points, the gallery and the latest
    comments, with "Like or comment in the browser" opening the mod's page.
  - **Install:** download to `mods/.staging/`, check size and SHA-256, then the shared installer (package I)
    checks the mod with the game's own readers and publishes it. **It stays off** until the player enables it.
  - **Update:** shown when the index has a newer compatible release. Before updating, the game warns that saves
    made with the old version need it (the fingerprint), and keeps the old version for rollback.
- **Manual install stays:** unzip into `mods/` and add the id to `enabled.yml`, or use Install from file, or
  `oymap mod install`.

## Security

This page adds a download path. It is protected by:

- the human review at merge;
- the signed index;
- the pinned SHA-256;
- HTTPS only, and size caps checked before and after download;
- images re-encoded by CI;
- the installer's checks: no links, no `..`, only known file types;
- never enabling a mod on its own.

It does not replace the game's own defences, because a mod can always arrive by hand: the private folder, the Lua
sandbox (finish plan package A, then R), and hardened file readers (the proposed hardening package).

## Decisions (2026-12-20)

- **Hosting: GitHub Pages under your own domain** (for example `mods.jasicek.net`, a CNAME to Pages, HTTPS free).
  The game fetches `https://<that domain>/index.json`.
  - The domain is yours, so hosting can move later without a game update.
  - The public registry repository takes pull requests from strangers. Publishing to Pages needs only GitHub's own
    token, so CI never holds credentials for your server. The index signing key is a secret used only by the
    workflow that runs on a merge to main, never by pull request checks.
  - **The website is generated by CI from the same data**, as static files:
    - the front page: cards with preview, summary, likes and downloads;
    - search, tag filters and sorting, in the browser over `index.json`;
    - one page per mod with its own shareable URL: description, bullet points, a gallery that opens full size,
      download, compatibility, versions, and the comment thread with its 👍 reaction bar (giscus);
    - "Submit a mod" (the issue form) and a modders' page linking `docs/modding/`.
  - **Mirror on from the start:** CI attaches each approved ZIP to a release of the registry repository (up to
    2 GiB a file), and `index.json` lists that copy first and the modder's URL second.
  - Pages limits (1 GB a site, about 100 GB of traffic a month, builds per hour) fit a catalogue with re-encoded
    previews. Full-size gallery images move to release assets if the site grows.
  - **Nothing of this runs on the user's servers.** A ratings service with in-game 1-5 votes was built and deployed
    on the lobby VM on 2026-12-20, then dropped the same day for the VCMI-style likes (user's decision: in-game
    voting is too much, and no server of ours should be exposed for it). It was removed from the VM: service,
    Caddy and the iptables rule. Its source stays in `tools/mod_ratings/` (marked not deployed) in case it is wanted
    later.
- **Review: every release is reviewed, half automatically.**
  - A registry entry pins each release by SHA-256, so an approved release can never change. An update is a new
    release, which means a new pull request and a new review; approving version 1 does not approve version 2.
  - **Submission:** an issue form in the registry repository (mod URL, ZIP URL, version). A bot turns it into a
    pull request, so modders need not know git. Pull requests by hand work too.
  - **Automatic (CI, on every pull request):** the package check (section 2): download, hash, size, ZIP safety,
    `mod.yml`, listing and images, cook rules, an add-on's target, the allocation list. A failed check is commented
    on the pull request for the modder to fix.
  - **Three recorded results.** A release is approved only with all three passed, written by the review agent to
    `reviews/<id>/<version>.yml` in the registry (`tools/review_record.py`, schema `schema/review.schema.json`), and
    the publish build refuses an approved release without such a record:
    - **package check:** CI's check above, repeated on the review's own download;
    - **Studio check:** `oymap mod check` with no problems on one fixture (the candidate and the releases it needs),
      and `oymap audit` with no errors on each new map;
    - **gameplay review:** the game plays the fixture under Standard and under MAW, each with a save and a reload
      (`oymap mod check --scenario`, which writes the save and reload, turned by the registry's
      `tools/review_scenarios.py --fixture` into a Standard and a MAW scenario on the review fixture with every
      fixture mod asserted on before and after the reload).
    - The record also keeps the game's commit and version, the `oymap` binary's SHA-256, the mod Lua API revision
      the scripts were read against (`game/events/ModLuaApi.yml`), the dependencies' versions and the reviewer.
  - **Review agent (run by you, every few days: "review pending mods"):** for each open pull request that passed
    CI, it:
    - diffs the new release against the last approved one: added or changed tables, maps, scripts (Lua is read in
      full), file types and sizes;
    - reads every script against the mod Lua API (`game/events/ModLuaApi.yml`, `oymap event-functions --mod`);
    - runs the Studio check and plays the mod under Standard and MAW with a save and a reload;
    - looks at the screenshots and listing text (no offensive content, no misleading claims, no files ripped from
      other games);
    - fixes what is clerical (a listing typo, a redirecting URL, a missing tag) by pushing to the pull request;
    - judges admission: does it belong in the official registry (a new map, a quest, placed monsters, a themed pack
      the player meets in play; not a few loose items, balance tweaks, cheats or test mods);
    - writes a review comment with a verdict: approve, changes requested, or reject with reasons.
    - Its brief lives at `REVIEW_AGENT.md` in the registry repository.
  - **The agent carries out its verdict with your `gh` login (user, 2026-12-20):** on approve it approves the check
    run, pushes the review record to the pull request, merges, and approves the `publish` deployment of its own
    merge; on reject it closes the pull request. You
    ask for the review and read one line per mod; you merge nothing by hand. When admission is unclear, it asks you.
  - Later, if the load grows, CI may merge an update on its own: from an author with an approved earlier release,
    that changes no Lua and adds no new file types, once the agent's verdict is "approve".
- **Popularity: likes and downloads, VCMI style (RG4)**, as section 5 describes. No voting in the game.
- **Comments: GitHub Discussions, shown on the website and read in the game (RG5).**
  - CI opens one discussion per mod in the registry repository when the mod is first merged.
  - The website embeds it on the mod's page with giscus (the giscus.app iframe, no server of ours), with its
    reaction bar for likes. It needs the giscus GitHub App installed on the registry repository once (the user, in
    the browser). Commenting and liking need a GitHub account, and GitHub supplies spam filtering, reporting,
    blocking, and the hide, lock and delete tools for you as the owner.
  - The game shows the latest comments read-only on the expanded card, with "Comment in the browser" opening the
    mod's page. It never calls GitHub's API: unauthenticated callers get 60 requests an hour per IP address. A
    workflow triggered by `discussion` and `discussion_comment` events (and hourly as a fallback) writes
    `comments.json` to Pages: per mod, the latest 20 comments as plain text, with author, date and link. The game
    reads that file with the index; it shows no images and follows no links.
  - We run no comment storage of our own: no accounts, no moderation queue, no personal data on your server.

### Translation add-ons

A translation add-on (`mod.yml` `translation_for: <target id>`) translates a mod already in the registry.

- **Files.** The ZIP may hold only `mod.yml`, `languages/<language>/text/mod.po`, and optionally `listing.yml` with
  `listing/<name>.png` (name: lower case letters, digits, `-`, `_`, at most 64 characters), at most 512 files. Its
  manifest may not declare `save_schema`, `worlds`, `requires`, `tables`, `maps`, `scripts`, `idRanges`, `bindings`,
  `writes_qbits` or `aliases`. The target must be in the registry. The registry check (`tools/registry_lib.py`) and
  `tools/mod_submit.py` in this repository apply the same rules.
- **Listing.** A carried `listing.yml` is checked like any mod's. Without one the registry derives the listing:
  summary "<language> translation of <target>", the target's preview, tag `translation`, and the add-on's
  `description` when it has at least 20 characters.
- **Index.** An add-on's releases carry `translation_for` and `languages`, the mod carries `translation_for`. The
  game ignores unknown keys; the Browse tab may use them once the target is installed.
- **The game's half (finish plan package EF).** The installer and `oymap mod check` must accept `listing.yml` and
  `listing/*.png` in an add-on, within the 512-entry limit, and never mount or read them as gameplay assets: only
  the Mods screen's listing reader opens them. Anything else in an add-on stays refused. Until that lands, an
  add-on is submitted without a listing.
- **Review.** No maps and no scripts: the Studio check runs on the add-on, the gameplay review on its target with
  the add-on turned on (`REVIEW_AGENT.md`, section 5), and the whole catalogue is read.

### Allocation list

`https://mods.jasicek.net/allocations.json` (format 1, unsigned, written with every publish) lists every published
mod's id ranges per lookup table and its new map numbers. The registry check refuses a release whose ranges or
map numbers overlap another mod's in the proposed registry (the list plus releases merged but not published), and
the publish build refuses a release not in the signed index yet that overlaps any other (two submissions checked
against the same list and merged one after the other). A modder can read it before choosing `idRanges`.

A published mod that must leave a block keeps its old numbers in the list (its older releases stay installable) and names
the move in `renumbered` ([when numbers clash](../modding/README.md#when-numbers-clash-or-a-block-is-full)).

Not covered: fixed records a mod adds outside its declared `idRanges` (the game allows most of them,
`ContentModSelection.cpp`). The registry reads only ranges and `map_stats` numbers; covering the rest needs Studio to
export each release's actual claims (see the RX2 notes in `modding_finish/paused/RX_STATE.md`).

### Index fields for the game's Browse

Each release in `index.json` carries `lua_api`: `{"version": "<major>.<minor>", "features": {"<name>": <revision>}}`
from `mod.yml` (features sorted, may be `{}`), or `null` when `mod.yml` declares none. Browse applies activation's
predicate (`contentModLuaApiProblem`) to it.

### Caveats accepted

- **Redistribution.** The mirror makes the registry a redistributor of modders' files. Takedown requests go to
  GitHub, and the mirror copy is removed. The review checks that a mod carries no files ripped from other games or
  other mods.
- **GitHub outages and terms.** An outage stops browsing, never playing: installed mods need no network. If the
  terms change, the site is static files on your own domain, so it can move to your server with the mirror.
- **Privacy.** "Check for mods" contacts GitHub (Pages and release downloads). One sentence on the Browse tab says
  so; the site's mod pages load giscus from giscus.app, which its own privacy note covers.
- **The game's downloader** follows redirects only over HTTPS, and only to the hosts allowed for mod files: GitHub,
  GitLab and Codeberg release storage, plus each mod's own listed URL host. It checks size and hash whatever the
  host.

## Packages (added to the finish plan)

| Package | Content | After |
|---|---|---|
| **RG1 Listing** | `listing.yml` schema, reader in `core/`, `oymap mod check` and pack support, the example's listing and screenshots | B, I |
| **RG2 Registry** | the `openyamm-mods` repository layout, the issue form and its bot, CI (validate, headless check, image re-encode, index build, website build, sign, publish to your server), a new registry key slot, the review agent's brief, the example as the first entry | RG1 |
| **RG3 Browser** | Browse tab: fetch and verify, cards, install/update through the shared installer, compatibility badges, api range in the manifest | P, RG2 |
| **RG4 Likes** | likes and downloads read by CI into `index.json`; shown on every card (website and game); sorting | RG2, RG3 |
| **RG5 Comments** | a discussion per mod opened by CI, giscus on the website, read-only latest comments in the game | RG2, RG3 |

## As built: the game's Browse tab (RG3, with the game halves of RG4 and RG5), 2026-12-20

- **Code.** `game/mods/ModRegistry.*` (pure: index and comments parsing, signature check, URL and host rules,
  compatibility, sorting), `game/mods/ModRegistryClient.*` (fetch, cache, pictures, install), the Browse tab in
  `game/ui/screens/ModsScreen.*` (layout in `assets_dev/engine/ui/menu/mods.yml`, `ModsBrowse*`), the console's
  `mods registry ...` (`game/mods/ModRegistryConsole.*`). `Engine::HttpTransport::getWithoutRedirects` (curl and
  WinHTTP) lets the client follow each redirect itself.
- **Network only on request.** Nothing is fetched at startup, in headless runs or when the tab opens: the tab shows
  the last verified list from `mods/.registry/` (verified again on load) or "Find new mods" with **Check for mods**.
  **Refresh** fetches again; a failed refresh keeps the older list with "Not refreshed" (a refused one is dropped).
  Pictures are fetched only after a refresh in the same session; until then cached ones show.
- **Signature.** `index.json.sig` is `{"key": 3, "algorithm": "ed25519", "signature": <base64>}` over the exact
  bytes of `index.json`. The game knows only slot 3's public key (`modRegistryPublicKeys()`, the same bytes as
  `openyamm-mods/keys/mod_registry_ed25519.pub`; a unit test compares them). A missing, malformed or wrong signature
  refuses the whole index ("The mod list was refused"), and nothing from it is shown or cached. The test key exists
  only behind the console's `mods registry fixture <folder> <key>`, which reads files from a folder (never the
  network) into its own cache, `.registry_fixture/`.
- **Index.** Format 1; unknown keys are ignored; the index's `site` must be `https://mods.jasicek.net/`; pictures,
  pages and `comments.json` must be on that site; ids, versions (`x.y.z`), api (`major.minor`), SHA-256 (lowercase hex)
  and every URL (https, lowercase host, no user or port) are checked, and a bad entry refuses the index. Texts lose
  control and bidi characters and are capped. Limits: index 4 MiB, signature 4 KiB, comments 4 MiB, a picture 4 MiB
  and 2048 pixels a side (PNG only, decoded through the image loader), a release `Engine::ModTotalSizeLimit`.
- **Counts and comments.** Likes and downloads come from the signed index only (`stats.json` is not read).
  `comments.json` is unsigned and shown as plain text: author, date and text of the newest five, with the count and
  "Comment on the website"; the details header has "Like or comment on the website". Likes show as the brass
  thumbs-up glyph (`omenu_glyph_like.png`) and the count. Its URLs are not used; both buttons open the mod's `page`,
  which must be on the site.
- **Compatibility.** Against the game's mod API (`ContentModApiMajor.Minor`, 1.0): same major and minor fits; an
  older minor is "Untested" and installs; a newer minor or another major, or a world the game lacks, does not install
  (the badge says why). Install takes the newest release that installs; Update shows when it is newer than the
  installed version.
- **Install.** Only over https, only from github.com, objects.githubusercontent.com,
  release-assets.githubusercontent.com, gitlab.com, codeberg.org, the registry's site and the hosts of the release's
  own URLs; redirects are followed by hand (5 at most), each checked the same way. The download streams to
  `mods/.staging/download-<id>.zip.part` with the size cap (the index's size) and a running SHA-256; a mismatch
  deletes it before anything else ("Checksum"). Then the ZIP's `mod.yml` must name the same id and version, and the
  shared installer (`ContentModInstaller`) checks and publishes it. The mod stays off; the dialog offers "Go to
  Installed". An update first warns that saves made with the old version need it.
- **Sorting.** Most liked, most downloaded, newest (the later of `updated` and the newest release), name; example
  mods always after the others, ties by name.
- **Platforms.** Android and iOS have no HTTP transport: the tab says mods cannot be fetched there. The WinHTTP
  redirect path is compiled (mingw syntax check) but not yet run on Windows.
- **Not done.** Required mods are listed on the details ("It needs these mods too") but not installed with it.
- **Tests.** `openyamm_unit_tests --test-case='*mod registry*'` (live index and key, signatures, schema refusals,
  comments, URL and host rules, compatibility, sorting, fixture install with a checksum refusal, cache);
  `tests/scenarios/mods/registry_install.yml` (signed fixture made by `tests/fixtures/mod_registry/make_fixture.py`);
  desktop tours in `level_generation/ui/mods_page_20261220/native/` (`run_browse_tour.sh`, live and offline comments).

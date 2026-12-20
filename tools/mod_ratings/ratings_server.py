#!/usr/bin/env python3
"""OpenYAMM mod ratings service (mod registry package RG4); README.md beside this file.

Python 3 standard library only. Serves, behind Caddy on 127.0.0.1:
  POST /mods/<id>/rating   {"install": "<32-64 hex>", "stars": 1-5}; one rating per install id and mod, changeable
  GET  /mods/ratings.json  per mod: average, votes, Bayesian score; rebuilt at most every five minutes
  GET  /mods/health

Stores a keyed hash (HMAC-SHA256 with a random per-database salt) of the install id, never the id itself, and no IP
addresses. Rate limits are kept in memory only.

Admin commands (run as the service's user, see README.md): reset-mod, delete-rating, backup, stats.
"""

import argparse
import hashlib
import hmac
import http.server
import ipaddress
import json
import os
import re
import secrets
import signal
import sqlite3
import sys
import threading
import time
import traceback
import urllib.error
import urllib.request
from datetime import datetime, timezone
from email.message import Message

MOD_ID_PATTERN = re.compile(r"[a-z][a-z0-9_]{0,47}")
INSTALL_ID_PATTERN = re.compile(r"[0-9a-fA-F]{32,64}")
RATING_PATH = re.compile(r"/mods/([a-z][a-z0-9_]{0,47})/rating")
RATINGS_PATH = "/mods/ratings.json"
HEALTH_PATH = "/mods/health"

MAX_BODY_BYTES = 512
ALLOWED_POST_ORIGINS = frozenset({"https://pjasicek.github.io", "https://mods.jasicek.net"})

# Sorting score: the average of the mod's votes plus PRIOR_VOTES imaginary votes of PRIOR_MEAN stars, so that one
# 5-star vote (score 3.33) does not top a mod with forty votes averaging 4.5 (score 4.33).
PRIOR_MEAN = 3.0
PRIOR_VOTES = 5

RATINGS_TTL_SECONDS = 300
CACHE_CONTROL_RATINGS = "public, max-age=300"

DEFAULT_INDEX_URL = "https://pjasicek.github.io/openyamm-mods/index.json"
INDEX_INTERVAL_SECONDS = 900
INDEX_MAX_BYTES = 8 * 1024 * 1024
INDEX_TIMEOUT_SECONDS = 20

DEFAULT_STATE_DIR = "/var/lib/openyamm-mod-ratings"
DB_FILE_NAME = "ratings.sqlite"
INDEX_CACHE_FILE_NAME = "index_ids.json"

RATINGS_PER_MINUTE = 10
RATINGS_PER_DAY = 100
RATINGS_PER_MINUTE_ALL = 600
MAX_CONCURRENT_REQUESTS = 16


def log(message):
    print(message, file=sys.stderr, flush=True)


# --- Validation -----------------------------------------------------------------------------------------------------

class BadRequest(Exception):
    pass


def _object_without_duplicates(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise BadRequest("duplicate key")
        result[key] = value
    return result


def _reject_constant(name):
    raise BadRequest("invalid number")


def parse_rating_body(body):
    """Returns (install id in lower case, stars) or raises BadRequest."""
    if len(body) > MAX_BODY_BYTES:
        raise BadRequest("body too large")
    try:
        text = body.decode("utf-8")
        document = json.loads(text, object_pairs_hook=_object_without_duplicates, parse_constant=_reject_constant)
    except (UnicodeDecodeError, ValueError, RecursionError):
        raise BadRequest("body is not JSON")
    if not isinstance(document, dict) or set(document) != {"install", "stars"}:
        raise BadRequest("body must be an object with exactly 'install' and 'stars'")
    install = document["install"]
    stars = document["stars"]
    if not isinstance(install, str) or not INSTALL_ID_PATTERN.fullmatch(install):
        raise BadRequest("install must be 32 to 64 hexadecimal characters")
    if type(stars) is not int or not 1 <= stars <= 5:
        raise BadRequest("stars must be an integer from 1 to 5")
    return install.lower(), stars


def is_valid_mod_id(mod_id):
    return isinstance(mod_id, str) and MOD_ID_PATTERN.fullmatch(mod_id) is not None


def client_key(peer_address, forwarded_for):
    """The address a rate limit applies to, or None when it cannot be told.

    X-Forwarded-For is trusted only from a loopback peer (Caddy); its last entry is the address Caddy saw. IPv6
    addresses are limited by their /64, which one subscriber usually holds whole.
    """
    try:
        peer = ipaddress.ip_address(peer_address)
    except ValueError:
        return None
    address = peer
    if peer.is_loopback and forwarded_for:
        last = forwarded_for.split(",")[-1].strip()
        try:
            address = ipaddress.ip_address(last)
        except ValueError:
            return None
    if address.version == 6:
        if address.ipv4_mapped is not None:
            return str(address.ipv4_mapped)
        return str(ipaddress.ip_network(f"{address}/64", strict=False))
    return str(address)


# --- Rate limits ----------------------------------------------------------------------------------------------------

class RateLimiter:
    """Fixed one-minute and one-day windows per address, plus one minute window for everyone. Memory only."""

    def __init__(self, per_minute=RATINGS_PER_MINUTE, per_day=RATINGS_PER_DAY, all_per_minute=RATINGS_PER_MINUTE_ALL,
                 clock=time.time):
        self.m_perMinute = per_minute
        self.m_perDay = per_day
        self.m_allPerMinute = all_per_minute
        self.m_clock = clock
        self.m_lock = threading.Lock()
        self.m_entries = {}
        self.m_all = [-1, 0]
        self.m_lastPruneDay = -1

    def allow(self, key):
        """Returns (allowed, seconds to wait) and counts the attempt when allowed."""
        now = self.m_clock()
        minute = int(now // 60)
        day = int(now // 86400)
        with self.m_lock:
            if day != self.m_lastPruneDay:
                self.m_entries = {k: v for k, v in self.m_entries.items() if v[2] == day}
                self.m_lastPruneDay = day
            entry = self.m_entries.get(key)
            if entry is None:
                entry = [minute, 0, day, 0]
                self.m_entries[key] = entry
            if entry[0] != minute:
                entry[0] = minute
                entry[1] = 0
            if entry[2] != day:
                entry[2] = day
                entry[3] = 0
            if self.m_all[0] != minute:
                self.m_all = [minute, 0]
            if entry[3] >= self.m_perDay:
                return False, int((day + 1) * 86400 - now) + 1
            if entry[1] >= self.m_perMinute or self.m_all[1] >= self.m_allPerMinute:
                return False, int((minute + 1) * 60 - now) + 1
            entry[1] += 1
            entry[3] += 1
            self.m_all[1] += 1
            return True, 0

    def tracked_addresses(self):
        with self.m_lock:
            return len(self.m_entries)


# --- Storage --------------------------------------------------------------------------------------------------------

class RatingStore:
    def __init__(self, path):
        self.m_lock = threading.Lock()
        self.m_db = sqlite3.connect(path, check_same_thread=False, isolation_level=None, timeout=5.0)
        self.m_db.execute("PRAGMA journal_mode=WAL")
        self.m_db.execute("PRAGMA synchronous=NORMAL")
        self.m_db.execute("CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value BLOB NOT NULL)")
        self.m_db.execute(
            "CREATE TABLE IF NOT EXISTS ratings ("
            " mod TEXT NOT NULL,"
            " voter BLOB NOT NULL,"
            " stars INTEGER NOT NULL CHECK (stars BETWEEN 1 AND 5),"
            " day INTEGER NOT NULL,"
            " PRIMARY KEY (mod, voter)) WITHOUT ROWID")
        row = self.m_db.execute("SELECT value FROM meta WHERE key = 'salt'").fetchone()
        if row is None:
            self.m_db.execute("INSERT OR IGNORE INTO meta (key, value) VALUES ('salt', ?)", (secrets.token_bytes(32),))
            row = self.m_db.execute("SELECT value FROM meta WHERE key = 'salt'").fetchone()
        self.m_salt = bytes(row[0])

    def close(self):
        with self.m_lock:
            self.m_db.close()

    def voter(self, install):
        return hmac.new(self.m_salt, install.lower().encode("ascii"), hashlib.sha256).digest()

    def rate(self, mod_id, install, stars, now=None):
        """Stores the rating; returns 'new', 'changed' or 'unchanged'."""
        voter = self.voter(install)
        day = int((time.time() if now is None else now) // 86400)
        with self.m_lock:
            self.m_db.execute("BEGIN IMMEDIATE")
            try:
                row = self.m_db.execute("SELECT stars FROM ratings WHERE mod = ? AND voter = ?",
                                        (mod_id, voter)).fetchone()
                if row is not None and row[0] == stars:
                    result = "unchanged"
                else:
                    self.m_db.execute(
                        "INSERT INTO ratings (mod, voter, stars, day) VALUES (?, ?, ?, ?)"
                        " ON CONFLICT (mod, voter) DO UPDATE SET stars = excluded.stars, day = excluded.day",
                        (mod_id, voter, stars, day))
                    result = "new" if row is None else "changed"
                self.m_db.execute("COMMIT")
            except BaseException:
                self.m_db.execute("ROLLBACK")
                raise
        return result

    def delete_rating(self, mod_id, install):
        with self.m_lock:
            cursor = self.m_db.execute("DELETE FROM ratings WHERE mod = ? AND voter = ?", (mod_id, self.voter(install)))
        return cursor.rowcount

    def reset_mod(self, mod_id):
        with self.m_lock:
            cursor = self.m_db.execute("DELETE FROM ratings WHERE mod = ?", (mod_id,))
        return cursor.rowcount

    def totals(self):
        """Returns {mod id: (votes, sum of stars)}."""
        with self.m_lock:
            rows = self.m_db.execute("SELECT mod, COUNT(*), SUM(stars) FROM ratings GROUP BY mod").fetchall()
        return {mod_id: (votes, total) for mod_id, votes, total in rows}

    def backup(self, destination):
        target = sqlite3.connect(destination)
        try:
            with self.m_lock:
                self.m_db.backup(target)
        finally:
            target.close()


def build_ratings_document(totals, generated):
    mods = {}
    for mod_id in sorted(totals):
        votes, total = totals[mod_id]
        mods[mod_id] = {
            "average": round(total / votes, 2),
            "votes": votes,
            "score": round((PRIOR_MEAN * PRIOR_VOTES + total) / (PRIOR_VOTES + votes), 3),
        }
    return {
        "version": 1,
        "generated": datetime.fromtimestamp(generated, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "score": {"formula": "(prior_mean * prior_votes + sum of stars) / (prior_votes + votes)",
                  "prior_mean": PRIOR_MEAN, "prior_votes": PRIOR_VOTES},
        "mods": mods,
    }


# --- Registry index -------------------------------------------------------------------------------------------------

def extract_mod_ids(document):
    """Mod ids of a registry index: {"mods": [{"id": ...}, ...]}, {"mods": {"<id>": ...}} or [{"id": ...}, ...]."""
    mods = document.get("mods") if isinstance(document, dict) else document
    if isinstance(mods, dict):
        candidates = list(mods.keys())
    elif isinstance(mods, list):
        candidates = []
        for item in mods:
            if not isinstance(item, dict) or "id" not in item:
                raise ValueError("an index entry has no id")
            candidates.append(item["id"])
    else:
        raise ValueError("index has no mods list")
    return frozenset(c for c in candidates if is_valid_mod_id(c))


class _HttpsOnlyRedirects(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not newurl.startswith("https://"):
            raise urllib.error.HTTPError(newurl, code, "redirect away from https refused", headers, fp)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch_url(url):
    if not url.startswith("https://"):
        raise ValueError("the index URL must be https")
    opener = urllib.request.build_opener(_HttpsOnlyRedirects)
    request = urllib.request.Request(url, headers={"User-Agent": "openyamm-mod-ratings"})
    with opener.open(request, timeout=INDEX_TIMEOUT_SECONDS) as response:
        data = response.read(INDEX_MAX_BYTES + 1)
    if len(data) > INDEX_MAX_BYTES:
        raise ValueError("index larger than the cap")
    return data


class IndexWatcher:
    """Mod ids from the registry index, refreshed every 15 minutes; the last good copy is kept (also on disk).

    Until a good copy has been seen, any id matching MOD_ID_PATTERN is accepted.
    """

    def __init__(self, url, cache_path, fetch=fetch_url):
        self.m_url = url
        self.m_cachePath = cache_path
        self.m_fetch = fetch
        self.m_lock = threading.Lock()
        self.m_ids = None
        self.m_lastError = None
        self.m_stop = threading.Event()
        if cache_path and os.path.exists(cache_path):
            try:
                with open(cache_path, "r", encoding="utf-8") as file:
                    self.m_ids = extract_mod_ids(json.load(file))
                log(f"registry index: {len(self.m_ids)} mod ids from the saved copy")
            except (OSError, ValueError) as error:
                log(f"registry index: saved copy unreadable ({error})")

    def refresh(self):
        try:
            ids = extract_mod_ids(json.loads(self.m_fetch(self.m_url)))
        except Exception as error:  # Any failure keeps the last good copy.
            message = f"{type(error).__name__}: {error}"
            with self.m_lock:
                changed = message != self.m_lastError
                self.m_lastError = message
            if changed:
                log(f"registry index: fetch failed ({message}); "
                    + ("keeping the last good copy" if self.m_ids is not None else "accepting ids by pattern"))
            return False
        with self.m_lock:
            changed = ids != self.m_ids
            self.m_ids = ids
            self.m_lastError = None
        if changed:
            log(f"registry index: {len(ids)} mod ids")
            if self.m_cachePath:
                temporary = self.m_cachePath + ".tmp"
                with open(temporary, "w", encoding="utf-8") as file:
                    json.dump({"mods": [{"id": mod_id} for mod_id in sorted(ids)]}, file)
                os.replace(temporary, self.m_cachePath)
        return True

    def is_known(self, mod_id):
        if not is_valid_mod_id(mod_id):
            return False
        with self.m_lock:
            return self.m_ids is None or mod_id in self.m_ids

    def status(self):
        with self.m_lock:
            if self.m_ids is None:
                return {"index": "not loaded; ids accepted by pattern", "known_mods": None}
            return {"index": "stale" if self.m_lastError else "live", "known_mods": len(self.m_ids)}

    def run(self):
        while not self.m_stop.is_set():
            self.refresh()
            self.m_stop.wait(INDEX_INTERVAL_SECONDS)

    def start(self):
        thread = threading.Thread(target=self.run, name="index", daemon=True)
        thread.start()
        return thread

    def stop(self):
        self.m_stop.set()


# --- HTTP -----------------------------------------------------------------------------------------------------------

class RatingsApp:
    def __init__(self, store, limiter, index, clock=time.time):
        self.m_store = store
        self.m_limiter = limiter
        self.m_index = index
        self.m_clock = clock
        self.m_lock = threading.Lock()
        self.m_ratingsBody = None
        self.m_ratingsTime = 0.0

    def ratings_body(self):
        with self.m_lock:
            now = self.m_clock()
            if self.m_ratingsBody is None or now - self.m_ratingsTime >= RATINGS_TTL_SECONDS:
                document = build_ratings_document(self.m_store.totals(), now)
                self.m_ratingsBody = json.dumps(document, separators=(",", ":")).encode("utf-8")
                self.m_ratingsTime = now
            return self.m_ratingsBody


class RatingsHandler(http.server.BaseHTTPRequestHandler):
    server_version = "openyamm-mod-ratings"
    sys_version = ""
    timeout = 10

    def log_message(self, format, *args):
        pass  # No access log: it would hold addresses.

    def send_error(self, code, message=None, explain=None):
        self.send_json(code, {"error": message or http.HTTPStatus(code).phrase})

    def send_json(self, status, document, headers=None, cache_control="no-store"):
        body = document if isinstance(document, bytes) else json.dumps(document).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", cache_control)
        self.send_header("X-Content-Type-Options", "nosniff")
        for name, value in (headers or {}).items():
            self.send_header(name, value)
        self.send_header("Connection", "close")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def _path(self):
        return self.path.split("?", 1)[0]

    def _guarded(self, method):
        try:
            method()
        except (BrokenPipeError, ConnectionResetError, TimeoutError):
            pass
        except Exception:
            log("request failed:\n" + traceback.format_exc())
            try:
                self.send_json(500, {"error": "internal error"})
            except OSError:
                pass

    def do_GET(self):
        self._guarded(self._get)

    def do_POST(self):
        self._guarded(self._post)

    def do_OPTIONS(self):
        self._guarded(self._options)

    def _get(self):
        app = self.server.m_app
        path = self._path()
        if path == RATINGS_PATH:
            self.send_json(200, app.ratings_body(), {"Access-Control-Allow-Origin": "*"}, CACHE_CONTROL_RATINGS)
        elif path == HEALTH_PATH:
            document = {"ok": True}
            document.update(app.m_index.status())
            self.send_json(200, document, {"Access-Control-Allow-Origin": "*"})
        elif RATING_PATH.fullmatch(path):
            self.send_json(405, {"error": "use POST"}, {"Allow": "POST, OPTIONS"})
        else:
            self.send_json(404, {"error": "not found"})

    def _options(self):
        path = self._path()
        if path in (RATINGS_PATH, HEALTH_PATH):
            self.send_json(204, b"", {"Access-Control-Allow-Origin": "*",
                                      "Access-Control-Allow-Methods": "GET, OPTIONS",
                                      "Access-Control-Max-Age": "86400"})
        elif RATING_PATH.fullmatch(path):
            origin = self.headers.get("Origin")
            if origin not in ALLOWED_POST_ORIGINS:
                self.send_json(403, {"error": "origin not allowed"})
                return
            self.send_json(204, b"", {"Access-Control-Allow-Origin": origin,
                                      "Vary": "Origin",
                                      "Access-Control-Allow-Methods": "POST, OPTIONS",
                                      "Access-Control-Allow-Headers": "Content-Type",
                                      "Access-Control-Max-Age": "86400"})
        else:
            self.send_json(404, {"error": "not found"})

    def _post(self):
        app = self.server.m_app
        match = RATING_PATH.fullmatch(self.path)
        if match is None:
            self.send_json(404, {"error": "not found"})
            return
        mod_id = match.group(1)

        cors = {}
        origin = self.headers.get("Origin")
        if origin is not None:
            if origin not in ALLOWED_POST_ORIGINS:
                self.send_json(403, {"error": "origin not allowed"})
                return
            cors = {"Access-Control-Allow-Origin": origin, "Vary": "Origin"}

        forwarded = self.headers.get_all("X-Forwarded-For")
        key = client_key(self.client_address[0], ",".join(forwarded) if forwarded else None)
        if key is None:
            self.send_json(400, {"error": "bad client address"}, cors)
            return
        allowed, retry_after = app.m_limiter.allow(key)
        if not allowed:
            self.send_json(429, {"error": "too many ratings, try later"}, dict(cors, **{"Retry-After": str(retry_after)}))
            return

        content_type = Message()
        content_type["Content-Type"] = self.headers.get("Content-Type", "")
        if content_type.get_content_type() != "application/json":
            self.send_json(415, {"error": "Content-Type must be application/json"}, cors)
            return
        if self.headers.get("Transfer-Encoding") is not None:
            self.send_json(411, {"error": "Content-Length required"}, cors)
            return
        length_text = self.headers.get("Content-Length")
        if length_text is None:
            self.send_json(411, {"error": "Content-Length required"}, cors)
            return
        if not length_text.isascii() or not length_text.isdigit() or len(length_text) > 6:
            self.send_json(400, {"error": "bad Content-Length"}, cors)
            return
        length = int(length_text)
        if length > MAX_BODY_BYTES:
            self.send_json(413, {"error": f"body over {MAX_BODY_BYTES} bytes"}, cors)
            return
        body = self.rfile.read(length)
        if len(body) != length:
            self.send_json(400, {"error": "body shorter than Content-Length"}, cors)
            return
        try:
            install, stars = parse_rating_body(body)
        except BadRequest as error:
            self.send_json(400, {"error": str(error)}, cors)
            return
        if not app.m_index.is_known(mod_id):
            self.send_json(404, {"error": "unknown mod"}, cors)
            return
        result = app.m_store.rate(mod_id, install, stars)
        self.send_json(200, {"ok": True, "mod": mod_id, "stars": stars, "result": result}, cors)


class RatingsServer(http.server.ThreadingHTTPServer):
    """A thread per request, at most MAX_CONCURRENT_REQUESTS at once; more are closed at once."""

    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, address, app, max_concurrent=MAX_CONCURRENT_REQUESTS):
        super().__init__(address, RatingsHandler)
        self.m_app = app
        self.m_slots = threading.BoundedSemaphore(max_concurrent)

    def process_request(self, request, client_address):
        if not self.m_slots.acquire(blocking=False):
            self.shutdown_request(request)
            return
        try:
            threading.Thread(target=self._serve, args=(request, client_address), daemon=True).start()
        except RuntimeError:
            self.m_slots.release()
            self.shutdown_request(request)

    def _serve(self, request, client_address):
        try:
            self.process_request_thread(request, client_address)
        finally:
            self.m_slots.release()

    def handle_error(self, request, client_address):
        log("connection error:\n" + traceback.format_exc())


# --- Command line ---------------------------------------------------------------------------------------------------

def serve(arguments):
    os.makedirs(arguments.state_dir, exist_ok=True)
    store = RatingStore(os.path.join(arguments.state_dir, DB_FILE_NAME))
    index = IndexWatcher(arguments.index_url, os.path.join(arguments.state_dir, INDEX_CACHE_FILE_NAME))
    app = RatingsApp(store, RateLimiter(), index)
    threading.stack_size(512 * 1024)
    server = RatingsServer((arguments.listen, arguments.port), app)

    def stop(signum, frame):
        raise SystemExit(0)

    signal.signal(signal.SIGTERM, stop)
    index.start()
    log(f"mod ratings on http://{arguments.listen}:{arguments.port}, index {arguments.index_url}")
    try:
        server.serve_forever()
    finally:
        index.stop()
        server.server_close()
        store.close()


def admin_store(arguments):
    path = os.path.join(arguments.state_dir, DB_FILE_NAME)
    if not os.path.exists(path):
        raise SystemExit(f"no database at {path}")
    return RatingStore(path)


def main(argv=None):
    parser = argparse.ArgumentParser(description="OpenYAMM mod ratings service")
    parser.add_argument("--state-dir", default=os.environ.get("STATE_DIRECTORY", DEFAULT_STATE_DIR))
    commands = parser.add_subparsers(dest="command")
    serve_parser = commands.add_parser("serve", help="run the service (the default)")
    serve_parser.add_argument("--listen", default="127.0.0.1")
    serve_parser.add_argument("--port", type=int, default=8095)
    serve_parser.add_argument("--index-url", default=DEFAULT_INDEX_URL)
    reset_parser = commands.add_parser("reset-mod", help="delete every rating of one mod")
    reset_parser.add_argument("mod")
    delete_parser = commands.add_parser("delete-rating", help="delete one install id's rating of one mod")
    delete_parser.add_argument("mod")
    delete_parser.add_argument("install")
    backup_parser = commands.add_parser("backup", help="write a consistent copy of the database")
    backup_parser.add_argument("destination")
    commands.add_parser("stats", help="print votes per mod")
    parser.set_defaults(listen="127.0.0.1", port=8095, index_url=DEFAULT_INDEX_URL)
    arguments = parser.parse_args(argv)

    if arguments.command in (None, "serve"):
        serve(arguments)
        return 0
    store = admin_store(arguments)
    try:
        if arguments.command == "reset-mod":
            print(f"deleted {store.reset_mod(arguments.mod)} ratings of {arguments.mod}; "
                  "ratings.json shows it within five minutes")
        elif arguments.command == "delete-rating":
            print(f"deleted {store.delete_rating(arguments.mod, arguments.install)} rating; "
                  "ratings.json shows it within five minutes")
        elif arguments.command == "backup":
            store.backup(arguments.destination)
            print(f"wrote {arguments.destination}")
        elif arguments.command == "stats":
            print(json.dumps(build_ratings_document(store.totals(), time.time()), indent=2))
    finally:
        store.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())

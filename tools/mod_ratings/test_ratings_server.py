#!/usr/bin/env python3
"""Unit tests of ratings_server.py: python3 -m unittest discover -s tools/mod_ratings"""

import http.client
import json
import os
import sqlite3
import sys
import tempfile
import threading
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import ratings_server as rs  # noqa: E402

INSTALL_A = "0123456789abcdef0123456789abcdef"
INSTALL_B = "fedcba9876543210fedcba9876543210fedcba9876543210"


class FakeClock:
    def __init__(self, now=1_800_000_000.0):
        self.now = now

    def __call__(self):
        return self.now


class ValidationTest(unittest.TestCase):
    def parse(self, document):
        return rs.parse_rating_body(document.encode("utf-8") if isinstance(document, str) else document)

    def test_good_body(self):
        self.assertEqual(self.parse('{"install": "%s", "stars": 4}' % INSTALL_A.upper()), (INSTALL_A, 4))
        self.assertEqual(self.parse(json.dumps({"stars": 1, "install": "a" * 64})), ("a" * 64, 1))

    def test_bad_bodies(self):
        bad = [
            b"", b"not json", b"\xff\xfe", b"[]", b"null", b'"x"',
            json.dumps({"install": INSTALL_A}),
            json.dumps({"install": INSTALL_A, "stars": 3, "extra": 1}),
            '{"install": "%s", "stars": 3, "stars": 4}' % INSTALL_A,
            json.dumps({"install": INSTALL_A, "stars": True}),
            json.dumps({"install": INSTALL_A, "stars": 4.0}),
            json.dumps({"install": INSTALL_A, "stars": "4"}),
            json.dumps({"install": INSTALL_A, "stars": 0}),
            json.dumps({"install": INSTALL_A, "stars": 6}),
            '{"install": "%s", "stars": NaN}' % INSTALL_A,
            json.dumps({"install": "a" * 31, "stars": 3}),
            json.dumps({"install": "a" * 65, "stars": 3}),
            json.dumps({"install": "g" * 32, "stars": 3}),
            json.dumps({"install": INSTALL_A + "\n", "stars": 3}),
            json.dumps({"install": 12345678901234567890123456789012, "stars": 3}),
            json.dumps({"install": "\u0661" * 32, "stars": 3}),
            ("[" * 300) + ("]" * 300),
            json.dumps({"install": INSTALL_A, "stars": 3, "pad": "x" * 600}),
        ]
        for body in bad:
            with self.subTest(body=body[:60]):
                with self.assertRaises(rs.BadRequest):
                    self.parse(body)

    def test_mod_ids(self):
        for good in ["a", "my_mod", "x" + "1" * 47]:
            self.assertTrue(rs.is_valid_mod_id(good), good)
        for bad in ["", "1mod", "_x", "Mod", "my-mod", "x" * 49, "mod\n", "mod.x", None, 5]:
            self.assertFalse(rs.is_valid_mod_id(bad), bad)

    def test_client_key(self):
        self.assertEqual(rs.client_key("127.0.0.1", "203.0.113.5"), "203.0.113.5")
        self.assertEqual(rs.client_key("127.0.0.1", "198.51.100.1, 203.0.113.5"), "203.0.113.5")
        self.assertEqual(rs.client_key("127.0.0.1", None), "127.0.0.1")
        self.assertEqual(rs.client_key("198.51.100.7", "203.0.113.5"), "198.51.100.7")
        self.assertEqual(rs.client_key("127.0.0.1", "2001:db8:1:2:3:4:5:6"), "2001:db8:1:2::/64")
        self.assertEqual(rs.client_key("127.0.0.1", "::ffff:203.0.113.9"), "203.0.113.9")
        self.assertIsNone(rs.client_key("127.0.0.1", "garbage"))
        self.assertIsNone(rs.client_key("not an address", None))


class RateLimiterTest(unittest.TestCase):
    def test_per_minute_then_next_minute(self):
        clock = FakeClock(1_800_000_000.0 - (1_800_000_000.0 % 86400) + 3600)
        limiter = rs.RateLimiter(per_minute=10, per_day=100, all_per_minute=1000, clock=clock)
        for _ in range(10):
            self.assertTrue(limiter.allow("a")[0])
        allowed, retry = limiter.allow("a")
        self.assertFalse(allowed)
        self.assertTrue(1 <= retry <= 61)
        self.assertTrue(limiter.allow("b")[0])
        clock.now += 60
        self.assertTrue(limiter.allow("a")[0])

    def test_per_day(self):
        clock = FakeClock(1_800_000_000.0 - (1_800_000_000.0 % 86400) + 3600)
        limiter = rs.RateLimiter(per_minute=10, per_day=100, all_per_minute=1000, clock=clock)
        for _ in range(10):
            for _ in range(10):
                self.assertTrue(limiter.allow("a")[0])
            clock.now += 60
        allowed, retry = limiter.allow("a")
        self.assertFalse(allowed)
        self.assertGreater(retry, 60)
        clock.now += 86400
        self.assertTrue(limiter.allow("a")[0])
        self.assertEqual(limiter.tracked_addresses(), 1)

    def test_everyone_per_minute(self):
        clock = FakeClock()
        limiter = rs.RateLimiter(per_minute=10, per_day=100, all_per_minute=3, clock=clock)
        self.assertTrue(limiter.allow("a")[0])
        self.assertTrue(limiter.allow("b")[0])
        self.assertTrue(limiter.allow("c")[0])
        self.assertFalse(limiter.allow("d")[0])

    def test_refused_attempts_are_not_counted(self):
        clock = FakeClock(1_800_000_000.0 - (1_800_000_000.0 % 86400) + 3600)
        limiter = rs.RateLimiter(per_minute=2, per_day=3, all_per_minute=1000, clock=clock)
        limiter.allow("a")
        limiter.allow("a")
        for _ in range(20):
            self.assertFalse(limiter.allow("a")[0])
        clock.now += 60
        self.assertTrue(limiter.allow("a")[0])


class StoreTest(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.directory.name, "ratings.sqlite")
        self.store = rs.RatingStore(self.path)

    def tearDown(self):
        self.store.close()
        self.directory.cleanup()

    def test_rating_change(self):
        self.assertEqual(self.store.rate("mod_a", INSTALL_A, 5), "new")
        self.assertEqual(self.store.rate("mod_a", INSTALL_A, 5), "unchanged")
        self.assertEqual(self.store.rate("mod_a", INSTALL_A.upper(), 2), "changed")
        self.assertEqual(self.store.rate("mod_b", INSTALL_A, 3), "new")
        self.assertEqual(self.store.totals(), {"mod_a": (1, 2), "mod_b": (1, 3)})

    def test_install_id_is_never_stored(self):
        self.store.rate("mod_a", INSTALL_A, 4)
        self.store.close()
        connection = sqlite3.connect(self.path)
        rows = connection.execute("SELECT mod, voter, stars FROM ratings").fetchall()
        connection.close()
        self.assertEqual(len(rows), 1)
        self.assertEqual(len(rows[0][1]), 32)
        self.assertNotIn(INSTALL_A.encode(), bytes(rows[0][1]))
        for name in os.listdir(self.directory.name):
            with open(os.path.join(self.directory.name, name), "rb") as file:
                self.assertNotIn(INSTALL_A.encode(), file.read())
        self.store = rs.RatingStore(self.path)
        self.assertEqual(self.store.rate("mod_a", INSTALL_A, 1), "changed")

    def test_salts_differ_between_databases(self):
        other = rs.RatingStore(os.path.join(self.directory.name, "other.sqlite"))
        self.assertNotEqual(self.store.voter(INSTALL_A), other.voter(INSTALL_A))
        other.close()

    def test_delete_and_reset(self):
        self.store.rate("mod_a", INSTALL_A, 4)
        self.store.rate("mod_a", INSTALL_B, 2)
        self.store.rate("mod_b", INSTALL_B, 2)
        self.assertEqual(self.store.delete_rating("mod_a", INSTALL_A), 1)
        self.assertEqual(self.store.delete_rating("mod_a", INSTALL_A), 0)
        self.assertEqual(self.store.reset_mod("mod_a"), 1)
        self.assertEqual(self.store.totals(), {"mod_b": (1, 2)})

    def test_backup(self):
        self.store.rate("mod_a", INSTALL_A, 4)
        destination = os.path.join(self.directory.name, "copy.sqlite")
        self.store.backup(destination)
        copy = rs.RatingStore(destination)
        self.assertEqual(copy.totals(), {"mod_a": (1, 4)})
        self.assertEqual(copy.rate("mod_a", INSTALL_A, 3), "changed")
        copy.close()


class AggregationTest(unittest.TestCase):
    def test_document(self):
        document = rs.build_ratings_document({"zeta": (1, 5), "alpha": (40, 180), "mid": (3, 10)}, 1_800_000_000)
        self.assertEqual(list(document["mods"]), ["alpha", "mid", "zeta"])
        self.assertEqual(document["mods"]["zeta"], {"average": 5.0, "votes": 1, "score": round(20 / 6, 3)})
        self.assertEqual(document["mods"]["alpha"], {"average": 4.5, "votes": 40, "score": round(195 / 45, 3)})
        self.assertEqual(document["mods"]["mid"]["average"], 3.33)
        self.assertGreater(document["mods"]["alpha"]["score"], document["mods"]["zeta"]["score"])
        self.assertEqual(document["score"]["prior_mean"], 3.0)
        self.assertEqual(document["score"]["prior_votes"], 5)
        self.assertEqual(document["generated"], "2027-01-15T08:00:00Z")


class IndexTest(unittest.TestCase):
    def test_extract_formats(self):
        self.assertEqual(rs.extract_mod_ids({"mods": [{"id": "a"}, {"id": "b_2"}, {"id": "Bad"}]}),
                         frozenset({"a", "b_2"}))
        self.assertEqual(rs.extract_mod_ids({"mods": {"a": {}, "c": {}}}), frozenset({"a", "c"}))
        self.assertEqual(rs.extract_mod_ids([{"id": "x"}]), frozenset({"x"}))
        self.assertEqual(rs.extract_mod_ids({"mods": []}), frozenset())
        for bad in [{}, {"mods": "x"}, {"mods": [1]}, {"mods": [{"name": "a"}]}, 5]:
            with self.assertRaises(ValueError):
                rs.extract_mod_ids(bad)

    def test_watcher_keeps_last_good_copy(self):
        with tempfile.TemporaryDirectory() as directory:
            cache = os.path.join(directory, "index_ids.json")
            responses = []

            def fetch(url):
                result = responses.pop(0)
                if isinstance(result, Exception):
                    raise result
                return result

            watcher = rs.IndexWatcher("https://example.invalid/index.json", cache, fetch)
            responses.append(OSError("404"))
            self.assertFalse(watcher.refresh())
            self.assertTrue(watcher.is_known("anything"))
            self.assertFalse(watcher.is_known("Bad-Id"))
            self.assertIsNone(watcher.status()["known_mods"])

            responses.append(json.dumps({"mods": [{"id": "real_mod"}]}).encode())
            self.assertTrue(watcher.refresh())
            self.assertTrue(watcher.is_known("real_mod"))
            self.assertFalse(watcher.is_known("anything"))
            self.assertEqual(watcher.status(), {"index": "live", "known_mods": 1})

            responses.append(b"{broken")
            self.assertFalse(watcher.refresh())
            self.assertTrue(watcher.is_known("real_mod"))
            self.assertEqual(watcher.status()["index"], "stale")

            restarted = rs.IndexWatcher("https://example.invalid/index.json", cache, fetch)
            self.assertTrue(restarted.is_known("real_mod"))
            self.assertFalse(restarted.is_known("anything"))


class HttpTest(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.store = rs.RatingStore(os.path.join(self.directory.name, "ratings.sqlite"))
        self.clock = FakeClock()
        self.limiter = rs.RateLimiter(per_minute=10, per_day=100, all_per_minute=1000, clock=self.clock)
        self.index = rs.IndexWatcher("https://example.invalid/index.json", None,
                                     lambda url: json.dumps({"mods": [{"id": "known_mod"}]}).encode())
        self.app = rs.RatingsApp(self.store, self.limiter, self.index, clock=self.clock)
        self.server = rs.RatingsServer(("127.0.0.1", 0), self.app)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.store.close()
        self.directory.cleanup()

    def request(self, method, path, body=None, headers=None):
        connection = http.client.HTTPConnection("127.0.0.1", self.server.server_address[1], timeout=5)
        all_headers = {"Content-Type": "application/json"} if body is not None else {}
        all_headers.update(headers or {})
        connection.request(method, path, body=body, headers=all_headers)
        response = connection.getresponse()
        data = response.read()
        connection.close()
        return response.status, response, json.loads(data) if data else None

    def rate(self, mod_id="any_mod", install=INSTALL_A, stars=4, headers=None):
        body = json.dumps({"install": install, "stars": stars})
        return self.request("POST", f"/mods/{mod_id}/rating", body, headers)

    def test_rating_and_change(self):
        status, _, document = self.rate(stars=4)
        self.assertEqual((status, document["result"]), (200, "new"))
        status, _, document = self.rate(stars=2)
        self.assertEqual((status, document["result"]), (200, "changed"))
        self.assertEqual(self.store.totals(), {"any_mod": (1, 2)})

    def test_bad_requests(self):
        self.assertEqual(self.rate(stars=9)[0], 400)
        self.assertEqual(self.rate(mod_id="Bad-Mod")[0], 404)
        self.assertEqual(self.request("POST", "/mods/x/rating", "x" * 600)[0], 413)
        self.assertEqual(self.request("POST", "/mods/x/rating", "{}", {"Content-Type": "text/plain"})[0], 415)
        self.assertEqual(self.request("POST", "/mods/x/rating?a=1", "{}")[0], 404)
        self.assertEqual(self.request("POST", "/other", "{}")[0], 404)
        self.assertEqual(self.request("GET", "/mods/x/rating")[0], 405)
        self.assertEqual(self.request("GET", "/")[0], 404)
        self.assertEqual(self.request("DELETE", "/mods/x/rating")[0], 501)

    def test_unknown_mod_once_index_is_live(self):
        self.index.refresh()
        self.assertEqual(self.rate(mod_id="any_mod")[0], 404)
        self.assertEqual(self.rate(mod_id="known_mod")[0], 200)

    def test_cors(self):
        status, response, _ = self.rate(headers={"Origin": "https://evil.example"})
        self.assertEqual(status, 403)
        status, response, _ = self.rate(headers={"Origin": "https://pjasicek.github.io"})
        self.assertEqual(status, 200)
        self.assertEqual(response.getheader("Access-Control-Allow-Origin"), "https://pjasicek.github.io")
        status, response, _ = self.request("OPTIONS", "/mods/x/rating", headers={"Origin": "https://mods.jasicek.net"})
        self.assertEqual(status, 204)
        self.assertEqual(response.getheader("Access-Control-Allow-Origin"), "https://mods.jasicek.net")
        self.assertIn("POST", response.getheader("Access-Control-Allow-Methods"))
        status, _, _ = self.request("OPTIONS", "/mods/x/rating", headers={"Origin": "https://evil.example"})
        self.assertEqual(status, 403)
        status, response, _ = self.rate()
        self.assertIsNone(response.getheader("Access-Control-Allow-Origin"))

    def test_rate_limit_by_forwarded_address(self):
        for stars in [1, 2, 3, 4, 5, 1, 2, 3, 4, 5]:
            self.assertEqual(self.rate(stars=stars, headers={"X-Forwarded-For": "203.0.113.5"})[0], 200)
        status, response, _ = self.rate(headers={"X-Forwarded-For": "203.0.113.5"})
        self.assertEqual(status, 429)
        self.assertIsNotNone(response.getheader("Retry-After"))
        self.assertEqual(self.rate(headers={"X-Forwarded-For": "203.0.113.6"})[0], 200)
        self.clock.now += 60
        self.assertEqual(self.rate(headers={"X-Forwarded-For": "203.0.113.5"})[0], 200)

    def test_ratings_json_is_cached_for_five_minutes(self):
        self.rate(mod_id="any_mod", stars=5)
        status, response, document = self.request("GET", "/mods/ratings.json")
        self.assertEqual(status, 200)
        self.assertEqual(response.getheader("Access-Control-Allow-Origin"), "*")
        self.assertEqual(response.getheader("Cache-Control"), "public, max-age=300")
        self.assertEqual(document["mods"]["any_mod"]["votes"], 1)
        self.rate(mod_id="any_mod", install=INSTALL_B, stars=1)
        self.clock.now += 299
        self.assertEqual(self.request("GET", "/mods/ratings.json")[2]["mods"]["any_mod"]["votes"], 1)
        self.clock.now += 1
        document = self.request("GET", "/mods/ratings.json?t=1")[2]
        self.assertEqual(document["mods"]["any_mod"], {"average": 3.0, "votes": 2, "score": 3.0})

    def test_health(self):
        status, response, document = self.request("GET", "/mods/health")
        self.assertEqual(status, 200)
        self.assertTrue(document["ok"])
        self.assertIsNone(document["known_mods"])


if __name__ == "__main__":
    unittest.main()

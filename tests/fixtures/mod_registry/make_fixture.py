#!/usr/bin/env python3
"""Writes the local mod registry the Browse tab's tests read (tests/ModRegistryTests.cpp,
tests/scenarios/mods/registry_install.yml): site/<host>/<path> for every https address, as the game's folder fetcher
(createFolderModRegistryFetcher) reads it.

    python3 tests/fixtures/mod_registry/make_fixture.py

- rg_fixture-1.0.0.zip: the mod in rg_fixture/, zipped deterministically; its mirror address is missing on purpose,
  so an install falls back to the modder's address.
- index.json lists rg_fixture (fits), rg_bad_hash (the same ZIP under a wrong SHA-256: refused) and rg_newer_api
  (api 1.9: needs a newer game), signed in index.json.sig with the TEST key below (key slot 3, as the registry's).
  The game trusts this key only for a local folder given by a test (the console's `mods registry fixture`), never for
  the network; the registry's real key is compiled in (game/mods/ModRegistry.cpp).
- comments.json and small PNG pictures.
Needs the Python package cryptography.
"""
import base64
import hashlib
import json
import struct
import zipfile
import zlib
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat

HERE = Path(__file__).resolve().parent
SITE = "https://mods.jasicek.net/"
# A test seed, public in this repository. It signs fixtures only.
TEST_SEED = bytes((index * 11 + 5) % 256 for index in range(32))
ZIP_URL = "https://github.com/openyamm-test/rg-fixture/releases/download/v1.0.0/rg_fixture-1.0.0.zip"


def local(url):
    assert url.startswith("https://")
    return HERE / "site" / url[len("https://"):]


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def png(width, height, rgb):
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xffffffff)

    rows = b"".join(b"\x00" + bytes(rgb) * width for _ in range(height))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(rows, 9)) + chunk(b"IEND", b""))


def mod_zip():
    path = local(ZIP_URL)
    path.parent.mkdir(parents=True, exist_ok=True)
    source = HERE / "rg_fixture"
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        for file in sorted(p for p in source.rglob("*") if p.is_file()):
            info = zipfile.ZipInfo("rg_fixture/" + file.relative_to(source).as_posix(), (1980, 1, 1, 0, 0, 0))
            info.external_attr = 0o644 << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, file.read_bytes())
    data = path.read_bytes()
    return len(data), hashlib.sha256(data).hexdigest()


def picture(mod_id, name, rgb, caption=None):
    url = f"{SITE}images/{mod_id}/1.0.0/{name}.png"
    thumb = f"{SITE}images/{mod_id}/1.0.0/{name}-thumb.png"
    write(local(url), png(64, 36, rgb))
    write(local(thumb), png(32, 18, rgb))
    entry = {"url": url, "thumb": thumb, "width": 64, "height": 36}
    if caption is not None:
        entry["caption"] = caption
    return entry


def mod(mod_id, name, summary, likes, downloads, api, sha256, size, rgb, example=False):
    return {
        "id": mod_id, "name": name, "author": "OpenYAMM tests", "summary": summary, "example": example,
        "description": f"{name} is a test fixture.\n\nIt changes one encounter chance on Mire of the Damned.",
        "adds": ["One changed encounter chance"], "tags": ["fix"], "links": {},
        "preview": picture(mod_id, "preview", rgb),
        "gallery": [picture(mod_id, "gallery-1", rgb, "A plain colour")],
        "page": f"{SITE}mods/{mod_id}/", "discussion": None, "discussion_number": None,
        "updated": "2026-12-20T10:00:00Z", "likes": likes, "downloads": downloads,
        "releases": [{
            "version": "1.0.0", "api": api, "worlds": ["mm6"], "requires": [], "save_schema": 1, "size": size,
            "sha256": sha256,
            "urls": [f"https://github.com/openyamm-test/registry/releases/download/sha256-{sha256}/{mod_id}-1.0.0.zip",
                     ZIP_URL],
            "published": "2026-12-20T10:00:00Z"}],
    }


def main():
    size, sha256 = mod_zip()
    index = {
        "format": 1, "name": "OpenYAMM mod registry (test fixture)", "generated": "2026-12-20T10:00:00Z",
        "site": SITE,
        "info": {"privacy": "Checking for mods contacts GitHub.", "submit": SITE + "submit/",
                 "comments": SITE + "comments.json", "stats": SITE + "stats.json"},
        "mods": [
            mod("rg_fixture", "Registry fixture", "Changes one encounter chance.", 3, 40, "1.0", sha256, size,
                (120, 90, 60)),
            mod("rg_bad_hash", "Registry fixture, wrong checksum", "Its ZIP does not match its checksum.", 9, 5,
                "1.0", "0" * 64, size, (60, 90, 120)),
            mod("rg_newer_api", "Registry fixture, newer API", "Needs a newer game.", 1, 90, "1.9", sha256, size,
                (90, 120, 60)),
        ],
    }
    index_bytes = (json.dumps(index, indent=1, ensure_ascii=False) + "\n").encode("utf-8")
    write(local(SITE + "index.json"), index_bytes)
    key = Ed25519PrivateKey.from_private_bytes(TEST_SEED)
    signature = {"key": 3, "algorithm": "ed25519", "signature": base64.b64encode(key.sign(index_bytes)).decode()}
    write(local(SITE + "index.json.sig"), (json.dumps(signature, indent=1) + "\n").encode())
    public = key.public_key().public_bytes(Encoding.Raw, PublicFormat.Raw).hex()
    write(HERE / "test_key.pub", (public + "\n").encode())
    comments = {"format": 1, "mods": {"rg_fixture": {"discussion": None, "likes": 3, "count": 2, "comments": [
        {"author": "kestrel", "date": "2026-12-19T08:00:00Z", "text": "Works on my save.", "url": SITE},
        {"author": "tharin", "date": "2026-12-20T09:00:00Z", "text": "Thanks!\nA second line.", "url": SITE}]}}}
    write(local(SITE + "comments.json"), (json.dumps(comments, indent=1) + "\n").encode())
    print(f"rg_fixture-1.0.0.zip {size} bytes, sha256 {sha256}; test key {public}")


if __name__ == "__main__":
    main()

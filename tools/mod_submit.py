#!/usr/bin/env python3
"""Submits a content mod's release to the OpenYAMM mod registry (github.com/pjasicek/openyamm-mods).

    python3 tools/mod_submit.py <mod folder> [--url <release ZIP URL>] [--repository <mod repository URL>]
        [--contact github:<you>] [--notes <text>] [--web | --create --confirm-rights]

It fills the registry's "Submit a mod" issue form (.github/ISSUE_TEMPLATE/submit-mod.yml there) from the mod folder
(`mods/<id>/` of the mod's repository): id and version from mod.yml, the repository from the folder's git remote, the
ZIP's URL from the GitHub release `v<version>` (its asset `<id>-<version>.zip`, as `oymap mod zip` names it), the
contact from the GitHub login of `gh`. Then, by default, it prints the form's link with every field filled in: the
author opens it, ticks the rights box and presses "Create". `--web` opens that link in the browser. `--create
--confirm-rights` opens the issue itself with `gh issue create`; pass --confirm-rights only when the author has said
that they made the mod or may share all of it, that it holds no files taken from other games or mods without
permission, and that the registry may mirror the ZIP (the form's checkbox). The registry's bot turns the issue into a
pull request within minutes and comments its check on the issue.

A translation add-on (mod.yml `translation_for`) needs no listing.yml: the registry then shows it from the listing of
the mod it translates. Its folder may hold only mod.yml, languages/<language>/text/mod.po and, when it carries a
listing of its own, listing.yml and listing/<name>.png; anything else is refused here, as the registry would.

Needs python3 with PyYAML, and the GitHub CLI `gh` (logged in) for the defaults and --create.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import urllib.parse
import webbrowser
from pathlib import Path

import yaml

REGISTRY = "pjasicek/openyamm-mods"
TEMPLATE = "submit-mod.yml"
RIGHTS = ("I made this mod or have the right to share all of its content, it holds no files taken from other games "
          "or other mods without permission, and I agree that the registry mirrors the ZIP.")
ID_PATTERN = re.compile(r"^[a-z][a-z0-9_]{0,47}$")
VERSION_PATTERN = re.compile(r"^[0-9]+(\.[0-9]+){0,2}$")

# A translation add-on (mod.yml `translation_for`), as the registry checks one (tools/registry_lib.py there,
# docs/plans/MOD_REGISTRY.md "Translation add-ons"): its manifest, its catalogues and, optionally, its listing.
LANGUAGE_CATALOGUE = re.compile(r"^languages/[A-Za-z][A-Za-z0-9_-]{0,15}/text/mod\.po$")
ADDON_LISTING_PICTURE = re.compile(r"^listing/[a-z0-9][a-z0-9_-]{0,63}\.png$")
ADDON_FORBIDDEN_KEYS = ("compatible_from", "map_state_revisions", "save_schema", "worlds", "requires", "tables", "maps", "scripts", "idRanges", "bindings",
                        "writes_qbits", "aliases", "lua_api", "settings", "endings", "replaces_events", "defeats",
                        "allow_add_to_save", "allow_remove_from_save", "renumbered")
ADDON_FILE_LIMIT = 512


def run(*command, cwd=None):
    result = subprocess.run(command, cwd=cwd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"{' '.join(command[:3])} failed: {result.stderr.strip() or result.stdout.strip()}")
    return result.stdout.strip()


def https_repository(remote):
    """A git remote as the HTTPS page of its repository (git@github.com:a/b.git -> https://github.com/a/b)."""
    match = re.match(r"^(?:ssh://)?git@([^:/]+)[:/](.+?)(?:\.git)?/?$", remote)
    if match:
        return f"https://{match.group(1)}/{match.group(2)}"
    match = re.match(r"^https://(?:[^@/]+@)?(.+?)(?:\.git)?/?$", remote)
    return f"https://{match.group(1)}" if match else None


def github_slug(repository):
    match = re.match(r"^https://github\.com/([^/]+/[^/]+)$", repository or "")
    return match.group(1) if match else None


def release_asset_url(slug, version, name):
    """The download URL of the release v<version>'s asset `name`, or an error text."""
    try:
        data = json.loads(run("gh", "release", "view", f"v{version}", "--repo", slug, "--json", "assets,isDraft"))
    except RuntimeError as error:
        return None, (f"{slug} has no release v{version} ({error}). Make it first: gh release create v{version} "
                      f"dist/{name} --repo {slug} --title ... --notes ...")
    if data.get("isDraft"):
        return None, (f"the release v{version} of {slug} is a draft: publish it first "
                      f"(gh release edit v{version} --draft=false)")
    for asset in data.get("assets", []):
        if asset.get("name") == name:
            return asset.get("url") or f"https://github.com/{slug}/releases/download/v{version}/{name}", None
    return None, f"the release v{version} of {slug} has no asset {name}: gh release upload v{version} dist/{name} --repo {slug}"


class ManifestLoader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        result = super().construct_mapping(node, deep)
        if len(result) != len(node.value):
            raise yaml.constructor.ConstructorError(None, None, "duplicate mapping key", node.start_mark)
        return result


def save_compatibility_problems(manifest):
    if not {"compatible_from", "map_state_revisions"}.intersection(manifest):
        return []
    problems = []
    if not re.fullmatch(r"1\.[0-9]+", str(manifest.get("api"))) or not str(manifest["api"]).split(".")[1].strip("0"):
        problems.append("mod.yml: save compatibility requires api 1.1")
    if "compatible_from" in manifest:
        def parts(value):
            if isinstance(value, str) and VERSION_PATTERN.fullmatch(value):
                numbers = [int(n) for n in value.split(".") if len(n) <= 10]
                if len(numbers) == len(value.split(".")) and max(numbers) <= 4294967295:
                    return numbers + [0] * (3 - len(numbers))
            return []

        floor = parts(manifest["compatible_from"])
        if not floor or floor >= parts(manifest.get("version")):
            problems.append("mod.yml: compatible_from must be an earlier quoted dotted version")
    revisions = manifest.get("map_state_revisions", {})
    targets = set()
    for section, key in (("maps", "file"), ("scripts", "map")):
        entries = manifest.get(section)
        if isinstance(entries, list):
            targets.update(row[key].lower() for row in entries
                           if isinstance(row, dict) and isinstance(row.get(key), str) and row[key])
    if not isinstance(revisions, dict) or any(
            name not in targets or type(value) is not int or not 1 <= value <= 4294967295
            for name, value in revisions.items()):
        problems.append("mod.yml: map_state_revisions needs declared map filenames and positive revisions")
    return problems


def addon_problems(folder, manifest):
    """Why the registry would refuse this translation add-on: its manifest's keys and its file set."""
    problems = []
    target = manifest.get("translation_for")
    if not isinstance(target, str) or not ID_PATTERN.match(target):
        problems.append(f"mod.yml: translation_for must be the id of the mod it translates, found {target!r}")
    elif target == manifest.get("id"):
        problems.append("mod.yml: translation_for names the mod itself")
    declared = [key for key in ADDON_FORBIDDEN_KEYS if key in manifest]
    if declared:
        problems.append("mod.yml: a translation add-on cannot declare " + ", ".join(declared))
    names = sorted(path.relative_to(folder).as_posix() for path in folder.rglob("*") if not path.is_dir())
    if len(names) > ADDON_FILE_LIMIT:
        problems.append(f"a translation add-on holds at most {ADDON_FILE_LIMIT} files; this one {len(names)}")
    for name in names:
        if name in ("mod.yml", "listing.yml") or LANGUAGE_CATALOGUE.match(name) or ADDON_LISTING_PICTURE.match(name):
            continue
        problems.append(f"{name}: a translation add-on holds only mod.yml, languages/<language>/text/mod.po and "
                        "its listing (listing.yml, listing/<name>.png)")
    if not any(LANGUAGE_CATALOGUE.match(name) for name in names):
        problems.append("a translation add-on needs a catalogue at languages/<language>/text/mod.po")
    return problems


def form_body(fields):
    """The issue body as GitHub renders the form, which the registry's bot parses (tools/submission.py there)."""
    sections = [
        ("Mod repository", fields["repository"]),
        ("Release ZIP URL", fields["url"]),
        ("Version", fields["version"]),
        ("Mod id", fields["id"]),
        ("Contact", fields["contact"]),
        ("Notes for the reviewer", fields["notes"] or "_No response_"),
        ("Rights", f"- [X] {RIGHTS}"),
    ]
    return "\n\n".join(f"### {label}\n\n{value}" for label, value in sections) + "\n"


def form_link(registry, fields, title):
    query = {"template": TEMPLATE, "title": title, "repository": fields["repository"], "url": fields["url"],
             "version": fields["version"], "id": fields["id"], "contact": fields["contact"]}
    if fields["notes"]:
        query["notes"] = fields["notes"]
    return f"https://github.com/{registry}/issues/new?" + urllib.parse.urlencode(query, quote_via=urllib.parse.quote)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("mod", type=Path, help="the mod folder (mods/<id>/, with mod.yml)")
    parser.add_argument("--url", help="the release ZIP's HTTPS URL (default: the GitHub release v<version>'s asset)")
    parser.add_argument("--repository", help="the mod's repository page (default: the folder's git remote origin)")
    parser.add_argument("--contact", help="how the registry reaches you, public (default: github:<your gh login>)")
    parser.add_argument("--notes", default="", help="notes for the reviewer: what changed, how to reach the content")
    parser.add_argument("--registry", default=REGISTRY, help=argparse.SUPPRESS)
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--web", action="store_true", help="open the filled form in the browser")
    action.add_argument("--create", action="store_true", help="open the issue with gh issue create")
    parser.add_argument("--confirm-rights", action="store_true",
                        help="with --create: the author confirms the form's rights statement")
    args = parser.parse_args()

    folder = args.mod.resolve()
    try:
        manifest = yaml.load((folder / "mod.yml").read_text(encoding="utf-8"), Loader=ManifestLoader)
    except (OSError, yaml.YAMLError) as error:
        sys.exit(f"mod_submit: cannot read {folder / 'mod.yml'}: {error}")
    mod_id = manifest.get("id") if isinstance(manifest, dict) else None
    version = manifest.get("version") if isinstance(manifest, dict) else None
    if not isinstance(mod_id, str) or not ID_PATTERN.match(mod_id):
        sys.exit("mod_submit: mod.yml has no valid id")
    if not isinstance(version, str) or not VERSION_PATTERN.match(version):
        sys.exit("mod_submit: mod.yml's version must be quoted dotted numbers, as \"1.0.0\"")
    if manifest.get("format") != 2:
        sys.exit("mod_submit: the registry lists content mods only (mod.yml format: 2)")
    problems = save_compatibility_problems(manifest)
    if problems:
        sys.exit("mod_submit: " + "\n".join(problems))
    if "translation_for" in manifest:
        problems = addon_problems(folder, manifest)
        if problems:
            sys.exit("mod_submit: the registry would refuse this translation add-on:\n  " + "\n  ".join(problems))
        if not (folder / "listing.yml").is_file():
            print(f"a translation add-on without listing.yml: the registry shows it from {manifest['translation_for']}"
                  "'s listing and its languages")
    elif not (folder / "listing.yml").is_file():
        sys.exit("mod_submit: listing.yml is missing; the registry shows the mod from it")

    have_gh = shutil.which("gh") is not None
    repository = args.repository
    if not repository:
        try:
            repository = https_repository(run("git", "-C", str(folder), "remote", "get-url", "origin"))
        except RuntimeError:
            repository = None
        if not repository:
            sys.exit("mod_submit: the folder has no git remote 'origin'; pass --repository https://...")
    repository = repository.rstrip("/")

    zip_name = f"{mod_id}-{version}.zip"
    url = args.url
    if not url:
        slug = github_slug(repository)
        if not slug:
            sys.exit(f"mod_submit: {repository} is not on GitHub; pass --url with the release ZIP's HTTPS link")
        if not have_gh:
            sys.exit("mod_submit: the GitHub CLI gh is needed to find the release; install it or pass --url")
        url, problem = release_asset_url(slug, version, zip_name)
        if problem:
            sys.exit(f"mod_submit: {problem}")

    contact = args.contact
    if not contact:
        if not have_gh:
            sys.exit("mod_submit: pass --contact (github:<you> or an email address)")
        contact = "github:" + run("gh", "api", "user", "--jq", ".login")

    fields = {"repository": repository, "url": url, "version": version, "id": mod_id, "contact": contact,
              "notes": args.notes.strip()}
    for key in ("repository", "url"):
        if not re.match(r"^https://[^\s\"'<>]+$", fields[key]):
            sys.exit(f"mod_submit: {key} must be an HTTPS URL: {fields[key]}")
    title = f"Submit: {mod_id} {version}"

    print(f"{title}\n  repository: {repository}\n  ZIP: {url}\n  contact: {contact} (public)")
    if args.create:
        if not args.confirm_rights:
            sys.exit("mod_submit: --create needs --confirm-rights: ask the author to confirm the statement first:\n  "
                     + RIGHTS)
        if not have_gh:
            sys.exit("mod_submit: --create needs the GitHub CLI gh")
        # No --label: GitHub drops labels on issues opened through its API by anyone without push access; the bot
        # also answers to the title.
        result = subprocess.run(["gh", "issue", "create", "--repo", args.registry, "--title", title, "--body-file", "-"],
                                input=form_body(fields), capture_output=True, text=True)
        if result.returncode != 0:
            sys.exit(f"mod_submit: gh issue create failed: {result.stderr.strip()}")
        print(f"opened {result.stdout.strip()}: the bot comments its check there within minutes")
        return 0

    link = form_link(args.registry, fields, title)
    if args.web:
        webbrowser.open(link)
    print("\nOpen this link, tick the rights box and press Create (every field is filled in):\n" + link)
    return 0


if __name__ == "__main__":
    sys.exit(main())

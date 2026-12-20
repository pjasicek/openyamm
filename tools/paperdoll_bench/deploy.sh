#!/bin/bash
# Uploads a paperdoll bench site built by tools/paperdoll_bench/build_site.py (with its PC tabs) to
# https://oyeditor.jasicek.net/paperdoll/ (web root /var/www/oyeditor on the release server, see
# packaging/server/README.md). Maintainers only. Order: everything but the page first, then bench.js and index.html
# together (the page and its script change as one), and last the files the new build no longer has (a removed
# portrait's layers, retired gear art) are deleted, so a visitor never loads a page whose files are not there yet.
# Contents are compared by checksum, so a rebuild from unchanged data uploads nothing.
#
#   tools/paperdoll_bench/deploy.sh [site folder, default: output/paperdoll_bench/site] [ssh destination, default: server]
set -euo pipefail
repo=$(cd "$(dirname "$0")/../.." && pwd)
site=${1:-$repo/output/paperdoll_bench/site}
dest=${2:-server}
root=/var/www/oyeditor/paperdoll

for file in index.html bench.js bench_data.js bench.css openyamm_paperdolls.zip layers/t0_body.png pc/data.js; do
    [ -f "$site/$file" ] || { echo "not a built bench site (no $file): $site" >&2; exit 1; }
done
grep -q '<!-- PC tools -->' "$site/index.html" || { echo "no PC tabs in $site/index.html: build without --no-pc-tabs" >&2; exit 1; }

ssh "$dest" "mkdir -p $root"
rsync -rlt --checksum --chmod=D755,F644 --exclude=/index.html --exclude=/bench.js "$site/" "$dest:$root/"
rsync -lt --checksum --chmod=F644 "$site/bench.js" "$site/index.html" "$dest:$root/"
rsync -rlt --checksum --chmod=D755,F644 --delete "$site/" "$dest:$root/"
echo "deployed $site to https://oyeditor.jasicek.net/paperdoll/"

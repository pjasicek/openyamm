#!/usr/bin/env bash
# Publishes the OpenYAMM Guide to https://jasicek.net/openyamm/guide/ (/var/www/html/openyamm/guide/ on the server,
# root-owned like the old guides beside it): assembles output/oy_guide_public from the books' builds without the
# draft books (tools/oy_guide/build.py --public; build the books first, see README.md), uploads it to
# ~/oy-guide-upload with the login user and installs it with sudo.
# The old separate guides (mm9-guide, xeen-guide, maw-guide) become one redirect page each, which keeps the old link's
# route: .../mm9-guide/#map-x opens .../guide/#mm9/map-x.
# Usage: tools/oy_guide/deploy.sh [SSH_DESTINATION]   (default: 192.168.1.128, the server on the LAN)
set -euo pipefail
destination="${1:-192.168.1.128}"
repo="$(cd "$(dirname "$0")/../.." && pwd)"
site="$repo/output/oy_guide_public"  # the public build (draft books left out); output/oy_guide keeps every book
redirects="$repo/output/oy_guide_redirects"
ssh_options=(-o BatchMode=yes -o ConnectTimeout=10)

python3 "$repo/tools/oy_guide/build.py" --public --out "$site"

for old in mm9 xeen maw; do
    mkdir -p "$redirects/$old-guide"
    cat > "$redirects/$old-guide/index.html" <<EOF
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>OpenYAMM Guide</title>
<script>location.replace("../guide/#$old/" + location.hash.replace(/^#/, ""));</script>
<noscript><meta http-equiv="refresh" content="0; url=../guide/#$old/"></noscript>
</head>
<body>
<p>This guide is now part of the <a href="../guide/#$old/">OpenYAMM Guide</a>.</p>
</body>
</html>
EOF
done

rsync -rt --delete --chmod=D755,F644 --exclude=page.html -e "ssh ${ssh_options[*]}" "$site/" \
    "$destination:oy-guide-upload/"
rsync -rt --delete --chmod=D755,F644 -e "ssh ${ssh_options[*]}" "$redirects/" "$destination:oy-guide-redirects/"
ssh "${ssh_options[@]}" "$destination" '
    set -e
    sudo -n rsync -rt --delete --chmod=D755,F644 --chown=root:root ~/oy-guide-upload/ /var/www/html/openyamm/guide/
    for old in mm9-guide xeen-guide maw-guide; do
        sudo -n rsync -rt --delete --chmod=D755,F644 --chown=root:root ~/oy-guide-redirects/$old/ \
            /var/www/html/openyamm/$old/
    done'
public=https://jasicek.net/openyamm/guide/
curl -fsS -o /dev/null -w "published: %{http_code} $public\n" "$public"

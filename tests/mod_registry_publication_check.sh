#!/usr/bin/env bash
# Publication acceptance check of the mod registry (review R2#11): downloads the index the registry publishes now and
# its signature, and checks them with this game's own verifier and parser (the unit case "mod registry publication:
# ...", skipped in the shards, which never go on the network). Run after a registry publish and before a release.
# Usage: tests/mod_registry_publication_check.sh [build dir]
set -u -o pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
build="${1:-$root/build}"
site=https://mods.jasicek.net
folder=$(mktemp -d -t openyamm_registry_publication.XXXXXX)
trap 'rm -rf "$folder"' EXIT
for file in index.json index.json.sig; do
    if ! curl --fail --silent --show-error --location --max-time 60 -o "$folder/$file" "$site/$file"; then
        echo "could not download $site/$file"
        exit 1
    fi
done
OPENYAMM_REGISTRY_PUBLICATION_DIR="$folder" "$build/tests/openyamm_unit_tests" --no-skip \
    --test-case="mod registry publication: *" --success=false > "$folder/log" 2>&1
code=$?
# A name that matches no case runs nothing and exits 0.
if [ $code -eq 0 ] && ! grep -q -E "test cases: +1 \| +1 passed" "$folder/log"; then
    code=1
fi
grep -E "published index:|ERROR|FATAL|test cases:" "$folder/log"
echo "registry publication check: exit $code"
exit $code

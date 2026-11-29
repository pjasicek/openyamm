#!/usr/bin/env bash
# The Xeen guide is a book of the OpenYAMM Guide (https://jasicek.net/openyamm/guide/#xeen/) since 2026-11-27; its old
# address, https://jasicek.net/openyamm/xeen-guide/, redirects there. This publishes the whole guide with this book's
# latest build: run tools/xeen_site/build_site.py first.
# Usage: tools/xeen_site/deploy.sh [SSH_DESTINATION]
exec "$(dirname "$0")/../oy_guide/deploy.sh" "$@"

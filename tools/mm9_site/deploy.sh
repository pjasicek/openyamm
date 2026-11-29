#!/usr/bin/env bash
# The MM9 guide is a book of the OpenYAMM Guide (https://jasicek.net/openyamm/guide/#mm9/) since 2026-11-27; its old
# address, https://jasicek.net/openyamm/mm9-guide/, redirects there. This publishes the whole guide with this book's
# latest build: run tools/mm9_site/build_site.py first.
# Usage: tools/mm9_site/deploy.sh [SSH_DESTINATION]
exec "$(dirname "$0")/../oy_guide/deploy.sh" "$@"

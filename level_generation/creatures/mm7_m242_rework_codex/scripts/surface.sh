#!/usr/bin/env bash
set -euo pipefail
p=$(cd "$(dirname "$0")/.." && pwd)
exec "$p/scripts/blender.sh" 8 cloth_contacts.py

#!/bin/bash
# view.sh <name> <parts> <args>: detailed and game mesh side by side in time
D=$(dirname "$0"); n=$1; p=$2; shift 2; exec bash $D/clay.sh review/inputs/${n}_hi.png $p which=high "$@" -- review/inputs/${n}_lo.png $p which=low "$@"

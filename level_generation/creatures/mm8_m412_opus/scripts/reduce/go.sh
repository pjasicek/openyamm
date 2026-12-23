#!/usr/bin/env bash
# go.sh <plan> [body npz:target] [head npz:target] : far.sh + judge.sh at LOD3 and LOD2, short output; candidate work/reduce/cand/t<plan>
S=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m412_opus/scripts/reduce; bash $S/far.sh $1; bash $S/judge.sh $1 t$1 ${2:-qb.npz:2900} ${3:-qh.npz:1500} ${4:-3,2} | grep "switch\|worst\|LOD[123] "

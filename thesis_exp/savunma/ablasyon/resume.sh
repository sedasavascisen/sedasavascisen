#!/bin/bash
# Resume after the worker restart: runs whose json is missing (seeds are fixed, so a rerun is identical).
set -e; cd "$(dirname "$0")"
for s in 0 1 2; do for a in lstm_only cnn_only fc_angle fc_sincos; do [ -f raw/${a}_s$s.json ] && [ "$a$s" != "lstm_only1" ] || echo "$a $s"; done; done | \
  xargs -P2 -L1 sh -c 'python3 run.py --arch $0 --seed $1 --threads 2 > raw/logs/$0_s$1.log 2>&1'
python3 analyze.py > raw/analysis.txt; echo DONE

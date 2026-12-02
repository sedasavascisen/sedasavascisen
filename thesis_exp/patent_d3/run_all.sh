#!/bin/bash
# Full pre-registered run (ON_KAYIT.md). Logs in raw/logs/.
set -e
cd "$(dirname "$0")"; mkdir -p raw/logs
XS="0.0 0.05 0.2 0.5"
# 1) invention: CNN-LSTM, 4 x 3 seeds, 2 parallel jobs x 2 threads
for x in $XS; do for s in 0 1 2; do echo "$x $s"; done; done | \
  xargs -P2 -L1 sh -c 'python3 run.py --arm cnnlstm --x $0 --seed $1 --threads 2 > raw/logs/cnnlstm_x$0_s$1.log 2>&1'
# 2) D3 family, seed 0: 8 configurations per x (selection on validation)
for x in $XS; do for h in 200 1000; do for l in 1 2; do for i in angle reim; do echo "$x $h $l $i"; done; done; done; done | \
  xargs -P4 -L1 sh -c 'python3 run.py --arm fcn --x $0 --hidden $1 --layers $2 --inp $3 --seed 0 --threads 1 > raw/logs/fcn_h$1_l$2_$3_x$0_s0.log 2>&1'
# 3) seeds 1, 2 for the validation-selected configuration and for the faithful D3 (200, 1 layer, angle)
python3 select_fcn.py > raw/selected.txt
cat raw/selected.txt | xargs -P4 -L1 sh -c 'python3 run.py --arm fcn --x $0 --hidden $1 --layers $2 --inp $3 --seed $4 --threads 1 > raw/logs/fcn_h$1_l$2_$3_x$0_s$4.log 2>&1'
echo DONE

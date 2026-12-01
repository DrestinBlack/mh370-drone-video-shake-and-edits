#!/usr/bin/env bash
# bash run_all.sh quick   measurement, fits, replays, replay grain, frames 1290-1488, check   (about 5 minutes)
# bash run_all.sh full    quick + close-ups (about 12 minutes) + broad search (about 20 minutes on 2 cores)
set -euo pipefail
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
mode=${1:-quick}
python3 code/measure_shake.py
python3 code/fit_shake.py
python3 code/replays.py
python3 code/replay_grain.py
python3 code/gap_check.py
if [ "$mode" = "full" ]; then
  python3 code/closeups.py
  python3 code/search.py
fi
python3 code/check_expected.py

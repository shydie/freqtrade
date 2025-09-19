#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR=$(cd "$(dirname "$0")/.." && pwd)
MONTHS_FILE="$ROOT_DIR/tools/months.txt"
RESULTS_ROOT="$ROOT_DIR/results/E0V1E"
CONFIG_GEN="$ROOT_DIR/user_data/configs/backtest-docker.gen.json"

python3 "$ROOT_DIR/tools/render_backtest_config.py" >/dev/null

mkdir -p "$RESULTS_ROOT"

while read -r MONTH; do
  [[ -z "$MONTH" ]] && continue
  Y=${MONTH%-*}
  M=${MONTH#*-}
  if [[ "$M" == "12" ]]; then NY=$((10#$Y+1)); NM=01; else NY=$Y; NM=$(printf "%02d" $((10#$M+1))); fi
  START_COMPACT="${Y}${M}01"
  END_COMPACT="${NY}$(printf "%02d" ${NM})01"
  OUTDIR="$RESULTS_ROOT/$MONTH"
  mkdir -p "$OUTDIR"
  docker compose run --rm \
    -v "$ROOT_DIR/user_data:/freqtrade/user_data" \
    -v "$ROOT_DIR/results:/freqtrade/results" \
    freqtrade \
      backtesting \
        --config "/freqtrade/user_data/configs/$(basename "$CONFIG_GEN")" \
        --strategy E0V1E \
        --timeframe 5m \
        --timerange "${START_COMPACT}-${END_COMPACT}" \
        --enable-protections \
        --cache none \
        --export trades \
        --export-filename "/freqtrade/results/E0V1E/${MONTH}/trades.json" \
        < /dev/null \
        > "$OUTDIR/backtest.log" 2>&1 || true

done < "$MONTHS_FILE"

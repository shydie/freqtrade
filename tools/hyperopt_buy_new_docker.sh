#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR=$(cd "$(dirname "$0")/.." && pwd)
CONFIG_GEN="$ROOT_DIR/user_data/configs/backtest-docker.gen.json"
STRAT="E0V1E"

# Render config with whitelist (allow pruned list for hyperopt)
export PAIRS_FILE="$ROOT_DIR/user_data/pairlists/hyperopt-pruned.json"
python3 "$ROOT_DIR/tools/render_backtest_config.py" >/dev/null

# Determine timerange from months.txt (full span)
MONTHS_FILE="$ROOT_DIR/tools/months.txt"
FIRST_MONTH=$(grep -E '^[0-9]{4}-[0-9]{2}$' "$MONTHS_FILE" | head -n1)
LAST_MONTH=$(grep -E '^[0-9]{4}-[0-9]{2}$' "$MONTHS_FILE" | tail -n1)
FY=${FIRST_MONTH%-*}; FM=${FIRST_MONTH#*-}
LY=${LAST_MONTH%-*}; LM=${LAST_MONTH#*-}
if [[ "$LM" == "12" ]]; then NY=$((10#$LY+1)); NM=01; else NY=$LY; NM=$(printf "%02d" $((10#$LM+1))); fi
TRANGE="${FY}${FM}01-${NY}${NM}01"

# Run hyperopt for buy space only
exec docker compose run --rm \
  -v "$ROOT_DIR/user_data:/freqtrade/user_data" \
  -v "$ROOT_DIR/results:/freqtrade/results" \
  freqtrade \
    hyperopt \
      --config "/freqtrade/user_data/configs/$(basename "$CONFIG_GEN")" \
      --strategy "$STRAT" \
      --timeframe 5m \
      --timerange "$TRANGE" \
      --spaces buy \
      --hyperopt-loss SharpeHyperOptLossDaily \
      --epochs 200 \
      --min-trades 50 \
      --print-all \
      --random-state 42 \
      --job-workers 4

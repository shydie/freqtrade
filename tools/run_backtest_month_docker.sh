#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR=$(cd "$(dirname "$0")/.." && pwd)
CONFIG_GEN="$ROOT_DIR/user_data/configs/backtest-docker.gen.json"
MONTH_INPUT="${1:-}"

if [[ -z "${MONTH_INPUT}" ]]; then
  echo "Usage: run_backtest_month_docker.sh YYYY-MM" >&2
  exit 1
fi

# Render config with pair_whitelist
python3 "$ROOT_DIR/tools/render_backtest_config.py" >/dev/null

Y=${MONTH_INPUT%-*}
M=${MONTH_INPUT#*-}
if [[ "$M" == "12" ]]; then NY=$((10#$Y+1)); NM=01; else NY=$Y; NM=$(printf "%02d" $((10#$M+1))); fi
START_COMPACT="${Y}${M}01"
END_COMPACT="${NY}${NM}01"

OUTDIR="$ROOT_DIR/results/E0V1E/${MONTH_INPUT}"
mkdir -p "$OUTDIR"

# Assumes data is pre-downloaded via tools/download_data_docker.sh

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
      --export-filename "/freqtrade/results/E0V1E/${MONTH_INPUT}/trades.json" \
      > "$OUTDIR/backtest.log" 2>&1 || true

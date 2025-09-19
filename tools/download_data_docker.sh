#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR=$(cd "$(dirname "$0")/.." && pwd)
CONFIG_GEN="$ROOT_DIR/user_data/configs/backtest-docker.gen.json"

# Render config with pair_whitelist
python3 "$ROOT_DIR/tools/render_backtest_config.py" >/dev/null

# Allow overriding full timerange via env var, else use a very wide default
TIMERANGE_DEFAULT="20170101-20260101"
TIMERANGE="${TIMERANGE:-$TIMERANGE_DEFAULT}"

# Download 5m data for all whitelisted pairs inside the container
exec docker compose run --rm \
  -v "$ROOT_DIR/user_data:/freqtrade/user_data" \
  freqtrade \
    download-data \
      --config "/freqtrade/user_data/configs/$(basename "$CONFIG_GEN")" \
      -t 5m \
      --timerange "$TIMERANGE" \
      --prepend

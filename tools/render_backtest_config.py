#!/usr/bin/env python3
import json
import os
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
BASE_CFG = ROOT / "user_data" / "configs" / "backtest-docker.json"
# Allow overriding the pairlist file via environment variable
PAIRS_ENV = os.environ.get("PAIRS_FILE")
PAIRS_FILE = (
    Path(PAIRS_ENV) if PAIRS_ENV else (ROOT / "user_data" / "pairlists" / "pairlist-120.json")
)
OUT_CFG = ROOT / "user_data" / "configs" / "backtest-docker.gen.json"


def main():
    cfg = json.loads(BASE_CFG.read_text())
    pairs = json.loads(PAIRS_FILE.read_text())
    # Ensure correct types
    cfg.setdefault("exchange", {})["pair_whitelist"] = pairs
    OUT_CFG.write_text(json.dumps(cfg, indent=2))
    print(str(OUT_CFG))


if __name__ == "__main__":
    sys.exit(main())

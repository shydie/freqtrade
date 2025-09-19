#!/usr/bin/env python3
import subprocess
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MONTHS_FILE = ROOT / "tools" / "months.txt"
RESULTS_ROOT = ROOT / "results" / "E0V1E"
CONFIG = ROOT / "user_data" / "configs" / "backtest-static-120.json"
STRATEGY = "E0V1E"


def iter_months():
    for line in MONTHS_FILE.read_text().splitlines():
        m = line.strip()
        if not m:
            continue
        y, mm = m.split("-")
        y = int(y)
        mm = int(mm)
        ny, nmm = (y + 1, 1) if mm == 12 else (y, mm + 1)
        start = f"{y:04d}-{mm:02d}-01"
        end = f"{ny:04d}-{nmm:02d}-01"
        yield m, start, end


def run_one(month, start, end):
    outdir = RESULTS_ROOT / month
    outdir.mkdir(parents=True, exist_ok=True)
    log = (outdir / "backtest.log").open("w")
    trades = outdir / "trades.json"

    cmd = [
        "freqtrade",
        "backtesting",
        "--config",
        str(CONFIG),
        "--strategy",
        STRATEGY,
        "--timeframe",
        "5m",
        "--timerange",
        f"{start}-{end}",
        "--export",
        "trades",
        "--export-filename",
        str(trades),
    ]
    subprocess.run(cmd, cwd=str(ROOT), stdout=log, stderr=subprocess.STDOUT, check=False)
    log.close()


def main():
    RESULTS_ROOT.mkdir(parents=True, exist_ok=True)
    for month, start, end in iter_months():
        run_one(month, start, end)


if __name__ == "__main__":
    main()

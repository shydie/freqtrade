import re
import statistics as st
import sys
from pathlib import Path


def extract_first(txt: str, pattern: str, flags=re.MULTILINE):
    m = re.search(pattern, txt, flags)
    return m.group(1).strip() if m else None


def to_float(val):
    if not val:
        return None
    s = val.replace("%", "").replace("+", "").replace(",", "").replace("USDT", "").replace(" ", "")
    try:
        return float(s)
    except Exception:
        return None


def collect_metrics(root, strat):
    rows = []
    for month_dir in sorted(Path(root, strat).glob("*")):
        btlog = month_dir / "backtest.log"
        metrics = {"month": month_dir.name}
        if not btlog.exists():
            rows.append(metrics)
            continue
        txt = btlog.read_text(errors="ignore")

        # Prefer extracting from tables/summary lines printed by Freqtrade 2025.x
        # ROI: line "│ Total profit %                │ 9.20%" (Summary Metrics)
        roi = extract_first(txt, r"Total profit %\s*│\s*([\-\d\.]+)%")
        # PF: line "│ Profit factor                 │ 6.46"
        pf = extract_first(txt, r"Profit factor\s*│\s*([\-\d\.]+)")
        # Sharpe: line "│ Sharpe\s*│\s*([\-\d\.]+)"
        sharpe = extract_first(txt, r"\bSharpe\s*│\s*([\-\d\.]+)")
        # MaxDD: line "│ Max % of account underwater   │ 1.66%"
        maxdd = extract_first(txt, r"Max % of account underwater\s*│\s*([\-\d\.]+)%")
        # Trades: line "│ Total/Daily Avg Trades        │ 16 /"
        trades_count = extract_first(txt, r"Total/Daily Avg Trades\s*│\s*(\d+)\s*/")
        # Fallbacks for older logs
        if not roi:
            roi = extract_first(txt, r"Tot Profit %\s*│\s*([\-\d\.]+)%")
        if not trades_count:
            # Strategy row: "│    E0V1E │     16 │" — extract the first numeric after strategy name
            trades_count = extract_first(txt, rf"\│\s*{re.escape(strat)}\s*\│\s*(\d+)\s*\│")

        metrics.update(
            {
                "trades": int(trades_count) if trades_count and trades_count.isdigit() else None,
                "roi": roi,
                "pf": pf,
                "maxdd": maxdd,
                "sharpe": sharpe,
            }
        )
        rows.append(metrics)
    return rows


def main():
    if len(sys.argv) < 3:
        print("Usage: summarize_backtests.py <results_root> <strategy>")
        sys.exit(1)
    root, strat = sys.argv[1], sys.argv[2]
    rows = collect_metrics(root, strat)

    def f(v):
        return to_float(v)

    rois = [f(x.get("roi")) for x in rows if x.get("roi")]
    pfs = [f(x.get("pf")) for x in rows if x.get("pf")]
    dds = [f(x.get("maxdd")) for x in rows if x.get("maxdd")]
    sharpes = [f(x.get("sharpe")) for x in rows if x.get("sharpe")]

    print(f"\n## Summary — {strat}")
    print("| Month | Trades | ROI% | PF | MaxDD% | Sharpe |")
    print("|---|---:|---:|---:|---:|---:|")
    for r in rows:
        roi = r.get("roi", "")
        pf = r.get("pf", "")
        maxdd = r.get("maxdd", "")
        sharpe = r.get("sharpe", "")
        print(f"| {r['month']} | {r.get('trades', '')} | {roi} | {pf} | {maxdd} | {sharpe} |")

    def med(x):
        x = [v for v in x if v is not None]
        return round(st.median(x), 3) if x else None

    print(
        f"\n**Medians:** ROI={med(rois)}%, PF={med(pfs)}, MaxDD={med(dds)}%, Sharpe={med(sharpes)}"
    )


if __name__ == "__main__":
    main()

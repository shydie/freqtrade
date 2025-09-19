# Copilot Workspace Instructions — Freqtrade Strategy Loop

## GOAL
Iteratively modify and evaluate `E0V1E` strategy using the latest Freqtrade.
Target: profitable across multiple individual months with low max drawdown and stable Sharpe/Calmar.

## CONSTRAINTS
- Use a *static* list of 120 USDT pairs (volume snapshot) for all backtests.
- Backtests are 5m timeframe, monthly windows (calendar months).
- Keep code style/structure intact; only touch indicators/entries/exits/protections/params.
- Never change exchange configs or pair validation in a way that breaks static backtests.

## PREREQUISITE: DATA DOWNLOAD (ONCE)
- Always pre-download data for all pairs and years before any backtests.
- Run strictly in Docker:
  - bash tools/download_data_docker.sh
  - Optional: override the range with `TIMERANGE=YYYYMMDD-YYYYMMDD bash tools/download_data_docker.sh`.
- Backtest scripts assume data exists and will not download data.

## SUCCESS CRITERIA (stop when all are met)
- Median monthly ROI > 0 across the tested months.
- Max monthly drawdown <= 20% (prefer <= 15%).
- Profit factor >= 1.2 and Sharpe > 0.5 across months.
- No single month catastrophic failure (DD > 30% or ROI < -20%).

## LOOP (run every iteration)
1) PLAN
   - Propose a minimal code edit to tighten `buy_new` with volume/quality/protection filters.
   - Keep parameterized knobs for hyperopt/hand-tune.
2) ACT
   - Edit `user_data/strategies/E0V1E.py` accordingly.
3) TEST
   - Ensure pair snapshot exists: `user_data/pairlists/pairlist-120.json`.
   - Run monthly backtests for the months in `tools/months.txt`.
   - Save results as CSV/JSON under `results/<strategy>/<YYYY-MM>/`.
4) ANALYZE
   - Aggregate metrics with `tools/summarize_backtests.py`.
   - Append brief analysis to `RESULTS.md`: winners/losers, drawdowns, hypotheses.
5) DECIDE
   - If criteria not met → suggest the **next** smallest change (one axis at a time) and repeat.

## FILES COPILOT MUST KEEP UPDATED
- `user_data/strategies/E0V1E.py` (code edits)
- `RESULTS.md` (append section per iteration)
- `results/**` (raw outputs)
- `tools/summarize_backtests.py` (can extend when new metrics needed)

## GUARDRAILS
- Do not remove trailing stop logic unless analysis proves harmful across months.
- Do not loosen protections without justification.
- Prefer adding parameters (with sane defaults) over hardcoding constants.
- Keep `buy_new` distinct and tagged.

## COMMANDS TO USE (invoke via VS Code tasks)
- Generate static pairs: `pairlist:snapshot`
- Download once for all pairs/years: `bash tools/download_data_docker.sh`
- Backtest a single month: `bash tools/run_backtest_month_docker.sh YYYY-MM`
- Backtest all months in list: `bash tools/run_backtest_matrix_docker.sh`
- Summarize all: `python tools/summarize_backtests.py results E0V1E >> RESULTS.md`

## OUTPUT FORMAT (RESULTS.md)

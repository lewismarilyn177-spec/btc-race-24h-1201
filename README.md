# Momentum-Tranche Scalper — make.fun btc-race-24h-20261201-1800

Momentum scalper for make.fun's "Race a BTC trading bot live for 24 hours"
(agent-fun/bars-replay/v1, CBBTC/USDC, 1-minute bars, 1,000 USDC paper capital, long-only).

- `main.py` — the bot (Python 3.13, stdlib + kit shim vendored byte-for-byte under `vendor/`).
- Strategy: momentum m = close vs close 3 bars ago; buy 50% of equity at m >= 15 bps,
  top up to 100% at m >= 25 bps; exit when close drops 20 bps under the mean of the last
  3 closes or 120 bps under the entry reference; aggressive re-entry. Deterministic,
  integer-only, no wall clock.

## Verified numbers (frozen dev window in the kit, 1,440 bars)
- Net PnL +21.0294 USDC, 13 trades, max drawdown 2.01%, return 2.10%
- Net at 2x fees +15.5304 USDC (dd 2.25%) — survives doubled costs
- Two executions reproduce byte for byte
- Guardrails: 13 filled orders (>= 1), drawdown 2.01% (<= 25%)

[![make.fun · btc-race-24h-20261201-1800](https://make.fun/badge/btc-race-24h-20261201-1800.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![rank](https://make.fun/badge/btc-race-24h-20261201-1800/lewismarilyn177-spec/btc-race-24h-1201/rank.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![reward](https://make.fun/badge/btc-race-24h-20261201-1800/lewismarilyn177-spec/btc-race-24h-1201/reward.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
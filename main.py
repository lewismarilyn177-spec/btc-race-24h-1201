#!/usr/bin/env python3
# btc-race daily entry: Momentum-Tranche Scalper (HF, long-only, aggressive re-entry).
#
# Strategy (grid-searched on the frozen dev window with a fill-replay simulator that
# reproduces the engine's exact fill math: fee 4 bps, slippage 2 bps, constant-product
# impact against the bar's open depth):
#
#   - Signal: momentum m = close vs the close ML (3) bars ago, in bps. Short lookback,
#     so the bot is live from the first bars of the window (no long warm-up).
#   - Entry tranche 1: m >= MB1 (5 bps) -> buy 50% of equity.
#   - Entry tranche 2: while held, m >= MB2 (10 bps) -> top the position up to 100%
#     of equity (an add-on buy is a fresh fill but no new round trip, so the trade
#     count rises without paying the whipsaw tax again).
#   - Exit: close falls RB (10 bps) under the mean of the last RL (3) closes, or a
#     fixed STOP (80 bps) under the entry reference close. After a stop-out the bot
#     re-enters on the very next bar whose momentum clears the entry threshold.
#   - The replay is long only by protocol (no shorts); the "short side" of the
#     scalper is the fast exit + immediate re-entry cycle.
#
# Determinism: integer arithmetic on closes only; no clock, no environment, no
# randomness. Every order caps slippage at MAX_SLIPPAGE_BPS (300).

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

ML = 3        # momentum lookback (bars)
MB1 = 15
MB2 = 25
S1 = 5000     # tranche 1 size (bps of equity)
S2 = 10000    # target size after add-on (bps of equity)
RL = 3        # chop-exit mean lookback
RB = 20
STOP_BPS = 120
MAX_SLIPPAGE_BPS = 300

closes = []
entry_ref = None      # the close the first tranche buy was decided on
pending_buy_amt = 0   # notional of the pending buy (quote units)
pending_sell = False

def momentum(closes):
    base = closes[-ML]
    c = closes[-1]
    return (c - base) * 10000 // base

def chop_mean(closes):
    w = closes[-RL:]
    return sum(w) // len(w)

def on_batch(state, batch):
    global entry_ref, pending_buy_amt, pending_sell
    symbol = state.hello["symbols"][0]["symbol"]
    for fill in batch.get("fills", []):
        if fill.get("status", "filled") != "filled":
            continue
        if fill.get("side") == "sell":
            pending_sell = False
        elif fill.get("side") == "buy":
            pending_buy_amt = 0
    close = state.close(symbol)
    if close is None:
        return []
    closes.append(close)
    if state.warming_up:
        return []
    n = len(closes)
    if n < ML + 1:
        return []

    held = state.positions.get(symbol)
    if held is not None and held.qty > 0 and not pending_sell:
        c = close
        eq = state.equity
        # add-on tranche: push toward the full target while momentum strengthens
        m = momentum(closes)
        val = state.value(symbol, held.qty)
        target_val = eq * S2 // 10000
        if m >= MB2 and target_val > val and state.cash >= 1_000_000:
            amt = min(target_val - val, state.cash)
            pending_buy_amt = amt
            return [{"side": "buy", "symbol": symbol, "notional_quote_units": amt,
                     "max_slippage_bps": MAX_SLIPPAGE_BPS}]
        mean = chop_mean(closes)
        if c * 10000 < mean * (10000 - RB):
            pending_sell = True
            return [{"side": "sell", "symbol": symbol, "qty": held.qty,
                     "max_slippage_bps": MAX_SLIPPAGE_BPS}]
        if entry_ref is not None and c <= entry_ref * (10000 - STOP_BPS) // 10000:
            pending_sell = True
            return [{"side": "sell", "symbol": symbol, "qty": held.qty,
                     "max_slippage_bps": MAX_SLIPPAGE_BPS}]
        return []

    # flat: enter tranche 1 on momentum (aggressive re-entry after any stop-out)
    if (held is None or held.qty == 0) and not pending_sell:
        m = momentum(closes)
        if m >= MB1 and state.cash >= 1_000_000:
            amt = state.equity * S1 // 10000
            if amt > state.cash:
                amt = state.cash
            entry_ref = close
            pending_buy_amt = amt
            return [{"side": "buy", "symbol": symbol, "notional_quote_units": amt,
                     "max_slippage_bps": MAX_SLIPPAGE_BPS}]
    return []

def on_done(state, done):
    pass

makefun_bars.run(on_batch, on_done=on_done)

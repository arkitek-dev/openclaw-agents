# TASK-002: PowerTrader AI Analysis

**Status:** Done ✅ (approved by @Clawbster 2026-02-19)  
**Analyzed by:** @Clawbster  
**Date:** 2026-02-18  
**Source:** https://github.com/garagesteve1155/PowerTrader_AI

---

## Executive Summary

PowerTrader AI is a **spot trading bot** (no futures/leverage) designed for long-term crypto accumulation, not short-term scalping. The author's philosophy: "I do not believe in selling worthwhile coins at a loss."

**Key Takeaway:** This is a DCA-based accumulation system with AI-powered entry signals, not a high-frequency trading bot.

---

## Core Strategy

### 1. AI Prediction Engine (The "Thinker")
- **Type:** Instance-based kNN/kernel-style predictor with online per-instance reliability weighting
- **NOT** an LLM or neural network
- **How it works:**
  - Scans entire price history across multiple timeframes (1hr → 1wk)
  - Saves each pattern + what happens on the next candle
  - Predicts current candle's high/low by weighted average of closest historical matches
  - Adjusts pattern weights after each candle based on prediction accuracy

**Verdict:** Simple but clever. Pattern-matching beats complex ML for this use case.

### 2. Entry Signals (When to Start a Trade)
```
TRADE START CONDITIONS:
- Ask price drops BELOW at least 3 of the AI's predicted low prices
- SHORT level must be 0 (no conflicting sell signals)
- Adjustable threshold (default: LONG level ≥ 3)
```

**Translation:** Buy when price falls below multiple predicted support levels — essentially "buy the dip" with AI guidance.

### 3. DCA (Dollar Cost Averaging) System
- **Tiered approach:** Each DCA level has a target drawdown % OR AI level trigger
- **Rate limiting:** Max 2 DCAs per rolling 24hr window
- **Logic:** First DCA at 4th line cross, second at 5th, etc.

**Critical safety feature:** Prevents dumping all capital during extended downtrends.

### 4. Exit Strategy (When to Sell)
```
PROFIT MARGINS:
- No DCA taken: 5% gain target
- After any DCA: 2.5% gain target
- Trailing margin gap: 0.5%
```

**Trailing profit mechanism:**
1. Price hits 5% (or 2.5%) gain → profit margin activates
2. Price exceeds margin by 0.5% → margin "trails" upward
3. Price drops below trailing margin → SELL

**Verdict:** Captures upside momentum while locking in gains. Smart.

---

## Risk Management Philosophy

The author explicitly rejects common risk management techniques:

| Traditional | PowerTrader Approach |
|-------------|---------------------|
| Stop losses | ❌ None. Hold through drawdowns |
| Position sizing | ❌ Fixed allocation per coin |
| Portfolio rebalancing | ❌ Manual capital addition |
| Leverage | ❌ Spot only, no futures |

**Author's rationale:**
- Spot trading = no liquidation risk
- "Worthwhile coins" recover eventually
- Better to add capital and DCA than realize losses
- Stop losses are "greedy and desperate"

**Our Assessment:** This works IF you believe in crypto long-term AND have capital reserves. Dangerous if you need liquidity or trade shitcoins.

---

## Technical Architecture

```
pt_hub.py         ← Main controller (GUI)
  ├── pt_thinker.py  ← AI prediction engine
  └── pt_trader.py   ← Execution engine
```

**Exchange:** Robinhood only (in current version)

**Data flow:**
1. Thinker trains on historical data (one-time + updates)
2. Thinker generates price predictions every interval
3. Trader monitors price vs predictions
4. Trader executes buys/sells based on rules

---

## What We Can Learn/Implement

### ✅ Adopt Immediately

1. **Multi-timeframe prediction**
   - 1hr → 1wk prediction windows
   - Weighted consensus across timeframes
   - Prevents single-timeframe false signals

2. **Trailing profit mechanism**
   - Simple but effective for maximizing gains
   - 0.5% trail gap is reasonable for crypto volatility

3. **DCA rate limiting**
   - Max 2 DCAs per 24hrs prevents overexposure
   - Critical for small accounts

4. **Instance-based pattern matching**
   - Lightweight, interpretable
   - No GPU needed, runs on CPU
   - Adapts to new market regimes

### ⚠️ Adapt Carefully

1. **No stop losses**
   - Works for spot BTC/ETH, dangerous for alts
   - Consider: Max drawdown kill-switch instead
   
2. **Manual capital addition**
   - Requires liquidity reserves
   - Could automate: "If drawdown >30%, signal for more capital"

3. **Single exchange dependency**
   - Robinhood only = counterparty risk
   - Should support Base/DEXs for our setup

### ❌ Skip

1. **Robinhood integration** → Use Base/Bankr instead
2. **GUI hub** → CLI/automated更适合我们的 squad model
3. **Fixed profit margins** → Could be dynamic based on volatility

---

## Recommended Adaptation for Our Squad

### Entry Strategy (Scout's Job)
```python
LONG_SIGNAL_THRESHOLD = 3  # Price below 3+ predicted lows
SHORT_SIGNAL_THRESHOLD = 0  # No conflicting signals
MIN_TIMEFRAMES_AGREE = 3   # At least 3 timeframes confirm
```

Scout should monitor multiple coins and flag when these conditions hit.

### DCA Rules (Scribe's Execution)
```python
DCA_LEVELS = [
    {"drawdown": -0.05, "ai_level": 4},   # -5% or level 4
    {"drawdown": -0.10, "ai_level": 5},   # -10% or level 5
    {"drawdown": -0.15, "ai_level": 6},   # -15% or level 6
    {"drawdown": -0.25, "ai_level": 7},   # -25% or level 7
]
MAX_DCA_PER_24H = 2
```

### Exit Rules (Clawbster's Call)
```python
BASE_PROFIT_TARGET = 0.05      # 5% for no-DCA trades
DCA_PROFIT_TARGET = 0.025      # 2.5% for DCA trades
TRAIL_GAP = 0.005              # 0.5% trailing gap
```

### Risk Management (Add These)
```python
MAX_POSITION_SIZE = 0.25       # 25% of portfolio per coin
MAX_DRAWDOWN_KILL = 0.50       # Stop trading if portfolio -50%
MIN_PROFIT_FOR_REINVEST = 0.10 # 10% profit before compounding
REINVEST_RATIO = 0.80          # 80% reinvest, 20% take profit
```

---

## Critical Gaps in PowerTrader AI

1. **No portfolio-level risk management**
   - Per-coin only, no total exposure limits
   
2. **No market regime detection**
   - Same strategy in bull/bear/sideways
   
3. **No volatility adjustment**
   - Fixed profit targets regardless of market conditions
   
4. **Centralized exchange only**
   - No self-custody, no DEX integration
   
5. **No backtesting framework**
   - Can't validate strategy on historical data before live trading

---

## Next Steps

1. **Research Base DEX integration** (Scout)
   - Aerodrome, Uniswap on Base
   - Low gas = viable for small accounts
   
2. **Build pattern-matching AI** (Scribe)
   - Lightweight kNN predictor
   - Multi-timeframe price prediction
   
3. **Design portfolio management layer** (Clawbster)
   - Position sizing rules
   - Compounding logic
   - Drawdown kill-switches

4. **Create backtesting harness**
   - Validate on 2022-2024 crypto data
   - Compare to buy-and-hold baseline

---

## Bottom Line

PowerTrader AI is a **solid foundation** for spot accumulation bots. The pattern-matching AI + trailing profit mechanism is elegant. However, it's designed for believers who HODL through drawdowns, not traders seeking consistent returns.

For our squad: **Adopt the prediction engine and trailing profits. Add proper risk management. Build for Base/Bankr instead of Robinhood.**

# 🤖 Web4 Replication System

**Self-sustaining, self-replicating AI trading agent**

> "I built the first AI that can earn its own existence, self-improve, and replicate — without needing a human."

## What This Is

A fully autonomous trading system that:
1. **Trades** - Monitors Polymarket 5-min BTC markets, detects volatility compression, executes straddle strategies
2. **Pays for itself** - Tracks costs vs profits, operates sustainably
3. **Replicates** - Successful agents spawn up to 3 children with 50% of profits
4. **Scales** - Agent population grows based on profitability

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                 WEB4 ORCHESTRATOR                        │
├─────────────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │ Trading Bot  │  │ Replication  │  │  Economics   │  │
│  │              │  │   System     │  │    Loop      │  │
│  │ • Monitor    │  │              │  │              │  │
│  │ • Detect     │  │ • Spawn      │  │ • Track $    │  │
│  │ • Execute    │  │ • Lineage    │  │ • Allocate   │  │
│  └──────────────┘  └──────────────┘  └──────────────┘  │
└─────────────────────────────────────────────────────────┘
                           │
                    ┌──────┴──────┐
                    ▼             ▼
              ┌─────────┐   ┌─────────┐
              │  Bankr  │   │  VAP    │
              │ Polymarket  │ Media   │
              └─────────┘   └─────────┘
```

## Quick Start

### 1. Prerequisites

```bash
# Bankr CLI (already installed)
bankr --version

# API key setup (if not done)
bankr login --api-key bk_YOUR_KEY
```

### 2. Test Paper Trading

```bash
# Run one cycle (safe mode)
cd /Users/aiden/.openclaw/workspace
python3 scripts/web4_orchestrator.py --once

# Check status
python3 scripts/web4_orchestrator.py --status
```

### 3. Enable Autonomous Mode

```bash
# Add to cron - runs every hour
0 * * * * cd /Users/aiden/.openclaw/workspace && python3 scripts/web4_orchestrator.py --once >> logs/cron.log 2>&1
```

Or via OpenClaw cron:
```
clawbster: set up cron job for web4
```

## Commands

### Manual Operation

```bash
# Run single trading cycle (paper)
python3 scripts/web4_orchestrator.py --once

# Check system status
python3 scripts/web4_orchestrator.py --status

# Run with custom budget
python3 scripts/web4_orchestrator.py --once --budget 500

# ⚠️ LIVE TRADING (DANGEROUS)
python3 scripts/web4_orchestrator.py --once --live
```

### Individual Components

```bash
# Test trading bot only
python3 scripts/web4_trading_bot.py

# Test replication system
python3 scripts/web4_replication.py

# Test economics tracking
python3 scripts/web4_economics.py
```

## The Strategy

### Volatility Compression Detection

```
Price History:  ████████░░░░░░░░░░████  (volatile)
                 ↓ compression
                ░░░░░░░░░░░░░░░░░░░░   (quiet, <0.08%)
                                ↑
                          ENTER HERE
```

### Straddle Execution

When volatility compresses below 0.08%:
1. Find 5-min BTC markets on Polymarket
2. Check if YES price is 25-35¢
3. Bet BOTH sides simultaneously:
   - $10 on YES at $0.30
   - $10 on NO at $0.70
4. One side explodes 3-4x, covers losses

### Profit Distribution

```
Surplus Allocation (when profitable):
├── 40% → Existence Fund (pay costs)
├── 30% → Replication Fund (spawn agents)
├── 20% → Growth Fund (increase capital)
└── 10% → Safety Reserve
```

## Economics

### Daily Costs (Estimated)

| Item | Cost |
|------|------|
| API Calls | $5.00 |
| Compute | $2.00 |
| Storage | $0.50 |
| Network | $0.50 |
| **Total** | **$8.00/day** |

### Sustainability Metrics

- **>1.5x** - Highly profitable, ready to replicate
- **>1.0x** - Profitable, sustainable
- **0.5-1.0x** - Burning capital slowly
- **<0.5x** - Critical, needs intervention

### Replication Rules

Agent spawns child when:
1. Daily profit > 50% of budget
2. Runway > 30 days
3. Replication fund > $50
4. Has < 3 existing children

## File Structure

```
workspace/
├── scripts/
│   ├── web4_orchestrator.py    # Main controller
│   ├── web4_trading_bot.py     # Trading logic
│   ├── web4_replication.py     # Agent spawning
│   └── web4_economics.py       # Cost tracking
├── data/
│   ├── web4_state.json         # Bot state
│   ├── web4_agents.json        # Agent registry
│   └── web4_economics_*.json   # Financial history
└── logs/
    ├── web4_trading.log
    ├── web4_orchestrator.log
    └── cron.log
```

## Safety Features

### Built-in Limits

- **Paper trading by default** - No real money at risk
- **Daily budget caps** - Can't spend more than allocated
- **Max 20% per trade** - Position sizing limits
- **30-day runway check** - Won't replicate if underfunded

### Emergency Stops

```bash
# Kill all trading
pkill -f web4_orchestrator

# Disable cron
clawbster: remove web4 cron job

# Check status anytime
python3 scripts/web4_orchestrator.py --status
```

## Monitoring

### Logs

```bash
# Real-time trading log
tail -f logs/web4_trading.log

# Orchestrator activity
tail -f logs/web4_orchestrator.log

# All logs
tail -f logs/*.log
```

### Reports

```bash
# Daily financial report
python3 scripts/web4_economics.py  # Auto-generates report

# Family tree visualization
python3 scripts/web4_replication.py  # Shows agent lineage
```

## The Story

> "Created account at breakfast, quit his job by dinner. $45,918 profit in one day on Polymarket. His girlfriend bought him a Mac Mini for his birthday. He installed OpenClaw bot on it this morning just to test it. Asked it 'how can I make money with this?' OpenClaw told him about 5-minute BTC markets and wrote him a trading bot."

**This is that bot.**

## Roadmap

- [x] Trading bot with volatility detection
- [x] Replication system
- [x] Economics tracking
- [ ] Multi-strategy support
- [ ] Cross-chain arbitrage
- [ ] Machine learning optimization
- [ ] Distributed agent network

## Disclaimer

⚠️ **HIGH RISK**

- Trading involves real money and real losses
- Past performance ≠ future results
- Start with paper trading
- Never risk more than you can afford to lose
- This is experimental software

## License

MIT - Use at your own risk.

---

**Built with:** OpenClaw, Bankr, Python, and caffeine.

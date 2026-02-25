#!/usr/bin/env python3
"""
Web4 Orchestrator - Main controller for autonomous operation
Ties together trading, replication, and economics
"""

import asyncio
import sys
import os
from pathlib import Path
import logging
from datetime import datetime

# Add scripts directory to path
sys.path.insert(0, '/Users/aiden/.openclaw/workspace/scripts')

from web4_trading_bot import Web4TradingBot
from web4_replication import Web4ReplicationSystem
from web4_economics import SelfSustainingLoop

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)s | %(message)s',
    handlers=[
        logging.FileHandler('/Users/aiden/.openclaw/workspace/logs/web4_orchestrator.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger('web4-orchestrator')

class Web4Orchestrator:
    """
    Master controller that:
    1. Initializes the trading bot
    2. Manages the replication system
    3. Tracks economics
    4. Runs autonomous cycles
    """
    
    def __init__(self, 
                 agent_id: str = "genesis",
                 initial_budget: float = 100.0,
                 paper_trading: bool = True):
        
        self.agent_id = agent_id
        self.paper_trading = paper_trading
        
        logger.info("╔════════════════════════════════════════════════╗")
        logger.info("║     🤖 WEB4 AUTONOMOUS ORCHESTRATOR            ║")
        logger.info("║  Self-Replicating, Self-Sustaining AI Agent    ║")
        logger.info("╚════════════════════════════════════════════════╝")
        logger.info(f"")
        logger.info(f"   Agent ID: {agent_id}")
        logger.info(f"   Initial Budget: ${initial_budget:.2f}")
        logger.info(f"   Paper Trading: {paper_trading}")
        logger.info(f"")
        
        # Initialize subsystems
        self.trading_bot = Web4TradingBot(
            daily_budget=initial_budget,
            max_trade_size=initial_budget * 0.2,  # 20% per trade
            paper_trading=paper_trading
        )
        
        self.replication = Web4ReplicationSystem()
        self.economics = SelfSustainingLoop(agent_id=agent_id)
        
        # Load state
        self.trading_bot.load_state()
        
        # Register agent in replication system
        self.agent = self.replication.find_agent(agent_id)
        if not self.agent:
            self.agent = self.replication.spawn_agent(
                budget=initial_budget,
                strategy="volatility_straddle"
            )
            self.agent_id = self.agent.id
        
        logger.info("✅ All systems initialized")
    
    async def run_trading_cycle(self):
        """Run one trading cycle (called by cron/heartbeat)"""
        logger.info("🔄 Starting trading cycle...")
        
        # Get current market price
        price = await self.trading_bot.get_market_price()
        
        if not price:
            logger.error("Failed to get price, skipping cycle")
            return
        
        # Check volatility
        compressed, vol = self.trading_bot.is_volatility_compressed()
        
        logger.info(f"Price: ${price:,.2f} | Vol: {vol:.6f} | Compressed: {compressed}")
        
        # If compressed and have budget, look for trades
        if compressed and self.trading_bot.daily_stats['budget_remaining'] > 20:
            logger.info("🎯 Volatility compression detected - seeking opportunities")
            
            # Find markets
            markets = await self.trading_bot.find_polymarket_btc_markets()
            
            for market in markets[:3]:  # Check top 3 markets
                odds = await self.trading_bot.check_market_odds(
                    market.get('title', 'BTC Market')
                )
                
                if odds:
                    yes_price = odds.get('YES', 0)
                    
                    # Check if in straddle range (25-35¢)
                    if 0.25 <= yes_price <= 0.35:
                        logger.info(f"🚀 STRADDLE OPPORTUNITY: {market.get('title')}")
                        logger.info(f"   YES: ${yes_price:.2f}")
                        
                        success = await self.trading_bot.execute_straddle(
                            market.get('title', 'BTC Market'),
                            min(20, self.trading_bot.daily_stats['budget_remaining'])
                        )
                        
                        if success:
                            logger.info("✅ Trade executed")
                            break  # One trade per cycle
                
                await asyncio.sleep(2)  # Rate limiting
        
        # Save state
        self.trading_bot.save_state()
    
    def run_economics_cycle(self):
        """Run economics tracking cycle"""
        logger.info("💰 Running economics cycle...")
        
        # Calculate daily stats
        starting_balance = self.agent.budget
        trading_profits = self.trading_bot.daily_stats.get('profit_loss', 0)
        
        state = self.economics.record_daily_economics(
            starting_balance=starting_balance,
            trading_profits=trading_profits,
            api_calls=100  # Estimate
        )
        
        # Update agent balance
        self.replication.update_agent_profit(self.agent_id, trading_profits)
        
        return state
    
    def run_replication_cycle(self):
        """Check and execute replication"""
        logger.info("🧬 Running replication cycle...")
        
        # Check if this agent should replicate
        current_balance = self.agent.budget
        replication_fund = self.agent.daily_profit * 0.3 if self.agent.daily_profit > 0 else 0
        
        if self.economics.should_replicate(current_balance, replication_fund):
            logger.info("✅ Replication conditions met!")
            child = self.replication.replicate(self.agent_id)
            
            if child:
                logger.info(f"🆕 Spawned child agent: {child.id}")
                return child
        else:
            logger.info("⏳ Not ready for replication yet")
        
        return None
    
    async def run_full_cycle(self):
        """Run complete autonomous cycle"""
        logger.info(f"\n{'='*50}")
        logger.info(f"🤖 WEB4 CYCLE - {datetime.now().isoformat()}")
        logger.info(f"{'='*50}\n")
        
        # 1. Trading
        await self.run_trading_cycle()
        
        # 2. Economics
        econ_state = self.run_economics_cycle()
        
        # 3. Replication (only if highly profitable)
        if econ_state.sustainability_ratio > 1.5:
            self.run_replication_cycle()
        
        # 4. Generate report
        report = self.economics.generate_financial_report()
        logger.info("\n" + report)
        
        # 5. Check health
        runway = self.economics.get_runway_days(self.agent.budget)
        logger.info(f"⛽ Runway: {runway:.1f} days")
        
        if runway < 7:
            logger.warning("🚨 LOW RUNWAY - Agent needs funding!")
        
        logger.info(f"\n{'='*50}")
        logger.info("✅ Cycle complete")
        logger.info(f"{'='*50}\n")
    
    def print_status(self):
        """Print current system status"""
        print("\n" + "="*50)
        print("🤖 WEB4 SYSTEM STATUS")
        print("="*50)
        print(f"\nAgent ID: {self.agent_id}")
        print(f"Generation: {self.agent.generation}")
        print(f"Budget: ${self.agent.budget:.2f}")
        print(f"Daily Profit: ${self.agent.daily_profit:+.2f}")
        print(f"Status: {self.agent.status}")
        print(f"\nPaper Trading: {self.paper_trading}")
        print(f"Active Trades: {len(self.trading_bot.active_trades)}")
        print("\n" + self.economics.generate_financial_report())

async def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Web4 Autonomous Agent')
    parser.add_argument('--agent-id', default='genesis', help='Agent ID')
    parser.add_argument('--budget', type=float, default=100.0, help='Initial budget')
    parser.add_argument('--live', action='store_true', help='Enable live trading (DANGEROUS)')
    parser.add_argument('--status', action='store_true', help='Print status and exit')
    parser.add_argument('--once', action='store_true', help='Run one cycle and exit')
    
    args = parser.parse_args()
    
    # Safety check for live trading
    paper_trading = not args.live
    
    if not paper_trading:
        print("⚠️  ⚠️  ⚠️  LIVE TRADING MODE  ⚠️  ⚠️  ⚠️")
        print("Real money will be used!")
        confirm = input("Type 'LIVE' to confirm: ")
        if confirm != 'LIVE':
            print("Cancelled. Use --live with caution.")
            return
    
    # Initialize orchestrator
    orchestrator = Web4Orchestrator(
        agent_id=args.agent_id,
        initial_budget=args.budget,
        paper_trading=paper_trading
    )
    
    if args.status:
        orchestrator.print_status()
        return
    
    if args.once:
        await orchestrator.run_full_cycle()
        return
    
    # Continuous mode (run one cycle - intended for cron/heartbeat)
    await orchestrator.run_full_cycle()

if __name__ == '__main__':
    asyncio.run(main())

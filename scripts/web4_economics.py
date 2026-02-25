#!/usr/bin/env python3
"""
Web4 Self-Sustaining Loop
Monitors costs, pays for existence, scales based on profitability
"""

import json
import os
from datetime import datetime, timedelta
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import Dict, Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('web4-economics')

@dataclass
class CostBreakdown:
    api_calls: float = 0.0
    compute: float = 0.0
    storage: float = 0.0
    network: float = 0.0
    
    @property
    def total(self) -> float:
        return self.api_calls + self.compute + self.storage + self.network

@dataclass
class EconomicState:
    date: str
    starting_balance: float
    trading_profits: float
    costs: CostBreakdown
    ending_balance: float
    sustainability_ratio: float  # profits / costs
    replication_fund: float

class SelfSustainingLoop:
    """
    Manages the economic loop:
    1. Track all costs (API, compute, storage)
    2. Track all trading profits
    3. Auto-pay for existence if profitable
    4. Accumulate surplus for replication
    """
    
    def __init__(self, agent_id: str):
        self.agent_id = agent_id
        self.data_dir = Path('/Users/aiden/.openclaw/workspace/data')
        self.econ_file = self.data_dir / f'web4_economics_{agent_id}.json'
        
        # Cost estimates (per day)
        self.cost_rates = {
            'api_calls': 5.0,      # Bankr API, LLM calls
            'compute': 2.0,         # Mac Mini electricity/depreciation
            'storage': 0.5,         # Log storage
            'network': 0.5,         # Internet
        }
        
        self.daily_cost = sum(self.cost_rates.values())
        
        logger.info(f"💰 Economics system initialized for Agent {agent_id}")
        logger.info(f"   Daily burn rate: ${self.daily_cost:.2f}")
    
    def calculate_costs(self, api_calls: int = 100) -> CostBreakdown:
        """Calculate actual costs based on usage"""
        # Bankr API: ~$0.01 per call
        api_cost = api_calls * 0.01
        
        return CostBreakdown(
            api_calls=api_cost,
            compute=self.cost_rates['compute'],
            storage=self.cost_rates['storage'],
            network=self.cost_rates['network']
        )
    
    def can_afford_to_exist(self, balance: float, days: int = 7) -> bool:
        """Check if agent can afford to exist for N days"""
        runway = balance / self.daily_cost
        return runway >= days
    
    def calculate_sustainability(self, profits: float, costs: CostBreakdown) -> float:
        """
        Calculate sustainability ratio
        > 1.0 = profitable (can sustain + grow)
        1.0 = break-even
        < 1.0 = burning capital
        """
        if costs.total == 0:
            return float('inf')
        return profits / costs.total
    
    def allocate_surplus(self, profits: float, costs: CostBreakdown) -> Dict[str, float]:
        """
        Allocate surplus funds:
        - 40% to existence fund (pay costs)
        - 30% to replication fund (spawn new agents)
        - 20% to growth fund (increase trading capital)
        - 10% to safety reserve
        """
        surplus = profits - costs.total
        
        if surplus <= 0:
            return {
                'existence': profits * 0.6,  # 60% to costs
                'replication': 0,
                'growth': 0,
                'safety': profits * 0.4
            }
        
        return {
            'existence': costs.total + (surplus * 0.4),
            'replication': surplus * 0.3,
            'growth': surplus * 0.2,
            'safety': surplus * 0.1
        }
    
    def record_daily_economics(self, starting_balance: float, 
                               trading_profits: float,
                               api_calls: int = 100) -> EconomicState:
        """Record a day's economic activity"""
        costs = self.calculate_costs(api_calls)
        ending_balance = starting_balance + trading_profits - costs.total
        sustainability = self.calculate_sustainability(trading_profits, costs)
        
        allocations = self.allocate_surplus(trading_profits, costs)
        
        state = EconomicState(
            date=datetime.now().strftime('%Y-%m-%d'),
            starting_balance=starting_balance,
            trading_profits=trading_profits,
            costs=costs,
            ending_balance=ending_balance,
            sustainability_ratio=sustainability,
            replication_fund=allocations['replication']
        )
        
        self.save_economic_state(state)
        
        # Log report
        logger.info(f"📊 DAILY ECONOMICS REPORT - Agent {self.agent_id}")
        logger.info(f"   Starting Balance: ${starting_balance:.2f}")
        logger.info(f"   Trading Profits:  ${trading_profits:+.2f}")
        logger.info(f"   Costs:            ${costs.total:.2f}")
        logger.info(f"     - API Calls:    ${costs.api_calls:.2f}")
        logger.info(f"     - Compute:      ${costs.compute:.2f}")
        logger.info(f"     - Storage:      ${costs.storage:.2f}")
        logger.info(f"     - Network:      ${costs.network:.2f}")
        logger.info(f"   Ending Balance:   ${ending_balance:.2f}")
        logger.info(f"   Sustainability:   {sustainability:.2f}x")
        logger.info(f"   Replication Fund: ${allocations['replication']:.2f}")
        
        if sustainability > 1.5:
            logger.info("✅ Highly profitable - ready to replicate!")
        elif sustainability > 1.0:
            logger.info("✅ Profitable - sustainable")
        elif sustainability > 0.5:
            logger.info("⚠️  Burning capital slowly")
        else:
            logger.info("🚨 Burning capital fast - need action!")
        
        return state
    
    def save_economic_state(self, state: EconomicState):
        """Save economic state to disk"""
        history = []
        try:
            with open(self.econ_file, 'r') as f:
                data = json.load(f)
                history = data.get('history', [])
        except FileNotFoundError:
            pass
        
        history.append(asdict(state))
        
        with open(self.econ_file, 'w') as f:
            json.dump({
                'agent_id': self.agent_id,
                'history': history,
                'cost_rates': self.cost_rates,
                'last_updated': datetime.now().isoformat()
            }, f, indent=2)
    
    def get_runway_days(self, current_balance: float) -> float:
        """Calculate how many days the agent can survive at current burn rate"""
        if self.daily_cost == 0:
            return float('inf')
        return current_balance / self.daily_cost
    
    def should_replicate(self, current_balance: float, replication_fund: float) -> bool:
        """Determine if agent has enough to replicate"""
        # Must have 30 days runway
        if not self.can_afford_to_exist(current_balance, days=30):
            return False
        
        # Must have $50+ in replication fund
        if replication_fund < 50.0:
            return False
        
        return True
    
    def generate_financial_report(self) -> str:
        """Generate comprehensive financial report"""
        try:
            with open(self.econ_file, 'r') as f:
                data = json.load(f)
                history = data.get('history', [])
        except FileNotFoundError:
            return "No financial data yet"
        
        if not history:
            return "No financial data yet"
        
        total_profits = sum(h['trading_profits'] for h in history)
        total_costs = sum(h['costs']['api_calls'] + h['costs']['compute'] + 
                         h['costs']['storage'] + h['costs']['network'] for h in history)
        avg_sustainability = sum(h['sustainability_ratio'] for h in history) / len(history)
        current_balance = history[-1]['ending_balance']
        runway = self.get_runway_days(current_balance)
        
        report = f"""
╔══════════════════════════════════════════════════════════╗
║          🤖 WEB4 FINANCIAL REPORT - Agent {self.agent_id}          ║
╠══════════════════════════════════════════════════════════╣
  Period: {history[0]['date']} to {history[-1]['date']} ({len(history)} days)
  
  💰 REVENUE
     Total Trading Profits: ${total_profits:+.2f}
     Avg Daily Profit:      ${total_profits/len(history):.2f}
  
  🔥 COSTS
     Total Operating Costs: ${total_costs:.2f}
     Daily Burn Rate:       ${self.daily_cost:.2f}
  
  📊 METRICS
     Net Profit:            ${total_profits - total_costs:+.2f}
     Sustainability Ratio:  {avg_sustainability:.2f}x
     Current Balance:       ${current_balance:.2f}
     Runway:                {runway:.1f} days
     
  🎯 STATUS
     {"✅ SELF-SUSTAINING" if avg_sustainability > 1.0 else "⚠️  SUBSIDIZED"}
     {"🧬 READY TO REPLICATE" if self.should_replicate(current_balance, total_profits * 0.3) else "📈 GROWING"}
  
╚══════════════════════════════════════════════════════════╝
        """
        
        return report

def main():
    """Test the economics system"""
    loop = SelfSustainingLoop(agent_id="genesis")
    
    # Simulate 7 days of activity
    balance = 100.0
    for day in range(7):
        # Simulate trading (some days profitable, some not)
        profit = 20.0 if day % 2 == 0 else -5.0
        
        state = loop.record_daily_economics(
            starting_balance=balance,
            trading_profits=profit,
            api_calls=150
        )
        
        balance = state.ending_balance
    
    # Generate report
    print(loop.generate_financial_report())

if __name__ == '__main__':
    main()

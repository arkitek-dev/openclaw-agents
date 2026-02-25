#!/usr/bin/env python3
"""
Web4 Replication System - Spawns and manages sub-agents
Each successful agent can spawn up to 3 replicas with 50% of its budget
"""

import json
import subprocess
import uuid
from datetime import datetime
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import List, Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger('web4-replication')

@dataclass
class Agent:
    id: str
    created_at: str
    parent_id: Optional[str]
    budget: float
    daily_profit: float
    generation: int
    status: str  # active, dead, retired
    strategy: str

class Web4ReplicationSystem:
    def __init__(self):
        self.data_dir = Path('/Users/aiden/.openclaw/workspace/data')
        self.agents_file = self.data_dir / 'web4_agents.json'
        self.agents: List[Agent] = []
        self.load_agents()
        
        logger.info("🧬 Web4 Replication System initialized")
    
    def load_agents(self):
        """Load agent registry"""
        try:
            with open(self.agents_file, 'r') as f:
                data = json.load(f)
                self.agents = [Agent(**a) for a in data.get('agents', [])]
            logger.info(f"📂 Loaded {len(self.agents)} agents from registry")
        except FileNotFoundError:
            logger.info("No existing agents, starting fresh")
    
    def save_agents(self):
        """Save agent registry"""
        data = {
            'agents': [asdict(a) for a in self.agents],
            'last_updated': datetime.now().isoformat()
        }
        with open(self.agents_file, 'w') as f:
            json.dump(data, f, indent=2)
    
    def spawn_agent(self, parent_id: Optional[str] = None, budget: float = 100.0, 
                    strategy: str = "volatility_straddle") -> Agent:
        """Spawn a new trading agent"""
        agent_id = str(uuid.uuid4())[:8]
        
        # Determine generation
        generation = 0
        if parent_id:
            parent = self.find_agent(parent_id)
            if parent:
                generation = parent.generation + 1
        
        agent = Agent(
            id=agent_id,
            created_at=datetime.now().isoformat(),
            parent_id=parent_id,
            budget=budget,
            daily_profit=0.0,
            generation=generation,
            status='active',
            strategy=strategy
        )
        
        self.agents.append(agent)
        self.save_agents()
        
        logger.info(f"🆕 SPAWNED Agent {agent_id} (Gen {generation})")
        if parent_id:
            logger.info(f"   Parent: {parent_id}")
        logger.info(f"   Budget: ${budget:.2f}")
        logger.info(f"   Strategy: {strategy}")
        
        return agent
    
    def find_agent(self, agent_id: str) -> Optional[Agent]:
        """Find agent by ID"""
        for agent in self.agents:
            if agent.id == agent_id:
                return agent
        return None
    
    def update_agent_profit(self, agent_id: str, profit: float):
        """Update agent's daily profit"""
        agent = self.find_agent(agent_id)
        if agent:
            agent.daily_profit += profit
            agent.budget += profit
            self.save_agents()
            
            logger.info(f"💰 Agent {agent_id} P&L: ${profit:+.2f} | Balance: ${agent.budget:.2f}")
    
    def should_replicate(self, agent: Agent) -> bool:
        """Determine if agent should replicate"""
        # Only profitable agents replicate
        if agent.daily_profit <= 0:
            return False
        
        # Count existing children
        children = [a for a in self.agents if a.parent_id == agent.id]
        if len(children) >= 3:
            return False  # Max 3 replicas per agent
        
        # Need minimum profit to spawn
        min_spawn_profit = agent.budget * 0.5  # 50% of budget
        if agent.daily_profit < min_spawn_profit:
            return False
        
        return True
    
    def replicate(self, parent_id: str) -> Optional[Agent]:
        """Replicate a successful agent"""
        parent = self.find_agent(parent_id)
        if not parent:
            logger.error(f"Parent agent {parent_id} not found")
            return None
        
        if not self.should_replicate(parent):
            logger.info(f"Agent {parent_id} not ready for replication")
            return None
        
        # Child gets 50% of parent's profit as budget
        child_budget = parent.daily_profit * 0.5
        
        # Deduct from parent
        parent.daily_profit -= child_budget
        
        # Spawn child with same strategy
        child = self.spawn_agent(
            parent_id=parent_id,
            budget=child_budget,
            strategy=parent.strategy
        )
        
        self.save_agents()
        
        logger.info(f"🧬 REPLICATION: {parent_id} → {child.id}")
        logger.info(f"   Transferred: ${child_budget:.2f}")
        
        return child
    
    def get_lineage(self, agent_id: str) -> List[Agent]:
        """Get full lineage of an agent"""
        lineage = []
        current = self.find_agent(agent_id)
        
        while current:
            lineage.append(current)
            if current.parent_id:
                current = self.find_agent(current.parent_id)
            else:
                break
        
        return list(reversed(lineage))
    
    def print_family_tree(self):
        """Print visual family tree of agents"""
        print("\n🌳 WEB4 AGENT FAMILY TREE")
        print("═══════════════════════════════════════")
        
        # Find root agents (Gen 0)
        roots = [a for a in self.agents if a.generation == 0]
        
        for root in roots:
            self._print_agent_tree(root, 0)
        
        print(f"\nTotal Agents: {len(self.agents)}")
        active = len([a for a in self.agents if a.status == 'active'])
        print(f"Active: {active}")
        print("═══════════════════════════════════════\n")
    
    def _print_agent_tree(self, agent: Agent, depth: int):
        """Recursive tree printer"""
        indent = "  " * depth
        status_emoji = "🟢" if agent.status == 'active' else "🔴"
        
        print(f"{indent}{status_emoji} Agent {agent.id} (Gen {agent.gen})")
        print(f"{indent}   Budget: ${agent.budget:.2f} | Profit: ${agent.daily_profit:+.2f}")
        
        # Find children
        children = [a for a in self.agents if a.parent_id == agent.id]
        for child in children:
            self._print_agent_tree(child, depth + 1)
    
    def run_replication_cycle(self):
        """Run one replication cycle - check all agents for replication eligibility"""
        logger.info("🔄 Running replication cycle...")
        
        active_agents = [a for a in self.agents if a.status == 'active']
        
        for agent in active_agents:
            if self.should_replicate(agent):
                child = self.replicate(agent.id)
                if child:
                    logger.info(f"✅ Successfully replicated {agent.id} → {child.id}")
    
    def get_system_stats(self) -> dict:
        """Get overall system statistics"""
        total_budget = sum(a.budget for a in self.agents)
        total_profit = sum(a.daily_profit for a in self.agents)
        active_count = len([a for a in self.agents if a.status == 'active'])
        
        return {
            'total_agents': len(self.agents),
            'active_agents': active_count,
            'total_budget': total_budget,
            'total_profit': total_profit,
            'generations': max((a.generation for a in self.agents), default=0) + 1
        }

def main():
    """Test replication system"""
    system = Web4ReplicationSystem()
    
    # Spawn genesis agent
    if not system.agents:
        genesis = system.spawn_agent(budget=100.0)
        print(f"\n🌟 Genesis Agent spawned: {genesis.id}")
    
    # Simulate some profits
    for agent in system.agents[:3]:  # First 3 agents
        system.update_agent_profit(agent.id, 50.0)  # Add $50 profit
    
    # Run replication cycle
    system.run_replication_cycle()
    
    # Show family tree
    system.print_family_tree()
    
    # Show stats
    stats = system.get_system_stats()
    print("\n📊 SYSTEM STATS")
    print(f"   Total Agents: {stats['total_agents']}")
    print(f"   Active: {stats['active_agents']}")
    print(f"   Total Budget: ${stats['total_budget']:.2f}")
    print(f"   Total Profit: ${stats['total_profit']:.2f}")
    print(f"   Generations: {stats['generations']}")

if __name__ == '__main__':
    main()

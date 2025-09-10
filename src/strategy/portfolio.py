"""
Dynamic risk parity portfolio strategy with regime awareness.
Optimized for efficiency and minimal complexity.
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)

@dataclass
class PortfolioAllocation:
    """Portfolio allocation structure."""
    equities: float
    bonds: float
    gold: float
    cash: float
    risk_score: float
    expected_return: float
    volatility: float

class DynamicPortfolioStrategy:
    """Efficient dynamic portfolio strategy with regime awareness."""
    
    def __init__(self, base_capital: float = 1000000, risk_free_rate: float = 0.02):
        self.base_capital = base_capital
        self.risk_free_rate = risk_free_rate
        
        # Regime-based base allocations
        self.regime_allocations = {
            0: {'equities': 0.8, 'bonds': 0.15, 'gold': 0.0, 'cash': 0.05},  # Calm
            1: {'equities': 0.7, 'bonds': 0.25, 'gold': 0.0, 'cash': 0.05},  # Normal
            2: {'equities': 0.5, 'bonds': 0.35, 'gold': 0.1, 'cash': 0.05},  # Stressed
            3: {'equities': 0.2, 'bonds': 0.4, 'gold': 0.3, 'cash': 0.1}     # Crisis
        }
        
        # Asset characteristics (annualized)
        self.asset_characteristics = {
            'equities': {'return': 0.08, 'volatility': 0.16},
            'bonds': {'return': 0.03, 'volatility': 0.05},
            'gold': {'return': 0.02, 'volatility': 0.12},
            'cash': {'return': 0.02, 'volatility': 0.01}
        }
    
    def calculate_risk_score(self, crash_prob: float, volatility: float, 
                           vix_level: float, additional_factors: Dict = None) -> float:
        """Calculate comprehensive risk score efficiently."""
        # Base risk from crash probability
        base_risk = crash_prob
        
        # Volatility adjustment
        vol_risk = min(volatility / 0.3, 1.0)
        
        # VIX adjustment
        vix_risk = min(vix_level / 40, 1.0)
        
        # Additional factors
        additional_risk = 0.0
        if additional_factors:
            if 'credit_spread' in additional_factors:
                credit_risk = min(additional_factors['credit_spread'] / 0.05, 1.0)
                additional_risk += credit_risk * 0.2
        
        # Weighted combination
        risk_score = (0.4 * base_risk + 0.3 * vol_risk + 
                     0.2 * vix_risk + 0.1 * additional_risk)
        
        return min(risk_score, 1.0)
    
    def generate_allocation(self, crash_prob: float, market_regime: int, 
                          volatility: float, vix_level: float) -> PortfolioAllocation:
        """Generate adaptive portfolio allocation."""
        # Get base allocation from regime
        base_allocation = self.regime_allocations[market_regime].copy()
        
        # Calculate risk score
        risk_score = self.calculate_risk_score(crash_prob, volatility, vix_level)
        
        # Apply risk-based adjustments
        adjusted_allocation = self._apply_risk_adjustments(base_allocation, risk_score)
        
        # Calculate portfolio metrics
        portfolio_metrics = self._calculate_portfolio_metrics(adjusted_allocation)
        
        return PortfolioAllocation(
            equities=adjusted_allocation['equities'],
            bonds=adjusted_allocation['bonds'],
            gold=adjusted_allocation['gold'],
            cash=adjusted_allocation['cash'],
            risk_score=risk_score,
            expected_return=portfolio_metrics['expected_return'],
            volatility=portfolio_metrics['volatility']
        )
    
    def _apply_risk_adjustments(self, base_allocation: Dict, risk_score: float) -> Dict:
        """Apply risk-based adjustments to allocation."""
        # Calculate adjustment factor
        adjustment = min(0.6, risk_score * 0.8)
        
        # Apply adjustments
        adjusted = {}
        for asset, weight in base_allocation.items():
            if asset == 'equities':
                adjusted[asset] = weight * (1 - adjustment)
            elif asset == 'bonds':
                adjusted[asset] = weight * (1 + adjustment * 0.3)
            elif asset == 'gold':
                adjusted[asset] = weight * (1 + adjustment * 2)
            else:  # cash
                adjusted[asset] = weight * (1 + adjustment)
        
        # Normalize to ensure weights sum to 1
        total = sum(adjusted.values())
        return {k: v/total for k, v in adjusted.items()}
    
    def _calculate_portfolio_metrics(self, allocation: Dict) -> Dict:
        """Calculate portfolio performance metrics efficiently."""
        # Get asset characteristics
        weights = np.array([allocation[asset] for asset in ['equities', 'bonds', 'gold', 'cash']])
        returns = np.array([self.asset_characteristics[asset]['return'] 
                           for asset in ['equities', 'bonds', 'gold', 'cash']])
        volatilities = np.array([self.asset_characteristics[asset]['volatility'] 
                                for asset in ['equities', 'bonds', 'gold', 'cash']])
        
        # Calculate expected return
        expected_return = np.dot(weights, returns)
        
        # Calculate volatility (simplified correlation matrix)
        correlation_matrix = np.array([
            [1.0, -0.2, 0.1, 0.0],    # Equities
            [-0.2, 1.0, -0.1, 0.0],   # Bonds
            [0.1, -0.1, 1.0, 0.0],    # Gold
            [0.0, 0.0, 0.0, 1.0]      # Cash
        ])
        
        portfolio_variance = 0
        for i, (w1, v1) in enumerate(zip(weights, volatilities)):
            for j, (w2, v2) in enumerate(zip(weights, volatilities)):
                portfolio_variance += w1 * w2 * v1 * v2 * correlation_matrix[i, j]
        
        portfolio_volatility = np.sqrt(portfolio_variance)
        
        return {
            'expected_return': expected_return,
            'volatility': portfolio_volatility
        }
    
    def generate_hedging_recommendations(self, crash_prob: float, risk_score: float, 
                                       portfolio_value: float) -> List[Dict]:
        """Generate cost-effective hedging recommendations."""
        recommendations = []
        
        # Only hedge when probability exceeds threshold
        if crash_prob > 0.6:
            # Calculate expected loss
            expected_loss = crash_prob * portfolio_value * 0.2  # Assume 20% max loss
            
            # Calculate hedging cost
            hedge_cost = self._calculate_hedge_cost(crash_prob, portfolio_value)
            
            # Only hedge if cost-effective
            if expected_loss > hedge_cost * 1.5:
                hedge_ratio = min(0.3, (expected_loss - hedge_cost) / expected_loss)
                recommendations.append({
                    'type': 'protective_puts',
                    'ratio': hedge_ratio,
                    'cost': hedge_cost,
                    'effectiveness': 0.9
                })
        
        return recommendations
    
    def _calculate_hedge_cost(self, crash_prob: float, portfolio_value: float) -> float:
        """Calculate hedging cost efficiently."""
        # Simplified cost calculation
        base_cost = 0.02  # 2% base cost
        risk_multiplier = crash_prob * 2
        return base_cost * risk_multiplier * portfolio_value
    
    def backtest_strategy(self, predictions: pd.Series, market_data: pd.DataFrame) -> Dict:
        """Efficient backtesting of the strategy."""
        portfolio_value = self.base_capital
        portfolio_history = []
        
        for date, crash_prob in predictions.items():
            if date not in market_data.index:
                continue
            
            # Get market data
            market_state = market_data.loc[date]
            
            # Generate allocation
            allocation = self.generate_allocation(
                crash_prob, 
                market_state.get('regime', 1),
                market_state.get('volatility', 0.15),
                market_state.get('vix', 20)
            )
            
            # Calculate portfolio return (simplified)
            portfolio_return = self._calculate_daily_return(allocation, market_state)
            portfolio_value *= (1 + portfolio_return)
            
            portfolio_history.append({
                'date': date,
                'portfolio_value': portfolio_value,
                'allocation': allocation,
                'return': portfolio_return
            })
        
        # Calculate performance metrics
        returns = pd.Series([h['return'] for h in portfolio_history])
        return self._calculate_performance_metrics(returns)
    
    def _calculate_daily_return(self, allocation: PortfolioAllocation, 
                               market_state: pd.Series) -> float:
        """Calculate daily portfolio return."""
        # Simplified return calculation
        equity_return = market_state.get('equity_return', 0)
        bond_return = market_state.get('bond_return', 0)
        gold_return = market_state.get('gold_return', 0)
        cash_return = 0.0001  # Daily risk-free rate
        
        return (allocation.equities * equity_return + 
                allocation.bonds * bond_return + 
                allocation.gold * gold_return + 
                allocation.cash * cash_return)
    
    def _calculate_performance_metrics(self, returns: pd.Series) -> Dict:
        """Calculate comprehensive performance metrics."""
        if len(returns) == 0:
            return {}
        
        total_return = (1 + returns).prod() - 1
        annualized_return = (1 + total_return) ** (252 / len(returns)) - 1
        volatility = returns.std() * np.sqrt(252)
        sharpe_ratio = (annualized_return - self.risk_free_rate) / volatility if volatility > 0 else 0
        
        # Calculate maximum drawdown
        cumulative = (1 + returns).cumprod()
        peak = cumulative.expanding().max()
        drawdown = (cumulative - peak) / peak
        max_drawdown = drawdown.min()
        
        return {
            'total_return': total_return,
            'annualized_return': annualized_return,
            'volatility': volatility,
            'sharpe_ratio': sharpe_ratio,
            'max_drawdown': max_drawdown,
            'win_rate': (returns > 0).mean()
        }

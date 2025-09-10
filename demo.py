"""
Demo script for Market Anomaly Detection System.
Shows key features and capabilities.

Author: Hasibur Rashid
Email: atm.hasibur.rashid20367@gmail.com
Version: 1.0.0
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import sys
import os

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from data.loader import MarketDataLoader
from data.features import FeatureEngineer
from models.detector import HybridAnomalyDetector
from strategy.portfolio import DynamicPortfolioStrategy
from explanation.bot import ExplanationBot

def create_sample_data():
    """Create sample market data for demo."""
    print("📊 Creating sample market data...")
    
    # Generate sample data
    dates = pd.date_range(start='2020-01-01', end='2023-12-31', freq='D')
    n_days = len(dates)
    
    # S&P 500 data
    sp500_returns = np.random.normal(0.0005, 0.02, n_days)
    sp500_prices = 3000 * np.exp(np.cumsum(sp500_returns))
    
    # VIX data (inversely correlated with S&P 500)
    vix_base = 20 + 10 * np.sin(np.arange(n_days) * 2 * np.pi / 252)
    vix_noise = np.random.normal(0, 2, n_days)
    vix_values = np.maximum(10, vix_base + vix_noise)
    
    # Create DataFrame
    data = pd.DataFrame({
        'Date': dates,
        'Symbol': '^GSPC',
        'Close': sp500_prices,
        'High': sp500_prices * (1 + np.abs(np.random.normal(0, 0.01, n_days))),
        'Low': sp500_prices * (1 - np.abs(np.random.normal(0, 0.01, n_days))),
        'Volume': np.random.randint(1000000, 5000000, n_days)
    })
    
    # Add VIX data
    vix_data = pd.DataFrame({
        'Date': dates,
        'Symbol': '^VIX',
        'Close': vix_values,
        'High': vix_values * 1.1,
        'Low': vix_values * 0.9,
        'Volume': np.random.randint(100000, 500000, n_days)
    })
    
    return pd.concat([data, vix_data], ignore_index=True)

def run_demo():
    """Run the complete demo."""
    print("🚀 Market Anomaly Detection System Demo")
    print("=" * 50)
    
    # Create sample data
    data = create_sample_data()
    print(f"✅ Generated {len(data)} data points")
    
    # Initialize components
    print("\n🔧 Initializing components...")
    
    # Data loader
    data_loader = MarketDataLoader(['^GSPC', '^VIX'])
    print("✅ Data loader initialized")
    
    # Feature engineer
    feature_engineer = FeatureEngineer()
    features = feature_engineer.create_features(data)
    print(f"✅ Created {len(features.columns)} features")
    
    # Create crash labels
    sp500_prices = data[data['Symbol'] == '^GSPC']['Close']
    crash_labels = data_loader.create_crash_labels(sp500_prices)
    print(f"✅ Created crash labels: {crash_labels.sum()} crashes detected")
    
    # Align features and labels
    # Remove rows where we don't have both features and labels
    min_length = min(len(features), len(crash_labels))
    X = features.values[:min_length]
    y = crash_labels.values[:min_length]
    
    print(f"✅ Aligned data: {len(X)} samples, {X.shape[1]} features")
    
    # Anomaly detector
    anomaly_detector = HybridAnomalyDetector()
    anomaly_detector.initialize_models()
    
    print("\n🤖 Training anomaly detection models...")
    training_results = anomaly_detector.train(X, y)
    print(f"✅ Model training completed")
    print(f"   Model performance: {training_results}")
    
    # Generate predictions
    print("\n🔮 Generating predictions...")
    predictions = anomaly_detector.predict_proba(X[-10:])  # Last 10 days
    print(f"✅ Generated predictions for last 10 days")
    print(f"   Average crash probability: {predictions.mean():.3f}")
    print(f"   Max crash probability: {predictions.max():.3f}")
    
    # Portfolio strategy
    print("\n💼 Generating investment strategy...")
    portfolio_strategy = DynamicPortfolioStrategy()
    
    # Generate allocation for current prediction
    current_prob = predictions[-1]
    allocation = portfolio_strategy.generate_allocation(
        crash_prob=current_prob,
        market_regime=1,
        volatility=0.15,
        vix_level=20
    )
    
    print(f"✅ Portfolio allocation generated")
    print(f"   Equities: {allocation.equities:.1%}")
    print(f"   Bonds: {allocation.bonds:.1%}")
    print(f"   Gold: {allocation.gold:.1%}")
    print(f"   Cash: {allocation.cash:.1%}")
    print(f"   Risk Score: {allocation.risk_score:.3f}")
    
    # Hedging recommendations
    hedging = portfolio_strategy.generate_hedging_recommendations(
        crash_prob=current_prob,
        risk_score=allocation.risk_score,
        portfolio_value=1000000
    )
    
    if hedging:
        print(f"✅ Hedging recommendations:")
        for hedge in hedging:
            print(f"   - {hedge['type']}: {hedge['ratio']:.1%} (cost: ${hedge['cost']:,.0f})")
    else:
        print("✅ No hedging recommended at current risk level")
    
    # AI Explanation
    print("\n🤖 Generating AI explanation...")
    explanation_bot = ExplanationBot(anomaly_detector, features.columns.tolist())
    
    explanation = explanation_bot.generate_explanation(
        features=X[-1:],
        crash_prob=current_prob,
        user_type='professional'
    )
    
    print("✅ AI explanation generated:")
    print("-" * 30)
    print(explanation['explanation'])
    print("-" * 30)
    
    # Backtest
    print("\n📈 Running backtest...")
    backtest_results = portfolio_strategy.backtest_strategy(
        pd.Series(predictions, index=features.index[-10:]),
        pd.DataFrame({
            'equity_return': np.random.normal(0.0005, 0.02, 10),
            'bond_return': np.random.normal(0.0002, 0.005, 10),
            'gold_return': np.random.normal(0.0001, 0.01, 10),
            'regime': np.random.choice([0, 1, 2, 3], 10),
            'volatility': np.random.uniform(0.1, 0.3, 10),
            'vix': np.random.uniform(15, 35, 10)
        }, index=features.index[-10:])
    )
    
    print("✅ Backtest completed:")
    print(f"   Total Return: {backtest_results.get('total_return', 0):.2%}")
    print(f"   Sharpe Ratio: {backtest_results.get('sharpe_ratio', 0):.2f}")
    print(f"   Max Drawdown: {backtest_results.get('max_drawdown', 0):.2%}")
    print(f"   Win Rate: {backtest_results.get('win_rate', 0):.1%}")
    
    print("\n🎉 Demo completed successfully!")
    print("\nTo run the full system:")
    print("1. python main.py")
    print("2. python run_dashboard.py")

if __name__ == "__main__":
    run_demo()

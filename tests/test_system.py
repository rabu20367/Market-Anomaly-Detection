"""
Basic tests for the Market Anomaly Detection System.
"""

import unittest
import numpy as np
import pandas as pd
from datetime import datetime
import sys
import os

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from data.loader import MarketDataLoader
from data.features import FeatureEngineer
from models.detector import HybridAnomalyDetector
from strategy.portfolio import DynamicPortfolioStrategy, PortfolioAllocation

class TestMarketAnomalySystem(unittest.TestCase):
    """Test cases for the main system components."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.data_loader = MarketDataLoader(['^GSPC'])
        self.feature_engineer = FeatureEngineer()
        self.anomaly_detector = HybridAnomalyDetector()
        self.portfolio_strategy = DynamicPortfolioStrategy()
    
    def test_data_loader_initialization(self):
        """Test data loader initialization."""
        self.assertIsNotNone(self.data_loader)
        self.assertEqual(self.data_loader.symbols, ['^GSPC'])
    
    def test_feature_engineer_initialization(self):
        """Test feature engineer initialization."""
        self.assertIsNotNone(self.feature_engineer)
        self.assertIsInstance(self.feature_engineer.feature_names, list)
    
    def test_anomaly_detector_initialization(self):
        """Test anomaly detector initialization."""
        self.assertIsNotNone(self.anomaly_detector)
        self.assertFalse(self.anomaly_detector.is_trained)
    
    def test_portfolio_strategy_initialization(self):
        """Test portfolio strategy initialization."""
        self.assertIsNotNone(self.portfolio_strategy)
        self.assertEqual(self.portfolio_strategy.base_capital, 1000000)
    
    def test_crash_label_creation(self):
        """Test crash label creation."""
        # Create sample price data
        dates = pd.date_range(start='2020-01-01', end='2020-12-31', freq='D')
        prices = pd.Series(100 + np.cumsum(np.random.normal(0, 1, len(dates))), index=dates)
        
        # Create crash labels
        labels = self.data_loader.create_crash_labels(prices, horizon=20, threshold=-0.12)
        
        self.assertEqual(len(labels), len(prices))
        self.assertTrue(all(label in [0, 1] for label in labels))
    
    def test_feature_creation(self):
        """Test feature creation."""
        # Create sample data
        data = pd.DataFrame({
            'Symbol': ['^GSPC'] * 100,
            'Date': pd.date_range(start='2020-01-01', periods=100, freq='D'),
            'Close': 100 + np.cumsum(np.random.normal(0, 1, 100)),
            'High': 100 + np.cumsum(np.random.normal(0, 1, 100)) + 1,
            'Low': 100 + np.cumsum(np.random.normal(0, 1, 100)) - 1,
            'Volume': np.random.randint(1000, 10000, 100)
        })
        
        # Create features
        features = self.feature_engineer.create_features(data)
        
        self.assertIsInstance(features, pd.DataFrame)
        self.assertGreater(len(features.columns), 0)
    
    def test_anomaly_detector_training(self):
        """Test anomaly detector training."""
        # Create sample data
        X = np.random.randn(100, 10)
        y = np.random.randint(0, 2, 100)
        
        # Initialize and train
        self.anomaly_detector.initialize_models()
        results = self.anomaly_detector.train(X, y)
        
        self.assertTrue(self.anomaly_detector.is_trained)
        self.assertIsInstance(results, dict)
    
    def test_portfolio_allocation(self):
        """Test portfolio allocation generation."""
        allocation = self.portfolio_strategy.generate_allocation(
            crash_prob=0.3,
            market_regime=1,
            volatility=0.15,
            vix_level=20
        )
        
        self.assertIsInstance(allocation, PortfolioAllocation)
        self.assertAlmostEqual(
            allocation.equities + allocation.bonds + allocation.gold + allocation.cash,
            1.0,
            places=2
        )
    
    def test_risk_score_calculation(self):
        """Test risk score calculation."""
        risk_score = self.portfolio_strategy.calculate_risk_score(
            crash_prob=0.5,
            volatility=0.2,
            vix_level=25
        )
        
        self.assertGreaterEqual(risk_score, 0)
        self.assertLessEqual(risk_score, 1)
    
    def test_hedging_recommendations(self):
        """Test hedging recommendations."""
        recommendations = self.portfolio_strategy.generate_hedging_recommendations(
            crash_prob=0.7,
            risk_score=0.6,
            portfolio_value=1000000
        )
        
        self.assertIsInstance(recommendations, list)
        if recommendations:
            self.assertIn('type', recommendations[0])
            self.assertIn('ratio', recommendations[0])

if __name__ == '__main__':
    unittest.main()

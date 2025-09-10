"""
Comprehensive test suite for Market Anomaly Detection System.
Tests all components and security features.

Author: Hasibur Rashid
Email: atm.hasibur.rashid20367@gmail.com
Version: 1.0.0
"""

import unittest
import sys
import os
import numpy as np
import pandas as pd
from datetime import datetime

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from data.loader import MarketDataLoader
from data.features import FeatureEngineer
from models.detector import HybridAnomalyDetector
from strategy.portfolio import DynamicPortfolioStrategy
from explanation.bot import ExplanationBot
from security_config import validate_input_data, validate_model_input, sanitize_filename

class TestComprehensiveSystem(unittest.TestCase):
    """Comprehensive test suite for the entire system."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.data_loader = MarketDataLoader(['^GSPC'])
        self.feature_engineer = FeatureEngineer()
        self.anomaly_detector = HybridAnomalyDetector()
        self.portfolio_strategy = DynamicPortfolioStrategy()
        
        # Create sample data
        self.sample_data = self._create_sample_data()
    
    def _create_sample_data(self):
        """Create sample data for testing."""
        dates = pd.date_range(start='2020-01-01', end='2023-12-31', freq='D')
        n_days = len(dates)
        
        # S&P 500 data
        sp500_returns = np.random.normal(0.0005, 0.02, n_days)
        sp500_prices = 3000 * np.exp(np.cumsum(sp500_returns))
        
        # VIX data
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
    
    def test_data_pipeline(self):
        """Test data pipeline components."""
        # Test data loader
        self.assertIsNotNone(self.data_loader)
        self.assertEqual(self.data_loader.symbols, ['^GSPC'])
        
        # Test feature engineer
        features = self.feature_engineer.create_features(self.sample_data)
        self.assertIsInstance(features, pd.DataFrame)
        self.assertGreater(len(features.columns), 0)
        
        # Test crash labels
        sp500_prices = self.sample_data[self.sample_data['Symbol'] == '^GSPC']['Close']
        labels = self.data_loader.create_crash_labels(sp500_prices)
        self.assertEqual(len(labels), len(sp500_prices))
        self.assertTrue(all(label in [0, 1] for label in labels))
    
    def test_anomaly_detection(self):
        """Test anomaly detection system."""
        # Create features and labels
        features = self.feature_engineer.create_features(self.sample_data)
        sp500_prices = self.sample_data[self.sample_data['Symbol'] == '^GSPC']['Close']
        labels = self.data_loader.create_crash_labels(sp500_prices)
        
        # Align data
        min_length = min(len(features), len(labels))
        X = features.values[:min_length]
        y = labels.values[:min_length]
        
        # Test detector
        self.anomaly_detector.initialize_models()
        results = self.anomaly_detector.train(X, y)
        
        self.assertTrue(self.anomaly_detector.is_trained)
        self.assertIsInstance(results, dict)
        
        # Test predictions
        probabilities = self.anomaly_detector.predict_proba(X[-10:])
        self.assertEqual(len(probabilities), 10)
        self.assertTrue(all(0 <= p <= 1 for p in probabilities))
    
    def test_portfolio_strategy(self):
        """Test portfolio strategy system."""
        # Test allocation generation
        allocation = self.portfolio_strategy.generate_allocation(
            crash_prob=0.3,
            market_regime=1,
            volatility=0.15,
            vix_level=20
        )
        
        from strategy.portfolio import PortfolioAllocation
        self.assertIsInstance(allocation, PortfolioAllocation)
        self.assertAlmostEqual(
            allocation.equities + allocation.bonds + allocation.gold + allocation.cash,
            1.0,
            places=2
        )
        
        # Test hedging recommendations
        hedging = self.portfolio_strategy.generate_hedging_recommendations(
            crash_prob=0.7,
            risk_score=0.6,
            portfolio_value=1000000
        )
        
        self.assertIsInstance(hedging, list)
    
    def test_explanation_system(self):
        """Test AI explanation system."""
        # Create features
        features = self.feature_engineer.create_features(self.sample_data)
        
        # Test explanation bot
        bot = ExplanationBot(self.anomaly_detector, features.columns.tolist())
        
        explanation = bot.generate_explanation(
            features=features.values[-1:],
            crash_prob=0.3,
            user_type='professional'
        )
        
        self.assertIsInstance(explanation, dict)
        self.assertIn('explanation', explanation)
        self.assertIn('key_drivers', explanation)
        self.assertIn('market_context', explanation)
    
    def test_security_features(self):
        """Test security features."""
        # Test input validation
        valid_data = np.random.randn(100, 10)
        self.assertTrue(validate_input_data(valid_data))
        
        # Test model input validation
        self.assertTrue(validate_model_input(valid_data))
        
        # Test filename sanitization
        dangerous_filename = "../../../etc/passwd"
        sanitized = sanitize_filename(dangerous_filename)
        self.assertNotIn("../", sanitized)
        self.assertNotIn("etc", sanitized)
    
    def test_end_to_end_system(self):
        """Test complete end-to-end system."""
        # Create features
        features = self.feature_engineer.create_features(self.sample_data)
        sp500_prices = self.sample_data[self.sample_data['Symbol'] == '^GSPC']['Close']
        labels = self.data_loader.create_crash_labels(sp500_prices)
        
        # Align data
        min_length = min(len(features), len(labels))
        X = features.values[:min_length]
        y = labels.values[:min_length]
        
        # Train system
        self.anomaly_detector.initialize_models()
        self.anomaly_detector.train(X, y)
        
        # Generate predictions
        probabilities = self.anomaly_detector.predict_proba(X[-1:])
        crash_prob = probabilities[0]
        
        # Generate strategy
        allocation = self.portfolio_strategy.generate_allocation(
            crash_prob=crash_prob,
            market_regime=1,
            volatility=0.15,
            vix_level=20
        )
        
        # Generate explanation
        bot = ExplanationBot(self.anomaly_detector, features.columns.tolist())
        explanation = bot.generate_explanation(
            features=X[-1:],
            crash_prob=crash_prob,
            user_type='professional'
        )
        
        # Verify all components work together
        self.assertIsInstance(crash_prob, (int, float))
        self.assertTrue(0 <= crash_prob <= 1)
        from strategy.portfolio import PortfolioAllocation
        self.assertIsInstance(allocation, PortfolioAllocation)
        self.assertIsInstance(explanation, dict)
    
    def test_performance(self):
        """Test system performance."""
        import time
        
        # Create features
        features = self.feature_engineer.create_features(self.sample_data)
        sp500_prices = self.sample_data[self.sample_data['Symbol'] == '^GSPC']['Close']
        labels = self.data_loader.create_crash_labels(sp500_prices)
        
        # Align data
        min_length = min(len(features), len(labels))
        X = features.values[:min_length]
        y = labels.values[:min_length]
        
        # Test training time
        start_time = time.time()
        self.anomaly_detector.initialize_models()
        self.anomaly_detector.train(X, y)
        training_time = time.time() - start_time
        
        # Training should complete within reasonable time
        self.assertLess(training_time, 60)  # Less than 1 minute
        
        # Test prediction time
        start_time = time.time()
        probabilities = self.anomaly_detector.predict_proba(X[-100:])
        prediction_time = time.time() - start_time
        
        # Prediction should be very fast
        self.assertLess(prediction_time, 5)  # Less than 5 seconds

if __name__ == '__main__':
    # Run comprehensive tests
    unittest.main(verbosity=2)

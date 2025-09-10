"""
Main application for Market Anomaly Detection System with sample data.
Orchestrates all components and provides unified interface.

Author: Hasibur Rashid
Email: atm.hasibur.rashid20367@gmail.com
Version: 1.0.0
"""

import pandas as pd
import numpy as np
import logging
from datetime import datetime
import warnings
from typing import Dict, List, Optional

# Import our modules
from src.data.loader import MarketDataLoader
from src.data.features import FeatureEngineer
from src.models.detector import HybridAnomalyDetector
from src.strategy.portfolio import DynamicPortfolioStrategy
from src.explanation.bot import ExplanationBot

warnings.filterwarnings('ignore')

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def create_sample_data():
    """Create sample market data for demonstration."""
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

class MarketAnomalySystem:
    """Main system orchestrating all components."""
    
    def __init__(self):
        self.data_loader = MarketDataLoader()
        self.feature_engineer = FeatureEngineer()
        self.anomaly_detector = HybridAnomalyDetector()
        self.portfolio_strategy = DynamicPortfolioStrategy()
        self.explanation_bot = None
        
        self.is_initialized = False
        self.current_data = None
        self.current_features = None
        self.current_predictions = None
        
    def initialize(self, use_sample_data: bool = True):
        """Initialize the system with data and models."""
        logger.info("Initializing Market Anomaly Detection System...")
        
        try:
            if use_sample_data:
                # Use sample data
                logger.info("Using sample data...")
                self.current_data = create_sample_data()
            else:
                # Load real data
                logger.info("Loading market data...")
                self.current_data = self.data_loader.load_data(period="2y")
            
            # Create features
            logger.info("Creating features...")
            self.current_features = self.feature_engineer.create_features(self.current_data)
            
            # Create crash labels
            logger.info("Creating crash labels...")
            crash_labels = self.data_loader.create_crash_labels(
                self.current_data[self.current_data['Symbol'] == '^GSPC']['Close']
            )
            
            # Align data
            min_length = min(len(self.current_features), len(crash_labels))
            X = self.current_features.values[:min_length]
            y = crash_labels.values[:min_length]
            
            # Train models
            logger.info("Training anomaly detection models...")
            self.anomaly_detector.initialize_models()
            training_results = self.anomaly_detector.train(X, y)
            
            # Initialize explanation bot
            self.explanation_bot = ExplanationBot(
                self.anomaly_detector, 
                self.current_features.columns.tolist()
            )
            
            self.is_initialized = True
            logger.info("System initialized successfully!")
            
            return training_results
            
        except Exception as e:
            logger.error(f"Initialization failed: {e}")
            raise
    
    def predict_anomalies(self, features: Optional[np.ndarray] = None) -> Dict:
        """Predict market anomalies."""
        if not self.is_initialized:
            raise ValueError("System must be initialized first")
        
        if features is None:
            features = self.current_features.values[-1:]  # Use latest features
        
        # Get predictions
        crash_probability = self.anomaly_detector.predict_proba(features)[0]
        is_anomaly = crash_probability > 0.5
        
        # Store predictions
        self.current_predictions = {
            'crash_probability': crash_probability,
            'is_anomaly': is_anomaly,
            'timestamp': datetime.now()
        }
        
        return self.current_predictions
    
    def generate_strategy(self, crash_prob: float = None) -> Dict:
        """Generate investment strategy based on predictions."""
        if not self.is_initialized:
            raise ValueError("System must be initialized first")
        
        if crash_prob is None:
            if self.current_predictions is None:
                crash_prob = self.predict_anomalies()['crash_probability']
            else:
                crash_prob = self.current_predictions['crash_probability']
        
        # Generate portfolio allocation
        allocation = self.portfolio_strategy.generate_allocation(
            crash_prob=crash_prob,
            market_regime=1,  # Simplified
            volatility=0.15,  # Simplified
            vix_level=20      # Simplified
        )
        
        # Generate hedging recommendations
        hedging = self.portfolio_strategy.generate_hedging_recommendations(
            crash_prob=crash_prob,
            risk_score=allocation.risk_score,
            portfolio_value=self.portfolio_strategy.base_capital
        )
        
        return {
            'allocation': allocation,
            'hedging': hedging,
            'recommendations': self._generate_recommendations(crash_prob)
        }
    
    def generate_explanation(self, user_type: str = 'professional') -> Dict:
        """Generate AI explanation for current predictions."""
        if not self.is_initialized or self.explanation_bot is None:
            raise ValueError("System must be initialized first")
        
        if self.current_predictions is None:
            self.predict_anomalies()
        
        features = self.current_features.values[-1:]
        crash_prob = self.current_predictions['crash_probability']
        
        return self.explanation_bot.generate_explanation(
            features=features,
            crash_prob=crash_prob,
            user_type=user_type
        )
    
    def get_system_status(self) -> Dict:
        """Get current system status."""
        return {
            'initialized': self.is_initialized,
            'data_loaded': self.current_data is not None,
            'features_created': self.current_features is not None,
            'models_trained': self.anomaly_detector.is_trained,
            'last_prediction': self.current_predictions['timestamp'] if self.current_predictions else None
        }
    
    def _generate_recommendations(self, crash_prob: float) -> List[str]:
        """Generate actionable recommendations."""
        recommendations = []
        
        if crash_prob > 0.8:
            recommendations.extend([
                "Immediately reduce equity exposure by 40-60%",
                "Implement protective puts on major positions",
                "Increase cash allocation to 20-30%",
                "Monitor market conditions hourly"
            ])
        elif crash_prob > 0.6:
            recommendations.extend([
                "Reduce equity exposure by 20-30%",
                "Consider protective hedges",
                "Increase bond and gold allocation",
                "Monitor market conditions daily"
            ])
        elif crash_prob > 0.4:
            recommendations.extend([
                "Review portfolio allocation",
                "Consider defensive positioning",
                "Monitor key risk indicators",
                "Prepare contingency plans"
            ])
        else:
            recommendations.extend([
                "Maintain current allocation",
                "Continue regular monitoring",
                "Look for tactical opportunities",
                "Stay informed about market developments"
            ])
        
        return recommendations

def main():
    """Main function to run the system."""
    print("🚀 Market Anomaly Detection System")
    print("=" * 50)
    
    # Initialize system
    system = MarketAnomalySystem()
    
    try:
        # Initialize with sample data
        print("Initializing system with sample data...")
        training_results = system.initialize(use_sample_data=True)
        print(f"Training completed. Model performance: {training_results}")
        
        # Generate predictions
        print("\nGenerating predictions...")
        predictions = system.predict_anomalies()
        print(f"Crash probability: {predictions['crash_probability']*100:.1f}%")
        
        # Generate strategy
        print("\nGenerating investment strategy...")
        strategy = system.generate_strategy()
        print(f"Portfolio allocation:")
        print(f"  Equities: {strategy['allocation'].equities:.1%}")
        print(f"  Bonds: {strategy['allocation'].bonds:.1%}")
        print(f"  Gold: {strategy['allocation'].gold:.1%}")
        print(f"  Cash: {strategy['allocation'].cash:.1%}")
        print(f"  Risk Score: {strategy['allocation'].risk_score:.3f}")
        
        # Generate explanation
        print("\nGenerating AI explanation...")
        explanation = system.generate_explanation('professional')
        print(f"Explanation: {explanation['explanation'][:200]}...")
        
        # System status
        print("\nSystem status:")
        status = system.get_system_status()
        for key, value in status.items():
            print(f"  {key}: {value}")
        
        print("\n✅ System running successfully!")
        print("\nDashboard should be running at: http://localhost:8501")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        logger.error(f"System error: {e}")

if __name__ == "__main__":
    main()

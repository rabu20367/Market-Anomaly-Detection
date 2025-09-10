# API Documentation

**Author:** Hasibur Rashid  
**Email:** atm.hasibur.rashid20367@gmail.com  
**Version:** 1.0.0

## Overview

The Market Anomaly Detection System provides a comprehensive API for detecting financial market anomalies and generating investment strategies. The system consists of several modules that work together to provide real-time market analysis.

## Core Modules

### 1. Data Pipeline (`src/data/`)

#### `MarketDataLoader`
```python
from src.data.loader import MarketDataLoader

# Initialize with symbols
loader = MarketDataLoader(['^GSPC', '^VIX', '^TNX'])

# Load data
data = loader.load_data(period="2y")

# Create crash labels
labels = loader.create_crash_labels(prices, horizon=20, threshold=-0.12)
```

**Methods:**
- `load_data(period: str)`: Load market data for specified period
- `create_crash_labels(prices, horizon, threshold)`: Create binary crash labels

#### `FeatureEngineer`
```python
from src.data.features import FeatureEngineer

# Initialize
engineer = FeatureEngineer()

# Create features
features = engineer.create_features(data)
```

**Methods:**
- `create_features(data)`: Generate 15 high-impact features
- `get_feature_importance_weights()`: Get feature importance weights

### 2. Anomaly Detection (`src/models/`)

#### `HybridAnomalyDetector`
```python
from src.models.detector import HybridAnomalyDetector

# Initialize
detector = HybridAnomalyDetector(contamination=0.1)

# Initialize models
detector.initialize_models()

# Train
results = detector.train(X, y)

# Predict
probabilities = detector.predict_proba(X)
predictions = detector.predict(X, threshold=0.5)
```

**Methods:**
- `initialize_models()`: Initialize all 5 models
- `train(X, y)`: Train all models with ensemble optimization
- `predict_proba(X)`: Get crash probabilities
- `predict(X, threshold)`: Get binary predictions
- `save(filepath)`: Save trained models
- `load(filepath)`: Load trained models

### 3. Portfolio Strategy (`src/strategy/`)

#### `DynamicPortfolioStrategy`
```python
from src.strategy.portfolio import DynamicPortfolioStrategy

# Initialize
strategy = DynamicPortfolioStrategy(base_capital=1000000)

# Generate allocation
allocation = strategy.generate_allocation(
    crash_prob=0.3,
    market_regime=1,
    volatility=0.15,
    vix_level=20
)

# Generate hedging
hedging = strategy.generate_hedging_recommendations(
    crash_prob=0.7,
    risk_score=0.6,
    portfolio_value=1000000
)
```

**Methods:**
- `generate_allocation(crash_prob, market_regime, volatility, vix_level)`: Generate portfolio allocation
- `generate_hedging_recommendations(crash_prob, risk_score, portfolio_value)`: Generate hedging recommendations
- `backtest_strategy(predictions, market_data)`: Run backtest

### 4. AI Explanation (`src/explanation/`)

#### `ExplanationBot`
```python
from src.explanation.bot import ExplanationBot

# Initialize
bot = ExplanationBot(model, feature_names)

# Generate explanation
explanation = bot.generate_explanation(
    features=X,
    crash_prob=0.3,
    user_type='professional'
)
```

**Methods:**
- `generate_explanation(features, crash_prob, user_type)`: Generate context-aware explanations

## Web API Endpoints

### Dashboard (`simple_dashboard.py`)

#### `GET /`
Returns the main dashboard HTML page.

#### `GET /api/data`
Returns current market analysis data in JSON format.

**Response:**
```json
{
    "crash_probability": 0.066,
    "risk_level": "NORMAL",
    "allocation": {
        "equities": 0.625,
        "bonds": 0.305,
        "gold": 0.0,
        "cash": 0.07
    },
    "explanation": "## Market Anomaly Detection Report...",
    "probability_history": {
        "dates": ["2025-09-01", "2025-09-02", ...],
        "probabilities": [0.05, 0.06, ...]
    }
}
```

## Usage Examples

### Basic Usage
```python
from main_sample import MarketAnomalySystem

# Initialize system
system = MarketAnomalySystem()
system.initialize(use_sample_data=True)

# Get predictions
predictions = system.predict_anomalies()
print(f"Crash probability: {predictions['crash_probability']*100:.1f}%")

# Generate strategy
strategy = system.generate_strategy()
print(f"Portfolio allocation: {strategy['allocation']}")

# Get explanation
explanation = system.generate_explanation('professional')
print(explanation['explanation'])
```

### Advanced Usage
```python
# Custom data loading
system = MarketAnomalySystem()
system.data_loader = MarketDataLoader(['^GSPC', '^VIX', '^TNX'])
system.initialize(use_sample_data=False)

# Run backtest
backtest_results = system.run_backtest()
print(f"Sharpe ratio: {backtest_results['sharpe_ratio']:.2f}")

# Get system status
status = system.get_system_status()
print(f"System initialized: {status['initialized']}")
```

## Error Handling

The system includes comprehensive error handling:

```python
try:
    system.initialize()
    predictions = system.predict_anomalies()
except ValueError as e:
    print(f"Validation error: {e}")
except Exception as e:
    print(f"Unexpected error: {e}")
```

## Security Considerations

- All inputs are validated before processing
- File uploads are restricted by type and size
- Model inputs are sanitized
- Rate limiting is implemented for web endpoints
- Security logging is enabled

## Performance Notes

- Models are cached after training
- Features are computed efficiently using vectorized operations
- Memory usage is optimized for large datasets
- Parallel processing is used where applicable

## Dependencies

See `requirements.txt` for complete dependency list. Key dependencies:
- numpy, pandas, scikit-learn
- xgboost, shap
- flask, plotly
- yfinance, pandas-datareader

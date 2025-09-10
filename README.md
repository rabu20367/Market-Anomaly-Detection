# Market Anomaly Detection System

A comprehensive machine learning system for detecting financial market anomalies and providing data-driven investment strategies with AI-powered explanations.

**Author:** Hasibur Rashid  
**Email:** atm.hasibur.rashid20367@gmail.com  
**Version:** 1.0.0

## 🚀 Features

- **Hybrid Anomaly Detection**: Combines supervised and unsupervised learning approaches
- **Dynamic Portfolio Strategy**: Risk-parity allocation with regime awareness
- **AI Explanation System**: Context-aware explanations using SHAP
- **Real-time Dashboard**: Interactive monitoring interface
- **Efficient Implementation**: Optimized for performance and minimal resource usage

## 📁 Project Structure

```
Market-Anomaly-Detection/
├── src/
│   ├── data/
│   │   ├── loader.py          # Data loading and preprocessing
│   │   └── features.py        # Feature engineering
│   ├── models/
│   │   └── detector.py        # Hybrid anomaly detection
│   ├── strategy/
│   │   └── portfolio.py       # Dynamic portfolio strategy
│   ├── explanation/
│   │   └── bot.py            # AI explanation system
│   └── dashboard/
│       └── app.py            # Streamlit dashboard
├── main.py                   # Main application
├── run_dashboard.py         # Dashboard runner
├── config.py               # Configuration settings
├── requirements.txt        # Dependencies
└── README.md              # This file
```

## 🛠️ Installation

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd Market-Anomaly-Detection
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Create necessary directories:**
   ```bash
   python -c "from config import create_directories; create_directories()"
   ```

## 🚀 Quick Start

### 1. Run the Main System

```bash
python main.py
```

This will:
- Load market data
- Create features
- Train anomaly detection models
- Generate predictions
- Create investment strategy
- Provide AI explanations

### 2. Launch the Dashboard

```bash
python run_dashboard.py
```

Or directly with Streamlit:

```bash
cd src/dashboard
streamlit run app.py
```

## 📊 Usage Examples

### Basic Usage

```python
from main import MarketAnomalySystem

# Initialize system
system = MarketAnomalySystem()
system.initialize()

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
system.initialize(period='10y')

# Run backtest
backtest_results = system.run_backtest()
print(f"Sharpe ratio: {backtest_results['sharpe_ratio']:.2f}")

# Get system status
status = system.get_system_status()
print(f"System initialized: {status['initialized']}")
```

## 🔧 Configuration

Edit `config.py` to customize:

- **Data sources**: Add/remove market symbols
- **Model parameters**: Adjust ML model settings
- **Strategy settings**: Modify portfolio allocation rules
- **Dashboard options**: Customize UI settings

## 📈 Key Components

### 1. Data Pipeline
- Efficient data loading with caching
- 15 high-impact features
- Multi-tier crash labeling

### 2. Anomaly Detection
- Hybrid ensemble approach
- Dynamic weighting based on market regime
- Continuous learning capability

### 3. Investment Strategy
- Dynamic risk parity allocation
- Regime-aware adjustments
- Cost-effective hedging

### 4. AI Explanation
- SHAP-based feature attribution
- User-type specific explanations
- Historical analogue matching

### 5. Real-time Dashboard
- Interactive visualizations
- Live risk monitoring
- Alert system

## 🎯 Performance Metrics

The system tracks:
- **Model Performance**: AUC-ROC, Precision, Recall, F1-Score
- **Strategy Performance**: Sharpe Ratio, Max Drawdown, Win Rate
- **Explanation Quality**: User comprehension, Actionability
- **System Reliability**: Uptime, Response Time

## 🔍 Monitoring

The dashboard provides:
- Real-time risk assessment
- Portfolio allocation visualization
- Feature importance analysis
- Historical trend charts
- Active alerts and recommendations

## 🚀 Production Deployment

1. **Environment Setup:**
   ```bash
   export ENVIRONMENT=production
   ```

2. **Run with Production Config:**
   ```bash
   python main.py
   ```

3. **Deploy Dashboard:**
   ```bash
   streamlit run src/dashboard/app.py --server.port 8501
   ```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- Built with scikit-learn, XGBoost, and Streamlit
- Inspired by modern portfolio theory and behavioral finance
- Designed for efficiency and scalability

## 📞 Support

For questions or issues:
1. Check the documentation
2. Review the code comments
3. Open an issue on GitHub
4. Contact the development team

---

**Note**: This system is for educational and research purposes. Always consult with financial professionals before making investment decisions.

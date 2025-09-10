"""
Simple web dashboard using Flask for Market Anomaly Detection System.
Avoids Streamlit dependency issues.

Author: Hasibur Rashid
Email: atm.hasibur.rashid20367@gmail.com
Version: 1.0.0
"""

from flask import Flask, render_template_string, jsonify, request
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
import json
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

app = Flask(__name__)

# Global system instance
system = None

def create_sample_data():
    """Create sample market data for demonstration."""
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

def initialize_system():
    """Initialize the anomaly detection system."""
    global system
    
    if system is None:
        print("Initializing Market Anomaly Detection System...")
        
        # Create components
        data_loader = MarketDataLoader()
        feature_engineer = FeatureEngineer()
        anomaly_detector = HybridAnomalyDetector()
        portfolio_strategy = DynamicPortfolioStrategy()
        
        # Create sample data
        data = create_sample_data()
        
        # Create features
        features = feature_engineer.create_features(data)
        
        # Create crash labels
        crash_labels = data_loader.create_crash_labels(
            data[data['Symbol'] == '^GSPC']['Close']
        )
        
        # Align data
        min_length = min(len(features), len(crash_labels))
        X = features.values[:min_length]
        y = crash_labels.values[:min_length]
        
        # Train models
        anomaly_detector.initialize_models()
        anomaly_detector.train(X, y)
        
        # Initialize explanation bot
        explanation_bot = ExplanationBot(anomaly_detector, features.columns.tolist())
        
        system = {
            'data': data,
            'features': features,
            'anomaly_detector': anomaly_detector,
            'portfolio_strategy': portfolio_strategy,
            'explanation_bot': explanation_bot,
            'initialized': True
        }
        
        print("System initialized successfully!")

# HTML Template
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Market Anomaly Detection System</title>
    <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; background-color: #f5f5f5; }
        .container { max-width: 1200px; margin: 0 auto; background: white; padding: 20px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        .header { text-align: center; color: #2c3e50; margin-bottom: 30px; }
        .metrics { display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 20px; margin-bottom: 30px; }
        .metric-card { background: #ecf0f1; padding: 20px; border-radius: 8px; text-align: center; }
        .metric-value { font-size: 2em; font-weight: bold; color: #e74c3c; }
        .metric-label { color: #7f8c8d; margin-top: 5px; }
        .charts { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-bottom: 30px; }
        .chart { background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 5px rgba(0,0,0,0.1); }
        .explanation { background: #f8f9fa; padding: 20px; border-radius: 8px; border-left: 4px solid #3498db; }
        .refresh-btn { background: #3498db; color: white; padding: 10px 20px; border: none; border-radius: 5px; cursor: pointer; font-size: 16px; }
        .refresh-btn:hover { background: #2980b9; }
        .status { padding: 10px; border-radius: 5px; margin-bottom: 20px; }
        .status.success { background: #d4edda; color: #155724; border: 1px solid #c3e6cb; }
        .status.error { background: #f8d7da; color: #721c24; border: 1px solid #f5c6cb; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🚨 Market Anomaly Detection System</h1>
            <p>Real-time monitoring and analysis dashboard</p>
        </div>
        
        <div class="status success">
            ✅ System Status: Online | Last Update: <span id="lastUpdate"></span>
        </div>
        
        <div class="metrics">
            <div class="metric-card">
                <div class="metric-value" id="crashProb">--</div>
                <div class="metric-label">Crash Probability</div>
            </div>
            <div class="metric-card">
                <div class="metric-value" id="riskLevel">--</div>
                <div class="metric-label">Risk Level</div>
            </div>
            <div class="metric-card">
                <div class="metric-value" id="equityAlloc">--</div>
                <div class="metric-label">Equity Allocation</div>
            </div>
            <div class="metric-card">
                <div class="metric-value" id="bondAlloc">--</div>
                <div class="metric-label">Bond Allocation</div>
            </div>
        </div>
        
        <div class="charts">
            <div class="chart">
                <h3>Crash Probability Trend</h3>
                <div id="probabilityChart"></div>
            </div>
            <div class="chart">
                <h3>Portfolio Allocation</h3>
                <div id="allocationChart"></div>
            </div>
        </div>
        
        <div class="explanation">
            <h3>AI Explanation</h3>
            <div id="explanation"></div>
        </div>
        
        <div style="text-align: center; margin-top: 30px;">
            <button class="refresh-btn" onclick="refreshData()">🔄 Refresh Data</button>
        </div>
    </div>

    <script>
        function updateDisplay(data) {
            document.getElementById('crashProb').textContent = (data.crash_probability * 100).toFixed(1) + '%';
            document.getElementById('riskLevel').textContent = data.risk_level;
            document.getElementById('equityAlloc').textContent = (data.allocation.equities * 100).toFixed(1) + '%';
            document.getElementById('bondAlloc').textContent = (data.allocation.bonds * 100).toFixed(1) + '%';
            document.getElementById('lastUpdate').textContent = new Date().toLocaleTimeString();
            
            // Update explanation
            document.getElementById('explanation').innerHTML = data.explanation;
            
            // Update charts
            updateProbabilityChart(data.probability_history);
            updateAllocationChart(data.allocation);
        }
        
        function updateProbabilityChart(history) {
            const trace = {
                x: history.dates,
                y: history.probabilities,
                type: 'scatter',
                mode: 'lines+markers',
                name: 'Crash Probability',
                line: { color: '#e74c3c' }
            };
            
            const layout = {
                title: '30-Day Probability Trend',
                xaxis: { title: 'Date' },
                yaxis: { title: 'Probability', range: [0, 1] },
                height: 300
            };
            
            Plotly.newPlot('probabilityChart', [trace], layout);
        }
        
        function updateAllocationChart(allocation) {
            const data = [{
                values: [allocation.equities, allocation.bonds, allocation.gold, allocation.cash],
                labels: ['Equities', 'Bonds', 'Gold', 'Cash'],
                type: 'pie',
                hole: 0.3
            }];
            
            const layout = {
                title: 'Current Portfolio Allocation',
                height: 300
            };
            
            Plotly.newPlot('allocationChart', data, layout);
        }
        
        function refreshData() {
            fetch('/api/data')
                .then(response => response.json())
                .then(data => updateDisplay(data))
                .catch(error => console.error('Error:', error));
        }
        
        // Initial load
        refreshData();
        
        // Auto-refresh every 30 seconds
        setInterval(refreshData, 30000);
    </script>
</body>
</html>
"""

@app.route('/')
def dashboard():
    """Main dashboard page."""
    return render_template_string(HTML_TEMPLATE)

@app.route('/api/data')
def api_data():
    """API endpoint for dashboard data."""
    global system
    
    if system is None:
        initialize_system()
    
    try:
        # Generate predictions
        features = system['features'].values[-1:]
        crash_prob = system['anomaly_detector'].predict_proba(features)[0]
        
        # Generate portfolio allocation
        allocation = system['portfolio_strategy'].generate_allocation(
            crash_prob=crash_prob,
            market_regime=1,
            volatility=0.15,
            vix_level=20
        )
        
        # Generate explanation
        explanation = system['explanation_bot'].generate_explanation(
            features=features,
            crash_prob=crash_prob,
            user_type='professional'
        )
        
        # Generate probability history
        dates = pd.date_range(start=datetime.now() - timedelta(days=30), end=datetime.now(), freq='D')
        probabilities = np.random.beta(2, 8, len(dates))
        
        # Determine risk level
        if crash_prob > 0.8:
            risk_level = "CRITICAL"
        elif crash_prob > 0.6:
            risk_level = "HIGH"
        elif crash_prob > 0.4:
            risk_level = "ELEVATED"
        else:
            risk_level = "NORMAL"
        
        return jsonify({
            'crash_probability': float(crash_prob),
            'risk_level': risk_level,
            'allocation': {
                'equities': float(allocation.equities),
                'bonds': float(allocation.bonds),
                'gold': float(allocation.gold),
                'cash': float(allocation.cash)
            },
            'explanation': explanation['explanation'],
            'probability_history': {
                'dates': [d.strftime('%Y-%m-%d') for d in dates],
                'probabilities': probabilities.tolist()
            }
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("🚀 Starting Market Anomaly Detection Dashboard...")
    print("Dashboard will be available at: http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)

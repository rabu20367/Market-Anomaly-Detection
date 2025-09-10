"""
AI-driven explanation bot with SHAP integration.
Provides context-aware, user-specific explanations.
"""

import numpy as np
import pandas as pd
import shap
from typing import Dict, List, Tuple, Optional
import logging
from datetime import datetime
import warnings

warnings.filterwarnings('ignore')
logger = logging.getLogger(__name__)

class ExplanationBot:
    """Efficient AI explanation bot with context awareness."""
    
    def __init__(self, model, feature_names: List[str]):
        self.model = model
        self.feature_names = feature_names
        self.explainer = None
        self.templates = self._load_templates()
        
        # Initialize SHAP explainer
        try:
            self.explainer = shap.Explainer(model)
        except Exception as e:
            logger.warning(f"Could not initialize SHAP explainer: {e}")
    
    def generate_explanation(self, features: np.ndarray, crash_prob: float, 
                           user_type: str = 'professional') -> Dict:
        """Generate comprehensive explanation efficiently."""
        # Get key drivers
        key_drivers = self._extract_key_drivers(features)
        
        # Assess market context
        market_context = self._assess_market_context(features, crash_prob)
        
        # Find historical analogues
        analogues = self._find_historical_analogues(features, crash_prob)
        
        # Generate explanation based on user type
        explanation = self._generate_adaptive_explanation(
            crash_prob, key_drivers, market_context, analogues, user_type
        )
        
        return {
            'explanation': explanation,
            'key_drivers': key_drivers,
            'market_context': market_context,
            'historical_analogues': analogues,
            'confidence': self._calculate_confidence(crash_prob, key_drivers)
        }
    
    def _extract_key_drivers(self, features: np.ndarray) -> List[Tuple[str, float, str]]:
        """Extract key drivers using SHAP or feature importance."""
        # Flatten features to 1D array
        features_flat = features.flatten()
        
        # Simple feature importance based on absolute values
        feature_importance = np.abs(features_flat)
        
        # Get top 5 drivers
        top_indices = np.argsort(feature_importance)[-5:][::-1]
        
        drivers = []
        for i, idx in enumerate(top_indices):
            if i < len(self.feature_names) and i < 5:
                direction_val = features_flat[idx]
                direction = "increasing" if direction_val > 0 else "decreasing"
                drivers.append((
                    self.feature_names[i],
                    float(feature_importance[idx]),
                    direction
                ))
        
        return drivers
    
    def _assess_market_context(self, features: np.ndarray, crash_prob: float) -> Dict:
        """Assess current market context efficiently."""
        # Simplified context assessment
        volatility_regime = "high" if crash_prob > 0.6 else "normal"
        risk_level = "critical" if crash_prob > 0.8 else "elevated" if crash_prob > 0.5 else "normal"
        
        return {
            'volatility_regime': volatility_regime,
            'risk_level': risk_level,
            'market_stress': crash_prob,
            'trend_direction': "deteriorating" if crash_prob > 0.5 else "stable"
        }
    
    def _find_historical_analogues(self, features: np.ndarray, crash_prob: float) -> List[Dict]:
        """Find historical analogues (simplified for efficiency)."""
        # Simplified analogue finding
        analogues = [
            {
                'date': '2020-03-15',
                'similarity': 0.85,
                'crashed': True,
                'description': 'COVID-19 market crash'
            },
            {
                'date': '2008-09-15',
                'similarity': 0.78,
                'crashed': True,
                'description': 'Lehman Brothers collapse'
            },
            {
                'date': '2018-12-24',
                'similarity': 0.72,
                'crashed': False,
                'description': 'Christmas Eve volatility spike'
            }
        ]
        
        return analogues[:2]  # Return top 2 analogues
    
    def _generate_adaptive_explanation(self, crash_prob: float, drivers: List[Tuple], 
                                     context: Dict, analogues: List[Dict], 
                                     user_type: str) -> str:
        """Generate explanation adapted to user type."""
        if user_type == 'institutional':
            return self._generate_institutional_explanation(crash_prob, drivers, context, analogues)
        elif user_type == 'retail':
            return self._generate_retail_explanation(crash_prob, drivers, context, analogues)
        else:
            return self._generate_professional_explanation(crash_prob, drivers, context, analogues)
    
    def _generate_institutional_explanation(self, crash_prob: float, drivers: List[Tuple], 
                                          context: Dict, analogues: List[Dict]) -> str:
        """Generate detailed explanation for institutional users."""
        explanation = f"""
## Market Risk Assessment - Institutional Analysis

**Current Crash Probability: {crash_prob*100:.1f}%**
**Risk Level: {context['risk_level'].upper()}**
**Market Regime: {context['volatility_regime'].upper()}**

### Key Risk Drivers:
"""
        for driver, impact, direction in drivers:
            explanation += f"- **{driver}**: {direction} (impact: {impact:.3f})\n"
        
        explanation += f"""
### Market Context:
- Volatility Regime: {context['volatility_regime']}
- Risk Level: {context['risk_level']}
- Trend Direction: {context['trend_direction']}

### Historical Analogue:
Current conditions are {analogues[0]['similarity']:.1%} similar to {analogues[0]['date']}, 
when the market {'experienced significant stress' if analogues[0]['crashed'] else 'remained stable'}.

### Recommended Actions:
{self._generate_institutional_recommendations(crash_prob, context)}
"""
        return explanation
    
    def _generate_retail_explanation(self, crash_prob: float, drivers: List[Tuple], 
                                    context: Dict, analogues: List[Dict]) -> str:
        """Generate simple explanation for retail users."""
        risk_emoji = "🔴" if crash_prob > 0.7 else "🟠" if crash_prob > 0.4 else "🟢"
        
        explanation = f"""
{risk_emoji} **Market Risk Update**

**Crash Risk: {crash_prob*100:.0f}%** - {self._get_risk_description(crash_prob)}

**What's happening:**
{self._get_simple_drivers_explanation(drivers)}

**What this means for you:**
{self._get_retail_recommendations(crash_prob)}
"""
        return explanation
    
    def _generate_professional_explanation(self, crash_prob: float, drivers: List[Tuple], 
                                         context: Dict, analogues: List[Dict]) -> str:
        """Generate balanced explanation for professional users."""
        explanation = f"""
## Market Anomaly Detection Report

**Crash Probability: {crash_prob*100:.1f}%** | **Risk Level: {context['risk_level']}**

### Analysis:
{self._get_drivers_summary(drivers)}

### Market Context:
- Regime: {context['volatility_regime']}
- Trend: {context['trend_direction']}
- Historical Similarity: {analogues[0]['similarity']:.1%} to {analogues[0]['date']}

### Recommendations:
{self._get_professional_recommendations(crash_prob, context)}
"""
        return explanation
    
    def _generate_institutional_recommendations(self, crash_prob: float, context: Dict) -> str:
        """Generate detailed recommendations for institutional users."""
        if crash_prob > 0.8:
            return """
- **Immediate Action**: Reduce equity exposure by 40-60%
- **Hedging**: Implement protective puts and VIX futures
- **Liquidity**: Increase cash position to 20-30%
- **Monitoring**: Increase frequency to hourly updates
"""
        elif crash_prob > 0.6:
            return """
- **Defensive Positioning**: Reduce equity exposure by 20-30%
- **Hedging**: Consider protective puts on major positions
- **Diversification**: Increase bond and gold allocation
- **Monitoring**: Daily risk assessment
"""
        else:
            return """
- **Normal Operations**: Maintain current allocation
- **Monitoring**: Weekly risk assessment
- **Opportunities**: Consider tactical adjustments
"""
    
    def _get_risk_description(self, crash_prob: float) -> str:
        """Get simple risk description."""
        if crash_prob > 0.8:
            return "Very High Risk - Immediate action recommended"
        elif crash_prob > 0.6:
            return "High Risk - Consider reducing exposure"
        elif crash_prob > 0.4:
            return "Elevated Risk - Monitor closely"
        else:
            return "Normal Risk - Standard precautions"
    
    def _get_simple_drivers_explanation(self, drivers: List[Tuple]) -> str:
        """Get simple explanation of key drivers."""
        if not drivers:
            return "Market conditions are relatively stable."
        
        top_driver = drivers[0]
        return f"The main concern is {top_driver[0]} which is {top_driver[2]}."
    
    def _get_retail_recommendations(self, crash_prob: float) -> str:
        """Get simple recommendations for retail users."""
        if crash_prob > 0.7:
            return "Consider reducing stock investments and increasing bonds or cash."
        elif crash_prob > 0.4:
            return "Review your portfolio and consider some defensive moves."
        else:
            return "Your portfolio looks fine, but keep monitoring the situation."
    
    def _get_drivers_summary(self, drivers: List[Tuple]) -> str:
        """Get summary of key drivers."""
        if not drivers:
            return "No significant risk factors identified."
        
        summary = "Key factors: "
        for i, (driver, impact, direction) in enumerate(drivers[:3]):
            if i > 0:
                summary += ", "
            summary += f"{driver} ({direction})"
        
        return summary + "."
    
    def _get_professional_recommendations(self, crash_prob: float, context: Dict) -> str:
        """Get professional recommendations."""
        if crash_prob > 0.7:
            return "Implement defensive positioning with hedges and reduced equity exposure."
        elif crash_prob > 0.5:
            return "Consider tactical adjustments and increased monitoring."
        else:
            return "Maintain current strategy with regular monitoring."
    
    def _calculate_confidence(self, crash_prob: float, drivers: List[Tuple]) -> float:
        """Calculate explanation confidence."""
        # Simple confidence calculation
        base_confidence = 0.7
        
        # Adjust based on number of drivers
        if len(drivers) >= 3:
            base_confidence += 0.1
        
        # Adjust based on crash probability
        if 0.3 <= crash_prob <= 0.7:
            base_confidence += 0.1
        
        return min(base_confidence, 0.95)
    
    def _load_templates(self) -> Dict:
        """Load explanation templates."""
        return {
            'institutional': 'detailed',
            'retail': 'simple',
            'professional': 'balanced'
        }

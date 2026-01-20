"""
Forecasting Agent for AIDS Platform
Predicts future demand using ARIMA
"""

from .base_agent import BaseAgent, AgentResponse
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from analytics import get_analytics_engine
from ml_models import Forecaster, PatternAnalyzer


class ForecastingAgent(BaseAgent):
    """
    Forecasts future Aadhaar service demand
    """
    
    def __init__(self):
        super().__init__(name="ForecastingAgent")
        self.forecaster = Forecaster()
        self.analyzer = PatternAnalyzer()
    
    def observe(self):
        """Fetch historical time series data"""
        engine = get_analytics_engine()
        
        return {
            'enrolment_series': engine.get_time_series('enrolment'),
            'biometric_series': engine.get_time_series('biometric'),
            'demographic_series': engine.get_time_series('demographic'),
            'monthly_trends': engine.get_monthly_trends('enrolment'),
            'stats': engine.get_overall_stats()
        }
    
    def reason(self, observations):
        """Analyze patterns and generate forecasts"""
        insights = {
            'forecasts': {},
            'patterns': {},
            'capacity_alerts': []
        }
        
        # Generate forecasts for each data type
        for data_type in ['enrolment', 'biometric', 'demographic']:
            series = observations.get(f'{data_type}_series', [])
            if series:
                # Forecast next 30 days
                forecast = self.forecaster.forecast(series, steps=30)
                insights['forecasts'][data_type] = forecast
                
                # Analyze patterns
                pattern = self.analyzer.analyze_seasonality(series)
                insights['patterns'][data_type] = pattern
                
                # Check for capacity concerns
                if forecast:
                    avg_forecast = sum(f['predicted'] for f in forecast) / len(forecast)
                    recent_avg = sum(d['total'] for d in series[-7:]) / 7 if len(series) >= 7 else 0
                    
                    if avg_forecast > recent_avg * 1.3:
                        insights['capacity_alerts'].append({
                            'type': data_type,
                            'severity': 'warning',
                            'message': f'{data_type.title()} demand expected to increase by {round((avg_forecast/recent_avg - 1) * 100)}% in next 30 days',
                            'predicted_daily_avg': int(avg_forecast),
                            'current_daily_avg': int(recent_avg)
                        })
        
        return insights
    
    def plan(self, insights):
        """Generate capacity planning recommendations"""
        actions = []
        
        for alert in insights.get('capacity_alerts', []):
            actions.append({
                'action': 'capacity_planning',
                'priority': 'medium',
                'data_type': alert['type'],
                'recommendation': f"Prepare for increased {alert['type']} demand. Current avg: {alert['current_daily_avg']}/day, Predicted: {alert['predicted_daily_avg']}/day. Consider deploying additional mobile camps or extending service hours."
            })
        
        # Check patterns for seasonal recommendations
        for data_type, pattern in insights.get('patterns', {}).items():
            if pattern.get('trend_direction') == 'increasing':
                actions.append({
                    'action': 'trend_alert',
                    'priority': 'low',
                    'recommendation': f'{data_type.title()} shows increasing trend. Plan for sustained higher volumes.'
                })
        
        if not actions:
            actions.append({
                'action': 'stable_forecast',
                'priority': 'low',
                'recommendation': 'Demand forecast is stable. No immediate capacity changes needed.'
            })
        
        return actions
    
    def get_forecast(self, data_type='enrolment', days=30):
        """Get forecast for specific data type"""
        engine = get_analytics_engine()
        series = engine.get_time_series(data_type)
        
        if not series:
            return {'error': 'No data available'}
        
        forecast = self.forecaster.forecast(series, steps=days)
        pattern = self.analyzer.analyze_seasonality(series)
        
        return {
            'historical': series[-30:],
            'forecast': forecast,
            'pattern': pattern,
            'summary': f"Forecasted {days} days for {data_type}. Trend: {pattern.get('trend_direction', 'unknown')}"
        }
    
    def get_summary(self):
        """Get a human-readable summary"""
        result = self.run()
        
        summary = "📈 **Forecasting Agent Report**\n\n"
        
        # Pattern summaries
        patterns = result['insights'].get('patterns', {})
        for data_type, pattern in patterns.items():
            trend = pattern.get('trend_direction', 'stable')
            icon = "🔼" if trend == 'increasing' else "🔽" if trend == 'decreasing' else "➡️"
            summary += f"**{data_type.title()}:** {icon} {trend.title()} trend\n"
        
        # Capacity alerts
        alerts = result['insights'].get('capacity_alerts', [])
        if alerts:
            summary += "\n**⚠️ Capacity Alerts:**\n"
            for alert in alerts:
                summary += f"- {alert['message']}\n"
        
        # Recommendations
        if result['plan']:
            summary += "\n**Recommendations:**\n"
            for action in result['plan'][:3]:
                summary += f"- {action['recommendation']}\n"
        
        return summary

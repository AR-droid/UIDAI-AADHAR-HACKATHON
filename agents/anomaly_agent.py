"""
Anomaly Detection Agent for AIDS Platform
Identifies unusual patterns and potential fraud
"""

from .base_agent import BaseAgent, AgentResponse
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from analytics import get_analytics_engine
from ml_models import AnomalyDetector, PatternAnalyzer


class AnomalyAgent(BaseAgent):
    """
    Detects anomalies in Aadhaar data using Isolation Forest
    """
    
    def __init__(self):
        super().__init__(name="AnomalyAgent")
        self.detector = AnomalyDetector(contamination=0.1)
        self.analyzer = PatternAnalyzer()
    
    def observe(self):
        """Fetch data for anomaly analysis"""
        engine = get_analytics_engine()
        
        return {
            'state_aggregates': engine.get_state_aggregates('enrolment'),
            'biometric_aggregates': engine.get_state_aggregates('biometric'),
            'demographic_aggregates': engine.get_state_aggregates('demographic'),
            'time_series': engine.get_time_series('enrolment'),
            'top_districts': engine.get_top_districts(n=50, data_type='enrolment')
        }
    
    def reason(self, observations):
        """Detect anomalies and analyze root causes"""
        insights = {
            'state_anomalies': [],
            'temporal_anomalies': [],
            'district_anomalies': [],
            'risk_assessment': {}
        }
        
        # Detect state-level anomalies
        state_data = observations.get('state_aggregates', [])
        if state_data:
            import pandas as pd
            df = pd.DataFrame(state_data)
            state_anomalies = self.detector.detect(df, value_column='total')
            insights['state_anomalies'] = state_anomalies
        
        # Detect temporal anomalies (spikes)
        time_series = observations.get('time_series', [])
        if time_series:
            spikes = self.analyzer.detect_spikes(time_series, threshold=2.0)
            insights['temporal_anomalies'] = spikes
        
        # District-level analysis
        districts = observations.get('top_districts', [])
        if districts:
            import pandas as pd
            df = pd.DataFrame(districts)
            district_anomalies = self.detector.detect(df, value_column='total')
            insights['district_anomalies'] = district_anomalies[:10]  # Top 10
        
        # Overall risk assessment
        total_anomalies = (
            len(insights['state_anomalies']) + 
            len(insights['temporal_anomalies']) +
            len(insights['district_anomalies'])
        )
        
        if total_anomalies == 0:
            risk_level = 'low'
        elif total_anomalies <= 3:
            risk_level = 'medium'
        else:
            risk_level = 'high'
        
        insights['risk_assessment'] = {
            'level': risk_level,
            'total_anomalies': total_anomalies,
            'breakdown': {
                'state': len(insights['state_anomalies']),
                'temporal': len(insights['temporal_anomalies']),
                'district': len(insights['district_anomalies'])
            }
        }
        
        return insights
    
    def plan(self, insights):
        """Generate investigation and mitigation plans"""
        actions = []
        
        risk = insights.get('risk_assessment', {})
        
        if risk.get('level') == 'high':
            actions.append({
                'action': 'immediate_investigation',
                'priority': 'critical',
                'recommendation': f"High risk detected with {risk.get('total_anomalies', 0)} anomalies. Immediate investigation required."
            })
        
        # State anomaly actions
        for anomaly in insights.get('state_anomalies', [])[:3]:
            state = anomaly.get('state', 'Unknown')
            severity = anomaly.get('severity', 'medium')
            actions.append({
                'action': 'investigate_state',
                'priority': severity,
                'state': state,
                'recommendation': f"Investigate unusual activity in {state}. Severity: {severity}. Check for data quality issues, system errors, or genuine demand surge."
            })
        
        # Temporal anomaly actions
        for spike in insights.get('temporal_anomalies', [])[:3]:
            actions.append({
                'action': 'investigate_spike',
                'priority': 'medium',
                'date': spike.get('date'),
                'recommendation': f"Spike detected on {spike.get('date')}: {spike.get('value')} vs expected {spike.get('expected')}. Investigate cause."
            })
        
        # District anomaly actions
        for anomaly in insights.get('district_anomalies', [])[:3]:
            district = anomaly.get('district', 'Unknown')
            state = anomaly.get('state', 'Unknown')
            actions.append({
                'action': 'investigate_district',
                'priority': 'medium',
                'recommendation': f"Unusual activity in {district}, {state}. May indicate localized issue or fraud attempt."
            })
        
        if not actions:
            actions.append({
                'action': 'all_clear',
                'priority': 'low',
                'recommendation': 'No significant anomalies detected. System operating within normal parameters.'
            })
        
        return actions
    
    def get_summary(self):
        """Get a human-readable summary"""
        result = self.run()
        
        risk = result['insights'].get('risk_assessment', {})
        
        summary = "🔎 **Anomaly Detection Report**\n\n"
        
        # Risk level with icon
        level = risk.get('level', 'unknown')
        icon = "🟢" if level == 'low' else "🟡" if level == 'medium' else "🔴"
        summary += f"**Risk Level:** {icon} {level.upper()}\n\n"
        
        # Breakdown
        breakdown = risk.get('breakdown', {})
        summary += f"**Anomalies Detected:**\n"
        summary += f"- State-level: {breakdown.get('state', 0)}\n"
        summary += f"- Temporal: {breakdown.get('temporal', 0)}\n"
        summary += f"- District-level: {breakdown.get('district', 0)}\n"
        
        # Key findings
        if result['insights'].get('state_anomalies'):
            summary += "\n**State Anomalies:**\n"
            for a in result['insights']['state_anomalies'][:3]:
                summary += f"- {a.get('state', 'Unknown')}: {a.get('severity', 'unknown')} severity\n"
        
        # Top recommendations
        if result['plan']:
            summary += "\n**Recommendations:**\n"
            for action in result['plan'][:3]:
                summary += f"- {action['recommendation']}\n"
        
        return summary
    
    def get_anomalies(self):
        """Get list of all detected anomalies"""
        result = self.run()
        
        all_anomalies = []
        
        for a in result['insights'].get('state_anomalies', []):
            all_anomalies.append({
                'type': 'state',
                'location': a.get('state'),
                'severity': a.get('severity', 'medium'),
                'details': a
            })
        
        for s in result['insights'].get('temporal_anomalies', []):
            all_anomalies.append({
                'type': 'temporal',
                'date': s.get('date'),
                'severity': 'high' if s.get('deviation', 0) > 3 else 'medium',
                'details': s
            })
        
        for a in result['insights'].get('district_anomalies', []):
            all_anomalies.append({
                'type': 'district',
                'location': f"{a.get('district')}, {a.get('state')}",
                'severity': a.get('severity', 'medium'),
                'details': a
            })
        
        return {
            'risk_level': result['insights'].get('risk_assessment', {}).get('level', 'unknown'),
            'total_count': len(all_anomalies),
            'anomalies': all_anomalies
        }

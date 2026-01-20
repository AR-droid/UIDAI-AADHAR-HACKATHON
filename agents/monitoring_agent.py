"""
Monitoring Agent for AIDS Platform
Watches live data and detects sudden changes
"""

from .base_agent import BaseAgent, AgentResponse
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from analytics import get_analytics_engine


class MonitoringAgent(BaseAgent):
    """
    Monitors Aadhaar data for sudden changes and threshold violations
    """
    
    def __init__(self):
        super().__init__(name="MonitoringAgent")
        self.thresholds = {
            'daily_spike': 1.5,  # 50% increase
            'daily_drop': 0.5,   # 50% decrease
            'state_threshold': 10000
        }
    
    def observe(self):
        """Fetch current data state"""
        engine = get_analytics_engine()
        
        return {
            'stats': engine.get_overall_stats(),
            'state_data': engine.get_state_aggregates('enrolment'),
            'recent_trends': engine.get_time_series('enrolment')[-30:],
            'biometric_trends': engine.get_time_series('biometric')[-30:],
            'demographic_trends': engine.get_time_series('demographic')[-30:]
        }
    
    def reason(self, observations):
        """Analyze for anomalies and patterns"""
        insights = {
            'alerts': [],
            'summary': {},
            'changes': []
        }
        
        stats = observations.get('stats', {})
        state_data = observations.get('state_data', [])
        trends = observations.get('recent_trends', [])
        
        # Check for sudden changes in recent trends
        if len(trends) >= 7:
            recent_sum = sum(d['total'] for d in trends[-7:])
            previous_sum = sum(d['total'] for d in trends[-14:-7]) if len(trends) >= 14 else recent_sum
            
            if previous_sum > 0:
                change_ratio = recent_sum / previous_sum
                
                if change_ratio > self.thresholds['daily_spike']:
                    insights['alerts'].append({
                        'type': 'spike',
                        'severity': 'warning',
                        'message': f'Enrolment spike detected: {round((change_ratio - 1) * 100)}% increase in last 7 days',
                        'data': {'change_ratio': round(change_ratio, 2)}
                    })
                elif change_ratio < self.thresholds['daily_drop']:
                    insights['alerts'].append({
                        'type': 'drop',
                        'severity': 'warning', 
                        'message': f'Enrolment drop detected: {round((1 - change_ratio) * 100)}% decrease in last 7 days',
                        'data': {'change_ratio': round(change_ratio, 2)}
                    })
        
        # Check high-activity states
        high_activity_states = [s for s in state_data if s['total'] > self.thresholds['state_threshold']]
        insights['summary']['high_activity_states'] = len(high_activity_states)
        insights['summary']['top_state'] = state_data[0] if state_data else None
        
        # Calculate overall health
        alert_count = len(insights['alerts'])
        if alert_count == 0:
            insights['health'] = 'healthy'
        elif alert_count <= 2:
            insights['health'] = 'warning'
        else:
            insights['health'] = 'critical'
        
        return insights
    
    def plan(self, insights):
        """Generate action recommendations"""
        actions = []
        
        for alert in insights.get('alerts', []):
            if alert['type'] == 'spike':
                actions.append({
                    'action': 'investigate_spike',
                    'priority': 'high',
                    'recommendation': 'Investigate the spike cause. Possible reasons: school admissions, government drive, system backlog clearance.'
                })
            elif alert['type'] == 'drop':
                actions.append({
                    'action': 'check_infrastructure',
                    'priority': 'high',
                    'recommendation': 'Check for infrastructure issues, system downtime, or holiday period.'
                })
        
        if insights.get('health') == 'healthy':
            actions.append({
                'action': 'routine_monitoring',
                'priority': 'low',
                'recommendation': 'System operating normally. Continue routine monitoring.'
            })
        
        return actions
    
    def get_summary(self):
        """Get a human-readable summary"""
        result = self.run()
        
        summary = f"🔍 **Monitoring Agent Report**\n\n"
        summary += f"**Overall Health:** {result['insights'].get('health', 'unknown').upper()}\n\n"
        
        alerts = result['insights'].get('alerts', [])
        if alerts:
            summary += "**Alerts:**\n"
            for alert in alerts:
                icon = "⚠️" if alert['severity'] == 'warning' else "🚨"
                summary += f"- {icon} {alert['message']}\n"
        else:
            summary += "✅ No alerts detected\n"
        
        if result['plan']:
            summary += "\n**Recommendations:**\n"
            for action in result['plan']:
                summary += f"- {action['recommendation']}\n"
        
        return summary

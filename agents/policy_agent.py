"""
Policy Recommendation Agent for AIDS Platform
Converts insights into actionable policy recommendations
"""

from .base_agent import BaseAgent, AgentResponse
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from analytics import get_analytics_engine


class PolicyAgent(BaseAgent):
    """
    Generates policy recommendations based on data insights
    """
    
    def __init__(self):
        super().__init__(name="PolicyAgent")
        self.policy_templates = {
            'high_demand': {
                'title': 'High Demand Response',
                'actions': [
                    'Deploy additional mobile enrollment camps',
                    'Extend service center operating hours',
                    'Activate backup biometric devices',
                    'Increase staff allocation'
                ]
            },
            'low_coverage': {
                'title': 'Coverage Improvement',
                'actions': [
                    'Launch awareness campaigns',
                    'Partner with local panchayats',
                    'Set up temporary enrollment centers',
                    'Coordinate with schools for child enrollments'
                ]
            },
            'fraud_risk': {
                'title': 'Fraud Prevention',
                'actions': [
                    'Enable enhanced biometric verification',
                    'Increase audit frequency',
                    'Cross-verify with other databases',
                    'Alert field supervisors'
                ]
            },
            'infrastructure': {
                'title': 'Infrastructure Enhancement',
                'actions': [
                    'Upgrade network connectivity',
                    'Deploy UPS backup systems',
                    'Schedule preventive maintenance',
                    'Train additional operators'
                ]
            }
        }
    
    def observe(self):
        """Gather comprehensive data for policy analysis"""
        engine = get_analytics_engine()
        
        return {
            'overall_stats': engine.get_overall_stats(),
            'state_data': engine.get_state_aggregates('enrolment'),
            'age_distribution': engine.get_age_distribution('enrolment'),
            'trends': engine.get_time_series('enrolment')[-90:],
            'top_districts': engine.get_top_districts(n=20),
            'biometric_stats': engine.get_state_aggregates('biometric'),
            'demographic_stats': engine.get_state_aggregates('demographic')
        }
    
    def reason(self, observations):
        """Analyze data to identify policy needs"""
        insights = {
            'policy_triggers': [],
            'state_priorities': [],
            'resource_allocation': {},
            'strategic_focus': []
        }
        
        stats = observations.get('overall_stats', {})
        state_data = observations.get('state_data', [])
        age_dist = observations.get('age_distribution', {})
        
        # Identify high-growth states needing attention
        if state_data:
            total_activity = sum(s['total'] for s in state_data)
            for state in state_data[:10]:
                share = (state['total'] / total_activity * 100) if total_activity > 0 else 0
                insights['state_priorities'].append({
                    'state': state['state'],
                    'activity': state['total'],
                    'share_percentage': round(share, 2),
                    'priority': 'high' if share > 10 else 'medium' if share > 5 else 'low'
                })
        
        # Age-based policy triggers
        if age_dist:
            child_ratio = age_dist.get('age_0_5', 0) + age_dist.get('age_5_17', 0)
            adult_ratio = age_dist.get('age_18_greater', 0)
            total = child_ratio + adult_ratio
            
            if total > 0:
                child_percentage = (child_ratio / total) * 100
                if child_percentage > 40:
                    insights['policy_triggers'].append({
                        'type': 'child_enrollment_focus',
                        'description': f'High child enrollment rate ({round(child_percentage)}%). Coordinate with schools and anganwadis.',
                        'template': 'low_coverage'
                    })
        
        # Growth-based triggers
        growth = stats.get('enrolment_growth', 0)
        if growth > 20:
            insights['policy_triggers'].append({
                'type': 'high_demand',
                'description': f'Rapid growth detected ({growth}%). Capacity expansion needed.',
                'template': 'high_demand'
            })
        elif growth < -10:
            insights['policy_triggers'].append({
                'type': 'declining_trend',
                'description': f'Declining enrollments ({growth}%). Investigate causes and boost outreach.',
                'template': 'low_coverage'
            })
        
        # Resource allocation recommendations
        if state_data:
            insights['resource_allocation'] = {
                'high_priority_states': [s['state'] for s in state_data[:5]],
                'expansion_candidates': [s['state'] for s in state_data[5:10]],
                'maintenance_mode': [s['state'] for s in state_data[10:]]
            }
        
        return insights
    
    def plan(self, insights):
        """Generate specific policy recommendations"""
        actions = []
        
        # Process policy triggers
        for trigger in insights.get('policy_triggers', []):
            template_key = trigger.get('template', 'high_demand')
            template = self.policy_templates.get(template_key, {})
            
            actions.append({
                'action': 'policy_implementation',
                'priority': 'high',
                'title': template.get('title', 'Policy Action'),
                'trigger': trigger.get('description'),
                'recommendations': template.get('actions', [])
            })
        
        # State-specific recommendations
        for state_info in insights.get('state_priorities', [])[:5]:
            if state_info['priority'] == 'high':
                actions.append({
                    'action': 'state_focus',
                    'priority': 'medium',
                    'state': state_info['state'],
                    'recommendation': f"Focus resources on {state_info['state']} ({state_info['share_percentage']}% of activity). Ensure adequate infrastructure and staffing."
                })
        
        # Resource allocation
        allocation = insights.get('resource_allocation', {})
        if allocation:
            actions.append({
                'action': 'resource_planning',
                'priority': 'medium',
                'recommendation': f"Prioritize resources for: {', '.join(allocation.get('high_priority_states', [])[:3])}",
                'details': allocation
            })
        
        if not actions:
            actions.append({
                'action': 'maintain_course',
                'priority': 'low',
                'recommendation': 'Current policies are effective. Continue monitoring and maintain current resource allocation.'
            })
        
        return actions
    
    def get_policy_report(self):
        """Generate a comprehensive policy report"""
        result = self.run()
        
        report = {
            'timestamp': result['timestamp'],
            'summary': '',
            'priorities': result['insights'].get('state_priorities', []),
            'triggers': result['insights'].get('policy_triggers', []),
            'recommendations': result['plan'],
            'resource_allocation': result['insights'].get('resource_allocation', {})
        }
        
        # Generate summary
        trigger_count = len(result['insights'].get('policy_triggers', []))
        priority_states = len([s for s in result['insights'].get('state_priorities', []) if s['priority'] == 'high'])
        
        report['summary'] = f"Identified {trigger_count} policy triggers and {priority_states} high-priority states requiring attention."
        
        return report
    
    def get_summary(self):
        """Get a human-readable summary"""
        result = self.run()
        
        summary = "📋 **Policy Agent Report**\n\n"
        
        # Policy triggers
        triggers = result['insights'].get('policy_triggers', [])
        if triggers:
            summary += "**Policy Triggers:**\n"
            for t in triggers:
                summary += f"- 🎯 {t['description']}\n"
        
        # State priorities
        priorities = result['insights'].get('state_priorities', [])[:5]
        if priorities:
            summary += "\n**State Priorities:**\n"
            for p in priorities:
                icon = "🔴" if p['priority'] == 'high' else "🟡" if p['priority'] == 'medium' else "🟢"
                summary += f"- {icon} {p['state']}: {p['share_percentage']}% of activity\n"
        
        # Top recommendations
        if result['plan']:
            summary += "\n**Key Recommendations:**\n"
            for action in result['plan'][:3]:
                rec = action.get('recommendation', action.get('trigger', 'Policy action needed'))
                summary += f"- ✅ {rec}\n"
        
        return summary

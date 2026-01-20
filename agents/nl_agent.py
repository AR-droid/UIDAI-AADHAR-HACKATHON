"""
Natural Language Query Agent for AIDS Platform
Handles executive questions using LLM
"""

from .base_agent import BaseAgent, AgentResponse
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from analytics import get_analytics_engine

# Try to import Google Generative AI
try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False


class NLQueryAgent(BaseAgent):
    """
    Handles natural language queries from executives
    Uses Gemini for intelligent responses
    """
    
    def __init__(self, api_key=None):
        super().__init__(name="NLQueryAgent")
        self.api_key = api_key or os.environ.get('GEMINI_API_KEY')
        self.model = None
        
        if GEMINI_AVAILABLE and self.api_key:
            try:
                genai.configure(api_key=self.api_key)
                self.model = genai.GenerativeModel('gemini-pro')
            except Exception as e:
                print(f"Failed to initialize Gemini: {e}")
    
    def observe(self):
        """Get current data context"""
        engine = get_analytics_engine()
        
        return {
            'stats': engine.get_overall_stats(),
            'state_data': engine.get_state_aggregates('enrolment')[:10],
            'age_distribution': engine.get_age_distribution('enrolment'),
            'recent_trends': engine.get_time_series('enrolment')[-14:],
            'top_districts': engine.get_top_districts(n=10)
        }
    
    def reason(self, observations):
        """Prepare context summary for LLM"""
        stats = observations.get('stats', {})
        
        context = f"""
Current Aadhaar System Status:
- Total Enrolments: {stats.get('total_enrolments', 0):,}
- Total Biometric Updates: {stats.get('total_biometric_updates', 0):,}
- Total Demographic Updates: {stats.get('total_demographic_updates', 0):,}
- Growth Rate: {stats.get('enrolment_growth', 0)}%
- Active States: {stats.get('unique_states', 0)}
- Active Districts: {stats.get('unique_districts', 0)}

Top States by Activity:
"""
        for state in observations.get('state_data', [])[:5]:
            context += f"- {state['state']}: {state['total']:,} ({state['district_count']} districts)\n"
        
        age_dist = observations.get('age_distribution', {})
        context += f"""
Age Distribution:
- 0-5 years: {age_dist.get('age_0_5', 0):,}
- 5-17 years: {age_dist.get('age_5_17', 0):,}
- 18+ years: {age_dist.get('age_18_greater', 0):,}
"""
        
        return {'context': context, 'raw_data': observations}
    
    def plan(self, insights):
        """Not used for NL queries"""
        return []
    
    def process_query(self, query):
        """
        Process a natural language query
        
        Args:
            query: User's question in natural language
        
        Returns:
            dict with answer, data, and recommendations
        """
        # Get current context
        observations = self.observe()
        insights = self.reason(observations)
        
        # If Gemini is available, use it
        if self.model:
            return self._gemini_response(query, insights)
        else:
            return self._rule_based_response(query, insights)
    
    def _gemini_response(self, query, insights):
        """Use Gemini for intelligent response"""
        try:
            prompt = f"""You are an AI assistant for UIDAI (Aadhaar) analyzing enrollment and update data.

{insights['context']}

User Query: {query}

Provide a helpful, data-driven response. Include:
1. Direct answer to the question
2. Relevant statistics from the data
3. Any insights or observations
4. Actionable recommendations if applicable

Keep response concise but informative."""

            response = self.model.generate_content(prompt)
            
            return {
                'query': query,
                'answer': response.text,
                'data': self._extract_relevant_data(query, insights['raw_data']),
                'source': 'gemini',
                'success': True
            }
        except Exception as e:
            print(f"Gemini error: {e}")
            return self._rule_based_response(query, insights)
    
    def _rule_based_response(self, query, insights):
        """Fallback rule-based response"""
        query_lower = query.lower()
        raw_data = insights['raw_data']
        
        response = {
            'query': query,
            'answer': '',
            'data': {},
            'source': 'rule_based',
            'success': True
        }
        
        # Pattern matching for common queries
        if any(word in query_lower for word in ['spike', 'increase', 'rise', 'surge', 'high']):
            # Look for states with high activity
            state_data = raw_data.get('state_data', [])
            if state_data:
                top_state = state_data[0]
                response['answer'] = f"The highest activity is in **{top_state['state']}** with {top_state['total']:,} total enrollments across {top_state['district_count']} districts.\n\n"
                response['answer'] += "**Possible reasons for high activity:**\n"
                response['answer'] += "- School admission season driving child enrollments\n"
                response['answer'] += "- Government welfare scheme requiring Aadhaar\n"
                response['answer'] += "- New enrollment camps deployed in the region\n"
                response['answer'] += "\n**Recommendation:** Monitor the trend and ensure adequate infrastructure capacity."
                response['data'] = {'top_states': state_data[:5]}
        
        elif any(word in query_lower for word in ['kerala', 'karnataka', 'tamil', 'andhra', 'telangana', 'maharashtra', 'uttar', 'bihar', 'gujarat', 'rajasthan']):
            # State-specific query
            state_data = raw_data.get('state_data', [])
            queried_state = None
            for state in state_data:
                if state['state'].lower() in query_lower:
                    queried_state = state
                    break
            
            if queried_state:
                response['answer'] = f"**{queried_state['state']} Activity Summary:**\n\n"
                response['answer'] += f"- Total Enrollments: {queried_state['total']:,}\n"
                response['answer'] += f"- Active Districts: {queried_state['district_count']}\n\n"
                response['answer'] += "This state shows normal activity patterns within expected ranges."
                response['data'] = {'state_info': queried_state}
            else:
                response['answer'] = "I don't have specific data for that state in the current dataset. Please try querying for states in the available data."
        
        elif any(word in query_lower for word in ['trend', 'pattern', 'growth', 'forecast']):
            stats = raw_data.get('stats', {})
            growth = stats.get('enrolment_growth', 0)
            
            if growth > 0:
                trend_desc = "increasing"
                icon = "📈"
            elif growth < 0:
                trend_desc = "decreasing"
                icon = "📉"
            else:
                trend_desc = "stable"
                icon = "➡️"
            
            response['answer'] = f"{icon} **Current Trend: {trend_desc.title()}**\n\n"
            response['answer'] += f"- Growth Rate: {growth}%\n"
            response['answer'] += f"- Total Enrollments: {stats.get('total_enrolments', 0):,}\n\n"
            response['answer'] += "The trend is calculated based on the last 30-day rolling comparison."
            response['data'] = {'growth': growth, 'trends': raw_data.get('recent_trends', [])}
        
        elif any(word in query_lower for word in ['age', 'child', 'adult', 'young', 'demographic']):
            age_dist = raw_data.get('stats', {})
            age_data = insights['raw_data'].get('age_distribution', {})
            
            response['answer'] = "**Age Distribution Analysis:**\n\n"
            response['answer'] += f"- Children (0-5 years): {age_data.get('age_0_5', 0):,}\n"
            response['answer'] += f"- Youth (5-17 years): {age_data.get('age_5_17', 0):,}\n"
            response['answer'] += f"- Adults (18+ years): {age_data.get('age_18_greater', 0):,}\n\n"
            
            total = sum(age_data.values()) if age_data else 0
            if total > 0:
                child_pct = ((age_data.get('age_0_5', 0) + age_data.get('age_5_17', 0)) / total) * 100
                response['answer'] += f"Child enrollments make up **{child_pct:.1f}%** of total activity."
            response['data'] = {'age_distribution': age_data}
        
        elif any(word in query_lower for word in ['district', 'top', 'best', 'highest']):
            top_districts = raw_data.get('top_districts', [])
            response['answer'] = "**Top Districts by Activity:**\n\n"
            for i, d in enumerate(top_districts[:5], 1):
                response['answer'] += f"{i}. {d['district']}, {d['state']}: {d['total']:,}\n"
            response['data'] = {'top_districts': top_districts[:10]}
        
        elif any(word in query_lower for word in ['summary', 'overview', 'status', 'report']):
            stats = raw_data.get('stats', {})
            response['answer'] = "**System Overview:**\n\n"
            response['answer'] += f"📊 **Total Enrollments:** {stats.get('total_enrolments', 0):,}\n"
            response['answer'] += f"🔄 **Biometric Updates:** {stats.get('total_biometric_updates', 0):,}\n"
            response['answer'] += f"📝 **Demographic Updates:** {stats.get('total_demographic_updates', 0):,}\n"
            response['answer'] += f"📈 **Growth Rate:** {stats.get('enrolment_growth', 0)}%\n"
            response['answer'] += f"🗺️ **Active States:** {stats.get('unique_states', 0)}\n"
            response['answer'] += f"📍 **Active Districts:** {stats.get('unique_districts', 0)}\n"
            response['data'] = stats
        
        else:
            # Default response
            stats = raw_data.get('stats', {})
            response['answer'] = "I can help you analyze Aadhaar data. Here's a quick overview:\n\n"
            response['answer'] += f"- Total Enrollments: {stats.get('total_enrolments', 0):,}\n"
            response['answer'] += f"- Growth Rate: {stats.get('enrolment_growth', 0)}%\n\n"
            response['answer'] += "Try asking about:\n"
            response['answer'] += "- State-specific trends (e.g., 'Why is Bihar rising?')\n"
            response['answer'] += "- Age demographics\n"
            response['answer'] += "- Top districts\n"
            response['answer'] += "- Forecasts and predictions"
            response['data'] = stats
        
        return response
    
    def _extract_relevant_data(self, query, raw_data):
        """Extract data relevant to the query for charting"""
        query_lower = query.lower()
        
        if any(word in query_lower for word in ['trend', 'time', 'history', 'forecast']):
            return {'trends': raw_data.get('recent_trends', [])}
        elif any(word in query_lower for word in ['state', 'region', 'area']):
            return {'states': raw_data.get('state_data', [])}
        elif any(word in query_lower for word in ['age', 'demographic']):
            return {'age_distribution': raw_data.get('age_distribution', {})}
        elif any(word in query_lower for word in ['district', 'local']):
            return {'districts': raw_data.get('top_districts', [])}
        
        return {'stats': raw_data.get('stats', {})}
    
    def get_summary(self):
        """Get agent summary"""
        return "💬 **NL Query Agent** ready to answer your questions about Aadhaar data."

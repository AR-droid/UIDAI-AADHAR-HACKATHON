"""
Base Agent Class for AIDS Platform
Implements the observe-reason-plan-act cycle
"""

from abc import ABC, abstractmethod
from datetime import datetime
import json


class BaseAgent(ABC):
    """
    Base class for all AIDS agents
    Implements the Observe → Reason → Plan → Act cycle
    """
    
    def __init__(self, name="BaseAgent"):
        self.name = name
        self.last_run = None
        self.history = []
    
    @abstractmethod
    def observe(self):
        """
        Fetch and preprocess relevant data
        Returns: dict with observation data
        """
        pass
    
    @abstractmethod
    def reason(self, observations):
        """
        Analyze patterns and derive insights
        Args:
            observations: dict from observe()
        Returns: dict with insights
        """
        pass
    
    @abstractmethod
    def plan(self, insights):
        """
        Generate actionable recommendations
        Args:
            insights: dict from reason()
        Returns: list of action items
        """
        pass
    
    def act(self, plan):
        """
        Execute the plan and generate report
        Args:
            plan: list from plan()
        Returns: dict with execution results
        """
        result = {
            'agent': self.name,
            'timestamp': datetime.now().isoformat(),
            'actions': plan,
            'status': 'completed'
        }
        self.history.append(result)
        return result
    
    def run(self):
        """
        Execute the full observe-reason-plan-act cycle
        Returns: dict with complete run results
        """
        self.last_run = datetime.now()
        
        # Execute cycle
        observations = self.observe()
        insights = self.reason(observations)
        plan = self.plan(insights)
        result = self.act(plan)
        
        return {
            'agent': self.name,
            'timestamp': self.last_run.isoformat(),
            'observations': observations,
            'insights': insights,
            'plan': plan,
            'result': result
        }
    
    def get_status(self):
        """Get agent status"""
        return {
            'name': self.name,
            'last_run': self.last_run.isoformat() if self.last_run else None,
            'run_count': len(self.history)
        }


class AgentResponse:
    """Structured response from an agent"""
    
    def __init__(self, agent_name, message, data=None, actions=None, severity='info'):
        self.agent_name = agent_name
        self.message = message
        self.data = data or {}
        self.actions = actions or []
        self.severity = severity  # info, warning, alert, critical
        self.timestamp = datetime.now().isoformat()
    
    def to_dict(self):
        return {
            'agent': self.agent_name,
            'message': self.message,
            'data': self.data,
            'actions': self.actions,
            'severity': self.severity,
            'timestamp': self.timestamp
        }
    
    def to_json(self):
        return json.dumps(self.to_dict())

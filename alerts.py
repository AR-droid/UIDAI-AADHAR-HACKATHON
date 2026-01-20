"""
Alert System for AIDS Platform
Manages alerts, notifications, and alert history
"""

from datetime import datetime
import json
import os

ALERTS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'alerts_history.json')


class Alert:
    """Represents a single alert"""
    
    def __init__(self, alert_type, message, severity='info', source='system', data=None):
        self.id = f"alert_{datetime.now().strftime('%Y%m%d%H%M%S%f')}"
        self.type = alert_type
        self.message = message
        self.severity = severity  # info, warning, alert, critical
        self.source = source
        self.data = data or {}
        self.timestamp = datetime.now().isoformat()
        self.acknowledged = False
        self.acknowledged_at = None
        self.acknowledged_by = None
    
    def to_dict(self):
        return {
            'id': self.id,
            'type': self.type,
            'message': self.message,
            'severity': self.severity,
            'source': self.source,
            'data': self.data,
            'timestamp': self.timestamp,
            'acknowledged': self.acknowledged,
            'acknowledged_at': self.acknowledged_at,
            'acknowledged_by': self.acknowledged_by
        }
    
    @classmethod
    def from_dict(cls, data):
        alert = cls(
            alert_type=data['type'],
            message=data['message'],
            severity=data.get('severity', 'info'),
            source=data.get('source', 'system'),
            data=data.get('data', {})
        )
        alert.id = data['id']
        alert.timestamp = data['timestamp']
        alert.acknowledged = data.get('acknowledged', False)
        alert.acknowledged_at = data.get('acknowledged_at')
        alert.acknowledged_by = data.get('acknowledged_by')
        return alert


class AlertManager:
    """Manages all alerts in the system"""
    
    def __init__(self):
        self.alerts = []
        self._load_alerts()
    
    def _load_alerts(self):
        """Load alerts from file"""
        try:
            if os.path.exists(ALERTS_FILE):
                with open(ALERTS_FILE, 'r') as f:
                    data = json.load(f)
                    self.alerts = [Alert.from_dict(a) for a in data]
        except Exception as e:
            print(f"Error loading alerts: {e}")
            self.alerts = []
    
    def _save_alerts(self):
        """Save alerts to file"""
        try:
            with open(ALERTS_FILE, 'w') as f:
                json.dump([a.to_dict() for a in self.alerts], f, indent=2)
        except Exception as e:
            print(f"Error saving alerts: {e}")
    
    def create_alert(self, alert_type, message, severity='info', source='system', data=None):
        """Create a new alert"""
        alert = Alert(alert_type, message, severity, source, data)
        self.alerts.append(alert)
        self._save_alerts()
        return alert
    
    def get_alerts(self, severity=None, acknowledged=None, limit=50):
        """Get alerts with optional filters"""
        result = self.alerts
        
        if severity:
            result = [a for a in result if a.severity == severity]
        
        if acknowledged is not None:
            result = [a for a in result if a.acknowledged == acknowledged]
        
        # Sort by timestamp descending
        result = sorted(result, key=lambda a: a.timestamp, reverse=True)
        
        return [a.to_dict() for a in result[:limit]]
    
    def get_active_alerts(self):
        """Get all unacknowledged alerts"""
        return self.get_alerts(acknowledged=False)
    
    def get_critical_alerts(self):
        """Get critical and unacknowledged alerts"""
        critical = [a for a in self.alerts if not a.acknowledged and a.severity in ['critical', 'alert']]
        return [a.to_dict() for a in sorted(critical, key=lambda a: a.timestamp, reverse=True)]
    
    def acknowledge_alert(self, alert_id, user='system'):
        """Acknowledge an alert"""
        for alert in self.alerts:
            if alert.id == alert_id:
                alert.acknowledged = True
                alert.acknowledged_at = datetime.now().isoformat()
                alert.acknowledged_by = user
                self._save_alerts()
                return alert.to_dict()
        return None
    
    def acknowledge_all(self, user='system'):
        """Acknowledge all alerts"""
        count = 0
        for alert in self.alerts:
            if not alert.acknowledged:
                alert.acknowledged = True
                alert.acknowledged_at = datetime.now().isoformat()
                alert.acknowledged_by = user
                count += 1
        self._save_alerts()
        return count
    
    def get_alert_summary(self):
        """Get summary of alert counts by severity"""
        active = [a for a in self.alerts if not a.acknowledged]
        
        return {
            'total': len(self.alerts),
            'active': len(active),
            'by_severity': {
                'critical': len([a for a in active if a.severity == 'critical']),
                'alert': len([a for a in active if a.severity == 'alert']),
                'warning': len([a for a in active if a.severity == 'warning']),
                'info': len([a for a in active if a.severity == 'info'])
            }
        }
    
    def clear_old_alerts(self, days=30):
        """Remove alerts older than specified days"""
        from datetime import timedelta
        cutoff = (datetime.now() - timedelta(days=days)).isoformat()
        
        original_count = len(self.alerts)
        self.alerts = [a for a in self.alerts if a.timestamp > cutoff or not a.acknowledged]
        removed = original_count - len(self.alerts)
        
        if removed > 0:
            self._save_alerts()
        
        return removed


# Singleton instance
_alert_manager = None

def get_alert_manager():
    global _alert_manager
    if _alert_manager is None:
        _alert_manager = AlertManager()
    return _alert_manager

"""
Autonomous Scheduler for AIDS Platform
Runs agents periodically and generates alerts
"""

from datetime import datetime
import threading
import time

try:
    from apscheduler.schedulers.background import BackgroundScheduler
    from apscheduler.triggers.interval import IntervalTrigger
    APSCHEDULER_AVAILABLE = True
except ImportError:
    APSCHEDULER_AVAILABLE = False

from agents import MonitoringAgent, ForecastingAgent, AnomalyAgent, PolicyAgent
from alerts import get_alert_manager


class AutonomousScheduler:
    """
    Manages autonomous agent execution
    """
    
    def __init__(self):
        self.scheduler = BackgroundScheduler() if APSCHEDULER_AVAILABLE else None
        self.is_running = False
        self.last_run = None
        self.next_run = None
        self.run_history = []
        self.scan_interval_hours = 24
        
        # Initialize agents
        self.monitoring_agent = MonitoringAgent()
        self.forecasting_agent = ForecastingAgent()
        self.anomaly_agent = AnomalyAgent()
        self.policy_agent = PolicyAgent()
        
        self.alert_manager = get_alert_manager()
    
    def start(self, interval_hours=24):
        """Start the autonomous scheduler"""
        if not APSCHEDULER_AVAILABLE:
            return {'success': False, 'error': 'APScheduler not available'}
        
        if self.is_running:
            return {'success': True, 'message': 'Scheduler already running'}
        
        self.scan_interval_hours = interval_hours
        
        # Add job
        self.scheduler.add_job(
            self.run_all_agents,
            IntervalTrigger(hours=interval_hours),
            id='autonomous_scan',
            replace_existing=True
        )
        
        self.scheduler.start()
        self.is_running = True
        self._update_next_run()
        
        # Run immediately on start
        threading.Thread(target=self.run_all_agents).start()
        
        return {
            'success': True,
            'message': f'Autonomous mode started. Scanning every {interval_hours} hours.',
            'next_run': self.next_run
        }
    
    def stop(self):
        """Stop the autonomous scheduler"""
        if self.scheduler and self.is_running:
            try:
                self.scheduler.remove_job('autonomous_scan')
            except:
                pass
            self.scheduler.shutdown(wait=False)
            self.scheduler = BackgroundScheduler() if APSCHEDULER_AVAILABLE else None
        
        self.is_running = False
        self.next_run = None
        
        return {'success': True, 'message': 'Autonomous mode stopped'}
    
    def run_all_agents(self):
        """Execute all agents and process results"""
        self.last_run = datetime.now()
        
        run_result = {
            'timestamp': self.last_run.isoformat(),
            'agents': {},
            'alerts_generated': 0
        }
        
        # Run Monitoring Agent
        try:
            monitor_result = self.monitoring_agent.run()
            run_result['agents']['monitoring'] = 'success'
            
            # Generate alerts from monitoring
            for alert in monitor_result.get('insights', {}).get('alerts', []):
                self.alert_manager.create_alert(
                    alert_type=alert.get('type', 'monitoring'),
                    message=alert.get('message', 'Monitoring alert'),
                    severity=alert.get('severity', 'warning'),
                    source='MonitoringAgent',
                    data=alert.get('data', {})
                )
                run_result['alerts_generated'] += 1
        except Exception as e:
            run_result['agents']['monitoring'] = f'error: {str(e)}'
        
        # Run Anomaly Agent
        try:
            anomaly_result = self.anomaly_agent.run()
            run_result['agents']['anomaly'] = 'success'
            
            # Generate alerts from anomalies
            risk = anomaly_result.get('insights', {}).get('risk_assessment', {})
            if risk.get('level') in ['medium', 'high']:
                self.alert_manager.create_alert(
                    alert_type='anomaly_detection',
                    message=f"Anomaly detection: {risk.get('total_anomalies', 0)} anomalies detected. Risk level: {risk.get('level', 'unknown')}",
                    severity='alert' if risk.get('level') == 'high' else 'warning',
                    source='AnomalyAgent',
                    data=risk
                )
                run_result['alerts_generated'] += 1
        except Exception as e:
            run_result['agents']['anomaly'] = f'error: {str(e)}'
        
        # Run Forecasting Agent
        try:
            forecast_result = self.forecasting_agent.run()
            run_result['agents']['forecasting'] = 'success'
            
            # Generate alerts from capacity concerns
            for alert in forecast_result.get('insights', {}).get('capacity_alerts', []):
                self.alert_manager.create_alert(
                    alert_type='capacity_warning',
                    message=alert.get('message', 'Capacity alert'),
                    severity='warning',
                    source='ForecastingAgent',
                    data=alert
                )
                run_result['alerts_generated'] += 1
        except Exception as e:
            run_result['agents']['forecasting'] = f'error: {str(e)}'
        
        # Run Policy Agent
        try:
            policy_result = self.policy_agent.run()
            run_result['agents']['policy'] = 'success'
            
            # Generate alerts for high-priority policy triggers
            for trigger in policy_result.get('insights', {}).get('policy_triggers', []):
                if trigger.get('type') == 'high_demand':
                    self.alert_manager.create_alert(
                        alert_type='policy_trigger',
                        message=trigger.get('description', 'Policy action needed'),
                        severity='info',
                        source='PolicyAgent',
                        data=trigger
                    )
                    run_result['alerts_generated'] += 1
        except Exception as e:
            run_result['agents']['policy'] = f'error: {str(e)}'
        
        # Update history
        self.run_history.append(run_result)
        if len(self.run_history) > 100:
            self.run_history = self.run_history[-100:]
        
        self._update_next_run()
        
        return run_result
    
    def _update_next_run(self):
        """Update the next scheduled run time"""
        if self.is_running and self.scheduler:
            job = self.scheduler.get_job('autonomous_scan')
            if job and job.next_run_time:
                self.next_run = job.next_run_time.isoformat()
            else:
                self.next_run = None
    
    def get_status(self):
        """Get scheduler status"""
        return {
            'is_running': self.is_running,
            'last_run': self.last_run.isoformat() if self.last_run else None,
            'next_run': self.next_run,
            'scan_interval_hours': self.scan_interval_hours,
            'total_runs': len(self.run_history),
            'recent_runs': self.run_history[-5:] if self.run_history else [],
            'alert_summary': self.alert_manager.get_alert_summary()
        }
    
    def trigger_manual_scan(self):
        """Trigger an immediate scan"""
        result = self.run_all_agents()
        return {
            'success': True,
            'message': 'Manual scan completed',
            'result': result
        }


# Singleton instance
_scheduler = None

def get_scheduler():
    global _scheduler
    if _scheduler is None:
        _scheduler = AutonomousScheduler()
    return _scheduler

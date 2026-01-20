"""
AIDS Platform - Flask Application
Aadhaar Intelligence & Decision System
"""

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
import os

from analytics import get_analytics_engine
from ml_models import AnomalyDetector, Forecaster, PatternAnalyzer
from agents import MonitoringAgent, ForecastingAgent, AnomalyAgent, PolicyAgent, NLQueryAgent
from alerts import get_alert_manager
from scheduler import get_scheduler

app = Flask(__name__, static_folder='static', static_url_path='')
CORS(app)

# Initialize components
analytics = get_analytics_engine()
alert_manager = get_alert_manager()
scheduler = get_scheduler()

# Initialize agents
monitoring_agent = MonitoringAgent()
forecasting_agent = ForecastingAgent()
anomaly_agent = AnomalyAgent()
policy_agent = PolicyAgent()
nl_agent = NLQueryAgent()


# ============== Static Files ==============

@app.route('/')
def index():
    return send_from_directory('static', 'index.html')


# ============== Stats API ==============

@app.route('/api/stats')
def get_stats():
    """Get overall statistics"""
    try:
        stats = analytics.get_overall_stats()
        return jsonify({'success': True, 'data': stats})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/states')
def get_states():
    """Get state-wise aggregates"""
    try:
        data_type = request.args.get('type', 'enrolment')
        states = analytics.get_state_aggregates(data_type)
        return jsonify({'success': True, 'data': states})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/districts/<state>')
def get_districts(state):
    """Get district data for a state"""
    try:
        data_type = request.args.get('type', 'enrolment')
        districts = analytics.get_district_data(state, data_type)
        return jsonify({'success': True, 'data': districts, 'state': state})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/trends')
def get_trends():
    """Get time series trends"""
    try:
        data_type = request.args.get('type', 'enrolment')
        state = request.args.get('state')
        district = request.args.get('district')
        
        trends = analytics.get_time_series(data_type, state, district)
        return jsonify({'success': True, 'data': trends})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/monthly-trends')
def get_monthly_trends():
    """Get monthly aggregated trends"""
    try:
        data_type = request.args.get('type', 'enrolment')
        trends = analytics.get_monthly_trends(data_type)
        return jsonify({'success': True, 'data': trends})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/age-distribution')
def get_age_distribution():
    """Get age-wise distribution"""
    try:
        data_type = request.args.get('type', 'enrolment')
        state = request.args.get('state')
        distribution = analytics.get_age_distribution(data_type, state)
        return jsonify({'success': True, 'data': distribution})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/top-districts')
def get_top_districts():
    """Get top districts by activity"""
    try:
        n = int(request.args.get('n', 10))
        data_type = request.args.get('type', 'enrolment')
        districts = analytics.get_top_districts(n, data_type)
        return jsonify({'success': True, 'data': districts})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ============== ML API ==============

@app.route('/api/anomalies')
def get_anomalies():
    """Get detected anomalies"""
    try:
        result = anomaly_agent.get_anomalies()
        return jsonify({'success': True, 'data': result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/forecast')
def get_forecast():
    """Get demand forecast"""
    try:
        data_type = request.args.get('type', 'enrolment')
        days = int(request.args.get('days', 30))
        forecast = analytics.get_forecast_insights(days)
        return jsonify({'success': True, 'data': forecast})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ============== Insight API ==============

@app.route('/api/insights/temporal')
def get_temporal_insights():
    """Get temporal analysis insights"""
    try:
        insights = analytics.get_temporal_insights()
        return jsonify({'success': True, 'data': insights})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/insights/geographic')
def get_geographic_insights():
    """Get geographic analysis insights"""
    try:
        insights = analytics.get_geographic_insights()
        return jsonify({'success': True, 'data': insights})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/insights/demographic')
def get_demographic_insights():
    """Get demographic analysis insights"""
    try:
        insights = analytics.get_demographic_insights()
        return jsonify({'success': True, 'data': insights})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/insights/service')
def get_service_insights():
    """Get service usage insights"""
    try:
        insights = analytics.get_service_insights()
        return jsonify({'success': True, 'data': insights})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/insights/operational')
def get_operational_insights():
    """Get operational health insights"""
    try:
        insights = analytics.get_operational_insights()
        return jsonify({'success': True, 'data': insights})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/insights/anomaly')
def get_anomaly_insights():
    """Get anomaly and risk insights"""
    try:
        insights = analytics.get_anomaly_insights()
        return jsonify({'success': True, 'data': insights})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/insights/comparative')
def get_comparative_insights():
    """Get comparative analysis insights"""
    try:
        insights = analytics.get_comparative_insights()
        return jsonify({'success': True, 'data': insights})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/insights/executive')
def get_executive_summary():
    """Get executive-level summary of all insights"""
    try:
        summary = analytics.get_executive_summary()
        return jsonify({'success': True, 'data': summary})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ============== Agent API ==============

@app.route('/api/agents/monitoring')
def run_monitoring():
    """Run monitoring agent"""
    try:
        result = monitoring_agent.run()
        return jsonify({'success': True, 'data': result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/agents/monitoring/summary')
def get_monitoring_summary():
    """Get monitoring summary"""
    try:
        summary = monitoring_agent.get_summary()
        return jsonify({'success': True, 'data': summary})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/agents/anomaly')
def run_anomaly():
    """Run anomaly detection agent"""
    try:
        result = anomaly_agent.run()
        return jsonify({'success': True, 'data': result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/agents/anomaly/summary')
def get_anomaly_summary():
    """Get anomaly detection summary"""
    try:
        summary = anomaly_agent.get_summary()
        return jsonify({'success': True, 'data': summary})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/agents/forecast')
def run_forecast():
    """Run forecasting agent"""
    try:
        result = forecasting_agent.run()
        return jsonify({'success': True, 'data': result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/agents/forecast/summary')
def get_forecast_summary():
    """Get forecasting summary"""
    try:
        summary = forecasting_agent.get_summary()
        return jsonify({'success': True, 'data': summary})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/agents/policy')
def run_policy():
    """Run policy agent"""
    try:
        result = policy_agent.run()
        return jsonify({'success': True, 'data': result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/agents/policy/summary')
def get_policy_summary():
    """Get policy summary"""
    try:
        summary = policy_agent.get_summary()
        return jsonify({'success': True, 'data': summary})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/agents/policy/report')
def get_policy_report():
    """Get full policy report"""
    try:
        report = policy_agent.get_policy_report()
        return jsonify({'success': True, 'data': report})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ============== Chat API ==============

@app.route('/api/chat', methods=['POST'])
def chat():
    """Process natural language query"""
    try:
        data = request.get_json()
        query = data.get('query', '')
        
        if not query:
            return jsonify({'success': False, 'error': 'Query is required'}), 400
        
        response = nl_agent.process_query(query)
        return jsonify({'success': True, 'data': response})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ============== Alerts API ==============

@app.route('/api/alerts')
def get_alerts():
    """Get all alerts"""
    try:
        severity = request.args.get('severity')
        acknowledged = request.args.get('acknowledged')
        limit = int(request.args.get('limit', 50))
        
        if acknowledged is not None:
            acknowledged = acknowledged.lower() == 'true'
        
        alerts = alert_manager.get_alerts(severity, acknowledged, limit)
        return jsonify({'success': True, 'data': alerts})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/alerts/active')
def get_active_alerts():
    """Get active (unacknowledged) alerts"""
    try:
        alerts = alert_manager.get_active_alerts()
        return jsonify({'success': True, 'data': alerts})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/alerts/critical')
def get_critical_alerts():
    """Get critical alerts"""
    try:
        alerts = alert_manager.get_critical_alerts()
        return jsonify({'success': True, 'data': alerts})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/alerts/summary')
def get_alert_summary():
    """Get alert summary"""
    try:
        summary = alert_manager.get_alert_summary()
        return jsonify({'success': True, 'data': summary})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/alerts/<alert_id>/acknowledge', methods=['POST'])
def acknowledge_alert(alert_id):
    """Acknowledge an alert"""
    try:
        data = request.get_json() or {}
        user = data.get('user', 'system')
        
        result = alert_manager.acknowledge_alert(alert_id, user)
        if result:
            return jsonify({'success': True, 'data': result})
        return jsonify({'success': False, 'error': 'Alert not found'}), 404
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/alerts/acknowledge-all', methods=['POST'])
def acknowledge_all_alerts():
    """Acknowledge all alerts"""
    try:
        data = request.get_json() or {}
        user = data.get('user', 'system')
        
        count = alert_manager.acknowledge_all(user)
        return jsonify({'success': True, 'data': {'acknowledged': count}})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ============== Autonomous Mode API ==============

@app.route('/api/autonomous/status')
def get_autonomous_status():
    """Get autonomous mode status"""
    try:
        status = scheduler.get_status()
        return jsonify({'success': True, 'data': status})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/autonomous/start', methods=['POST'])
def start_autonomous():
    """Start autonomous mode"""
    try:
        data = request.get_json() or {}
        interval = int(data.get('interval_hours', 24))
        
        result = scheduler.start(interval)
        return jsonify({'success': True, 'data': result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/autonomous/stop', methods=['POST'])
def stop_autonomous():
    """Stop autonomous mode"""
    try:
        result = scheduler.stop()
        return jsonify({'success': True, 'data': result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/autonomous/toggle', methods=['POST'])
def toggle_autonomous():
    """Toggle autonomous mode"""
    try:
        status = scheduler.get_status()
        if status['is_running']:
            result = scheduler.stop()
        else:
            data = request.get_json() or {}
            interval = int(data.get('interval_hours', 24))
            result = scheduler.start(interval)
        return jsonify({'success': True, 'data': result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/autonomous/scan', methods=['POST'])
def trigger_scan():
    """Trigger immediate scan"""
    try:
        result = scheduler.trigger_manual_scan()
        return jsonify({'success': True, 'data': result})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500


# ============== Health Check ==============

@app.route('/api/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'AIDS Platform',
        'version': '1.0.0'
    })


if __name__ == '__main__':
    print("=" * 50)
    print("  AIDE Platform - Aadhaar Intelligence Engine")
    print("=" * 50)
    print("Starting server on http://localhost:5000")
    print("=" * 50)
    app.run(debug=True, host='0.0.0.0', port=5000)

"""
ML Models for AIDS Platform
Anomaly Detection and Forecasting
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta

try:
    from sklearn.ensemble import IsolationForest
    from sklearn.preprocessing import StandardScaler
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False

try:
    from statsmodels.tsa.arima.model import ARIMA
    from statsmodels.tsa.seasonal import seasonal_decompose
    STATSMODELS_AVAILABLE = True
except ImportError:
    STATSMODELS_AVAILABLE = False


class AnomalyDetector:
    """Detects anomalies in Aadhaar data using Isolation Forest"""
    
    def __init__(self, contamination=0.1):
        self.contamination = contamination
        self.model = None
        self.scaler = StandardScaler() if SKLEARN_AVAILABLE else None
    
    def detect(self, df, value_column='total', group_by=None):
        """
        Detect anomalies in the data
        
        Args:
            df: DataFrame with the data
            value_column: Column to analyze
            group_by: Optional grouping column (e.g., 'state', 'district')
        
        Returns:
            DataFrame with anomaly flags and scores
        """
        if not SKLEARN_AVAILABLE:
            return self._fallback_detection(df, value_column)
        
        if group_by:
            # Aggregate by group
            agg_df = df.groupby(group_by).agg({value_column: 'sum'}).reset_index()
        else:
            agg_df = df.copy()
        
        if len(agg_df) < 10:
            return []
        
        # Prepare features
        X = agg_df[[value_column]].values
        X_scaled = self.scaler.fit_transform(X)
        
        # Fit and predict
        self.model = IsolationForest(contamination=self.contamination, random_state=42)
        agg_df['anomaly'] = self.model.fit_predict(X_scaled)
        agg_df['anomaly_score'] = self.model.decision_function(X_scaled)
        
        # Filter anomalies (anomaly = -1)
        anomalies = agg_df[agg_df['anomaly'] == -1].copy()
        anomalies['severity'] = anomalies['anomaly_score'].apply(self._get_severity)
        
        return anomalies.to_dict('records')
    
    def _fallback_detection(self, df, value_column):
        """Simple statistical anomaly detection fallback"""
        if value_column not in df.columns:
            return []
        
        mean = df[value_column].mean()
        std = df[value_column].std()
        
        if std == 0:
            return []
        
        df_copy = df.copy()
        df_copy['z_score'] = (df_copy[value_column] - mean) / std
        anomalies = df_copy[abs(df_copy['z_score']) > 2].copy()
        anomalies['severity'] = anomalies['z_score'].apply(
            lambda x: 'high' if abs(x) > 3 else 'medium'
        )
        
        return anomalies.to_dict('records')
    
    def _get_severity(self, score):
        """Convert anomaly score to severity level"""
        if score < -0.3:
            return 'high'
        elif score < -0.1:
            return 'medium'
        return 'low'


class Forecaster:
    """Time series forecasting using ARIMA"""
    
    def __init__(self, order=(5, 1, 0)):
        self.order = order
        self.model = None
    
    def forecast(self, time_series, steps=30):
        """
        Forecast future values
        
        Args:
            time_series: List of dicts with 'date' and 'total' keys
            steps: Number of days to forecast
        
        Returns:
            List of forecasted values with dates
        """
        if not STATSMODELS_AVAILABLE:
            return self._fallback_forecast(time_series, steps)
        
        if len(time_series) < 30:
            return self._fallback_forecast(time_series, steps)
        
        try:
            # Convert to series
            df = pd.DataFrame(time_series)
            df['date'] = pd.to_datetime(df['date'])
            df = df.set_index('date').sort_index()
            
            # Fit ARIMA
            self.model = ARIMA(df['total'], order=self.order)
            fitted = self.model.fit()
            
            # Forecast
            forecast = fitted.forecast(steps=steps)
            
            # Generate dates
            last_date = df.index[-1]
            future_dates = [last_date + timedelta(days=i+1) for i in range(steps)]
            
            return [
                {'date': d.strftime('%Y-%m-%d'), 'predicted': max(0, int(v)), 'type': 'forecast'}
                for d, v in zip(future_dates, forecast)
            ]
        except Exception as e:
            print(f"ARIMA forecast error: {e}")
            return self._fallback_forecast(time_series, steps)
    
    def _fallback_forecast(self, time_series, steps):
        """Simple moving average fallback"""
        if not time_series:
            return []
        
        # Calculate moving average
        values = [x['total'] for x in time_series[-30:]]
        avg = sum(values) / len(values) if values else 0
        trend = 0
        
        if len(values) > 7:
            recent_avg = sum(values[-7:]) / 7
            older_avg = sum(values[-14:-7]) / 7 if len(values) > 14 else recent_avg
            trend = (recent_avg - older_avg) / 7
        
        # Generate forecast
        last_date = datetime.strptime(time_series[-1]['date'], '%Y-%m-%d')
        forecasts = []
        
        for i in range(steps):
            future_date = last_date + timedelta(days=i+1)
            predicted_value = max(0, int(avg + trend * (i + 1)))
            forecasts.append({
                'date': future_date.strftime('%Y-%m-%d'),
                'predicted': predicted_value,
                'type': 'forecast'
            })
        
        return forecasts


class PatternAnalyzer:
    """Analyzes patterns and seasonality in data"""
    
    def analyze_seasonality(self, time_series):
        """Detect seasonal patterns"""
        if not STATSMODELS_AVAILABLE or len(time_series) < 60:
            return self._simple_pattern_analysis(time_series)
        
        try:
            df = pd.DataFrame(time_series)
            df['date'] = pd.to_datetime(df['date'])
            df = df.set_index('date').sort_index()
            
            # Resample to ensure regular intervals
            df = df.resample('D').sum().fillna(0)
            
            if len(df) < 14:
                return self._simple_pattern_analysis(time_series)
            
            # Decompose
            decomposition = seasonal_decompose(df['total'], model='additive', period=7)
            
            return {
                'has_seasonality': True,
                'period': 7,
                'trend_direction': 'increasing' if decomposition.trend.iloc[-1] > decomposition.trend.iloc[0] else 'decreasing',
                'seasonal_strength': float(decomposition.seasonal.std() / df['total'].std()) if df['total'].std() > 0 else 0
            }
        except Exception as e:
            print(f"Seasonality analysis error: {e}")
            return self._simple_pattern_analysis(time_series)
    
    def _simple_pattern_analysis(self, time_series):
        """Fallback pattern analysis"""
        if not time_series:
            return {'has_seasonality': False, 'trend_direction': 'stable'}
        
        values = [x['total'] for x in time_series]
        
        # Simple trend detection
        if len(values) > 7:
            recent = sum(values[-7:]) / 7
            older = sum(values[:7]) / 7
            if recent > older * 1.1:
                trend = 'increasing'
            elif recent < older * 0.9:
                trend = 'decreasing'
            else:
                trend = 'stable'
        else:
            trend = 'stable'
        
        return {
            'has_seasonality': False,
            'trend_direction': trend
        }
    
    def detect_spikes(self, time_series, threshold=2.0):
        """Detect sudden spikes in time series"""
        if len(time_series) < 7:
            return []
        
        values = [x['total'] for x in time_series]
        dates = [x['date'] for x in time_series]
        
        # Calculate rolling statistics
        spikes = []
        for i in range(7, len(values)):
            window = values[i-7:i]
            mean = sum(window) / len(window)
            std = (sum((x - mean) ** 2 for x in window) / len(window)) ** 0.5
            
            if std > 0 and (values[i] - mean) / std > threshold:
                spikes.append({
                    'date': dates[i],
                    'value': values[i],
                    'expected': int(mean),
                    'deviation': round((values[i] - mean) / std, 2)
                })
        
        return spikes

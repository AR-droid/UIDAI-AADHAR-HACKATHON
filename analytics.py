"""
Advanced Analytics Engine for AIDS Platform
Comprehensive insights across 20 categories
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from functools import lru_cache
import os

DATA_DIR = os.path.dirname(os.path.abspath(__file__))


class AdvancedAnalytics:
    """Advanced analytics covering temporal, geographic, demographic, and operational insights"""
    
    def __init__(self):
        self.enrolment_df = None
        self.biometric_df = None
        self.demographic_df = None
        self._load_data()
    
    def _load_data(self):
        """Load and cache all CSV data"""
        try:
            self.enrolment_df = pd.read_csv(os.path.join(DATA_DIR, 'clean_enrolment.csv'))
            self.enrolment_df['date'] = pd.to_datetime(self.enrolment_df['date'])
            self.enrolment_df['total'] = self.enrolment_df[['age_0_5', 'age_5_17', 'age_18_greater']].sum(axis=1)
            self.enrolment_df['month'] = self.enrolment_df['date'].dt.to_period('M')
            self.enrolment_df['weekday'] = self.enrolment_df['date'].dt.dayofweek
            self.enrolment_df['is_weekend'] = self.enrolment_df['weekday'] >= 5
        except Exception as e:
            print(f"Error loading enrolment data: {e}")
            self.enrolment_df = pd.DataFrame()
        
        try:
            self.biometric_df = pd.read_csv(os.path.join(DATA_DIR, 'clean_biometric.csv'))
            self.biometric_df['date'] = pd.to_datetime(self.biometric_df['date'])
            self.biometric_df['total'] = self.biometric_df[['bio_age_5_17', 'bio_age_17_']].sum(axis=1)
        except Exception as e:
            print(f"Error loading biometric data: {e}")
            self.biometric_df = pd.DataFrame()
        
        try:
            self.demographic_df = pd.read_csv(os.path.join(DATA_DIR, 'clean_demographic.csv'))
            self.demographic_df['date'] = pd.to_datetime(self.demographic_df['date'])
            self.demographic_df['total'] = self.demographic_df[['demo_age_5_17', 'demo_age_17_']].sum(axis=1)
        except Exception as e:
            print(f"Error loading demographic data: {e}")
            self.demographic_df = pd.DataFrame()

    # ============== Core Stats ==============
    
    def get_overall_stats(self):
        """Get high-level KPI statistics"""
        stats = {
            'total_enrolments': int(self.enrolment_df['total'].sum()) if not self.enrolment_df.empty else 0,
            'total_biometric_updates': int(self.biometric_df['total'].sum()) if not self.biometric_df.empty else 0,
            'total_demographic_updates': int(self.demographic_df['total'].sum()) if not self.demographic_df.empty else 0,
            'unique_states': int(self.enrolment_df['state'].nunique()) if not self.enrolment_df.empty else 0,
            'unique_districts': int(self.enrolment_df['district'].nunique()) if not self.enrolment_df.empty else 0,
            'unique_pincodes': int(self.enrolment_df['pincode'].nunique()) if not self.enrolment_df.empty else 0,
            'date_range': {
                'start': str(self.enrolment_df['date'].min().date()) if not self.enrolment_df.empty else None,
                'end': str(self.enrolment_df['date'].max().date()) if not self.enrolment_df.empty else None
            }
        }
        
        # Growth rates
        if not self.enrolment_df.empty:
            recent = self.enrolment_df[self.enrolment_df['date'] >= self.enrolment_df['date'].max() - timedelta(days=30)]
            previous = self.enrolment_df[(self.enrolment_df['date'] < self.enrolment_df['date'].max() - timedelta(days=30)) & 
                                          (self.enrolment_df['date'] >= self.enrolment_df['date'].max() - timedelta(days=60))]
            if previous['total'].sum() > 0:
                stats['enrolment_growth'] = round((recent['total'].sum() - previous['total'].sum()) / previous['total'].sum() * 100, 2)
            else:
                stats['enrolment_growth'] = 0
        else:
            stats['enrolment_growth'] = 0
            
        return stats

    # ============== 1. Temporal Insights ==============
    
    def get_temporal_insights(self):
        """Comprehensive temporal analysis"""
        if self.enrolment_df.empty:
            return {}
        
        df = self.enrolment_df.copy()
        
        # Monthly trends
        monthly = df.groupby('month').agg({'total': 'sum'}).reset_index()
        monthly['month'] = monthly['month'].astype(str)
        
        # Year-on-Year growth
        df['year'] = df['date'].dt.year
        yearly = df.groupby('year').agg({'total': 'sum'}).reset_index()
        yoy_growth = []
        for i in range(1, len(yearly)):
            growth = ((yearly.iloc[i]['total'] - yearly.iloc[i-1]['total']) / yearly.iloc[i-1]['total'] * 100) if yearly.iloc[i-1]['total'] > 0 else 0
            yoy_growth.append({'year': int(yearly.iloc[i]['year']), 'growth': round(growth, 2)})
        
        # Weekday vs Weekend
        weekday_avg = df[~df['is_weekend']].groupby('date')['total'].sum().mean()
        weekend_avg = df[df['is_weekend']].groupby('date')['total'].sum().mean()
        
        # Day of week distribution
        day_dist = df.groupby('weekday').agg({'total': 'sum'}).reset_index()
        day_names = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
        day_dist['day'] = day_dist['weekday'].apply(lambda x: day_names[x])
        
        # Detect spikes (>2 std from mean)
        daily = df.groupby('date').agg({'total': 'sum'}).reset_index()
        mean_val = daily['total'].mean()
        std_val = daily['total'].std()
        spikes = daily[daily['total'] > mean_val + 2 * std_val].copy()
        spikes['date'] = spikes['date'].dt.strftime('%Y-%m-%d')
        
        # Long-term trend direction
        if len(monthly) > 3:
            first_half = monthly.head(len(monthly)//2)['total'].mean()
            second_half = monthly.tail(len(monthly)//2)['total'].mean()
            trend_direction = 'increasing' if second_half > first_half * 1.1 else 'decreasing' if second_half < first_half * 0.9 else 'stable'
        else:
            trend_direction = 'insufficient_data'
        
        return {
            'monthly_trends': monthly.to_dict('records'),
            'yoy_growth': yoy_growth,
            'weekday_avg': int(weekday_avg) if not pd.isna(weekday_avg) else 0,
            'weekend_avg': int(weekend_avg) if not pd.isna(weekend_avg) else 0,
            'weekday_weekend_ratio': round(weekday_avg / weekend_avg, 2) if weekend_avg > 0 else 0,
            'day_distribution': day_dist[['day', 'total']].to_dict('records'),
            'sudden_spikes': spikes.to_dict('records')[:10],
            'trend_direction': trend_direction,
            'total_days': len(daily)
        }

    # ============== 2. Geographic Insights ==============
    
    def get_geographic_insights(self):
        """State, district, and pincode level analysis"""
        if self.enrolment_df.empty:
            return {}
        
        df = self.enrolment_df.copy()
        
        # State-wise adoption
        state_data = df.groupby('state').agg({
            'total': 'sum',
            'district': 'nunique',
            'pincode': 'nunique'
        }).reset_index()
        state_data.columns = ['state', 'total', 'district_count', 'pincode_count']
        state_data = state_data.sort_values('total', ascending=False)
        
        # Identify high growth states (top quartile)
        total_activity = state_data['total'].sum()
        state_data['share_pct'] = round(state_data['total'] / total_activity * 100, 2)
        high_growth = state_data[state_data['share_pct'] >= state_data['share_pct'].quantile(0.75)]
        low_penetration = state_data[state_data['share_pct'] <= state_data['share_pct'].quantile(0.25)]
        
        # District hotspots
        district_data = df.groupby(['state', 'district']).agg({'total': 'sum'}).reset_index()
        district_data = district_data.nlargest(20, 'total')
        
        # Pincode clustering (top pincodes)
        pincode_data = df.groupby(['state', 'district', 'pincode']).agg({'total': 'sum'}).reset_index()
        top_pincodes = pincode_data.nlargest(20, 'total')
        
        # Regional analysis
        north_states = ['Delhi', 'Haryana', 'Punjab', 'Himachal Pradesh', 'Uttarakhand', 'Uttar Pradesh', 'Jammu And Kashmir']
        south_states = ['Tamil Nadu', 'Karnataka', 'Kerala', 'Andhra Pradesh', 'Telangana']
        east_states = ['West Bengal', 'Bihar', 'Jharkhand', 'Odisha']
        west_states = ['Maharashtra', 'Gujarat', 'Goa', 'Rajasthan']
        
        regional_dist = {
            'north': int(state_data[state_data['state'].isin(north_states)]['total'].sum()),
            'south': int(state_data[state_data['state'].isin(south_states)]['total'].sum()),
            'east': int(state_data[state_data['state'].isin(east_states)]['total'].sum()),
            'west': int(state_data[state_data['state'].isin(west_states)]['total'].sum()),
            'northeast': int(state_data[~state_data['state'].isin(north_states + south_states + east_states + west_states)]['total'].sum())
        }
        
        return {
            'state_data': state_data.to_dict('records'),
            'high_growth_states': high_growth['state'].tolist(),
            'low_penetration_states': low_penetration['state'].tolist(),
            'district_hotspots': district_data.to_dict('records'),
            'top_pincodes': top_pincodes.to_dict('records'),
            'regional_distribution': regional_dist,
            'total_states': len(state_data),
            'total_districts': int(df['district'].nunique()),
            'avg_districts_per_state': round(df.groupby('state')['district'].nunique().mean(), 1)
        }

    # ============== 3. Demographic Insights ==============
    
    def get_demographic_insights(self):
        """Age-wise and demographic analysis"""
        if self.enrolment_df.empty:
            return {}
        
        df = self.enrolment_df.copy()
        
        # Age distribution
        total_0_5 = int(df['age_0_5'].sum())
        total_5_17 = int(df['age_5_17'].sum())
        total_18_plus = int(df['age_18_greater'].sum())
        total = total_0_5 + total_5_17 + total_18_plus
        
        # Age trends over time
        age_trends = df.groupby('month').agg({
            'age_0_5': 'sum',
            'age_5_17': 'sum',
            'age_18_greater': 'sum'
        }).reset_index()
        age_trends['month'] = age_trends['month'].astype(str)
        
        # Child enrollment proportion by state
        state_age = df.groupby('state').agg({
            'age_0_5': 'sum',
            'age_5_17': 'sum',
            'age_18_greater': 'sum',
            'total': 'sum'
        }).reset_index()
        state_age['child_ratio'] = round((state_age['age_0_5'] + state_age['age_5_17']) / state_age['total'] * 100, 2)
        high_child_states = state_age.nlargest(10, 'child_ratio')[['state', 'child_ratio']].to_dict('records')
        
        # Biometric age patterns
        bio_insights = {}
        if not self.biometric_df.empty:
            bio_df = self.biometric_df.copy()
            bio_insights = {
                'youth_updates': int(bio_df['bio_age_5_17'].sum()),
                'adult_updates': int(bio_df['bio_age_17_'].sum()),
                'youth_ratio': round(bio_df['bio_age_5_17'].sum() / (bio_df['bio_age_5_17'].sum() + bio_df['bio_age_17_'].sum()) * 100, 2) if (bio_df['bio_age_5_17'].sum() + bio_df['bio_age_17_'].sum()) > 0 else 0
            }
        
        return {
            'age_distribution': {
                'children_0_5': total_0_5,
                'youth_5_17': total_5_17,
                'adults_18_plus': total_18_plus,
                'total': total
            },
            'age_percentages': {
                'children_0_5': round(total_0_5 / total * 100, 2) if total > 0 else 0,
                'youth_5_17': round(total_5_17 / total * 100, 2) if total > 0 else 0,
                'adults_18_plus': round(total_18_plus / total * 100, 2) if total > 0 else 0
            },
            'age_trends': age_trends.to_dict('records'),
            'high_child_enrollment_states': high_child_states,
            'biometric_age_patterns': bio_insights
        }

    # ============== 4. Service Usage Insights ==============
    
    def get_service_insights(self):
        """Service usage patterns"""
        insights = {
            'update_comparison': {},
            'service_trends': [],
            'peak_activity': {}
        }
        
        # Compare update types
        bio_total = int(self.biometric_df['total'].sum()) if not self.biometric_df.empty else 0
        demo_total = int(self.demographic_df['total'].sum()) if not self.demographic_df.empty else 0
        enrol_total = int(self.enrolment_df['total'].sum()) if not self.enrolment_df.empty else 0
        
        insights['update_comparison'] = {
            'enrolments': enrol_total,
            'biometric_updates': bio_total,
            'demographic_updates': demo_total,
            'most_common': 'biometric' if bio_total > demo_total else 'demographic',
            'update_to_enrol_ratio': round((bio_total + demo_total) / enrol_total, 2) if enrol_total > 0 else 0
        }
        
        # Daily patterns
        if not self.enrolment_df.empty:
            daily = self.enrolment_df.groupby('date').agg({'total': 'sum'}).reset_index()
            insights['peak_activity'] = {
                'max_daily': int(daily['total'].max()),
                'min_daily': int(daily['total'].min()),
                'avg_daily': int(daily['total'].mean()),
                'median_daily': int(daily['total'].median())
            }
        
        return insights

    # ============== 5. Operational Insights ==============
    
    def get_operational_insights(self):
        """Operational health and load balancing"""
        if self.enrolment_df.empty:
            return {}
        
        df = self.enrolment_df.copy()
        
        # District-wise load
        district_load = df.groupby(['state', 'district']).agg({'total': 'sum'}).reset_index()
        
        # Identify congestion zones (top 10% by volume)
        threshold = district_load['total'].quantile(0.9)
        congested = district_load[district_load['total'] >= threshold][['state', 'district', 'total']]
        
        # Underutilized zones (bottom 10%)
        low_threshold = district_load['total'].quantile(0.1)
        underutilized = district_load[district_load['total'] <= low_threshold][['state', 'district', 'total']]
        
        # Load imbalance by state
        state_stats = district_load.groupby('state').agg({
            'total': ['sum', 'mean', 'std']
        }).reset_index()
        state_stats.columns = ['state', 'total', 'avg_district', 'std_district']
        state_stats['cv'] = round(state_stats['std_district'] / state_stats['avg_district'] * 100, 2)
        high_imbalance = state_stats.nlargest(10, 'cv')[['state', 'cv']].to_dict('records')
        
        return {
            'congestion_zones': congested.nlargest(15, 'total').to_dict('records'),
            'underutilized_zones': underutilized.nsmallest(15, 'total').to_dict('records'),
            'load_imbalance_states': high_imbalance,
            'total_districts_analyzed': len(district_load)
        }

    # ============== 6. Anomaly & Risk Insights ==============
    
    def get_anomaly_insights(self):
        """Anomaly detection and risk assessment"""
        if self.enrolment_df.empty:
            return {}
        
        df = self.enrolment_df.copy()
        
        # Sudden spikes by state
        state_daily = df.groupby(['state', 'date']).agg({'total': 'sum'}).reset_index()
        
        anomalies = []
        for state in state_daily['state'].unique():
            state_data = state_daily[state_daily['state'] == state].copy()
            if len(state_data) > 7:
                mean_val = state_data['total'].mean()
                std_val = state_data['total'].std()
                if std_val > 0:
                    spikes = state_data[state_data['total'] > mean_val + 2.5 * std_val]
                    for _, row in spikes.iterrows():
                        anomalies.append({
                            'state': state,
                            'date': row['date'].strftime('%Y-%m-%d'),
                            'value': int(row['total']),
                            'expected': int(mean_val),
                            'deviation': round((row['total'] - mean_val) / std_val, 2)
                        })
        
        # District-level risk scoring
        district_data = df.groupby(['state', 'district']).agg({'total': 'sum'}).reset_index()
        district_data['z_score'] = (district_data['total'] - district_data['total'].mean()) / district_data['total'].std()
        high_risk = district_data[district_data['z_score'] > 2][['state', 'district', 'total', 'z_score']]
        high_risk['z_score'] = round(high_risk['z_score'], 2)
        
        return {
            'detected_anomalies': sorted(anomalies, key=lambda x: x['deviation'], reverse=True)[:20],
            'high_risk_districts': high_risk.to_dict('records'),
            'total_anomalies': len(anomalies),
            'risk_level': 'high' if len(anomalies) > 10 else 'medium' if len(anomalies) > 3 else 'low'
        }

    # ============== 7. Comparative Insights ==============
    
    def get_comparative_insights(self):
        """Cross-segment comparisons"""
        if self.enrolment_df.empty:
            return {}
        
        df = self.enrolment_df.copy()
        
        # State vs National average
        national_avg = df['total'].sum() / df['state'].nunique()
        state_comparison = df.groupby('state').agg({'total': 'sum'}).reset_index()
        state_comparison['vs_national'] = round((state_comparison['total'] - national_avg) / national_avg * 100, 2)
        state_comparison = state_comparison.sort_values('vs_national', ascending=False)
        
        # Child vs Adult
        total_child = df['age_0_5'].sum() + df['age_5_17'].sum()
        total_adult = df['age_18_greater'].sum()
        
        # Regional comparison
        regions = self.get_geographic_insights().get('regional_distribution', {})
        total_regional = sum(regions.values()) if regions else 1
        region_pct = {k: round(v/total_regional*100, 2) for k, v in regions.items()}
        
        return {
            'state_vs_national': state_comparison[['state', 'total', 'vs_national']].to_dict('records'),
            'above_average_states': state_comparison[state_comparison['vs_national'] > 0]['state'].tolist(),
            'below_average_states': state_comparison[state_comparison['vs_national'] < 0]['state'].tolist(),
            'child_vs_adult': {
                'child_total': int(total_child),
                'adult_total': int(total_adult),
                'ratio': round(total_child / total_adult, 2) if total_adult > 0 else 0
            },
            'regional_share': region_pct
        }

    # ============== 8. Forecasting Insights ==============
    
    def get_forecast_insights(self, days=30):
        """Demand forecasting"""
        if self.enrolment_df.empty:
            return {}
        
        df = self.enrolment_df.copy()
        daily = df.groupby('date').agg({'total': 'sum'}).reset_index()
        daily = daily.sort_values('date')
        
        # Simple moving average forecast
        if len(daily) >= 30:
            recent_30 = daily.tail(30)['total'].values
            ma_7 = np.convolve(recent_30, np.ones(7)/7, mode='valid')[-1]
            ma_14 = np.convolve(recent_30, np.ones(14)/14, mode='valid')[-1] if len(recent_30) >= 14 else ma_7
            
            # Trend estimation
            first_half = recent_30[:15].mean()
            second_half = recent_30[15:].mean()
            daily_trend = (second_half - first_half) / 15
            
            # Generate forecast
            last_date = daily['date'].max()
            forecast = []
            for i in range(1, days + 1):
                future_date = last_date + timedelta(days=i)
                predicted = max(0, int(ma_7 + daily_trend * i))
                forecast.append({
                    'date': future_date.strftime('%Y-%m-%d'),
                    'predicted': predicted,
                    'type': 'forecast'
                })
            
            # Predicted totals
            predicted_monthly = sum(f['predicted'] for f in forecast)
            current_monthly = int(recent_30.sum())
            
            return {
                'forecast': forecast,
                'predicted_30_day_total': predicted_monthly,
                'current_30_day_total': current_monthly,
                'predicted_change': round((predicted_monthly - current_monthly) / current_monthly * 100, 2) if current_monthly > 0 else 0,
                'trend_direction': 'increasing' if daily_trend > 0 else 'decreasing' if daily_trend < 0 else 'stable',
                'daily_trend': round(daily_trend, 2)
            }
        
        return {'error': 'Insufficient data for forecasting'}

    # ============== Summary Dashboard ==============
    
    def get_executive_summary(self):
        """Executive-level summary of all insights"""
        stats = self.get_overall_stats()
        temporal = self.get_temporal_insights()
        geographic = self.get_geographic_insights()
        demographic = self.get_demographic_insights()
        anomaly = self.get_anomaly_insights()
        forecast = self.get_forecast_insights()
        
        return {
            'key_metrics': stats,
            'trend_direction': temporal.get('trend_direction', 'unknown'),
            'top_3_states': geographic.get('state_data', [])[:3],
            'primary_demographic': 'adults' if demographic.get('age_percentages', {}).get('adults_18_plus', 0) > 50 else 'children_youth',
            'risk_level': anomaly.get('risk_level', 'unknown'),
            'forecast_outlook': forecast.get('trend_direction', 'unknown'),
            'action_items': self._generate_action_items(stats, anomaly, forecast)
        }
    
    def _generate_action_items(self, stats, anomaly, forecast):
        """Generate prioritized action items"""
        actions = []
        
        # Growth-based actions
        growth = stats.get('enrolment_growth', 0)
        if growth < -10:
            actions.append({
                'priority': 'high',
                'category': 'growth',
                'action': 'Investigate declining enrolment trend',
                'detail': f'Enrolment has declined by {abs(growth)}% over the last 30 days'
            })
        elif growth > 20:
            actions.append({
                'priority': 'medium',
                'category': 'capacity',
                'action': 'Prepare for increased demand',
                'detail': f'Enrolment has grown by {growth}%, capacity planning recommended'
            })
        
        # Risk-based actions
        if anomaly.get('risk_level') == 'high':
            actions.append({
                'priority': 'critical',
                'category': 'risk',
                'action': 'Review detected anomalies',
                'detail': f'{anomaly.get("total_anomalies", 0)} anomalies detected requiring investigation'
            })
        
        # Forecast-based actions
        if forecast.get('predicted_change', 0) > 30:
            actions.append({
                'priority': 'medium',
                'category': 'planning',
                'action': 'Scale infrastructure',
                'detail': f'Predicted {forecast.get("predicted_change")}% increase in next 30 days'
            })
        
        return actions

    # ============== Helper Methods ==============
    
    def get_state_aggregates(self, data_type='enrolment'):
        """Get state-wise aggregated data"""
        df = self._get_dataframe(data_type)
        if df.empty:
            return []
        
        state_data = df.groupby('state').agg({
            'total': 'sum',
            'district': 'nunique'
        }).reset_index()
        state_data.columns = ['state', 'total', 'district_count']
        state_data = state_data.sort_values('total', ascending=False)
        
        return state_data.to_dict('records')
    
    def get_district_data(self, state, data_type='enrolment'):
        """Get district-level data for a state"""
        df = self._get_dataframe(data_type)
        if df.empty:
            return []
        
        district_data = df[df['state'] == state].groupby('district').agg({
            'total': 'sum'
        }).reset_index()
        district_data = district_data.sort_values('total', ascending=False)
        
        return district_data.to_dict('records')
    
    def get_time_series(self, data_type='enrolment', state=None, district=None):
        """Get time series data for trend analysis"""
        df = self._get_dataframe(data_type)
        if df.empty:
            return []
        
        if state:
            df = df[df['state'] == state]
        if district:
            df = df[df['district'] == district]
        
        ts_data = df.groupby('date').agg({'total': 'sum'}).reset_index()
        ts_data = ts_data.sort_values('date')
        ts_data['date'] = ts_data['date'].dt.strftime('%Y-%m-%d')
        
        return ts_data.to_dict('records')
    
    def get_age_distribution(self, data_type='enrolment', state=None):
        """Get age-wise distribution"""
        df = self._get_dataframe(data_type)
        if df.empty:
            return {}
        
        if state:
            df = df[df['state'] == state]
        
        if data_type == 'enrolment':
            return {
                'age_0_5': int(df['age_0_5'].sum()),
                'age_5_17': int(df['age_5_17'].sum()),
                'age_18_greater': int(df['age_18_greater'].sum())
            }
        elif data_type == 'biometric':
            return {
                'age_5_17': int(df['bio_age_5_17'].sum()),
                'age_17_plus': int(df['bio_age_17_'].sum())
            }
        else:
            return {
                'age_5_17': int(df['demo_age_5_17'].sum()),
                'age_17_plus': int(df['demo_age_17_'].sum())
            }
    
    def get_top_districts(self, n=10, data_type='enrolment'):
        """Get top N districts by activity"""
        df = self._get_dataframe(data_type)
        if df.empty:
            return []
        
        district_data = df.groupby(['state', 'district']).agg({
            'total': 'sum'
        }).reset_index()
        district_data = district_data.nlargest(n, 'total')
        
        return district_data.to_dict('records')
    
    def get_monthly_trends(self, data_type='enrolment'):
        """Get monthly aggregated trends"""
        df = self._get_dataframe(data_type)
        if df.empty:
            return []
        
        df_copy = df.copy()
        df_copy['month'] = df_copy['date'].dt.to_period('M')
        monthly = df_copy.groupby('month').agg({'total': 'sum'}).reset_index()
        monthly['month'] = monthly['month'].astype(str)
        
        return monthly.to_dict('records')
    
    def _get_dataframe(self, data_type):
        """Helper to get the right dataframe"""
        if data_type == 'enrolment':
            return self.enrolment_df
        elif data_type == 'biometric':
            return self.biometric_df
        elif data_type == 'demographic':
            return self.demographic_df
        return pd.DataFrame()


# Singleton instance
_analytics_engine = None

def get_analytics_engine():
    global _analytics_engine
    if _analytics_engine is None:
        _analytics_engine = AdvancedAnalytics()
    return _analytics_engine

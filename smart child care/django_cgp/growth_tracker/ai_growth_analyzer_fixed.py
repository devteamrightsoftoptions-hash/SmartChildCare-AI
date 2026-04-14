import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

class AIGrowthAnalyzer:
    def __init__(self):
        self.weight_model = None
        self.height_model = None
        self.who_standards = {
            'male': {
                'weight': {0: 3.3, 1: 4.5, 2: 5.6, 3: 6.4, 4: 7.0, 5: 7.5, 6: 7.9, 7: 8.3, 8: 8.6, 9: 8.9, 10: 9.2, 11: 9.4, 12: 9.6, 18: 10.9, 24: 12.2, 30: 13.4, 36: 14.5},
                'height': {0: 49.9, 1: 54.7, 2: 58.4, 3: 61.4, 4: 63.9, 5: 65.9, 6: 67.6, 7: 69.2, 8: 70.6, 9: 72.0, 10: 73.3, 11: 74.5, 12: 75.7, 18: 82.3, 24: 87.8, 30: 92.7, 36: 96.1}
            },
            'female': {
                'weight': {0: 3.2, 1: 4.2, 2: 5.1, 3: 5.8, 4: 6.4, 5: 6.9, 6: 7.3, 7: 7.6, 8: 7.9, 9: 8.2, 10: 8.5, 11: 8.7, 12: 8.9, 18: 10.2, 24: 11.5, 30: 12.7, 36: 13.9},
                'height': {0: 49.1, 1: 53.7, 2: 57.1, 3: 59.8, 4: 62.1, 5: 64.0, 6: 65.7, 7: 67.3, 8: 68.7, 9: 70.1, 10: 71.5, 11: 72.8, 12: 74.0, 18: 80.5, 24: 86.4, 30: 91.2, 36: 94.9}
            }
        }
    
    def train_models(self, growth_records_data):
        """Train ML models for growth prediction"""
        if len(growth_records_data) < 3:
            print("DEBUG: Insufficient data for ML training (need >=3 records)")
            return False
        
        try:
            df = pd.DataFrame(growth_records_data)
            df['age_months'] = pd.to_datetime(df['record_date']).apply(
                lambda x: (x - pd.to_datetime(df['birth_date'].iloc[0])).days / 30.44
            )
            
            # Sort by age
            df = df.sort_values('age_months')
            
            # Train weight prediction model
            X_weight = df[['age_months']].values
            y_weight = df['weight'].values
            
            self.weight_model = LinearRegression()
            self.weight_model.fit(X_weight, y_weight)
            
            # Train height prediction model
            X_height = df[['age_months']].values
            y_height = df['height'].values
            
            self.height_model = LinearRegression()
            self.height_model.fit(X_height, y_height)
            
            print(f"DEBUG: ML models trained successfully with {len(df)} data points")
            return True
            
        except Exception as e:
            print(f"DEBUG: ML model training failed: {e}")
            return False
    
    def analyze_growth_patterns(self, growth_records_data):
        """Analyze growth patterns and provide AI-powered insights"""
        if not growth_records_data:
            return {"error": "No growth data available for analysis"}
        
        try:
            df = pd.DataFrame(growth_records_data)
            df['age_months'] = pd.to_datetime(df['record_date']).apply(
                lambda x: (x - pd.to_datetime(df['birth_date'].iloc[0])).days / 30.44
            )
            
            # Sort by age
            df = df.sort_values('age_months')
            
            # Calculate growth rates
            if len(df) >= 2:
                df['weight_change_rate'] = df['weight'].diff() / df['age_months'].diff()
                df['height_change_rate'] = df['height'].diff() / df['age_months'].diff()
            
            # Get latest measurements
            latest = df.iloc[-1]
            gender = latest['gender'].lower()
            
            # WHO standards comparison
            who_weight = self._get_who_standard(self.who_standards[gender]['weight'], int(latest['age_months']))
            who_height = self._get_who_standard(self.who_standards[gender]['height'], int(latest['age_months']))
            
            # Calculate percentiles
            weight_percentile = self._calculate_percentile(latest['weight'], self.who_standards[gender]['weight'], int(latest['age_months']))
            height_percentile = self._calculate_percentile(latest['height'], self.who_standards[gender]['height'], int(latest['age_months']))
            
            # Generate dynamic recommendations based on real-time analysis
            analysis = {
                'summary': {
                    'current_age_months': int(latest['age_months']),
                    'current_weight': float(latest['weight']),
                    'current_height': float(latest['height']),
                    'weight_percentile': weight_percentile,
                    'height_percentile': height_percentile,
                    'who_weight_comparison': float(latest['weight']) / who_weight if who_weight > 0 else 1.0,
                    'who_height_comparison': float(latest['height']) / who_height if who_height > 0 else 1.0
                },
                'trends': {},
                'risk_assessment': {},
                'recommendations': []
            }
            
            # Analyze trends if we have enough data
            if len(df) >= 3:
                recent_growth = df.tail(3)
                avg_weight_gain = recent_growth['weight_change_rate'].mean()
                avg_height_gain = recent_growth['height_change_rate'].mean()
                
                analysis['trends'] = {
                    'recent_weight_gain_rate': float(avg_weight_gain) if not pd.isna(avg_weight_gain) else 0,
                    'recent_height_gain_rate': float(avg_height_gain) if not pd.isna(avg_height_gain) else 0,
                    'growth_trend': self._analyze_growth_trend(avg_weight_gain, avg_height_gain, latest['age_months'])
                }
            
            # Risk assessment
            analysis['risk_assessment'] = self._assess_risks(weight_percentile, height_percentile, analysis.get('trends', {}))
            
            # Generate dynamic recommendations
            height_recommendations = []
            weight_recommendations = []
            
            # Weight-based recommendations
            if weight_percentile < 5:
                weight_recommendations.append({
                    'type': 'critical',
                    'category': 'weight',
                    'title': '⚠️ Critical: Underweight Detected',
                    'description': f"Child's weight is in the {weight_percentile}th percentile, significantly below WHO standards.",
                    'action': 'Immediate consultation with pediatrician recommended. Consider nutritional assessment.'
                })
            elif weight_percentile < 15:
                weight_recommendations.append({
                    'type': 'warning',
                    'category': 'weight',
                    'title': '⚡ Below Average Weight',
                    'description': f"Child's weight is in the {weight_percentile}th percentile.",
                    'action': 'Monitor diet closely and ensure adequate caloric intake.'
                })
            elif weight_percentile > 95:
                weight_recommendations.append({
                    'type': 'warning',
                    'category': 'weight',
                    'title': '⚡ Above Average Weight',
                    'description': f"Child's weight is in the {weight_percentile}th percentile.",
                    'action': 'Ensure balanced diet and regular physical activity.'
                })
            
            # Height-based recommendations
            if height_percentile < 5:
                height_recommendations.append({
                    'type': 'critical',
                    'category': 'height',
                    'title': '⚠️ Critical: Stunted Growth',
                    'description': f"Child's height is in the {height_percentile}th percentile, significantly below WHO standards.",
                    'action': 'Immediate pediatric consultation required. Assess for nutritional deficiencies.'
                })
            elif height_percentile < 15:
                height_recommendations.append({
                    'type': 'warning',
                    'category': 'height',
                    'title': '⚡ Below Average Height',
                    'description': f"Child's height is in the {height_percentile}th percentile.",
                    'action': 'Ensure adequate nutrition and monitor growth patterns.'
                })
            
            # Growth trend recommendations
            if 'trends' in analysis and analysis['trends'].get('growth_trend') == 'declining':
                weight_recommendations.append({
                    'type': 'critical',
                    'category': 'trend',
                    'title': '📉 Declining Growth Pattern',
                    'description': 'Recent growth rates are below expected patterns.',
                    'action': 'Immediate medical assessment recommended to identify underlying causes.'
                })
            
            # Ensure exactly 3 recommendations for each category
            height_recommendations = height_recommendations[:3]
            weight_recommendations = weight_recommendations[:3]
            
            # Store both sets of recommendations
            analysis['height_recommendations'] = height_recommendations
            analysis['weight_recommendations'] = weight_recommendations
            analysis['recommendations'] = height_recommendations + weight_recommendations
            
            return analysis
            
        except Exception as e:
            return {"error": f"Analysis failed: {str(e)}"}
    
    def _analyze_growth_trend(self, weight_rate, height_rate, age_months):
        """Analyze growth trend based on rates"""
        try:
            # Expected rates based on age (simplified)
            if age_months < 12:
                expected_weight_rate = 0.5  # kg/month
                expected_height_rate = 2.5  # cm/month
            elif age_months < 24:
                expected_weight_rate = 0.3
                expected_height_rate = 1.5
            else:
                expected_weight_rate = 0.2
                expected_height_rate = 1.0
            
            weight_ratio = weight_rate / expected_weight_rate if expected_weight_rate > 0 else 1
            height_ratio = height_rate / expected_height_rate if expected_height_rate > 0 else 1
            
            avg_ratio = (weight_ratio + height_ratio) / 2
            
            if avg_ratio < 0.7:
                return 'declining'
            elif avg_ratio < 0.9:
                return 'slow'
            elif avg_ratio > 1.3:
                return 'rapid'
            else:
                return 'normal'
                
        except:
            return 'unknown'
    
    def _assess_risks(self, weight_percentile, height_percentile, trends):
        """Assess health risks based on growth data"""
        risks = {
            'overall_risk': 'low',
            'risk_factors': [],
            'concerns': []
        }
        
        # Weight-related risks
        if weight_percentile < 5:
            risks['risk_factors'].append('severe_underweight')
            risks['concerns'].append('Malnutrition risk')
            risks['overall_risk'] = 'high'
        elif weight_percentile < 15:
            risks['risk_factors'].append('underweight')
            risks['concerns'].append('Mild malnutrition risk')
            if risks['overall_risk'] == 'low':
                risks['overall_risk'] = 'medium'
        elif weight_percentile > 95:
            risks['risk_factors'].append('overweight')
            risks['concerns'].append('Obesity risk')
            risks['overall_risk'] = 'medium'
        
        # Height-related risks
        if height_percentile < 5:
            risks['risk_factors'].append('severe_stunting')
            risks['concerns'].append('Severe growth impairment')
            risks['overall_risk'] = 'high'
        elif height_percentile < 15:
            risks['risk_factors'].append('mild_stunting')
            risks['concerns'].append('Mild growth impairment')
            if risks['overall_risk'] == 'low':
                risks['overall_risk'] = 'medium'
        
        # Trend-related risks
        if trends.get('growth_trend') == 'declining':
            risks['risk_factors'].append('declining_growth')
            risks['concerns'].append('Growth regression detected')
            risks['overall_risk'] = 'high'
        
        return risks
    
    def _calculate_percentile(self, value, standards, age_months):
        """Calculate percentile for a given value against WHO standards"""
        try:
            # Find the closest age standard
            age_keys = sorted(standards.keys())
            closest_age = min(age_keys, key=lambda x: abs(x - age_months))
            
            standard_value = standards[closest_age]
            
            # Simple percentile calculation (in reality, this would use more complex WHO percentile curves)
            if value < standard_value * 0.8:
                return 3
            elif value < standard_value * 0.9:
                return 15
            elif value < standard_value * 1.1:
                return 50
            elif value < standard_value * 1.2:
                return 85
            else:
                return 97
                
        except:
            return 50  # Default to 50th percentile if calculation fails
    
    def generate_chart_data(self, growth_records_data, gender):
        """Generate chart data with WHO comparison and ML predictions"""
        if not growth_records_data:
            return {}
        
        try:
            chart_data = {
                'dates': [],
                'weights': [],
                'heights': [],
                'who_weights': [],
                'who_heights': [],
                'weight_percentiles': [],
                'height_percentiles': [],
                'predicted_weights': [],
                'predicted_heights': []
            }
            
            # Convert to DataFrame
            df = pd.DataFrame(growth_records_data)
            df['age_months'] = pd.to_datetime(df['record_date']).apply(
                lambda x: (x - pd.to_datetime(df['birth_date'].iloc[0])).days / 30.44
            )
            
            gender = gender.lower()
            
            # Sort by date to ensure proper order
            df = df.sort_values('record_date')
            
            for _, row in df.iterrows():
                age = int(row['age_months'])
                
                chart_data['dates'].append(row['record_date'])
                chart_data['weights'].append(row['weight'])
                chart_data['heights'].append(row['height'])
                
                # Get WHO standards
                if gender in self.who_standards:
                    who_weight = self._get_who_standard(self.who_standards[gender]['weight'], age)
                    who_height = self._get_who_standard(self.who_standards[gender]['height'], age)
                    
                    chart_data['who_weights'].append(who_weight)
                    chart_data['who_heights'].append(who_height)
                    
                    # Calculate percentiles
                    weight_p = self._calculate_percentile(row['weight'], self.who_standards[gender]['weight'], age)
                    height_p = self._calculate_percentile(row['height'], self.who_standards[gender]['height'], age)
                    
                    chart_data['weight_percentiles'].append(weight_p)
                    chart_data['height_percentiles'].append(height_p)
            
            # Generate predictions for next 6 months
            try:
                if hasattr(self, 'weight_model') and hasattr(self, 'height_model') and len(df) >= 3:
                    last_age = df['age_months'].max()
                    last_date = pd.to_datetime(df['record_date'].iloc[-1])
                    
                    # Generate future dates (monthly predictions)
                    future_dates = []
                    for i in range(1, 7):
                        pred_date = (last_date + pd.DateOffset(months=i)).strftime('%Y-%m-%d')
                        future_dates.append(pred_date)
                    
                    # Extend chart data with future dates
                    chart_data['dates'].extend(future_dates)
                    
                    # Extend WHO standards for future dates
                    for i in range(1, 7):
                        pred_age = last_age + i
                        chart_data['who_weights'].append(self._get_who_standard(self.who_standards[gender]['weight'], int(pred_age)))
                        chart_data['who_heights'].append(self._get_who_standard(self.who_standards[gender]['height'], int(pred_age)))
                    
                    # Generate ML predictions
                    future_ages = [[last_age + i] for i in range(1, 7)]
                    predicted_weights = self.weight_model.predict(future_ages)
                    predicted_heights = self.height_model.predict(future_ages)
                    
                    # Fill actual data with None for future periods
                    chart_data['weights'].extend([None] * 6)
                    chart_data['heights'].extend([None] * 6)
                    
                    # Add predictions - align with actual data points
                    actual_data_length = len(chart_data['weights']) - 6  # Subtract the 6 None values we added
                    chart_data['predicted_weights'] = [None] * actual_data_length + list(predicted_weights)
                    chart_data['predicted_heights'] = [None] * actual_data_length + list(predicted_heights)
                    
                    print(f"DEBUG: Generated {len(predicted_weights)} weight predictions and {len(predicted_heights)} height predictions")
                else:
                    print(f"DEBUG: ML models not available or insufficient data (need >=3 records, have {len(df)})")
                    # Fill with None if no predictions available
                    chart_data['predicted_weights'] = [None] * len(chart_data['dates'])
                    chart_data['predicted_heights'] = [None] * len(chart_data['dates'])
                    
            except Exception as e:
                print(f"DEBUG: Prediction generation failed: {e}")
                # Fill with None if prediction fails
                chart_data['predicted_weights'] = [None] * len(chart_data['dates'])
                chart_data['predicted_heights'] = [None] * len(chart_data['dates'])
        
            return chart_data
            
        except Exception as e:
            print(f"DEBUG: Chart data generation failed: {e}")
            return {"error": f"Chart data generation failed: {str(e)}"}
    
    def _get_age_in_months(self, birth_date, measurement_date):
        """Calculate age in months from birth date"""
        from datetime import datetime
        birth = datetime.strptime(birth_date, '%Y-%m-%d')
        measure = datetime.strptime(measurement_date, '%Y-%m-%d')
        return (measure.year - birth.year) * 12 + (measure.month - birth.month)
    
    def _get_who_standard(self, standards, age_months):
        """Get WHO standard value for a specific age"""
        try:
            age_keys = sorted(standards.keys())
            closest_age = min(age_keys, key=lambda x: abs(x - age_months))
            return standards[closest_age]
        except:
            return 0

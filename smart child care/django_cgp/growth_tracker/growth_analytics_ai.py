import numpy as np
import pandas as pd
from datetime import datetime, date, timedelta
from django.utils import timezone
from django.db.models import Avg, Count, Q
from .models import Child, GrowthRecord, MedicalReport
import json

# Optional ML imports
try:
    from sklearn.preprocessing import StandardScaler
    from scipy import stats
    SCIKIT_AVAILABLE = True
    SCIPY_AVAILABLE = True
except ImportError:
    SCIKIT_AVAILABLE = False
    SCIPY_AVAILABLE = False
    print("Warning: ML libraries not available. Using basic statistical methods only.")

import warnings
warnings.filterwarnings('ignore')


class GrowthChartsAnalyticsAI:
    """AI-powered growth charts and analytics with WHO percentile comparison"""
    
    def __init__(self):
        self.who_standards = self._load_who_growth_standards()
        self.percentile_bands = [3, 15, 50, 85, 97]
        self.risk_thresholds = {
            'severe_underweight': 3,
            'underweight': 15,
            'overweight': 85,
            'obese': 97
        }
        
        # Initialize scaler if available
        if SCIKIT_AVAILABLE:
            self.scaler = StandardScaler()
        else:
            self.scaler = None
        
    def _load_who_growth_standards(self):
        """Load WHO growth standards for boys and girls"""
        # Simplified WHO standards - in production, load from official WHO data files
        return {
            'boys': {
                'weight_for_age': {
                    # Age in months: [3rd, 15th, 50th, 85th, 97th] percentiles in kg
                    0: [2.5, 2.9, 3.3, 3.7, 4.2],
                    1: [3.4, 3.9, 4.5, 5.1, 5.8],
                    3: [4.9, 5.7, 6.4, 7.2, 8.0],
                    6: [6.4, 7.1, 7.9, 8.8, 9.8],
                    9: [7.5, 8.2, 9.2, 10.2, 11.3],
                    12: [8.3, 9.1, 10.2, 11.3, 12.5],
                    18: [9.6, 10.5, 11.8, 13.0, 14.3],
                    24: [10.8, 11.8, 13.2, 14.8, 16.3],
                    36: [12.7, 13.9, 15.7, 17.7, 19.7],
                    48: [14.1, 15.4, 17.5, 19.8, 22.2],
                    60: [15.3, 16.8, 19.2, 21.7, 24.5]
                },
                'height_for_age': {
                    # Age in months: [3rd, 15th, 50th, 85th, 97th] percentiles in cm
                    0: [46.1, 47.5, 49.9, 52.3, 53.7],
                    1: [51.2, 52.8, 55.3, 57.8, 59.4],
                    3: [56.5, 58.4, 61.1, 63.8, 65.7],
                    6: [62.0, 64.1, 67.6, 71.1, 73.3],
                    9: [66.7, 69.0, 72.8, 76.5, 78.9],
                    12: [71.0, 73.4, 77.5, 81.7, 84.2],
                    18: [76.9, 79.6, 84.1, 88.7, 91.5],
                    24: [81.7, 84.8, 89.9, 95.1, 98.3],
                    36: [89.0, 92.6, 98.3, 104.1, 107.8],
                    48: [95.1, 99.1, 105.3, 111.7, 115.7],
                    60: [100.7, 105.0, 111.5, 118.5, 122.8]
                },
                'bmi_for_age': {
                    # Age in months: [3rd, 15th, 50th, 85th, 97th] percentiles
                    0: [11.8, 12.6, 13.4, 14.3, 15.1],
                    1: [13.5, 14.4, 15.4, 16.5, 17.5],
                    3: [15.0, 16.0, 17.2, 18.4, 19.6],
                    6: [15.9, 16.9, 18.2, 19.5, 20.8],
                    9: [16.2, 17.2, 18.6, 20.0, 21.4],
                    12: [16.3, 17.3, 18.8, 20.3, 21.8],
                    18: [16.1, 17.2, 18.8, 20.5, 22.1],
                    24: [15.7, 16.8, 18.4, 20.2, 21.9],
                    36: [15.2, 16.3, 18.0, 19.8, 21.6],
                    48: [14.8, 15.9, 17.6, 19.5, 21.3],
                    60: [14.4, 15.5, 17.2, 19.1, 21.0]
                }
            },
            'girls': {
                'weight_for_age': {
                    0: [2.4, 2.8, 3.2, 3.6, 4.0],
                    1: [3.2, 3.6, 4.2, 4.8, 5.4],
                    3: [4.5, 5.2, 5.9, 6.6, 7.3],
                    6: [5.8, 6.5, 7.3, 8.2, 9.1],
                    9: [6.8, 7.6, 8.5, 9.6, 10.7],
                    12: [7.6, 8.4, 9.5, 10.6, 11.8],
                    18: [8.9, 9.8, 11.0, 12.3, 13.7],
                    24: [10.2, 11.2, 12.6, 14.1, 15.8],
                    36: [12.1, 13.3, 15.0, 16.9, 19.0],
                    48: [13.6, 15.0, 16.9, 19.2, 21.6],
                    60: [14.8, 16.3, 18.5, 21.1, 23.9]
                },
                'height_for_age': {
                    0: [45.4, 46.8, 49.1, 51.5, 53.0],
                    1: [50.0, 51.5, 54.0, 56.5, 58.1],
                    3: [55.3, 57.1, 59.8, 62.5, 64.3],
                    6: [60.6, 62.5, 66.0, 69.5, 71.6],
                    9: [65.2, 67.3, 70.9, 74.5, 76.8],
                    12: [69.2, 71.5, 75.3, 79.1, 81.5],
                    18: [75.0, 77.5, 81.7, 85.9, 88.6],
                    24: [79.7, 82.5, 87.1, 91.8, 94.8],
                    36: [86.8, 90.2, 95.1, 100.3, 103.8],
                    48: [92.8, 96.4, 101.6, 107.0, 110.6],
                    60: [98.2, 102.0, 107.4, 113.2, 117.0]
                },
                'bmi_for_age': {
                    0: [11.6, 12.4, 13.3, 14.2, 15.0],
                    1: [13.2, 14.1, 15.2, 16.2, 17.2],
                    3: [14.7, 15.7, 17.0, 18.3, 19.5],
                    6: [15.6, 16.6, 18.0, 19.4, 20.7],
                    9: [15.9, 17.0, 18.5, 20.0, 21.4],
                    12: [16.1, 17.2, 18.8, 20.4, 21.9],
                    18: [15.8, 17.0, 18.7, 20.4, 22.0],
                    24: [15.4, 16.6, 18.3, 20.1, 21.8],
                    36: [14.9, 16.1, 17.8, 19.7, 21.5],
                    48: [14.5, 15.7, 17.4, 19.3, 21.2],
                    60: [14.1, 15.3, 17.0, 19.0, 20.9]
                }
            }
        }
    
    def generate_growth_analysis(self, child):
        """Generate comprehensive growth analysis with WHO comparison"""
        growth_records = GrowthRecord.objects.filter(child=child).order_by('record_date')
        
        if not growth_records.exists():
            return {
                'status': 'no_data',
                'message': 'No growth records found for analysis',
                'recommendations': ['Start recording regular growth measurements']
            }
        
        # Analyze each measurement
        measurements_analysis = []
        for record in growth_records:
            age_months = self._calculate_age_in_months(child.dob, record.record_date)
            analysis = self._analyze_single_measurement(record, age_months, child.gender)
            measurements_analysis.append(analysis)
        
        # Generate trend analysis
        trend_analysis = self._analyze_growth_trends(measurements_analysis)
        
        # Generate percentile trajectory
        percentile_trajectory = self._generate_percentile_trajectory(measurements_analysis)
        
        # Risk assessment
        risk_assessment = self._assess_growth_risks(measurements_analysis, trend_analysis)
        
        # Visual data for charts
        chart_data = self._prepare_chart_data(measurements_analysis, child)
        
        return {
            'status': 'analyzed',
            'child_info': {
                'name': child.child_name,
                'gender': child.gender,
                'current_age_months': child.get_age_in_months()
            },
            'measurements': measurements_analysis,
            'trend_analysis': trend_analysis,
            'percentile_trajectory': percentile_trajectory,
            'risk_assessment': risk_assessment,
            'chart_data': chart_data,
            'recommendations': self._generate_growth_recommendations(risk_assessment, trend_analysis),
            'next_actions': self._generate_next_growth_actions(measurements_analysis, risk_assessment)
        }
    
    def _calculate_age_in_months(self, dob, measurement_date):
        """Calculate age in months from birth date"""
        return (measurement_date.year - dob.year) * 12 + (measurement_date.month - dob.month)
    
    def _analyze_single_measurement(self, record, age_months, gender):
        """Analyze a single growth measurement against WHO standards"""
        gender_key = gender.lower()
        
        # Get WHO standards for this age and gender
        weight_standards = self._get_who_standard_for_age(gender_key, 'weight_for_age', age_months)
        height_standards = self._get_who_standard_for_age(gender_key, 'height_for_age', age_months)
        bmi_standards = self._get_who_standard_for_age(gender_key, 'bmi_for_age', age_months)
        
        # Calculate percentiles
        weight_percentile = self._calculate_percentile(float(record.weight), weight_standards)
        height_percentile = self._calculate_percentile(float(record.height), height_standards)
        
        # Calculate BMI
        height_m = float(record.height) / 100
        bmi = float(record.weight) / (height_m ** 2)
        bmi_percentile = self._calculate_percentile(bmi, bmi_standards)
        
        # Determine zones
        weight_zone = self._determine_growth_zone(weight_percentile)
        height_zone = self._determine_growth_zone(height_percentile)
        bmi_zone = self._determine_growth_zone(bmi_percentile)
        
        return {
            'date': record.record_date.strftime('%Y-%m-%d'),
            'age_months': age_months,
            'measurements': {
                'weight': float(record.weight),
                'height': float(record.height),
                'bmi': round(bmi, 2)
            },
            'percentiles': {
                'weight': weight_percentile,
                'height': height_percentile,
                'bmi': bmi_percentile
            },
            'zones': {
                'weight': weight_zone,
                'height': height_zone,
                'bmi': bmi_zone
            },
            'who_comparison': {
                'weight_status': self._interpret_percentile(weight_percentile, 'weight'),
                'height_status': self._interpret_percentile(height_percentile, 'height'),
                'bmi_status': self._interpret_percentile(bmi_percentile, 'bmi')
            }
        }
    
    def _get_who_standard_for_age(self, gender, measurement_type, age_months):
        """Get WHO standard values for specific age"""
        # Find closest age in WHO standards
        available_ages = list(self.who_standards[gender][measurement_type].keys())
        closest_age = min(available_ages, key=lambda x: abs(x - age_months))
        
        return self.who_standards[gender][measurement_type][closest_age]
    
    def _calculate_percentile(self, value, standards):
        """Calculate percentile for a given value against WHO standards"""
        if not standards or len(standards) != 5:
            return 50  # Default to 50th percentile
        
        percentiles = [3, 15, 50, 85, 97]
        
        # Find which percentile range the value falls into
        if value <= standards[0]:
            return 3
        elif value <= standards[1]:
            # Interpolate between 3rd and 15th percentile
            return self._interpolate_percentile(value, standards[0], standards[1], 3, 15)
        elif value <= standards[2]:
            # Interpolate between 15th and 50th percentile
            return self._interpolate_percentile(value, standards[1], standards[2], 15, 50)
        elif value <= standards[3]:
            # Interpolate between 50th and 85th percentile
            return self._interpolate_percentile(value, standards[2], standards[3], 50, 85)
        elif value <= standards[4]:
            # Interpolate between 85th and 97th percentile
            return self._interpolate_percentile(value, standards[3], standards[4], 85, 97)
        else:
            return 97
    
    def _interpolate_percentile(self, value, lower_std, upper_std, lower_pct, upper_pct):
        """Linear interpolation between percentile ranges"""
        if upper_std == lower_std:
            return lower_pct
        
        ratio = (value - lower_std) / (upper_std - lower_std)
        return lower_pct + ratio * (upper_pct - lower_pct)
    
    def _determine_growth_zone(self, percentile):
        """Determine growth zone based on percentile"""
        if percentile < 3:
            return 'red'  # Severely undergrown - needs medical attention
        elif percentile < 15:
            return 'yellow'  # Undergrown - needs monitoring
        elif percentile <= 85:
            return 'green'  # Normal range
        elif percentile <= 97:
            return 'yellow'  # Overweight risk - needs monitoring
        else:
            return 'red'  # Obese - needs medical attention
    
    def _interpret_percentile(self, percentile, measurement_type):
        """Interpret percentile in human-readable terms"""
        if percentile < 3:
            return f"Severely {self._get_adjective(measurement_type, 'low')} - Medical review recommended"
        elif percentile < 15:
            return f"{self._get_adjective(measurement_type, 'low')} - Monitor closely"
        elif percentile <= 85:
            return "Normal range - Healthy growth"
        elif percentile <= 97:
            return f"{self._get_adjective(measurement_type, 'high')} - Monitor diet"
        else:
            return f"Obese - Medical consultation recommended"
    
    def _get_adjective(self, measurement_type, level):
        """Get appropriate adjective for measurement type"""
        adjectives = {
            'weight': {'low': 'underweight', 'high': 'overweight'},
            'height': {'low': 'short', 'high': 'tall'},
            'bmi': {'low': 'underweight', 'high': 'overweight'}
        }
        return adjectives.get(measurement_type, {}).get(level, 'abnormal')
    
    def _analyze_growth_trends(self, measurements_analysis):
        """Analyze growth trends over time"""
        if len(measurements_analysis) < 2:
            return {
                'status': 'insufficient_data',
                'message': 'Need at least 2 measurements for trend analysis'
            }
        
        # Extract percentile data
        weight_percentiles = [m['percentiles']['weight'] for m in measurements_analysis]
        height_percentiles = [m['percentiles']['height'] for m in measurements_analysis]
        bmi_percentiles = [m['percentiles']['bmi'] for m in measurements_analysis]
        
        # Calculate trends
        weight_trend = self._calculate_trend(weight_percentiles)
        height_trend = self._calculate_trend(height_percentiles)
        bmi_trend = self._calculate_trend(bmi_percentiles)
        
        # Detect concerning patterns
        concerning_patterns = self._detect_concerning_patterns(measurements_analysis)
        
        return {
            'status': 'analyzed',
            'trends': {
                'weight': weight_trend,
                'height': height_trend,
                'bmi': bmi_trend
            },
            'patterns': {
                'weight_velocity': self._calculate_growth_velocity(measurements_analysis, 'weight'),
                'height_velocity': self._calculate_growth_velocity(measurements_analysis, 'height'),
                'concerning_patterns': concerning_patterns
            },
            'trajectory': self._analyze_percentile_trajectory(measurements_analysis)
        }
    
    def _calculate_trend(self, values):
        """Calculate trend direction and magnitude"""
        if len(values) < 2:
            return {'direction': 'stable', 'magnitude': 0}
        
        # Simple linear regression
        x = list(range(len(values)))
        slope = np.polyfit(x, values, 1)[0]
        
        if abs(slope) < 0.5:
            direction = 'stable'
        elif slope > 0:
            direction = 'increasing'
        else:
            direction = 'decreasing'
        
        return {
            'direction': direction,
            'magnitude': abs(slope),
            'slope': slope
        }
    
    def _detect_concerning_patterns(self, measurements_analysis):
        """Detect concerning growth patterns"""
        patterns = []
        
        for i in range(1, len(measurements_analysis)):
            current = measurements_analysis[i]
            previous = measurements_analysis[i-1]
            
            # Check for significant percentile drops
            weight_drop = previous['percentiles']['weight'] - current['percentiles']['weight']
            height_drop = previous['percentiles']['height'] - current['percentiles']['height']
            
            if weight_drop > 15:  # Dropped more than 15 percentiles
                patterns.append({
                    'type': 'significant_weight_drop',
                    'severity': 'high' if weight_drop > 25 else 'medium',
                    'description': f"Weight percentile dropped by {weight_drop:.1f} points",
                    'timeframe': f"{previous['date']} to {current['date']}"
                })
            
            if height_drop > 15:  # Dropped more than 15 percentiles
                patterns.append({
                    'type': 'significant_height_drop',
                    'severity': 'high' if height_drop > 25 else 'medium',
                    'description': f"Height percentile dropped by {height_drop:.1f} points",
                    'timeframe': f"{previous['date']} to {current['date']}"
                })
        
        return patterns
    
    def _calculate_growth_velocity(self, measurements_analysis, measurement_type):
        """Calculate growth velocity (change per month)"""
        if len(measurements_analysis) < 2:
            return {'velocity': 0, 'status': 'insufficient_data'}
        
        first = measurements_analysis[0]
        last = measurements_analysis[-1]
        
        # Calculate time difference in months
        months_diff = last['age_months'] - first['age_months']
        
        if months_diff == 0:
            return {'velocity': 0, 'status': 'no_time_elapsed'}
        
        # Calculate value change
        if measurement_type == 'weight':
            value_change = last['measurements']['weight'] - first['measurements']['weight']
        elif measurement_type == 'height':
            value_change = last['measurements']['height'] - first['measurements']['height']
        else:
            return {'velocity': 0, 'status': 'invalid_measurement'}
        
        velocity = value_change / months_diff
        
        return {
            'velocity': velocity,
            'unit': 'kg/month' if measurement_type == 'weight' else 'cm/month',
            'timeframe_months': months_diff,
            'status': 'calculated'
        }
    
    def _analyze_percentile_trajectory(self, measurements_analysis):
        """Analyze percentile trajectory over time"""
        trajectories = {
            'weight': [],
            'height': [],
            'bmi': []
        }
        
        for measurement in measurements_analysis:
            trajectories['weight'].append(measurement['percentiles']['weight'])
            trajectories['height'].append(measurement['percentiles']['height'])
            trajectories['bmi'].append(measurement['percentiles']['bmi'])
        
        # Determine trajectory patterns
        trajectory_patterns = {}
        for measurement_type, values in trajectories.items():
            if len(values) >= 3:
                pattern = self._classify_trajectory_pattern(values)
                trajectory_patterns[measurement_type] = pattern
            else:
                trajectory_patterns[measurement_type] = 'insufficient_data'
        
        return trajectory_patterns
    
    def _classify_trajectory_pattern(self, percentile_values):
        """Classify the pattern of percentile changes"""
        if len(percentile_values) < 3:
            return 'insufficient_data'
        
        # Calculate overall trend
        start_avg = np.mean(percentile_values[:2])
        end_avg = np.mean(percentile_values[-2:])
        
        overall_change = end_avg - start_avg
        
        # Check for stability
        variance = np.var(percentile_values)
        
        if variance < 25 and abs(overall_change) < 5:
            return 'stable'
        elif overall_change > 10:
            return 'accelerating'
        elif overall_change < -10:
            return 'decelerating'
        elif variance > 100:
            return 'fluctuating'
        else:
            return 'variable'
    
    def _generate_percentile_trajectory(self, measurements_analysis):
        """Generate percentile trajectory data for visualization"""
        trajectory = {
            'dates': [],
            'age_months': [],
            'weight_percentiles': [],
            'height_percentiles': [],
            'bmi_percentiles': [],
            'who_bands': {
                '3rd': [],
                '15th': [],
                '50th': [],
                '85th': [],
                '97th': []
            }
        }
        
        for measurement in measurements_analysis:
            trajectory['dates'].append(measurement['date'])
            trajectory['age_months'].append(measurement['age_months'])
            trajectory['weight_percentiles'].append(measurement['percentiles']['weight'])
            trajectory['height_percentiles'].append(measurement['percentiles']['height'])
            trajectory['bmi_percentiles'].append(measurement['percentiles']['bmi'])
            
            # Add WHO reference bands (simplified - would use actual WHO curves)
            trajectory['who_bands']['3rd'].append(3)
            trajectory['who_bands']['15th'].append(15)
            trajectory['who_bands']['50th'].append(50)
            trajectory['who_bands']['85th'].append(85)
            trajectory['who_bands']['97th'].append(97)
        
        return trajectory
    
    def _assess_growth_risks(self, measurements_analysis, trend_analysis):
        """Assess growth risks based on measurements and trends"""
        risks = []
        risk_score = 0
        
        latest_measurement = measurements_analysis[-1]
        
        # Check current percentile risks
        if latest_measurement['zones']['weight'] == 'red':
            risks.append({
                'type': 'current_weight_risk',
                'severity': 'high',
                'description': latest_measurement['who_comparison']['weight_status'],
                'percentile': latest_measurement['percentiles']['weight']
            })
            risk_score += 0.3
        
        if latest_measurement['zones']['height'] == 'red':
            risks.append({
                'type': 'current_height_risk',
                'severity': 'high',
                'description': latest_measurement['who_comparison']['height_status'],
                'percentile': latest_measurement['percentiles']['height']
            })
            risk_score += 0.3
        
        # Check trend risks
        if trend_analysis.get('status') == 'analyzed':
            concerning_patterns = trend_analysis.get('patterns', {}).get('concerning_patterns', [])
            for pattern in concerning_patterns:
                risks.append({
                    'type': f'trend_{pattern["type"]}',
                    'severity': pattern['severity'],
                    'description': pattern['description'],
                    'timeframe': pattern['timeframe']
                })
                risk_score += 0.2 if pattern['severity'] == 'high' else 0.1
        
        # Check velocity risks
        weight_velocity = trend_analysis.get('patterns', {}).get('weight_velocity', {})
        if weight_velocity.get('velocity', 0) < 0:
            risks.append({
                'type': 'negative_weight_velocity',
                'severity': 'medium',
                'description': f"Weight loss detected: {abs(weight_velocity['velocity']):.2f} kg/month",
                'velocity': weight_velocity['velocity']
            })
            risk_score += 0.2
        
        # Determine overall risk level
        risk_level = self._classify_overall_risk_level(risk_score)
        
        return {
            'risk_score': min(risk_score, 1.0),
            'risk_level': risk_level,
            'identified_risks': risks,
            'risk_factors': self._identify_risk_factors(measurements_analysis),
            'urgency': self._determine_urgency(risk_level, risks)
        }
    
    def _classify_overall_risk_level(self, risk_score):
        """Classify overall risk level"""
        if risk_score >= 0.8:
            return 'critical'
        elif risk_score >= 0.6:
            return 'high'
        elif risk_score >= 0.4:
            return 'moderate'
        elif risk_score >= 0.2:
            return 'low'
        else:
            return 'minimal'
    
    def _identify_risk_factors(self, measurements_analysis):
        """Identify potential risk factors"""
        factors = []
        
        # Check measurement frequency
        if len(measurements_analysis) < 3:
            factors.append({
                'type': 'insufficient_measurements',
                'description': 'Limited measurement frequency affects accuracy'
            })
        
        # Check for irregular intervals
        if len(measurements_analysis) >= 3:
            intervals = []
            for i in range(1, len(measurements_analysis)):
                months_diff = measurements_analysis[i]['age_months'] - measurements_analysis[i-1]['age_months']
                intervals.append(months_diff)
            
            if max(intervals) - min(intervals) > 6:  # More than 6 months variation
                factors.append({
                    'type': 'irregular_intervals',
                    'description': 'Irregular measurement intervals affect trend analysis'
                })
        
        return factors
    
    def _determine_urgency(self, risk_level, risks):
        """Determine urgency level for medical consultation"""
        high_severity_risks = [r for r in risks if r.get('severity') == 'high']
        
        if risk_level == 'critical' or len(high_severity_risks) > 0:
            return 'immediate'
        elif risk_level == 'high':
            return 'within_week'
        elif risk_level == 'moderate':
            return 'within_month'
        else:
            return 'routine'
    
    def _prepare_chart_data(self, measurements_analysis, child):
        """Prepare data for dynamic growth charts"""
        chart_data = {
            'child': {
                'name': child.child_name,
                'gender': child.gender
            },
            'measurements': [],
            'who_curves': {
                'weight': self._generate_who_curve_data('weight_for_age', child.gender),
                'height': self._generate_who_curve_data('height_for_age', child.gender),
                'bmi': self._generate_who_curve_data('bmi_for_age', child.gender)
            },
            'zones': {
                'green': {'min': 15, 'max': 85},
                'yellow_low': {'min': 3, 'max': 15},
                'yellow_high': {'min': 85, 'max': 97},
                'red_low': {'min': 0, 'max': 3},
                'red_high': {'min': 97, 'max': 100}
            }
        }
        
        for measurement in measurements_analysis:
            chart_data['measurements'].append({
                'date': measurement['date'],
                'age_months': measurement['age_months'],
                'weight': {
                    'value': measurement['measurements']['weight'],
                    'percentile': measurement['percentiles']['weight'],
                    'zone': measurement['zones']['weight']
                },
                'height': {
                    'value': measurement['measurements']['height'],
                    'percentile': measurement['percentiles']['height'],
                    'zone': measurement['zones']['height']
                },
                'bmi': {
                    'value': measurement['measurements']['bmi'],
                    'percentile': measurement['percentiles']['bmi'],
                    'zone': measurement['zones']['bmi']
                }
            })
        
        return chart_data
    
    def _generate_who_curve_data(self, measurement_type, gender):
        """Generate WHO curve data for chart visualization"""
        gender_key = gender.lower()
        standards = self.who_standards[gender_key][measurement_type]
        
        curve_data = {
            'ages': list(standards.keys()),
            'percentiles': {
                '3rd': [values[0] for values in standards.values()],
                '15th': [values[1] for values in standards.values()],
                '50th': [values[2] for values in standards.values()],
                '85th': [values[3] for values in standards.values()],
                '97th': [values[4] for values in standards.values()]
            }
        }
        
        return curve_data
    
    def _generate_growth_recommendations(self, risk_assessment, trend_analysis):
        """Generate personalized growth recommendations"""
        recommendations = []
        risk_level = risk_assessment['risk_level']
        
        if risk_level == 'critical':
            recommendations.extend([
                "Immediate pediatric consultation required",
                "Comprehensive medical evaluation recommended",
                "Possible nutritional intervention needed",
                "Monitor growth weekly until stable"
            ])
        elif risk_level == 'high':
            recommendations.extend([
                "Pediatric consultation within 1 week",
                "Review nutritional intake",
                "Consider specialist referral if needed",
                "Increase measurement frequency to bi-weekly"
            ])
        elif risk_level == 'moderate':
            recommendations.extend([
                "Schedule routine pediatric check-up",
                "Monitor growth trends closely",
                "Ensure balanced nutrition",
                "Monthly measurements recommended"
            ])
        else:
            recommendations.extend([
                "Continue current healthy practices",
                "Maintain regular measurement schedule",
                "Routine pediatric follow-ups"
            ])
        
        # Add specific recommendations based on identified risks
        for risk in risk_assessment['identified_risks']:
            if 'weight' in risk['type']:
                recommendations.append("Focus on nutrition and feeding practices")
            elif 'height' in risk['type']:
                recommendations.append("Monitor for potential developmental issues")
            elif 'velocity' in risk['type']:
                recommendations.append("Investigate causes of growth velocity changes")
        
        return recommendations
    
    def _generate_next_growth_actions(self, measurements_analysis, risk_assessment):
        """Generate next action items for growth monitoring"""
        actions = []
        
        # Next measurement recommendation
        last_measurement = measurements_analysis[-1]
        age_months = last_measurement['age_months']
        
        if age_months <= 12:
            next_measurement_days = 30  # Monthly for infants
        elif age_months <= 24:
            next_measurement_days = 60  # Bi-monthly for toddlers
        else:
            next_measurement_days = 90  # Quarterly for older children
        
        next_measurement_date = timezone.now().date() + timedelta(days=next_measurement_days)
        
        actions.append({
            'action': 'Schedule next growth measurement',
            'target_date': next_measurement_date,
            'priority': 'high' if risk_assessment['risk_level'] in ['critical', 'high'] else 'medium',
            'details': f"Measure height, weight, and calculate BMI"
        })
        
        # Medical consultation if needed
        if risk_assessment['urgency'] in ['immediate', 'within_week']:
            actions.append({
                'action': 'Schedule pediatric consultation',
                'target_date': timezone.now().date() + timedelta(days=7),
                'priority': 'critical',
                'details': f"Urgency: {risk_assessment['urgency']}"
            })
        
        # Nutrition review
        if any('weight' in risk['type'] for risk in risk_assessment['identified_risks']):
            actions.append({
                'action': 'Nutrition assessment',
                'target_date': timezone.now().date() + timedelta(days=14),
                'priority': 'high',
                'details': 'Review dietary intake and feeding patterns'
            })
        
        return actions

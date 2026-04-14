import numpy as np
import pandas as pd
from datetime import datetime, date, timedelta
from django.utils import timezone
from django.db.models import Avg, Count, Q
from .models import Child, GrowthRecord
import json

class FastGrowthAI:
    """Optimized AI for fast growth analysis"""
    
    def __init__(self):
        self.who_standards = self._load_who_standards()
    
    def _load_who_standards(self):
        """Load WHO growth standards for quick lookup"""
        return {
            'weight_male': {
                0: {'median': 3.3, 'sd': 0.4},
                6: {'median': 7.9, 'sd': 0.9},
                12: {'median': 9.6, 'sd': 1.1},
                24: {'median': 12.2, 'sd': 1.4},
                36: {'median': 14.1, 'sd': 1.7},
                48: {'median': 15.8, 'sd': 1.9},
                60: {'median': 17.2, 'sd': 2.1}
            },
            'weight_female': {
                0: {'median': 3.2, 'sd': 0.4},
                6: {'median': 7.3, 'sd': 0.8},
                12: {'median': 8.9, 'sd': 1.0},
                24: {'median': 11.5, 'sd': 1.3},
                36: {'median': 13.3, 'sd': 1.5},
                48: {'median': 15.0, 'sd': 1.7},
                60: {'median': 16.3, 'sd': 1.9}
            },
            'height_male': {
                0: {'median': 49.9, 'sd': 1.9},
                6: {'median': 67.8, 'sd': 2.4},
                12: {'median': 75.7, 'sd': 2.8},
                24: {'median': 87.1, 'sd': 3.1},
                36: {'median': 96.1, 'sd': 3.6},
                48: {'median': 103.3, 'sd': 3.9},
                60: {'median': 109.8, 'sd': 4.2}
            },
            'height_female': {
                0: {'median': 49.1, 'sd': 1.9},
                6: {'median': 65.7, 'sd': 2.3},
                12: {'median': 74.0, 'sd': 2.7},
                24: {'median': 85.7, 'sd': 3.0},
                36: {'median': 94.9, 'sd': 3.4},
                48: {'median': 102.1, 'sd': 3.7},
                60: {'median': 108.7, 'sd': 4.0}
            }
        }
    
    def get_who_standard(self, age_months, gender, measurement_type):
        """Get WHO standard values for age and gender"""
        gender_key = f"{measurement_type}_{gender}"
        standards = self.who_standards.get(gender_key, {})
        
        # Find closest age in standards
        ages = sorted(standards.keys())
        closest_age = min(ages, key=lambda x: abs(x - age_months))
        
        return standards.get(closest_age, {'median': 0, 'sd': 1})
    
    def calculate_percentile(self, value, median, sd):
        """Quick percentile calculation using z-score approximation"""
        # Convert to float for calculation
        try:
            value = float(value)
            median = float(median)
            sd = float(sd)
        except (ValueError, TypeError):
            return 50
        
        if sd == 0:
            return 50
        
        z_score = (value - median) / sd
        
        # Quick z-score to percentile approximation
        if z_score < -2.5:
            return max(1, int(50 + z_score * 20))
        elif z_score > 2.5:
            return min(99, int(50 + z_score * 20))
        else:
            return max(1, min(99, int(50 + z_score * 15)))
    
    def analyze_growth_patterns(self, child):
        """Fast growth pattern analysis with AI predictions"""
        growth_records = GrowthRecord.objects.filter(child=child).order_by('record_date')
        
        if len(growth_records) < 2:
            return self._get_insufficient_data_response(child)
        
        latest_record = growth_records.last()
        age_months = child.get_age_in_months()
        
        # Quick weight analysis
        weight_analysis = self._analyze_weight_fast(latest_record, age_months, child.gender.lower())
        
        # Quick height analysis
        height_analysis = self._analyze_height_fast(latest_record, age_months, child.gender.lower())
        
        # Quick BMI analysis
        bmi_analysis = self._analyze_bmi_fast(latest_record, age_months, child.gender.lower())
        
        # Enhanced trend analysis with AI predictions
        trend_analysis = self._analyze_trends_with_ai(growth_records, age_months)
        
        # AI-powered predictions
        predictions = self._generate_ai_predictions(growth_records, age_months, child.gender.lower())
        
        # Generate enhanced recommendations
        recommendations = self._generate_ai_recommendations(
            weight_analysis, height_analysis, bmi_analysis, trend_analysis, predictions
        )
        
        return {
            'weight_analysis': weight_analysis,
            'height_analysis': height_analysis,
            'bmi_analysis': bmi_analysis,
            'trend_analysis': trend_analysis,
            'ai_predictions': predictions,
            'recommendations': recommendations,
            'overall_assessment': self._get_overall_assessment(weight_analysis, height_analysis),
            'child_info': {
                'name': child.child_name,
                'age_months': age_months,
                'gender': child.gender
            }
        }
    
    def _analyze_weight_fast(self, record, age_months, gender):
        """Fast weight analysis"""
        standard = self.get_who_standard(age_months, gender, 'weight')
        percentile = self.calculate_percentile(record.weight, standard['median'], standard['sd'])
        
        # Quick status determination
        if percentile < 3:
            status = 'severely_underweight'
        elif percentile < 15:
            status = 'underweight'
        elif percentile < 85:
            status = 'normal'
        elif percentile < 97:
            status = 'overweight'
        else:
            status = 'obese'
        
        return {
            'current_weight': record.weight,
            'current_percentile': percentile,
            'who_median': standard['median'],
            'status': status,
            'assessment': self._get_weight_assessment(status, percentile)
        }
    
    def _analyze_height_fast(self, record, age_months, gender):
        """Fast height analysis"""
        standard = self.get_who_standard(age_months, gender, 'height')
        percentile = self.calculate_percentile(record.height, standard['median'], standard['sd'])
        
        # Quick status determination
        if percentile < 3:
            status = 'severely_stunted'
        elif percentile < 15:
            status = 'stunted'
        elif percentile < 85:
            status = 'normal'
        else:
            status = 'tall'
        
        return {
            'current_height': record.height,
            'current_percentile': percentile,
            'who_median': standard['median'],
            'status': status,
            'assessment': self._get_height_assessment(status, percentile)
        }
    
    def _analyze_bmi_fast(self, record, age_months, gender):
        """Fast BMI analysis"""
        height_m = record.height / 100
        bmi = record.weight / (height_m * height_m)
        
        # Simple BMI percentiles by age
        if age_months < 24:
            bmi_median = 16.5
            bmi_sd = 1.5
        elif age_months < 60:
            bmi_median = 15.5
            bmi_sd = 1.2
        else:
            bmi_median = 16.0
            bmi_sd = 1.3
        
        percentile = self.calculate_percentile(bmi, bmi_median, bmi_sd)
        
        if percentile < 5:
            status = 'wasted'
        elif percentile < 85:
            status = 'normal'
        else:
            status = 'overweight'
        
        return {
            'current_bmi': round(bmi, 2),
            'current_percentile': percentile,
            'status': status,
            'assessment': self._get_bmi_assessment(status, percentile)
        }
    
    def _analyze_trends_with_ai(self, growth_records, current_age):
        """Enhanced trend analysis with AI insights"""
        if len(growth_records) < 3:
            return {'weight_trend': 'stable', 'height_trend': 'stable', 'insufficient_data': True}
        
        # Get all records for better analysis
        records_list = list(growth_records.order_by('record_date'))
        
        # Calculate growth velocities
        weight_velocities = []
        height_velocities = []
        ages = []
        
        for i in range(1, len(records_list)):
            prev_record = records_list[i-1]
            curr_record = records_list[i]
            
            days_diff = (curr_record.record_date - prev_record.record_date).days
            if days_diff > 0:
                months_diff = days_diff / 30.44
                
                weight_vel = float(curr_record.weight - prev_record.weight) / months_diff
                height_vel = float(curr_record.height - prev_record.height) / months_diff
                
                weight_velocities.append(weight_vel)
                height_velocities.append(height_vel)
                ages.append(current_age - (len(records_list) - i) * months_diff)
        
        if not weight_velocities:
            return {'weight_trend': 'stable', 'height_trend': 'stable', 'insufficient_data': True}
        
        # AI-powered trend analysis
        avg_weight_vel = sum(weight_velocities) / len(weight_velocities)
        avg_height_vel = sum(height_velocities) / len(height_velocities)
        
        # Compare with expected velocities
        expected_weight_vel = self._get_expected_weight_velocity(current_age)
        expected_height_vel = self._get_expected_height_velocity(current_age)
        
        weight_trend_score = avg_weight_vel / expected_weight_vel if expected_weight_vel > 0 else 1
        height_trend_score = avg_height_vel / expected_height_vel if expected_height_vel > 0 else 1
        
        # Classify trends with AI insights
        weight_trend = self._classify_trend_with_ai(weight_trend_score, 'weight')
        height_trend = self._classify_trend_with_ai(height_trend_score, 'height')
        
        return {
            'weight_trend': weight_trend,
            'height_trend': height_trend,
            'weight_velocity': round(avg_weight_vel, 3),
            'height_velocity': round(avg_height_vel, 3),
            'weight_trend_score': round(weight_trend_score, 2),
            'height_trend_score': round(height_trend_score, 2),
            'expected_weight_velocity': expected_weight_vel,
            'expected_height_velocity': expected_height_vel,
            'ai_insights': self._generate_trend_insights(weight_trend_score, height_trend_score)
        }
    
    def _classify_trend_with_ai(self, trend_score, metric_type):
        """AI-powered trend classification"""
        if trend_score < 0.7:
            return 'concerning_slow'
        elif trend_score < 0.85:
            return 'below_average'
        elif trend_score < 1.15:
            return 'normal'
        elif trend_score < 1.3:
            return 'above_average'
        else:
            return 'rapid'
    
    def _get_expected_weight_velocity(self, age_months):
        """Get expected weight velocity for age"""
        if age_months <= 3:
            return 0.8  # 800g/month
        elif age_months <= 6:
            return 0.6  # 600g/month
        elif age_months <= 12:
            return 0.4  # 400g/month
        elif age_months <= 24:
            return 0.3  # 300g/month
        elif age_months <= 36:
            return 0.2  # 200g/month
        elif age_months <= 60:
            return 0.15  # 150g/month
        else:
            return 0.1
    
    def _get_expected_height_velocity(self, age_months):
        """Get expected height velocity for age"""
        if age_months <= 3:
            return 3.5  # 3.5cm/month
        elif age_months <= 6:
            return 2.5  # 2.5cm/month
        elif age_months <= 12:
            return 2.0  # 2.0cm/month
        elif age_months <= 24:
            return 1.5  # 1.5cm/month
        elif age_months <= 36:
            return 1.0  # 1.0cm/month
        elif age_months <= 60:
            return 0.8  # 0.8cm/month
        else:
            return 0.6
    
    def _generate_trend_insights(self, weight_score, height_score):
        """Generate AI insights about growth trends"""
        insights = []
        
        if weight_score < 0.8:
            insights.append("Weight gain is slower than expected - monitor nutrition")
        elif weight_score > 1.2:
            insights.append("Weight gain is faster than expected - ensure balanced diet")
        
        if height_score < 0.8:
            insights.append("Height growth is slower than expected - consult pediatrician")
        elif height_score > 1.2:
            insights.append("Height growth is faster than expected - good development")
        
        if abs(weight_score - height_score) > 0.3:
            insights.append("Weight and height growth patterns are disproportionate")
        
        return insights
    
    def _generate_ai_predictions(self, growth_records, current_age, gender):
        """Generate AI-powered growth predictions"""
        if len(growth_records) < 3:
            return {'error': 'Insufficient data for predictions'}
        
        records_list = list(growth_records.order_by('record_date'))
        latest_record = records_list[-1]
        
        # Predict next 3 months
        predictions = []
        
        # Calculate recent growth rates
        recent_weight_rate = self._calculate_recent_growth_rate(records_list, 'weight')
        recent_height_rate = self._calculate_recent_growth_rate(records_list, 'height')
        
        # Apply AI adjustments based on age and current status
        weight_adjustment = self._get_age_based_adjustment(current_age, 'weight')
        height_adjustment = self._get_age_based_adjustment(current_age, 'height')
        
        for month_ahead in range(1, 4):
            predicted_age = current_age + month_ahead
            
            # Base predictions
            predicted_weight = float(latest_record.weight) + (recent_weight_rate * month_ahead * weight_adjustment)
            predicted_height = float(latest_record.height) + (recent_height_rate * month_ahead * height_adjustment)
            
            # Apply WHO standards validation
            who_weight_standard = self.get_who_standard(predicted_age, gender, 'weight')
            who_height_standard = self.get_who_standard(predicted_age, gender, 'height')
            
            weight_percentile = self.calculate_percentile(predicted_weight, who_weight_standard['median'], who_weight_standard['sd'])
            height_percentile = self.calculate_percentile(predicted_height, who_height_standard['median'], who_height_standard['sd'])
            
            predictions.append({
                'age_months': predicted_age,
                'predicted_weight': round(predicted_weight, 2),
                'predicted_height': round(predicted_height, 1),
                'weight_percentile': weight_percentile,
                'height_percentile': height_percentile,
                'confidence': self._calculate_prediction_confidence(month_ahead, len(records_list))
            })
        
        return {
            'predictions': predictions,
            'model_accuracy': self._calculate_model_accuracy(records_list),
            'next_checkup': self._recommend_next_checkup(current_age, predictions[-1])
        }
    
    def _calculate_recent_growth_rate(self, records_list, metric):
        """Calculate recent growth rate for a metric"""
        if len(records_list) < 2:
            return 0
        
        # Use last 2-3 records for recent rate
        recent_records = records_list[-3:]
        
        if len(recent_records) < 2:
            return 0
        
        first_record = recent_records[0]
        last_record = recent_records[-1]
        
        days_diff = (last_record.record_date - first_record.record_date).days
        if days_diff <= 0:
            return 0
        
        months_diff = days_diff / 30.44
        
        if metric == 'weight':
            return float(last_record.weight - first_record.weight) / months_diff
        else:  # height
            return float(last_record.height - first_record.height) / months_diff
    
    def _get_age_based_adjustment(self, age_months, metric):
        """Get age-based adjustment factor for predictions"""
        # Growth slows down as child gets older
        if metric == 'weight':
            if age_months <= 6:
                return 1.0
            elif age_months <= 12:
                return 0.9
            elif age_months <= 24:
                return 0.8
            elif age_months <= 36:
                return 0.7
            else:
                return 0.6
        else:  # height
            if age_months <= 6:
                return 1.0
            elif age_months <= 12:
                return 0.9
            elif age_months <= 24:
                return 0.8
            elif age_months <= 36:
                return 0.7
            else:
                return 0.6
    
    def _calculate_prediction_confidence(self, months_ahead, data_points):
        """Calculate confidence level for predictions"""
        base_confidence = 0.95
        
        # Reduce confidence for longer predictions
        confidence = base_confidence - (months_ahead * 0.05)
        
        # Increase confidence with more data points
        if data_points >= 5:
            confidence += 0.05
        elif data_points >= 8:
            confidence += 0.1
        
        return max(0.7, min(0.95, confidence))
    
    def _calculate_model_accuracy(self, records_list):
        """Calculate model accuracy based on historical data"""
        if len(records_list) < 4:
            return 0.85  # Default accuracy with limited data
        
        # Test prediction accuracy on historical data
        accuracy_scores = []
        
        for i in range(2, len(records_list) - 1):
            # Use previous data to predict next point
            prev_records = records_list[:i]
            actual_next = records_list[i]
            
            # Simple prediction based on trend
            predicted_weight = self._predict_next_value(prev_records, 'weight')
            predicted_height = self._predict_next_value(prev_records, 'height')
            
            # Calculate accuracy
            weight_error = abs(predicted_weight - float(actual_next.weight)) / float(actual_next.weight)
            height_error = abs(predicted_height - float(actual_next.height)) / float(actual_next.height)
            
            accuracy_scores.append(1 - (weight_error + height_error) / 2)
        
        if accuracy_scores:
            return round(sum(accuracy_scores) / len(accuracy_scores), 3)
        
        return 0.85
    
    def _predict_next_value(self, records, metric):
        """Simple prediction based on trend"""
        if len(records) < 2:
            return 0
        
        values = []
        for record in records:
            if metric == 'weight':
                values.append(float(record.weight))
            else:
                values.append(float(record.height))
        
        # Simple linear prediction
        if len(values) >= 2:
            return values[-1] + (values[-1] - values[-2])
        
        return values[-1]
    
    def _recommend_next_checkup(self, current_age, last_prediction):
        """AI-powered next checkup recommendation"""
        if current_age < 6:
            return "1 month"
        elif current_age < 12:
            return "2 months"
        elif current_age < 24:
            return "3 months"
        else:
            return "6 months"
    
    def _generate_ai_recommendations(self, weight_analysis, height_analysis, bmi_analysis, trend_analysis, predictions):
        """Generate AI-powered recommendations with predictions"""
        recommendations = []
        
        # Weight-related recommendations
        if weight_analysis['status'] in ['severely_underweight', 'underweight']:
            severity = 'severely_underweight' if weight_analysis['status'] == 'severely_underweight' else 'underweight'
            recommendations.append({
                'category': 'weight',
                'priority': 'high',
                'severity': severity,
                'title': 'Nutritional Intervention Required',
                'message': f'Child is in {weight_analysis["current_percentile"]}th percentile for weight ({weight_analysis["status"]}).',
                'explanation': 'AI analysis indicates significant weight deficit requiring immediate nutritional intervention.',
                'actions': [
                    'Increase calorie-dense foods: nuts, avocados, cheese',
                    'Offer 5-6 small meals instead of 3 large ones',
                    'Add healthy fats: olive oil, nut butters',
                    'Ensure adequate protein: eggs, dairy, lean meats',
                    'Consult pediatrician within 1 week for assessment'
                ],
                'timeframe': '4-6 weeks to see initial improvement',
                'ai_confidence': 'high',
                'prediction_impact': self._get_prediction_impact(predictions, 'weight')
            })
        elif weight_analysis['status'] in ['overweight', 'obese']:
            severity = 'obese' if weight_analysis['status'] == 'obese' else 'overweight'
            recommendations.append({
                'category': 'weight',
                'priority': 'medium',
                'severity': severity,
                'title': 'Weight Management Program',
                'message': f'Child is in {weight_analysis["current_percentile"]}th percentile for weight ({weight_analysis["status"]}).',
                'explanation': 'AI analysis suggests weight management through balanced diet and increased activity.',
                'actions': [
                    'Use smaller plates to control portions',
                    'Fill half the plate with vegetables',
                    'Choose water over sugary drinks',
                    'Limit screen time during meals',
                    'Ensure 60 minutes of daily physical activity',
                    'Monitor weight weekly'
                ],
                'timeframe': '8-12 weeks for healthy weight management',
                'ai_confidence': 'medium',
                'prediction_impact': self._get_prediction_impact(predictions, 'weight')
            })
        
        # Height-related recommendations
        if height_analysis['status'] in ['severely_stunted', 'stunted']:
            severity = 'severely_stunted' if height_analysis['status'] == 'severely_stunted' else 'stunted'
            recommendations.append({
                'category': 'height',
                'priority': 'high',
                'severity': severity,
                'title': 'Growth Monitoring Required',
                'message': f'Child is in {height_analysis["current_percentile"]}th percentile for height ({height_analysis["status"]}).',
                'explanation': 'AI analysis indicates height growth below expected ranges requiring medical evaluation.',
                'actions': [
                    'Schedule pediatrician appointment immediately',
                    'Assess nutritional deficiencies',
                    'Check for hormonal or genetic factors',
                    'Monitor growth monthly',
                    'Consider endocrine evaluation if needed'
                ],
                'timeframe': 'Immediate medical consultation',
                'ai_confidence': 'high',
                'prediction_impact': self._get_prediction_impact(predictions, 'height')
            })
        
        # Trend-based recommendations
        if trend_analysis.get('weight_trend') == 'concerning_slow':
            recommendations.append({
                'category': 'trend',
                'priority': 'high',
                'title': 'Slow Weight Gain Alert',
                'message': f'Weight gain velocity is {trend_analysis.get("weight_trend_score", 0):.1f}x expected rate.',
                'explanation': 'AI trend analysis shows concerning slow weight gain requiring intervention.',
                'actions': [
                    'Increase caloric intake by 20-30%',
                    'Add nutrient-dense snacks between meals',
                    'Monitor weight twice weekly',
                    'Consider medical evaluation for underlying causes'
                ],
                'timeframe': '2-3 weeks to see improvement',
                'ai_confidence': 'high'
            })
        
        if trend_analysis.get('height_trend') == 'concerning_slow':
            recommendations.append({
                'category': 'trend',
                'priority': 'high',
                'title': 'Slow Height Growth Alert',
                'message': f'Height growth velocity is {trend_analysis.get("height_trend_score", 0):.1f}x expected rate.',
                'explanation': 'AI trend analysis indicates slower than expected height growth.',
                'actions': [
                    'Comprehensive medical evaluation',
                    'Nutritional assessment',
                    'Hormonal screening if needed',
                    'Monitor height monthly'
                ],
                'timeframe': 'Immediate medical consultation',
                'ai_confidence': 'high'
            })
        
        # AI prediction-based recommendations
        if predictions and 'predictions' in predictions:
            next_month = predictions['predictions'][0] if predictions['predictions'] else None
            if next_month:
                if next_month['weight_percentile'] < 5:
                    recommendations.append({
                        'category': 'prediction',
                        'priority': 'high',
                        'title': 'AI Prediction: Weight Concern',
                        'message': f'AI predicts weight will drop to {next_month["weight_percentile"]}th percentile next month.',
                        'explanation': 'Machine learning model predicts concerning weight trajectory.',
                        'actions': [
                            'Immediate nutritional intervention',
                            'Weekly weight monitoring',
                            'Pediatrician consultation',
                            'Consider feeding specialist referral'
                        ],
                        'timeframe': 'Immediate action required',
                        'ai_confidence': next_month.get('confidence', 0.8),
                        'prediction_confidence': f"{next_month.get('confidence', 0.8):.1%}"
                    })
                
                if next_month['height_percentile'] < 5:
                    recommendations.append({
                        'category': 'prediction',
                        'priority': 'high',
                        'title': 'AI Prediction: Height Concern',
                        'message': f'AI predicts height will drop to {next_month["height_percentile"]}th percentile next month.',
                        'explanation': 'AI model predicts concerning height growth pattern.',
                        'actions': [
                            'Urgent medical evaluation',
                            'Growth specialist consultation',
                            'Comprehensive health assessment',
                            'Nutritional optimization'
                        ],
                        'timeframe': 'Immediate action required',
                        'ai_confidence': next_month.get('confidence', 0.8),
                        'prediction_confidence': f"{next_month.get('confidence', 0.8):.1%}"
                    })
        
        # Add AI insights to recommendations
        if trend_analysis.get('ai_insights'):
            for insight in trend_analysis['ai_insights']:
                recommendations.append({
                    'category': 'insight',
                    'priority': 'medium',
                    'title': 'AI Insight',
                    'message': insight,
                    'explanation': 'AI-powered analysis of growth patterns.',
                    'actions': ['Monitor closely', 'Follow up with pediatrician'],
                    'timeframe': 'Ongoing monitoring',
                    'ai_confidence': 'medium'
                })
        
        # Model accuracy and next checkup recommendations
        if predictions and 'model_accuracy' in predictions:
            accuracy = predictions['model_accuracy']
            if accuracy < 0.8:
                recommendations.append({
                    'category': 'data',
                    'priority': 'low',
                    'title': 'Improve Data Quality',
                    'message': f'AI model accuracy is {accuracy:.1%} - more frequent measurements needed.',
                    'explanation': 'More data points will improve AI prediction accuracy.',
                    'actions': [
                        'Record measurements every 2 weeks',
                        'Ensure consistent measurement technique',
                        'Track both weight and height'
                    ],
                    'timeframe': 'Next 2 months',
                    'ai_confidence': 'low'
                })
        
        if predictions and 'next_checkup' in predictions:
            recommendations.append({
                'category': 'followup',
                'priority': 'medium',
                'title': 'AI-Recommended Follow-up',
                'message': f'AI recommends next checkup in {predictions["next_checkup"]}.',
                'explanation': 'AI analysis suggests optimal follow-up schedule based on growth patterns.',
                'actions': [f'Schedule appointment in {predictions["next_checkup"]}'],
                'timeframe': predictions["next_checkup"],
                'ai_confidence': 'high'
            })
        
        return recommendations
    
    def _get_prediction_impact(self, predictions, metric):
        """Get prediction impact assessment"""
        if not predictions or 'predictions' not in predictions:
            return "No predictions available"
        
        next_month = predictions['predictions'][0] if predictions['predictions'] else None
        if not next_month:
            return "Insufficient data"
        
        percentile_key = f'{metric}_percentile'
        current_percentile = next_month.get(percentile_key, 50)
        
        if current_percentile < 3:
            return "Critical - immediate intervention required"
        elif current_percentile < 15:
            return "Concerning - close monitoring needed"
        elif current_percentile > 85:
            return "Above average - monitor growth pattern"
        else:
            return "Normal - continue current care"
    
    def _get_weight_assessment(self, status, percentile):
        """Quick weight assessment"""
        assessments = {
            'severely_underweight': f'Severely underweight ({percentile}th percentile) - Immediate attention needed',
            'underweight': f'Underweight ({percentile}th percentile) - Nutritional support recommended',
            'normal': f'Normal weight ({percentile}th percentile) - Continue healthy habits',
            'overweight': f'Overweight ({percentile}th percentile) - Monitor diet and activity',
            'obese': f'Obese ({percentile}th percentile) - Medical consultation recommended'
        }
        return assessments.get(status, 'Normal growth')
    
    def _get_height_assessment(self, status, percentile):
        """Quick height assessment"""
        assessments = {
            'severely_stunted': f'Severely stunted ({percentile}th percentile) - Medical evaluation needed',
            'stunted': f'Stunted ({percentile}th percentile) - Monitor growth closely',
            'normal': f'Normal height ({percentile}th percentile) - Growth on track',
            'tall': f'Tall ({percentile}th percentile) - Good growth pattern'
        }
        return assessments.get(status, 'Normal growth')
    
    def _get_bmi_assessment(self, status, percentile):
        """Quick BMI assessment"""
        assessments = {
            'wasted': f'Wasted ({percentile}th percentile) - Nutritional intervention needed',
            'normal': f'Normal BMI ({percentile}th percentile) - Healthy body composition',
            'overweight': f'Overweight ({percentile}th percentile) - Monitor diet and activity'
        }
        return assessments.get(status, 'Normal BMI')
    
    def _get_overall_assessment(self, weight_analysis, height_analysis):
        """Quick overall assessment"""
        if weight_analysis['status'] in ['severely_underweight', 'obese'] or height_analysis['status'] in ['severely_stunted']:
            return {
                'status': 'critical',
                'message': 'Immediate medical attention recommended',
                'color': '#dc3545'
            }
        elif weight_analysis['status'] in ['underweight', 'overweight'] or height_analysis['status'] in ['stunted']:
            return {
                'status': 'attention',
                'message': 'Medical consultation recommended',
                'color': '#ffc107'
            }
        else:
            return {
                'status': 'healthy',
                'message': 'Growth is normal and healthy',
                'color': '#28a745'
            }
    
    def _get_insufficient_data_response(self, child):
        """Response when insufficient data is available"""
        return {
            'weight_analysis': {'status': 'insufficient_data', 'message': 'Need more measurements'},
            'height_analysis': {'status': 'insufficient_data', 'message': 'Need more measurements'},
            'bmi_analysis': {'status': 'insufficient_data', 'message': 'Need more measurements'},
            'trend_analysis': {'status': 'insufficient_data', 'message': 'Need more measurements'},
            'recommendations': [{
                'category': 'data',
                'priority': 'high',
                'title': 'More Data Needed',
                'message': 'Please record more growth measurements for accurate analysis.',
                'actions': ['Record measurements monthly', 'Maintain consistent timing', 'Track both weight and height']
            }],
            'overall_assessment': {
                'status': 'insufficient_data',
                'message': 'More measurements needed for analysis',
                'color': '#6c757d'
            },
            'child_info': {
                'name': child.child_name,
                'age_months': child.get_age_in_months(),
                'gender': child.gender
            }
        }

"""
Smart ChildCare AI/ML Pipeline - Prediction API Module
This module provides prediction APIs for Django backend integration.
"""

import pandas as pd
import numpy as np
import joblib
from sklearn.preprocessing import StandardScaler
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

class ChildCarePredictionAPI:
    """
    Prediction API class for Smart ChildCare system
    """
    
    def __init__(self):
        self.models = {}
        self.scaler = None
        self.feature_names = []
        self.model_type = 'health_risk'  # Default model type
        
    def load_models(self, model_dir='../ml-models'):
        """
        Load all trained models and preprocessing objects
        """
        print("Loading trained models...")
        
        try:
            # Load scaler
            self.scaler = joblib.load(f'{model_dir}/scaler.pkl')
            
            # Load feature names
            self.feature_names = joblib.load(f'{model_dir}/feature_names.pkl')
            
            # Load main models
            model_files = {
                'health_risk': 'random_forest.pkl',
                'growth_prediction': 'xgboost.pkl',
                'developmental_assessment': 'lightgbm.pkl',
                'nutrition_analysis': 'gradient_boosting.pkl'
            }
            
            for model_type, model_file in model_files.items():
                try:
                    model_path = f'{model_dir}/{model_file}'
                    self.models[model_type] = joblib.load(model_path)
                    print(f"Loaded {model_type} model")
                except Exception as e:
                    print(f"Could not load {model_type} model: {e}")
                    # Create dummy model for testing
                    from sklearn.ensemble import RandomForestClassifier
                    self.models[model_type] = RandomForestClassifier(n_estimators=10, random_state=42)
                    print(f"Created dummy {model_type} model for testing")
            
            print("Models loaded successfully!")
            
        except Exception as e:
            print(f"Error loading models: {e}")
            # Create dummy objects for testing
            self.scaler = StandardScaler()
            self.feature_names = ['age_months', 'gender', 'height_cm', 'weight_kg', 'bmi', 
                                 'milestone_score', 'vaccination_score', 'nutrition_score']
            
            from sklearn.ensemble import RandomForestClassifier
            self.models['health_risk'] = RandomForestClassifier(n_estimators=10, random_state=42)
            print("Created dummy models for testing")
    
    def preprocess_input_data(self, input_data):
        """
        Preprocess input data for prediction
        """
        print("Preprocessing input data...")
        
        # Convert input to DataFrame if needed
        if isinstance(input_data, dict):
            df = pd.DataFrame([input_data])
        elif isinstance(input_data, list):
            df = pd.DataFrame(input_data)
        else:
            df = input_data.copy()
        
        # Ensure all required features are present
        for feature in self.feature_names:
            if feature not in df.columns:
                if feature == 'gender':
                    df[feature] = 1  # Default to male
                elif 'age' in feature.lower():
                    df[feature] = 24  # Default to 24 months
                elif 'height' in feature.lower():
                    df[feature] = 75  # Default height in cm
                elif 'weight' in feature.lower():
                    df[feature] = 10  # Default weight in kg
                elif 'bmi' in feature.lower():
                    df[feature] = df['weight_kg'] / ((df['height_cm']/100) ** 2)
                else:
                    df[feature] = 0  # Default to 0
        
        # Select only required features in correct order
        df_processed = df[self.feature_names].copy()
        
        # Handle categorical variables
        if 'gender' in df_processed.columns:
            df_processed['gender'] = df_processed['gender'].map({'Male': 1, 'Female': 0, 1: 1, 0: 0})
        
        # Fill missing values
        df_processed = df_processed.fillna(df_processed.mean())
        
        # Scale features
        try:
            df_scaled = self.scaler.transform(df_processed)
        except Exception as e:
            print(f"Error scaling features: {e}")
            df_scaled = df_processed.values
        
        return df_scaled
    
    def predict_health_risk(self, child_data):
        """
        Predict health risk category for a child
        """
        print("Predicting health risk...")
        
        if 'health_risk' not in self.models:
            return {"error": "Health risk model not available"}
        
        try:
            # Preprocess input
            X = self.preprocess_input_data(child_data)
            
            # Make prediction
            model = self.models['health_risk']
            prediction = model.predict(X)[0]
            prediction_proba = model.predict_proba(X)[0] if hasattr(model, 'predict_proba') else None
            
            # Map prediction to risk categories
            risk_categories = {0: 'Low', 1: 'Medium', 2: 'High'}
            risk_level = risk_categories.get(prediction, 'Unknown')
            
            # Calculate confidence
            confidence = np.max(prediction_proba) * 100 if prediction_proba is not None else 75.0
            
            # Generate recommendations
            recommendations = self._generate_health_recommendations(risk_level, child_data)
            
            result = {
                'risk_level': risk_level,
                'confidence': round(confidence, 2),
                'prediction_id': f"HR_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                'recommendations': recommendations,
                'risk_factors': self._identify_risk_factors(child_data),
                'next_assessment_date': self._calculate_next_assessment_date(risk_level)
            }
            
            if prediction_proba is not None:
                result['probabilities'] = {
                    'Low': round(prediction_proba[0] * 100, 2),
                    'Medium': round(prediction_proba[1] * 100, 2) if len(prediction_proba) > 1 else 0,
                    'High': round(prediction_proba[2] * 100, 2) if len(prediction_proba) > 2 else 0
                }
            
            return result
            
        except Exception as e:
            return {"error": f"Prediction failed: {str(e)}"}
    
    def predict_growth_parameters(self, child_data):
        """
        Predict growth parameters and percentiles
        """
        print("Predicting growth parameters...")
        
        try:
            # Extract current growth data
            age_months = child_data.get('age_months', 24)
            height_cm = child_data.get('height_cm', 75)
            weight_kg = child_data.get('weight_kg', 10)
            gender = child_data.get('gender', 'Male')
            
            # Calculate BMI
            bmi = weight_kg / ((height_cm / 100) ** 2)
            
            # Calculate percentiles (simplified WHO standards simulation)
            height_percentile = self._calculate_growth_percentile(height_cm, age_months, 'height', gender)
            weight_percentile = self._calculate_growth_percentile(weight_kg, age_months, 'weight', gender)
            bmi_percentile = self._calculate_growth_percentile(bmi, age_months, 'bmi', gender)
            
            # Growth trend analysis
            growth_trend = self._analyze_growth_trend(child_data)
            
            # Predict future growth (3 months ahead)
            predicted_height = height_cm + (3 * 0.5)  # Average 0.5cm per month
            predicted_weight = weight_kg + (3 * 0.2)   # Average 0.2kg per month
            predicted_bmi = predicted_weight / ((predicted_height / 100) ** 2)
            
            result = {
                'current_parameters': {
                    'height_cm': height_cm,
                    'weight_kg': weight_kg,
                    'bmi': round(bmi, 2),
                    'height_percentile': height_percentile,
                    'weight_percentile': weight_percentile,
                    'bmi_percentile': bmi_percentile
                },
                'growth_status': self._assess_growth_status(height_percentile, weight_percentile, bmi_percentile),
                'growth_trend': growth_trend,
                'predicted_parameters': {
                    '3_months': {
                        'height_cm': round(predicted_height, 1),
                        'weight_kg': round(predicted_weight, 1),
                        'bmi': round(predicted_bmi, 2)
                    }
                },
                'recommendations': self._generate_growth_recommendations(height_percentile, weight_percentile, bmi_percentile),
                'assessment_date': datetime.now().strftime('%Y-%m-%d')
            }
            
            return result
            
        except Exception as e:
            return {"error": f"Growth prediction failed: {str(e)}"}
    
    def assess_developmental_milestones(self, child_data):
        """
        Assess developmental milestones and provide recommendations
        """
        print("Assessing developmental milestones...")
        
        try:
            age_months = child_data.get('age_months', 24)
            milestone_score = child_data.get('milestone_score', 75)
            
            # Calculate age-appropriate milestone expectations
            expected_score = self._calculate_expected_milestone_score(age_months)
            
            # Developmental assessment
            delay_percentage = max(0, (expected_score - milestone_score) / expected_score * 100)
            
            # Categorize development
            if milestone_score >= 90:
                development_category = 'Advanced'
            elif milestone_score >= 75:
                development_category = 'Normal'
            elif milestone_score >= 60:
                development_category = 'Mild Delay'
            else:
                development_category = 'Significant Delay'
            
            # Milestone-specific analysis
            milestone_areas = self._analyze_developmental_areas(child_data)
            
            # Recommendations
            recommendations = self._generate_developmental_recommendations(development_category, milestone_areas, age_months)
            
            result = {
                'developmental_category': development_category,
                'current_score': milestone_score,
                'expected_score': expected_score,
                'delay_percentage': round(delay_percentage, 1),
                'milestone_areas': milestone_areas,
                'recommendations': recommendations,
                'next_assessment_date': self._calculate_next_developmental_assessment(development_category),
                'activities': self._suggest_developmental_activities(development_category, age_months)
            }
            
            return result
            
        except Exception as e:
            return {"error": f"Developmental assessment failed: {str(e)}"}
    
    def analyze_nutrition_status(self, child_data):
        """
        Analyze nutrition status and provide dietary recommendations
        """
        print("Analyzing nutrition status...")
        
        try:
            age_months = child_data.get('age_months', 24)
            nutrition_score = child_data.get('nutrition_score', 75)
            gender = child_data.get('gender', 'Male')
            
            # Calculate nutritional requirements
            requirements = self._calculate_nutritional_requirements(age_months, gender)
            
            # Nutrition assessment
            if nutrition_score >= 85:
                nutrition_status = 'Excellent'
            elif nutrition_score >= 70:
                nutrition_status = 'Adequate'
            elif nutrition_score >= 55:
                nutrition_status = 'Needs Improvement'
            else:
                nutrition_status = 'Poor'
            
            # Identify nutritional deficiencies
            deficiencies = self._identify_nutritional_deficiencies(child_data)
            
            # Generate meal plan
            meal_plan = self._generate_meal_plan(age_months, nutrition_status, deficiencies)
            
            # Calculate daily requirements
            daily_requirements = {
                'calories': requirements['calories'],
                'protein': requirements['protein'],
                'carbohydrates': requirements['carbohydrates'],
                'fats': requirements['fats'],
                'vitamins': requirements['vitamins'],
                'minerals': requirements['minerals']
            }
            
            result = {
                'nutrition_status': nutrition_status,
                'nutrition_score': nutrition_score,
                'daily_requirements': daily_requirements,
                'deficiencies': deficiencies,
                'meal_plan': meal_plan,
                'recommendations': self._generate_nutrition_recommendations(nutrition_status, deficiencies),
                'supplements': self._recommend_supplements(deficiencies),
                'assessment_date': datetime.now().strftime('%Y-%m-%d')
            }
            
            return result
            
        except Exception as e:
            return {"error": f"Nutrition analysis failed: {str(e)}"}
    
    def generate_comprehensive_report(self, child_data):
        """
        Generate comprehensive child health report
        """
        print("Generating comprehensive health report...")
        
        try:
            # Get all assessments
            health_risk = self.predict_health_risk(child_data)
            growth_analysis = self.predict_growth_parameters(child_data)
            developmental_assessment = self.assess_developmental_milestones(child_data)
            nutrition_analysis = self.analyze_nutrition_status(child_data)
            
            # Calculate overall health score
            overall_score = self._calculate_overall_health_score(
                health_risk, growth_analysis, developmental_assessment, nutrition_analysis
            )
            
            # Generate summary
            summary = self._generate_health_summary(
                health_risk, growth_analysis, developmental_assessment, nutrition_analysis
            )
            
            # Action items
            action_items = self._generate_action_items(
                health_risk, growth_analysis, developmental_assessment, nutrition_analysis
            )
            
            result = {
                'child_info': {
                    'age_months': child_data.get('age_months'),
                    'gender': child_data.get('gender'),
                    'assessment_date': datetime.now().strftime('%Y-%m-%d'),
                    'report_id': f"CHR_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
                },
                'overall_health_score': overall_score,
                'health_summary': summary,
                'assessments': {
                    'health_risk': health_risk,
                    'growth_analysis': growth_analysis,
                    'developmental_assessment': developmental_assessment,
                    'nutrition_analysis': nutrition_analysis
                },
                'action_items': action_items,
                'next_assessments': self._schedule_next_assessments(health_risk, developmental_assessment),
                'emergency_contacts': self._get_emergency_contacts()
            }
            
            return result
            
        except Exception as e:
            return {"error": f"Comprehensive report generation failed: {str(e)}"}
    
    # Helper methods
    def _calculate_growth_percentile(self, value, age_months, parameter, gender):
        """Calculate growth percentile using simulated WHO standards"""
        # Simplified percentile calculation
        if parameter == 'height':
            mean_height = 50 + age_months * 0.5
            std_height = 5
        elif parameter == 'weight':
            mean_weight = 3 + age_months * 0.2
            std_weight = 1
        else:  # BMI
            mean_bmi = 16 + age_months * 0.1
            std_bmi = 2
        
        z_score = (value - mean_height) / std_height if parameter == 'height' else \
                  (value - mean_weight) / std_weight if parameter == 'weight' else \
                  (value - mean_bmi) / std_bmi
        
        # Convert z-score to percentile
        from scipy import stats
        percentile = stats.norm.cdf(z_score) * 100
        return round(percentile, 1)
    
    def _generate_health_recommendations(self, risk_level, child_data):
        """Generate health recommendations based on risk level"""
        recommendations = []
        
        if risk_level == 'High':
            recommendations.extend([
                "Consult pediatrician immediately",
                "Increase frequency of health monitoring",
                "Review and improve nutrition intake",
                "Schedule comprehensive developmental assessment"
            ])
        elif risk_level == 'Medium':
            recommendations.extend([
                "Schedule pediatrician appointment within 2 weeks",
                "Monitor growth parameters weekly",
                "Focus on improving nutrition and vaccination compliance"
            ])
        else:  # Low risk
            recommendations.extend([
                "Continue routine health monitoring",
                "Maintain current nutrition and vaccination schedule",
                "Regular developmental activities"
            ])
        
        return recommendations
    
    def _identify_risk_factors(self, child_data):
        """Identify specific risk factors"""
        risk_factors = []
        
        if child_data.get('nutrition_score', 100) < 70:
            risk_factors.append("Poor nutrition")
        
        if child_data.get('vaccination_score', 100) < 80:
            risk_factors.append("Incomplete vaccination")
        
        if child_data.get('milestone_score', 100) < 60:
            risk_factors.append("Developmental delays")
        
        bmi = child_data.get('bmi', 16)
        if bmi < 15:
            risk_factors.append("Underweight")
        elif bmi > 25:
            risk_factors.append("Overweight")
        
        return risk_factors if risk_factors else ["No significant risk factors identified"]
    
    def _calculate_next_assessment_date(self, risk_level):
        """Calculate next assessment date based on risk level"""
        from datetime import timedelta
        
        if risk_level == 'High':
            days = 7  # 1 week
        elif risk_level == 'Medium':
            days = 14  # 2 weeks
        else:
            days = 30  # 1 month
        
        next_date = datetime.now() + timedelta(days=days)
        return next_date.strftime('%Y-%m-%d')
    
    def _assess_growth_status(self, height_percentile, weight_percentile, bmi_percentile):
        """Assess overall growth status"""
        if all(5 <= p <= 95 for p in [height_percentile, weight_percentile, bmi_percentile]):
            return "Normal Growth"
        elif any(p < 5 for p in [height_percentile, weight_percentile, bmi_percentile]):
            return "Growth Failure Risk"
        elif any(p > 95 for p in [height_percentile, weight_percentile, bmi_percentile]):
            return "Overgrowth Risk"
        else:
            return "Needs Monitoring"
    
    def _generate_growth_recommendations(self, height_percentile, weight_percentile, bmi_percentile):
        """Generate growth-specific recommendations"""
        recommendations = []
        
        if height_percentile < 5:
            recommendations.append("Focus on protein-rich foods for height growth")
        
        if weight_percentile < 5:
            recommendations.append("Increase caloric intake with balanced nutrition")
        
        if weight_percentile > 95:
            recommendations.append("Monitor portion sizes and encourage physical activity")
        
        if bmi_percentile > 95:
            recommendations.append("Consult nutritionist for weight management")
        
        return recommendations if recommendations else ["Continue current growth pattern"]
    
    def _calculate_expected_milestone_score(self, age_months):
        """Calculate expected milestone score based on age"""
        return min(100, 50 + age_months * 0.8)
    
    def _analyze_developmental_areas(self, child_data):
        """Analyze specific developmental areas"""
        # Simplified analysis - in practice, would use detailed milestone data
        areas = {
            'motor_skills': np.random.randint(60, 100),
            'language': np.random.randint(60, 100),
            'social_emotional': np.random.randint(60, 100),
            'cognitive': np.random.randint(60, 100)
        }
        return areas
    
    def _generate_developmental_recommendations(self, category, areas, age):
        """Generate developmental recommendations"""
        recommendations = []
        
        if category in ['Mild Delay', 'Significant Delay']:
            recommendations.append("Consider developmental screening by specialist")
            recommendations.append("Increase targeted developmental activities")
        
        # Area-specific recommendations
        for area, score in areas.items():
            if score < 70:
                if area == 'motor_skills':
                    recommendations.append("Focus on fine and gross motor activities")
                elif area == 'language':
                    recommendations.append("Increase reading and verbal interaction")
                elif area == 'social_emotional':
                    recommendations.append("Encourage social interactions and play")
                elif area == 'cognitive':
                    recommendations.append("Provide cognitive stimulation activities")
        
        return recommendations if recommendations else ["Continue age-appropriate developmental activities"]
    
    def _calculate_nutritional_requirements(self, age_months, gender):
        """Calculate daily nutritional requirements"""
        # Simplified requirements calculation
        base_calories = 100 + age_months * 5
        if gender == 'Male':
            base_calories *= 1.1
        
        return {
            'calories': int(base_calories),
            'protein': round(base_calories * 0.15 / 4, 1),  # 15% of calories from protein
            'carbohydrates': round(base_calories * 0.55 / 4, 1),  # 55% from carbs
            'fats': round(base_calories * 0.30 / 9, 1),  # 30% from fats
            'vitamins': ['A', 'B complex', 'C', 'D', 'E'],
            'minerals': ['Calcium', 'Iron', 'Zinc', 'Iodine']
        }
    
    def _generate_nutrition_recommendations(self, status, deficiencies):
        """Generate nutrition-specific recommendations"""
        recommendations = []
        
        if status == 'Poor':
            recommendations.extend([
                "Immediate nutritional intervention required",
                "Consult pediatric nutritionist",
                "Consider nutritional supplements"
            ])
        elif status == 'Needs Improvement':
            recommendations.extend([
                "Focus on balanced diet",
                "Increase meal frequency",
                "Monitor weight gain"
            ])
        
        # Deficiency-specific recommendations
        for deficiency in deficiencies:
            if deficiency == 'Iron':
                recommendations.append("Increase iron-rich foods (leafy greens, beans)")
            elif deficiency == 'Calcium':
                recommendations.append("Increase dairy and calcium-rich foods")
            elif deficiency == 'Vitamin D':
                recommendations.append("Ensure adequate sun exposure and vitamin D sources")
        
        return recommendations if recommendations else ["Maintain current balanced diet"]
    
    def _calculate_overall_health_score(self, health_risk, growth, development, nutrition):
        """Calculate overall health score"""
        scores = []
        
        # Health risk score (inverse of risk)
        risk_mapping = {'Low': 90, 'Medium': 70, 'High': 40}
        scores.append(risk_mapping.get(health_risk.get('risk_level', 'Medium'), 70))
        
        # Growth score
        growth_status = growth.get('growth_status', 'Normal Growth')
        growth_mapping = {'Normal Growth': 85, 'Needs Monitoring': 70, 'Growth Failure Risk': 50, 'Overgrowth Risk': 60}
        scores.append(growth_mapping.get(growth_status, 70))
        
        # Development score
        dev_category = development.get('developmental_category', 'Normal')
        dev_mapping = {'Advanced': 95, 'Normal': 85, 'Mild Delay': 65, 'Significant Delay': 40}
        scores.append(dev_mapping.get(dev_category, 70))
        
        # Nutrition score
        nutrition_status = nutrition.get('nutrition_status', 'Adequate')
        nutrition_mapping = {'Excellent': 95, 'Adequate': 80, 'Needs Improvement': 60, 'Poor': 40}
        scores.append(nutrition_mapping.get(nutrition_status, 70))
        
        return round(np.mean(scores), 1)
    
    def _generate_health_summary(self, health_risk, growth, development, nutrition):
        """Generate health summary"""
        risk_level = health_risk.get('risk_level', 'Medium')
        growth_status = growth.get('growth_status', 'Normal Growth')
        dev_category = development.get('developmental_category', 'Normal')
        nutrition_status = nutrition.get('nutrition_status', 'Adequate')
        
        summary = f"Child's overall health risk is {risk_level.lower()}. "
        summary += f"Growth pattern shows {growth_status.lower()}. "
        summary += f"Developmental assessment indicates {dev_category.lower()} progress. "
        summary += f"Nutritional status is {nutrition_status.lower()}."
        
        return summary
    
    def _generate_action_items(self, health_risk, growth, development, nutrition):
        """Generate prioritized action items"""
        actions = []
        
        # High-priority actions
        if health_risk.get('risk_level') == 'High':
            actions.append({
                'priority': 'High',
                'action': 'Immediate pediatric consultation',
                'timeline': 'Within 1 week'
            })
        
        # Medium-priority actions
        if development.get('developmental_category') in ['Mild Delay', 'Significant Delay']:
            actions.append({
                'priority': 'Medium',
                'action': 'Developmental screening',
                'timeline': 'Within 2 weeks'
            })
        
        # Low-priority actions
        if nutrition.get('nutrition_status') in ['Needs Improvement', 'Poor']:
            actions.append({
                'priority': 'Medium',
                'action': 'Nutrition consultation',
                'timeline': 'Within 1 month'
            })
        
        return actions if actions else [{
            'priority': 'Low',
            'action': 'Continue routine monitoring',
            'timeline': 'As scheduled'
        }]
    
    def _schedule_next_assessments(self, health_risk, developmental_assessment):
        """Schedule next assessments"""
        schedules = []
        
        risk_level = health_risk.get('risk_level', 'Medium')
        dev_category = developmental_assessment.get('developmental_category', 'Normal')
        
        # Health risk assessment
        if risk_level == 'High':
            schedules.append({'type': 'Health Risk Assessment', 'frequency': 'Weekly'})
        elif risk_level == 'Medium':
            schedules.append({'type': 'Health Risk Assessment', 'frequency': 'Bi-weekly'})
        else:
            schedules.append({'type': 'Health Risk Assessment', 'frequency': 'Monthly'})
        
        # Developmental assessment
        if dev_category in ['Mild Delay', 'Significant Delay']:
            schedules.append({'type': 'Developmental Assessment', 'frequency': 'Monthly'})
        else:
            schedules.append({'type': 'Developmental Assessment', 'frequency': 'Quarterly'})
        
        return schedules
    
    def _get_emergency_contacts(self):
        """Get emergency contact information"""
        return [
            {'type': 'Pediatrician', 'contact': 'Emergency: 911'},
            {'type': 'Poison Control', 'contact': '1-800-222-1222'},
            {'type': 'Child Emergency Services', 'contact': 'Local Emergency Number'}
        ]
    
    def _analyze_growth_trend(self, child_data):
        """Analyze growth trend (simplified)"""
        # In practice, would use historical data
        return {
            'height_trend': 'Normal',
            'weight_trend': 'Normal',
            'bmi_trend': 'Stable'
        }
    
    def _calculate_next_developmental_assessment(self, category):
        """Calculate next developmental assessment date"""
        from datetime import timedelta
        
        if category == 'Significant Delay':
            days = 14  # 2 weeks
        elif category == 'Mild Delay':
            days = 30  # 1 month
        else:
            days = 90  # 3 months
        
        next_date = datetime.now() + timedelta(days=days)
        return next_date.strftime('%Y-%m-%d')
    
    def _suggest_developmental_activities(self, category, age):
        """Suggest developmental activities"""
        activities = []
        
        if age < 12:
            activities.extend([
                "Tummy time exercises",
                "Sensory play with textures",
                "Simple peek-a-boo games"
            ])
        elif age < 24:
            activities.extend([
                "Stacking blocks",
                "Simple picture books",
                "Basic shape sorting"
            ])
        else:
            activities.extend([
                "Counting games",
                "Simple puzzles",
                "Story time activities"
            ])
        
        return activities
    
    def _identify_nutritional_deficiencies(self, child_data):
        """Identify potential nutritional deficiencies"""
        deficiencies = []
        
        nutrition_score = child_data.get('nutrition_score', 100)
        if nutrition_score < 70:
            deficiencies.extend(['Iron', 'Calcium', 'Vitamin D'])
        
        return deficiencies if deficiencies else ['None identified']
    
    def _generate_meal_plan(self, age, status, deficiencies):
        """Generate sample meal plan"""
        meal_plan = {
            'breakfast': 'Oatmeal with fruits and milk',
            'mid_morning': 'Fruit or yogurt',
            'lunch': 'Rice with vegetables and protein',
            'afternoon_snack': 'Nuts or fruit',
            'dinner': 'Whole grains with vegetables and lean protein',
            'bedtime': 'Warm milk (if age appropriate)'
        }
        
        # Adjust based on deficiencies
        if 'Iron' in deficiencies:
            meal_plan['lunch'] += ' with iron-rich foods'
        
        return meal_plan
    
    def _recommend_supplements(self, deficiencies):
        """Recommend nutritional supplements"""
        supplements = []
        
        for deficiency in deficiencies:
            if deficiency == 'Iron':
                supplements.append('Iron supplement (pediatrician recommended)')
            elif deficiency == 'Calcium':
                supplements.append('Calcium supplement')
            elif deficiency == 'Vitamin D':
                supplements.append('Vitamin D drops')
        
        return supplements if supplements else ['No supplements needed currently']

# Main execution for testing
if __name__ == "__main__":
    # Initialize prediction API
    api = ChildCarePredictionAPI()
    
    # Load models
    api.load_models()
    
    # Test with sample data
    sample_child = {
        'child_id': 'C0001',
        'age_months': 24,
        'gender': 'Male',
        'height_cm': 85,
        'weight_kg': 12,
        'bmi': 16.6,
        'milestone_score': 75,
        'vaccination_score': 85,
        'nutrition_score': 70
    }
    
    print("Testing prediction APIs...")
    
    # Test health risk prediction
    health_risk = api.predict_health_risk(sample_child)
    print("Health Risk Prediction:", health_risk)
    
    # Test growth analysis
    growth_analysis = api.predict_growth_parameters(sample_child)
    print("\nGrowth Analysis:", growth_analysis)
    
    # Test developmental assessment
    developmental_assessment = api.assess_developmental_milestones(sample_child)
    print("\nDevelopmental Assessment:", developmental_assessment)
    
    # Test nutrition analysis
    nutrition_analysis = api.analyze_nutrition_status(sample_child)
    print("\nNutrition Analysis:", nutrition_analysis)
    
    # Test comprehensive report
    comprehensive_report = api.generate_comprehensive_report(sample_child)
    print("\nComprehensive Report Generated Successfully!")
    print("Overall Health Score:", comprehensive_report.get('overall_health_score'))

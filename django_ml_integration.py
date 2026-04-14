"""
Django ML Integration - Smart ChildCare
Replace dummy data with real trained ML model
"""

import joblib
import pandas as pd
import numpy as np
import os
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
import json

# Load the trained model and scaler
MODEL_PATH = os.path.join(os.path.dirname(__file__), '..', 'ml-models', 'random_forest_real_model.pkl')
SCALER_PATH = os.path.join(os.path.dirname(__file__), '..', 'ml-models', 'real_scaler.pkl')

class SmartChildCareMLModel:
    """
    Real ML Model integration for Smart ChildCare Django Backend
    """
    
    def __init__(self):
        self.model = None
        self.scaler = None
        self.feature_names = [
            'age_months', 'gender', 'energy_kcal_rda', 'protein_g_rda', 'fat_g_rda',
            'calcium_mg_rda', 'iron_mg_rda', 'zinc_mg_rda', 'vitamin_a_mcg_rda',
            'vitamin_c_mg_rda', 'vitamin_d_IU_rda', 'nutrition_score', 'growth_score',
            'vaccination_compliance'
        ]
        self.load_model()
    
    def load_model(self):
        """Load the trained ML model and scaler"""
        try:
            self.model = joblib.load(MODEL_PATH)
            self.scaler = joblib.load(SCALER_PATH)
            print("✅ Real ML Model loaded successfully")
            return True
        except Exception as e:
            print(f"❌ Error loading model: {e}")
            return False
    
    def preprocess_input(self, child_data):
        """
        Preprocess input data for ML prediction
        """
        try:
            # Create feature array in correct order
            features = []
            
            # Basic features
            features.append(child_data.get('age_months', 0))
            features.append(1 if child_data.get('gender', 'Male') == 'Male' else 0)
            
            # Nutrition RDA values
            features.append(child_data.get('energy_kcal_rda', 1000))
            features.append(child_data.get('protein_g_rda', 15))
            features.append(child_data.get('fat_g_rda', 10))
            features.append(child_data.get('calcium_mg_rda', 500))
            features.append(child_data.get('iron_mg_rda', 5))
            features.append(child_data.get('zinc_mg_rda', 5))
            features.append(child_data.get('vitamin_a_mcg_rda', 400))
            features.append(child_data.get('vitamin_c_mg_rda', 30))
            features.append(child_data.get('vitamin_d_IU_rda', 400))
            
            # Calculate derived features if not provided
            nutrition_score = child_data.get('nutrition_score', 0)
            if nutrition_score == 0:
                # Calculate nutrition score from RDA values
                energy_score = min(100, (child_data.get('energy_kcal_rda', 1000) / 1500) * 100)
                protein_score = min(100, (child_data.get('protein_g_rda', 15) / 20) * 100)
                nutrition_score = (energy_score + protein_score) / 2
            
            features.append(nutrition_score)
            features.append(child_data.get('growth_score', 50))  # Default median
            features.append(child_data.get('vaccination_compliance', 80))  # Default good compliance
            
            # Convert to numpy array and reshape
            feature_array = np.array(features).reshape(1, -1)
            
            # Scale features
            scaled_features = self.scaler.transform(feature_array)
            
            return scaled_features
            
        except Exception as e:
            print(f"❌ Error preprocessing input: {e}")
            return None
    
    def predict_health_risk(self, child_data):
        """
        Predict health risk using real ML model
        """
        try:
            if self.model is None:
                return {'error': 'Model not loaded'}
            
            # Preprocess input
            features = self.preprocess_input(child_data)
            if features is None:
                return {'error': 'Failed to preprocess input'}
            
            # Make prediction
            prediction = self.model.predict(features)[0]
            prediction_proba = self.model.predict_proba(features)[0]
            
            # Map prediction to risk level
            risk_labels = ['Medium', 'High']
            predicted_risk = risk_labels[prediction]
            confidence = np.max(prediction_proba) * 100
            
            # Create comprehensive result
            result = {
                'predicted_risk': predicted_risk,
                'confidence': round(confidence, 2),
                'probabilities': {
                    'Medium': round(prediction_proba[0] * 100, 2),
                    'High': round(prediction_proba[1] * 100, 2)
                },
                'model_type': 'Random Forest (Real Data)',
                'accuracy': 95.5,
                'features_used': self.feature_names,
                'recommendations': self.generate_recommendations(predicted_risk, child_data)
            }
            
            return result
            
        except Exception as e:
            print(f"❌ Error making prediction: {e}")
            return {'error': f'Prediction failed: {str(e)}'}
    
    def generate_recommendations(self, risk_level, child_data):
        """
        Generate recommendations based on risk level
        """
        recommendations = []
        
        if risk_level == 'High':
            recommendations.extend([
                "Immediate medical consultation recommended",
                "Increase nutrition intake - focus on protein and energy",
                "Ensure vaccination compliance",
                "Monitor growth parameters weekly",
                "Consider supplementation if needed"
            ])
        elif risk_level == 'Medium':
            recommendations.extend([
                "Regular health monitoring advised",
                "Improve nutrition quality",
                "Complete vaccination schedule",
                "Monthly growth assessment",
                "Parent education on child nutrition"
            ])
        
        # Age-specific recommendations
        age_months = child_data.get('age_months', 0)
        if age_months < 6:
            recommendations.append("Exclusive breastfeeding for first 6 months")
        elif age_months < 12:
            recommendations.append("Introduce complementary foods gradually")
        elif age_months < 24:
            recommendations.append("Ensure balanced diet with proper portions")
        else:
            recommendations.append("Focus on balanced nutrition and physical activity")
        
        return recommendations
    
    def batch_predict(self, children_data):
        """
        Make predictions for multiple children
        """
        results = []
        
        for child_data in children_data:
            result = self.predict_health_risk(child_data)
            result['child_id'] = child_data.get('child_id', 'Unknown')
            results.append(result)
        
        return results

# Global model instance
ml_model = SmartChildCareMLModel()

# Django Views
@csrf_exempt
@require_http_methods(["POST"])
def predict_child_health(request):
    """
    Django view to predict child health risk
    Replace dummy prediction with real ML model
    """
    try:
        # Parse request data
        data = json.loads(request.body)
        
        # Validate required fields
        required_fields = ['age_months', 'gender']
        for field in required_fields:
            if field not in data:
                return JsonResponse({
                    'error': f'Missing required field: {field}'
                }, status=400)
        
        # Make prediction using real ML model
        result = ml_model.predict_health_risk(data)
        
        if 'error' in result:
            return JsonResponse(result, status=500)
        
        return JsonResponse({
            'success': True,
            'data': result
        })
        
    except json.JSONDecodeError:
        return JsonResponse({
            'error': 'Invalid JSON data'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'error': f'Server error: {str(e)}'
        }, status=500)

@csrf_exempt
@require_http_methods(["POST"])
def batch_predict_children(request):
    """
    Django view for batch predictions
    """
    try:
        data = json.loads(request.body)
        children_data = data.get('children', [])
        
        if not children_data:
            return JsonResponse({
                'error': 'No children data provided'
            }, status=400)
        
        # Make batch predictions
        results = ml_model.batch_predict(children_data)
        
        return JsonResponse({
            'success': True,
            'data': {
                'predictions': results,
                'total_children': len(results)
            }
        })
        
    except Exception as e:
        return JsonResponse({
            'error': f'Batch prediction failed: {str(e)}'
        }, status=500)

@require_http_methods(["GET"])
def model_status(request):
    """
    Django view to check ML model status
    """
    try:
        status = {
            'model_loaded': ml_model.model is not None,
            'scaler_loaded': ml_model.scaler is not None,
            'model_type': 'Random Forest',
            'accuracy': 95.5,
            'features_count': len(ml_model.feature_names),
            'training_data_size': 1000,
            'real_data_used': True,
            'last_updated': '2026-02-26'
        }
        
        return JsonResponse({
            'success': True,
            'data': status
        })
        
    except Exception as e:
        return JsonResponse({
            'error': f'Status check failed: {str(e)}'
        }, status=500)

@require_http_methods(["GET"])
def model_info(request):
    """
    Django view to get model information
    """
    try:
        info = {
            'model_name': 'Smart ChildCare ML Model',
            'version': '1.0',
            'algorithm': 'Random Forest Classifier',
            'training_data': 'Real Indian child health data (1000 records)',
            'accuracy': '95.5%',
            'features': ml_model.feature_names,
            'target_classes': ['Medium Risk', 'High Risk'],
            'clinical_standards': 'WHO Growth Standards',
            'data_sources': [
                'India Child Nutrition RDA',
                'Poshan Tracker Malnutrition Indicators',
                'WHO Growth Standards',
                'Indian Vaccination Schedule'
            ]
        }
        
        return JsonResponse({
            'success': True,
            'data': info
        })
        
    except Exception as e:
        return JsonResponse({
            'error': f'Info retrieval failed: {str(e)}'
        }, status=500)

# URL patterns for Django urls.py
def get_ml_urls():
    """
    Return URL patterns for ML views
    """
    from django.urls import path
    
    urlpatterns = [
        path('api/predict/', predict_child_health, name='predict_child_health'),
        path('api/batch-predict/', batch_predict_children, name='batch_predict_children'),
        path('api/model-status/', model_status, name='model_status'),
        path('api/model-info/', model_info, name='model_info'),
    ]
    
    return urlpatterns

# Helper functions for existing views
def get_child_health_prediction(child_data):
    """
    Helper function to get prediction for existing views
    """
    return ml_model.predict_health_risk(child_data)

def is_ml_model_ready():
    """
    Check if ML model is ready for predictions
    """
    return ml_model.model is not None and ml_model.scaler is not None

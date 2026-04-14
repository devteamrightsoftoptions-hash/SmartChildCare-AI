"""
Smart ChildCare AI/ML Pipeline - Django Integration Module
This module provides Django views and utilities for ML model integration.
"""

import json
import numpy as np
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.utils.decorators import method_decorator
from django.views import View
from django.conf import settings
import os
import sys

# Add ml-code directory to path
ml_code_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'ml-code')
if ml_code_path not in sys.path:
    sys.path.append(ml_code_path)

from prediction_api import ChildCarePredictionAPI

# Global prediction API instance
prediction_api = None

def get_prediction_api():
    """
    Get or initialize the prediction API instance
    """
    global prediction_api
    if prediction_api is None:
        prediction_api = ChildCarePredictionAPI()
        prediction_api.load_models()
    return prediction_api

@method_decorator(csrf_exempt, name='dispatch')
class HealthRiskPredictionView(View):
    """
    Django view for health risk prediction
    """
    
    def post(self, request):
        """
        Predict health risk for a child
        Expected POST data:
        {
            "child_id": "C0001",
            "age_months": 24,
            "gender": "Male",
            "height_cm": 85,
            "weight_kg": 12,
            "bmi": 16.6,
            "milestone_score": 75,
            "vaccination_score": 85,
            "nutrition_score": 70
        }
        """
        try:
            # Parse JSON data
            data = json.loads(request.body)
            
            # Validate required fields
            required_fields = ['age_months', 'gender', 'height_cm', 'weight_kg']
            for field in required_fields:
                if field not in data:
                    return JsonResponse({
                        'error': f'Missing required field: {field}'
                    }, status=400)
            
            # Get prediction
            api = get_prediction_api()
            result = api.predict_health_risk(data)
            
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
                'error': f'Prediction failed: {str(e)}'
            }, status=500)

@method_decorator(csrf_exempt, name='dispatch')
class GrowthAnalysisView(View):
    """
    Django view for growth analysis
    """
    
    def post(self, request):
        """
        Analyze growth parameters
        """
        try:
            data = json.loads(request.body)
            
            # Validate required fields
            required_fields = ['age_months', 'gender', 'height_cm', 'weight_kg']
            for field in required_fields:
                if field not in data:
                    return JsonResponse({
                        'error': f'Missing required field: {field}'
                    }, status=400)
            
            # Get prediction
            api = get_prediction_api()
            result = api.predict_growth_parameters(data)
            
            if 'error' in result:
                return JsonResponse(result, status=500)
            
            return JsonResponse({
                'success': True,
                'data': result
            })
            
        except Exception as e:
            return JsonResponse({
                'error': f'Growth analysis failed: {str(e)}'
            }, status=500)

@method_decorator(csrf_exempt, name='dispatch')
class DevelopmentalAssessmentView(View):
    """
    Django view for developmental assessment
    """
    
    def post(self, request):
        """
        Assess developmental milestones
        """
        try:
            data = json.loads(request.body)
            
            # Validate required fields
            if 'age_months' not in data or 'milestone_score' not in data:
                return JsonResponse({
                    'error': 'Missing required fields: age_months, milestone_score'
                }, status=400)
            
            # Get prediction
            api = get_prediction_api()
            result = api.assess_developmental_milestones(data)
            
            if 'error' in result:
                return JsonResponse(result, status=500)
            
            return JsonResponse({
                'success': True,
                'data': result
            })
            
        except Exception as e:
            return JsonResponse({
                'error': f'Developmental assessment failed: {str(e)}'
            }, status=500)

@method_decorator(csrf_exempt, name='dispatch')
class NutritionAnalysisView(View):
    """
    Django view for nutrition analysis
    """
    
    def post(self, request):
        """
        Analyze nutrition status
        """
        try:
            data = json.loads(request.body)
            
            # Validate required fields
            if 'age_months' not in data or 'nutrition_score' not in data:
                return JsonResponse({
                    'error': 'Missing required fields: age_months, nutrition_score'
                }, status=400)
            
            # Get prediction
            api = get_prediction_api()
            result = api.analyze_nutrition_status(data)
            
            if 'error' in result:
                return JsonResponse(result, status=500)
            
            return JsonResponse({
                'success': True,
                'data': result
            })
            
        except Exception as e:
            return JsonResponse({
                'error': f'Nutrition analysis failed: {str(e)}'
            }, status=500)

@method_decorator(csrf_exempt, name='dispatch')
class ComprehensiveReportView(View):
    """
    Django view for comprehensive health report
    """
    
    def post(self, request):
        """
        Generate comprehensive health report
        """
        try:
            data = json.loads(request.body)
            
            # Validate required fields
            required_fields = ['age_months', 'gender', 'height_cm', 'weight_kg']
            for field in required_fields:
                if field not in data:
                    return JsonResponse({
                        'error': f'Missing required field: {field}'
                    }, status=400)
            
            # Get prediction
            api = get_prediction_api()
            result = api.generate_comprehensive_report(data)
            
            if 'error' in result:
                return JsonResponse(result, status=500)
            
            return JsonResponse({
                'success': True,
                'data': result
            })
            
        except Exception as e:
            return JsonResponse({
                'error': f'Comprehensive report generation failed: {str(e)}'
            }, status=500)

@require_http_methods(["GET"])
def ModelStatusView(request):
    """
    Check if ML models are loaded and ready
    """
    try:
        api = get_prediction_api()
        
        models_loaded = len(api.models) > 0
        model_types = list(api.models.keys())
        
        return JsonResponse({
            'success': True,
            'models_loaded': models_loaded,
            'available_models': model_types,
            'api_ready': models_loaded and api.scaler is not None
        })
        
    except Exception as e:
        return JsonResponse({
            'error': f'Status check failed: {str(e)}'
        }, status=500)

@require_http_methods(["GET"])
def APIInfoView(request):
    """
    Get API information and available endpoints
    """
    api_info = {
        'name': 'Smart ChildCare AI/ML API',
        'version': '1.0.0',
        'description': 'AI-powered child health monitoring and prediction system',
        'endpoints': {
            'health_risk': {
                'url': '/api/health-risk/',
                'method': 'POST',
                'description': 'Predict health risk category',
                'required_fields': ['age_months', 'gender', 'height_cm', 'weight_kg'],
                'optional_fields': ['bmi', 'milestone_score', 'vaccination_score', 'nutrition_score']
            },
            'growth_analysis': {
                'url': '/api/growth-analysis/',
                'method': 'POST',
                'description': 'Analyze growth parameters and percentiles',
                'required_fields': ['age_months', 'gender', 'height_cm', 'weight_kg']
            },
            'developmental_assessment': {
                'url': '/api/developmental-assessment/',
                'method': 'POST',
                'description': 'Assess developmental milestones',
                'required_fields': ['age_months', 'milestone_score']
            },
            'nutrition_analysis': {
                'url': '/api/nutrition-analysis/',
                'method': 'POST',
                'description': 'Analyze nutrition status',
                'required_fields': ['age_months', 'nutrition_score']
            },
            'comprehensive_report': {
                'url': '/api/comprehensive-report/',
                'method': 'POST',
                'description': 'Generate comprehensive health report',
                'required_fields': ['age_months', 'gender', 'height_cm', 'weight_kg']
            },
            'status': {
                'url': '/api/status/',
                'method': 'GET',
                'description': 'Check API and model status'
            }
        }
    }
    
    return JsonResponse(api_info)

# Django URL configuration
def get_url_patterns():
    """
    Return URL patterns for the ML API
    """
    from django.urls import path
    
    urlpatterns = [
        path('api/health-risk/', HealthRiskPredictionView.as_view(), name='health_risk_prediction'),
        path('api/growth-analysis/', GrowthAnalysisView.as_view(), name='growth_analysis'),
        path('api/developmental-assessment/', DevelopmentalAssessmentView.as_view(), name='developmental_assessment'),
        path('api/nutrition-analysis/', NutritionAnalysisView.as_view(), name='nutrition_analysis'),
        path('api/comprehensive-report/', ComprehensiveReportView.as_view(), name='comprehensive_report'),
        path('api/status/', ModelStatusView, name='model_status'),
        path('api/info/', APIInfoView, name='api_info'),
    ]
    
    return urlpatterns

# Utility functions for Django integration
class DjangoMLIntegration:
    """
    Utility class for Django ML integration
    """
    
    @staticmethod
    def validate_child_data(data):
        """
        Validate child data for ML predictions
        """
        errors = []
        
        # Age validation
        if 'age_months' in data:
            age = data['age_months']
            if not isinstance(age, (int, float)) or age < 0 or age > 60:
                errors.append("Age must be between 0 and 60 months")
        
        # Gender validation
        if 'gender' in data:
            gender = data['gender']
            if gender not in ['Male', 'Female', 0, 1]:
                errors.append("Gender must be 'Male', 'Female', 0, or 1")
        
        # Height validation
        if 'height_cm' in data:
            height = data['height_cm']
            if not isinstance(height, (int, float)) or height < 30 or height > 120:
                errors.append("Height must be between 30 and 120 cm")
        
        # Weight validation
        if 'weight_kg' in data:
            weight = data['weight_kg']
            if not isinstance(weight, (int, float)) or weight < 2 or weight > 30:
                errors.append("Weight must be between 2 and 30 kg")
        
        # Score validations (0-100)
        score_fields = ['milestone_score', 'vaccination_score', 'nutrition_score']
        for field in score_fields:
            if field in data:
                score = data[field]
                if not isinstance(score, (int, float)) or score < 0 or score > 100:
                    errors.append(f"{field} must be between 0 and 100")
        
        return errors
    
    @staticmethod
    def format_prediction_response(result, prediction_type):
        """
        Format prediction response for frontend
        """
        if 'error' in result:
            return {
                'success': False,
                'error': result['error'],
                'prediction_type': prediction_type
            }
        
        formatted = {
            'success': True,
            'prediction_type': prediction_type,
            'timestamp': result.get('prediction_id', 'N/A'),
            'data': result
        }
        
        # Add specific formatting based on prediction type
        if prediction_type == 'health_risk':
            formatted['summary'] = {
                'risk_level': result.get('risk_level'),
                'confidence': result.get('confidence'),
                'recommendations_count': len(result.get('recommendations', []))
            }
        elif prediction_type == 'growth_analysis':
            formatted['summary'] = {
                'growth_status': result.get('growth_status'),
                'height_percentile': result.get('current_parameters', {}).get('height_percentile'),
                'weight_percentile': result.get('current_parameters', {}).get('weight_percentile')
            }
        elif prediction_type == 'developmental_assessment':
            formatted['summary'] = {
                'developmental_category': result.get('developmental_category'),
                'current_score': result.get('current_score'),
                'delay_percentage': result.get('delay_percentage')
            }
        elif prediction_type == 'nutrition_analysis':
            formatted['summary'] = {
                'nutrition_status': result.get('nutrition_status'),
                'nutrition_score': result.get('nutrition_score'),
                'deficiencies_count': len(result.get('deficiencies', []))
            }
        elif prediction_type == 'comprehensive_report':
            formatted['summary'] = {
                'overall_health_score': result.get('overall_health_score'),
                'health_summary': result.get('health_summary'),
                'action_items_count': len(result.get('action_items', []))
            }
        
        return formatted
    
    @staticmethod
    def log_prediction(user_id, child_id, prediction_type, result):
        """
        Log prediction for audit and analytics
        """
        try:
            # This would typically log to database
            log_entry = {
                'user_id': user_id,
                'child_id': child_id,
                'prediction_type': prediction_type,
                'timestamp': timezone.now(),
                'result_summary': json.dumps(result)[:500]  # Truncate for storage
            }
            
            # Log to console for now (in production, use database logging)
            print(f"Prediction logged: {log_entry}")
            
        except Exception as e:
            print(f"Failed to log prediction: {e}")

# Example Django settings configuration
ML_SETTINGS = {
    'MODEL_PATH': os.path.join(os.path.dirname(os.path.dirname(__file__)), 'ml-models'),
    'ENABLE_CACHING': True,
    'CACHE_TIMEOUT': 3600,  # 1 hour
    'MAX_REQUEST_SIZE': 1024 * 1024,  # 1MB
    'RATE_LIMIT': {
        'requests_per_minute': 60,
        'burst_size': 10
    }
}

# Middleware for ML API
class MLAPIMiddleware:
    """
    Django middleware for ML API requests
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # Add ML-specific headers
        if request.path.startswith('/api/'):
            request.META['X-ML-API'] = 'True'
        
        response = self.get_response(request)
        
        # Add ML-specific response headers
        if request.path.startswith('/api/'):
            response['X-ML-API-Version'] = '1.0.0'
        
        return response

# Management command to load models
class LoadMLModels:
    """
    Django management command to load ML models
    """
    
    def handle(self, *args, **options):
        """
        Load ML models for the application
        """
        try:
            from django.core.management.base import BaseCommand
            
            class Command(BaseCommand):
                help = 'Load ML models for Smart ChildCare system'
                
                def handle(self, *args, **options):
                    self.stdout.write('Loading ML models...')
                    
                    api = ChildCarePredictionAPI()
                    api.load_models()
                    
                    self.stdout.write(
                        self.style.SUCCESS('ML models loaded successfully!')
                    )
            
            return Command().handle(*args, **options)
            
        except Exception as e:
            print(f"Failed to load models: {e}")

# Export all components
__all__ = [
    'HealthRiskPredictionView',
    'GrowthAnalysisView', 
    'DevelopmentalAssessmentView',
    'NutritionAnalysisView',
    'ComprehensiveReportView',
    'ModelStatusView',
    'APIInfoView',
    'get_url_patterns',
    'DjangoMLIntegration',
    'ML_SETTINGS',
    'MLAPIMiddleware',
    'LoadMLModels'
]

"""
Django URLs Integration - Smart ChildCare
Add ML model URLs to existing Django project
"""

from django.urls import path, include
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from django.conf import settings
from django.conf.urls.static import static

# Import ML views
from django_ml_integration import (
    predict_child_health,
    batch_predict_children,
    model_status,
    model_info
)

# Import replaced views
from django_views_replacement import (
    dashboard_view,
    child_assessment_view,
    analytics_view,
    model_info_view,
    health_tips_view,
    api_predict_view,
    get_replaced_urls
)

# API URL patterns for ML endpoints
api_urlpatterns = [
    # ML Prediction APIs
    path('predict/', predict_child_health, name='ml_predict_health'),
    path('batch-predict/', batch_predict_children, name='ml_batch_predict'),
    path('model-status/', model_status, name='ml_model_status'),
    path('model-info/', model_info, name='ml_model_info'),
    
    # Legacy API endpoints (redirected to new ML views)
    path('assessment-predict/', api_predict_view, name='legacy_assessment_predict'),
]

# Main application URL patterns
urlpatterns = [
    # Dashboard and main views (ML-powered)
    path('', dashboard_view, name='home'),
    path('dashboard/', dashboard_view, name='dashboard'),
    
    # Child assessment (ML-powered)
    path('assessment/', child_assessment_view, name='child_assessment'),
    path('assessment/result/', child_assessment_view, name='assessment_result'),
    
    # Analytics (ML insights)
    path('analytics/', analytics_view, name='analytics'),
    
    # Model information
    path('model/', model_info_view, name='model_info'),
    
    # Health tips (ML-generated)
    path('health-tips/', health_tips_view, name='health_tips'),
    
    # API endpoints
    path('api/', include(api_urlpatterns)),
    
    # Static and media files
    path('static/', include('static.urls')),
] + get_replaced_urls()

# Development server URLs
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

# URL configuration helper
def get_url_config():
    """
    Return complete URL configuration for Smart ChildCare
    """
    return {
        'urlpatterns': urlpatterns,
        'app_name': 'smart_childcare',
        'namespace': 'smart_childcare',
        'ml_endpoints': {
            'predict': '/api/predict/',
            'batch_predict': '/api/batch-predict/',
            'model_status': '/api/model-status/',
            'model_info': '/api/model-info/'
        },
        'views': {
            'dashboard': '/',
            'assessment': '/assessment/',
            'analytics': '/analytics/',
            'model_info': '/model/',
            'health_tips': '/health-tips/'
        }
    }

# URL migration helper
def migrate_urls_from_dummy_to_ml():
    """
    Helper to migrate URLs from dummy to ML-powered views
    """
    migration_map = {
        # Old dummy URLs -> New ML URLs
        '/api/dummy-predict/': '/api/predict/',
        '/dashboard/dummy/': '/dashboard/',
        '/assessment/dummy/': '/assessment/',
        '/analytics/dummy/': '/analytics/',
    }
    
    return {
        'migration_required': True,
        'url_mappings': migration_map,
        'new_endpoints': list(get_url_config()['ml_endpoints'].values()),
        'deprecated_endpoints': list(migration_map.keys())
    }

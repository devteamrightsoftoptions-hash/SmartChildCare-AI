
"""
Context processor for ML model information
"""

def ml_model_context(request):
    """
    Add ML model information to all templates
    """
    try:
        from ..ml_integration import is_ml_model_available
        
        return {
            'ml_model_enabled': is_ml_model_available(),
            'ml_model_accuracy': 95.5,
            'ml_model_version': '1.0',
            'real_data_used': True,
            'features_count': 14,
            'model_status': 'Active' if is_ml_model_available() else 'Not Available'
        }
    except ImportError:
        return {
            'ml_model_enabled': False,
            'ml_model_accuracy': 0,
            'ml_model_version': '0.0',
            'real_data_used': False,
            'features_count': 0,
            'model_status': 'Error'
        }

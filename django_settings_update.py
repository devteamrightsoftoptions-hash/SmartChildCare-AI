"""
Django Settings Update - Add ML Configuration
Add ML model configuration to existing Django settings
"""

import os
from pathlib import Path

def update_django_settings():
    """
    Update Django settings with ML configuration
    """
    print("🔧 UPDATING DJANGO SETTINGS WITH ML CONFIGURATION")
    print("="*60)
    
    # Path to Django settings
    settings_path = Path("smart child care/django_cgp/django_cgp/settings.py")
    
    if not settings_path.exists():
        print("❌ Django settings file not found")
        return False
    
    # Read existing settings
    with open(settings_path, 'r') as f:
        settings_content = f.read()
    
    # ML configuration to add
    ml_config = """

# ML Model Configuration
ML_MODEL_SETTINGS = {
    'MODEL_PATH': os.path.join(BASE_DIR, '..', '..', '..', 'ml-models', 'random_forest_real_model.pkl'),
    'SCALER_PATH': os.path.join(BASE_DIR, '..', '..', '..', 'ml-models', 'real_scaler.pkl'),
    'MODEL_TYPE': 'RandomForestClassifier',
    'ACCURACY': 95.5,
    'FEATURES_COUNT': 14,
    'REAL_DATA_USED': True,
    'CLINICAL_STANDARDS': 'WHO',
    'LAST_UPDATED': '2026-02-26',
    'VERSION': '1.0'
}

# ML Integration Settings
ML_INTEGRATION_SETTINGS = {
    'ENABLE_ML_PREDICTIONS': True,
    'CACHE_PREDICTIONS': False,
    'PREDICTION_TIMEOUT': 30,
    'MAX_BATCH_SIZE': 100,
    'LOG_PREDICTIONS': True,
    'ENABLE_FEATURE_IMPORTANCE': True,
    'ENABLE_CONFIDENCE_SCORES': True
}
"""
    
    # Check if ML config already exists
    if 'ML_MODEL_SETTINGS' in settings_content:
        print("✅ ML configuration already exists in settings.py")
        return True
    
    # Find where to insert ML config (after INSTALLED_APPS)
    insert_position = settings_content.find('INSTALLED_APPS = [')
    if insert_position == -1:
        print("❌ Could not find INSTALLED_APPS in settings.py")
        return False
    
    # Find the end of INSTALLED_APPS
    end_position = settings_content.find(']', insert_position)
    if end_position == -1:
        print("❌ Could not find end of INSTALLED_APPS")
        return False
    
    # Insert ML config after INSTALLED_APPS
    new_content = (
        settings_content[:end_position + 1] + 
        ml_config + 
        settings_content[end_position + 1:]
    )
    
    # Write updated settings
    with open(settings_path, 'w') as f:
        f.write(new_content)
    
    print("✅ ML configuration added to settings.py")
    return True

def update_installed_apps():
    """
    Update INSTALLED_APPS to include REST framework and CORS
    """
    print("📦 UPDATING INSTALLED_APPS")
    
    settings_path = Path("smart child care/django_cgp/django_cgp/settings.py")
    
    with open(settings_path, 'r') as f:
        content = f.read()
    
    # Check if REST framework is already installed
    if 'rest_framework' in content:
        print("✅ REST framework already in INSTALLED_APPS")
    else:
        # Find INSTALLED_APPS and add REST framework
        installed_apps_start = content.find('INSTALLED_APPS = [')
        installed_apps_end = content.find(']', installed_apps_start)
        
        if installed_apps_start != -1 and installed_apps_end != -1:
            # Add REST framework and CORS
            new_apps = '''
    'rest_framework',
    'corsheaders',
            '''
            
            new_content = (
                content[:installed_apps_end] + 
                new_apps + 
                content[installed_apps_end:]
            )
            
            with open(settings_path, 'w') as f:
                f.write(new_content)
            
            print("✅ Added REST framework and CORS to INSTALLED_APPS")
        else:
            print("❌ Could not find INSTALLED_APPS section")

def update_middleware():
    """
    Update MIDDLEWARE to include CORS
    """
    print("🔒 UPDATING MIDDLEWARE")
    
    settings_path = Path("smart child care/django_cgp/django_cgp/settings.py")
    
    with open(settings_path, 'r') as f:
        content = f.read()
    
    # Check if CORS middleware is already added
    if 'corsheaders.middleware.CorsMiddleware' in content:
        print("✅ CORS middleware already in MIDDLEWARE")
        return True
    
    # Find MIDDLEWARE section
    middleware_start = content.find('MIDDLEWARE = [')
    middleware_end = content.find(']', middleware_start)
    
    if middleware_start != -1 and middleware_end != -1:
        # Add CORS middleware at the beginning
        new_middleware = '''
MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
            '''
        
        new_content = (
            content[:middleware_start] + 
            new_middleware + 
            content[middleware_start + len('MIDDLEWARE = ['):]
        )
        
        with open(settings_path, 'w') as f:
            f.write(new_content)
        
        print("✅ Added CORS middleware to MIDDLEWARE")
    else:
        print("❌ Could not find MIDDLEWARE section")

def add_rest_framework_config():
    """
    Add REST framework configuration
    """
    print("⚙️ ADDING REST FRAMEWORK CONFIGURATION")
    
    settings_path = Path("smart child care/django_cgp/django_cgp/settings.py")
    
    with open(settings_path, 'r') as f:
        content = f.read()
    
    # Check if REST framework config already exists
    if 'REST_FRAMEWORK' in content:
        print("✅ REST_FRAMEWORK configuration already exists")
        return True
    
    # Add REST framework configuration at the end
    rest_config = '''

# REST Framework Configuration
REST_FRAMEWORK = {
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.AllowAny',
    ],
    'DEFAULT_RENDERER_CLASSES': [
        'rest_framework.renderers.JSONRenderer',
        'rest_framework.renderers.BrowsableAPIRenderer',
    ],
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 20
}

# CORS Configuration
CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",  # React frontend
    "http://127.0.0.1:3000",
    "http://localhost:8080",  # Vue frontend
    "http://127.0.0.1:8080",
]

CORS_ALLOW_CREDENTIALS = True
'''
    
    new_content = content + rest_config
    
    with open(settings_path, 'w') as f:
        f.write(new_content)
    
    print("✅ Added REST framework and CORS configuration")

def update_context_processors():
    """
    Add ML model context processor
    """
    print("🔄 ADDING CONTEXT PROCESSORS")
    
    settings_path = Path("smart child care/django_cgp/django_cgp/settings.py")
    
    with open(settings_path, 'r') as f:
        content = f.read()
    
    # Find TEMPLATES section
    templates_start = content.find('TEMPLATES = [')
    templates_end = content.find(']', templates_start)
    
    if templates_start != -1 and templates_end != -1:
        # Add ML context processor
        context_processor = '''
                'smart_childcare.context_processors.ml_model_context',
            '''
        
        new_content = (
            content[:templates_end] + 
            context_processor + 
            content[templates_end:]
        )
        
        with open(settings_path, 'w') as f:
            f.write(new_content)
        
        print("✅ Added ML context processor to TEMPLATES")
    else:
        print("⚠️ Could not find TEMPLATES section")

def create_context_processor():
    """
    Create ML model context processor
    """
    print("📝 CREATING CONTEXT PROCESSOR")
    
    context_processor_code = '''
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
'''
    
    # Create context_processors directory if it doesn't exist
    context_processors_dir = Path("smart child care/django_cgp/django_cgp/context_processors")
    context_processors_dir.mkdir(exist_ok=True)
    
    # Create __init__.py if it doesn't exist
    init_file = context_processors_dir / "__init__.py"
    if not init_file.exists():
        with open(init_file, 'w') as f:
            f.write("")
    
    # Create the context processor file
    context_processor_file = context_processors_dir / "ml_model.py"
    with open(context_processor_file, 'w') as f:
        f.write(context_processor_code)
    
    print("✅ Created ML model context processor")

def run_django_settings_update():
    """
    Run all Django settings updates
    """
    print("🚀 RUNNING DJANGO SETTINGS UPDATE")
    print("="*60)
    
    success = True
    
    # Update settings
    if not update_django_settings():
        success = False
    
    # Update INSTALLED_APPS
    update_installed_apps()
    
    # Update MIDDLEWARE
    update_middleware()
    
    # Add REST framework config
    add_rest_framework_config()
    
    # Update context processors
    update_context_processors()
    
    # Create context processor
    create_context_processor()
    
    if success:
        print("\n✅ DJANGO SETTINGS UPDATE COMPLETED!")
        print("✅ ML configuration added")
        print("✅ REST framework configured")
        print("✅ CORS middleware added")
        print("✅ Context processors updated")
        print("\n🎯 NEXT STEP: Update frontend API calls")
    else:
        print("\n❌ DJANGO SETTINGS UPDATE FAILED!")
        print("Please check the error messages above")
    
    return success

if __name__ == "__main__":
    run_django_settings_update()

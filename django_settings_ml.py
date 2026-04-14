"""
Django Settings Update - Smart ChildCare
Add ML model configuration to Django settings
"""

import os
from pathlib import Path

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# ML Model Configuration
ML_MODEL_SETTINGS = {
    'MODEL_PATH': os.path.join(BASE_DIR, 'ml-models', 'random_forest_real_model.pkl'),
    'SCALER_PATH': os.path.join(BASE_DIR, 'ml-models', 'real_scaler.pkl'),
    'MODEL_TYPE': 'RandomForestClassifier',
    'ACCURACY': 95.5,
    'FEATURES_COUNT': 14,
    'REAL_DATA_USED': True,
    'CLINICAL_STANDARDS': 'WHO',
    'LAST_UPDATED': '2026-02-26',
    'VERSION': '1.0'
}

# Quick settings development setup
if os.environ.get('QUICK_SETUP') == 'True':
    DEBUG = True
    SECRET_KEY = 'django-insecure-development-key-for-smart-childcare-ml-integration'
    ALLOWED_HOSTS = ['localhost', '127.0.0.1', '0.0.0.0']
    
    # Database
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        }
    }
    
    # Installed apps
    INSTALLED_APPS = [
        'django.contrib.admin',
        'django.contrib.auth',
        'django.contrib.contenttypes',
        'django.contrib.sessions',
        'django.contrib.messages',
        'django.contrib.staticfiles',
        'rest_framework',  # For API endpoints
        'corsheaders',     # For frontend integration
        'smart_childcare', # Main app
    ]
    
    # Middleware
    MIDDLEWARE = [
        'corsheaders.middleware.CorsMiddleware',
        'django.middleware.security.SecurityMiddleware',
        'django.contrib.sessions.middleware.SessionMiddleware',
        'django.middleware.common.CommonMiddleware',
        'django.middleware.csrf.CsrfViewMiddleware',
        'django.contrib.auth.middleware.AuthenticationMiddleware',
        'django.contrib.messages.middleware.MessageMiddleware',
        'django.middleware.clickjacking.XFrameOptionsMiddleware',
    ]
    
    ROOT_URLCONF = 'smart_childcare.urls'
    
    TEMPLATES = [
        {
            'BACKEND': 'django.template.backends.django.DjangoTemplates',
            'DIRS': [BASE_DIR / 'templates'],
            'APP_DIRS': True,
            'OPTIONS': {
                'context_processors': [
                    'django.template.context_processors.debug',
                    'django.template.context_processors.request',
                    'django.contrib.auth.context_processors.auth',
                    'django.contrib.messages.context_processors.messages',
                    'smart_childcare.context_processors.ml_model_context',
                ],
            },
        },
    ]
    
    # Static files
    STATIC_URL = '/static/'
    STATICFILES_DIRS = [
        BASE_DIR / 'static',
    ]
    STATIC_ROOT = BASE_DIR / 'staticfiles'
    
    # Media files
    MEDIA_URL = '/media/'
    MEDIA_ROOT = BASE_DIR / 'media'
    
    # Internationalization
    LANGUAGE_CODE = 'en-us'
    TIME_ZONE = 'UTC'
    USE_I18N = True
    USE_TZ = True
    
    # Security settings for development
    SECURE_BROWSER_XSS_FILTER = False
    SECURE_CONTENT_TYPE_NOSNIFF = False
    X_FRAME_OPTIONS = 'DENY'
    
    # REST Framework settings
    REST_FRAMEWORK = {
        'DEFAULT_PERMISSION_CLASSES': [
            'rest_framework.permissions.AllowAny',  # For development
        ],
        'DEFAULT_RENDERER_CLASSES': [
            'rest_framework.renderers.JSONRenderer',
            'rest_framework.renderers.BrowsableAPIRenderer',
        ],
        'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
        'PAGE_SIZE': 20
    }
    
    # CORS settings for frontend integration
    CORS_ALLOWED_ORIGINS = [
        "http://localhost:3000",  # React frontend
        "http://127.0.0.1:3000",
        "http://localhost:8080",  # Vue frontend
        "http://127.0.0.1:8080",
    ]
    
    CORS_ALLOW_CREDENTIALS = True
    
    # Logging
    LOGGING = {
        'version': 1,
        'disable_existing_loggers': False,
        'handlers': {
            'file': {
                'level': 'INFO',
                'class': 'logging.FileHandler',
                'filename': BASE_DIR / 'django.log',
            },
            'console': {
                'level': 'INFO',
                'class': 'logging.StreamHandler',
            },
        },
        'loggers': {
            'django': {
                'handlers': ['file', 'console'],
                'level': 'INFO',
                'propagate': True,
            },
            'smart_childcare': {
                'handlers': ['file', 'console'],
                'level': 'INFO',
                'propagate': True,
            },
        },
    }

# Context processors for templates
def ml_model_context(request):
    """
    Add ML model information to all templates
    """
    from django_ml_integration import is_ml_model_ready
    
    return {
        'ml_model_enabled': is_ml_model_ready(),
        'ml_model_accuracy': ML_MODEL_SETTINGS['ACCURACY'],
        'ml_model_version': ML_MODEL_SETTINGS['VERSION'],
        'real_data_used': ML_MODEL_SETTINGS['REAL_DATA_USED'],
        'features_count': ML_MODEL_SETTINGS['FEATURES_COUNT']
    }

# Environment-specific settings
def get_environment_settings():
    """
    Get settings based on environment
    """
    env = os.environ.get('DJANGO_ENV', 'development')
    
    if env == 'production':
        return {
            'DEBUG': False,
            'ALLOWED_HOSTS': ['yourdomain.com', 'www.yourdomain.com'],
            'SECURE_SSL_REDIRECT': True,
            'SECURE_BROWSER_XSS_FILTER': True,
            'SECURE_CONTENT_TYPE_NOSNIFF': True,
            'X_FRAME_OPTIONS': 'DENY',
            'CORS_ALLOWED_ORIGINS': ['https://yourdomain.com'],
        }
    elif env == 'staging':
        return {
            'DEBUG': True,
            'ALLOWED_HOSTS': ['staging.yourdomain.com'],
            'CORS_ALLOWED_ORIGINS': ['https://staging.yourdomain.com'],
        }
    else:
        return {
            'DEBUG': True,
            'ALLOWED_HOSTS': ['localhost', '127.0.0.1', '0.0.0.0'],
            'CORS_ALLOWED_ORIGINS': [
                "http://localhost:3000",
                "http://127.0.0.1:3000",
                "http://localhost:8080",
                "http://127.0.0.1:8080",
            ],
        }

# Apply environment-specific settings
env_settings = get_environment_settings()
for key, value in env_settings.items():
    globals()[key] = value

# ML Model validation
def validate_ml_model():
    """
    Validate ML model files exist and are accessible
    """
    model_exists = os.path.exists(ML_MODEL_SETTINGS['MODEL_PATH'])
    scaler_exists = os.path.exists(ML_MODEL_SETTINGS['SCALER_PATH'])
    
    if not model_exists:
        print(f"⚠️ Warning: ML model not found at {ML_MODEL_SETTINGS['MODEL_PATH']}")
    
    if not scaler_exists:
        print(f"⚠️ Warning: ML scaler not found at {ML_MODEL_SETTINGS['SCALER_PATH']}")
    
    return model_exists and scaler_exists

# Validate on startup
if not validate_ml_model():
    print("⚠️ ML model files not found. Please run ML training first.")
else:
    print("✅ ML model files validated successfully.")

# Settings for ML integration
ML_INTEGRATION_SETTINGS = {
    'ENABLE_ML_PREDICTIONS': True,
    'CACHE_PREDICTIONS': False,  # Set to True for production
    'PREDICTION_TIMEOUT': 30,  # seconds
    'MAX_BATCH_SIZE': 100,
    'LOG_PREDICTIONS': True,
    'ENABLE_FEATURE_IMPORTANCE': True,
    'ENABLE_CONFIDENCE_SCORES': True,
}

# Add to settings globals
globals().update(ML_INTEGRATION_SETTINGS)

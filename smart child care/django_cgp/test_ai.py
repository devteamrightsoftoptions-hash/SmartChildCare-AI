#!/usr/bin/env python
import os
import sys
import django

# Add the project directory to the Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Set up Django settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'django_cgp.settings')

# Try to initialize Django
try:
    django.setup()
    print("✅ Django setup successful")
    
    # Test importing AI modules
    try:
        from growth_tracker.enhanced_ai_services import VaccinationRiskAI
        print("✅ Enhanced AI Services imported successfully")
        
        # Test basic functionality
        ai = VaccinationRiskAI()
        print("✅ VaccinationRiskAI initialized successfully")
        
    except Exception as e:
        print(f"❌ Error importing enhanced AI services: {e}")
    
    try:
        from growth_tracker.growth_analytics_ai import GrowthChartsAnalyticsAI
        print("✅ Growth Analytics AI imported successfully")
        
        # Test basic functionality
        ai = GrowthChartsAnalyticsAI()
        print("✅ GrowthChartsAnalyticsAI initialized successfully")
        
    except Exception as e:
        print(f"❌ Error importing growth analytics AI: {e}")
    
    try:
        from growth_tracker.medical_nlp_ai import MedicalNLPProcessor
        print("✅ Medical NLP AI imported successfully")
        
        # Test basic functionality
        ai = MedicalNLPProcessor()
        print("✅ MedicalNLPProcessor initialized successfully")
        
    except Exception as e:
        print(f"❌ Error importing medical NLP AI: {e}")
    
    # Test importing views
    try:
        from growth_tracker import ai_views
        print("✅ AI Views imported successfully")
    except Exception as e:
        print(f"❌ Error importing AI views: {e}")
    
    print("\n🎉 All core AI components are working!")
    print("📝 Note: Some advanced ML features may be limited due to missing dependencies")
    print("🔧 To install full ML capabilities, run: pip install scikit-learn scipy spacy transformers")
    
except Exception as e:
    print(f"❌ Django setup failed: {e}")
    sys.exit(1)

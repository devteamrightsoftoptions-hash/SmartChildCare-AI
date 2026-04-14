"""
Test script for Smart ChildCare ML Pipeline
"""

import sys
import os
import pandas as pd
import numpy as np

def test_data_preprocessing():
    """Test data preprocessing module"""
    print("Testing Data Preprocessing...")
    
    try:
        # Add current directory to path
        current_dir = os.getcwd()
        if current_dir not in sys.path:
            sys.path.append(current_dir)
        
        # Add ml-code to path
        ml_code_path = os.path.join(current_dir, 'ml-code')
        if ml_code_path not in sys.path:
            sys.path.append(ml_code_path)
        
        try:
            from data_preprocessing import ChildCareDataPreprocessor
        except ImportError:
            from ml_code.data_preprocessing import ChildCareDataPreprocessor
        
        preprocessor = ChildCareDataPreprocessor()
        
        # Create synthetic data
        synthetic_data = preprocessor.create_synthetic_child_data(n_samples=100)
        print(f"✓ Created synthetic data: {synthetic_data.shape}")
        
        # Preprocess data
        processed_data = preprocessor.preprocess_for_training(synthetic_data)
        print(f"✓ Processed data: {processed_data.shape}")
        
        return True
        
    except Exception as e:
        print(f"❌ Data preprocessing test failed: {e}")
        return False

def test_prediction_api():
    """Test prediction API"""
    print("\nTesting Prediction API...")
    
    try:
        # Add current directory to path
        current_dir = os.getcwd()
        if current_dir not in sys.path:
            sys.path.append(current_dir)
        
        # Add ml-code to path
        ml_code_path = os.path.join(current_dir, 'ml-code')
        if ml_code_path not in sys.path:
            sys.path.append(ml_code_path)
        
        try:
            from prediction_api import ChildCarePredictionAPI
        except ImportError:
            from ml_code.prediction_api import ChildCarePredictionAPI
        
        api = ChildCarePredictionAPI()
        
        # Test with dummy models (since we haven't trained real ones yet)
        api.models = {
            'health_risk': None,  # Will create dummy model
            'growth_prediction': None,
            'developmental_assessment': None,
            'nutrition_analysis': None
        }
        
        # Create dummy scaler and feature names
        from sklearn.preprocessing import StandardScaler
        api.scaler = StandardScaler()
        api.feature_names = ['age_months', 'gender', 'height_cm', 'weight_kg', 'bmi', 
                           'milestone_score', 'vaccination_score', 'nutrition_score']
        
        # Test data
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
        
        # Test health risk prediction
        result = api.predict_health_risk(sample_child)
        print(f"✓ Health risk prediction: {result.get('risk_level', 'Unknown')}")
        
        # Test growth analysis
        growth_result = api.predict_growth_parameters(sample_child)
        print(f"✓ Growth analysis: {growth_result.get('growth_status', 'Unknown')}")
        
        # Test developmental assessment
        dev_result = api.assess_developmental_milestones(sample_child)
        print(f"✓ Developmental assessment: {dev_result.get('developmental_category', 'Unknown')}")
        
        # Test nutrition analysis
        nutrition_result = api.analyze_nutrition_status(sample_child)
        print(f"✓ Nutrition analysis: {nutrition_result.get('nutrition_status', 'Unknown')}")
        
        return True
        
    except Exception as e:
        print(f"❌ Prediction API test failed: {e}")
        return False

def test_basic_ml():
    """Test basic ML functionality"""
    print("\nTesting Basic ML...")
    
    try:
        from sklearn.ensemble import RandomForestClassifier
        from sklearn.model_selection import train_test_split
        from sklearn.metrics import accuracy_score
        
        # Create sample data
        np.random.seed(42)
        n_samples = 1000
        X = np.random.randn(n_samples, 8)  # 8 features
        y = np.random.choice([0, 1, 2], n_samples)  # 3 classes
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        # Train model
        model = RandomForestClassifier(n_estimators=10, random_state=42)
        model.fit(X_train, y_train)
        
        # Test prediction
        y_pred = model.predict(X_test)
        accuracy = accuracy_score(y_test, y_pred)
        
        print(f"✓ Basic ML test - Accuracy: {accuracy:.3f}")
        
        return True
        
    except Exception as e:
        print(f"❌ Basic ML test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("="*60)
    print("SMART CHILDCARE ML PIPELINE - COMPONENT TESTS")
    print("="*60)
    
    tests = [
        test_basic_ml,
        test_data_preprocessing,
        test_prediction_api
    ]
    
    results = []
    for test in tests:
        try:
            result = test()
            results.append(result)
        except Exception as e:
            print(f"❌ Test {test.__name__} failed with exception: {e}")
            results.append(False)
    
    # Summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)
    
    passed = sum(results)
    total = len(results)
    
    print(f"Tests Passed: {passed}/{total}")
    
    if passed == total:
        print("🎉 All tests passed! ML pipeline components are working.")
    else:
        print("⚠️  Some tests failed. Check the errors above.")
    
    print("\nNext steps:")
    print("1. Install ML requirements: pip install -r requirements_ml.txt")
    print("2. Run full pipeline: python run_ml_pipeline.py")
    print("3. Check ml-models/ and ml-reports/ for outputs")

if __name__ == "__main__":
    main()

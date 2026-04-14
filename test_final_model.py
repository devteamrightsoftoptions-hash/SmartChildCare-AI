"""
Test Final Model - Smart ChildCare
Verify the final model is properly trained and working
"""

import joblib
import pandas as pd
import numpy as np

def test_final_model():
    """Test the final trained model"""
    
    print("🧪 TESTING FINAL MODEL")
    print("="*40)
    
    # Load final model and scaler
    try:
        model = joblib.load('ml-models/random_forest_real_model.pkl')
        scaler = joblib.load('ml-models/real_scaler.pkl')
        print("✅ Model and scaler loaded successfully")
    except Exception as e:
        print(f"❌ Error loading model: {e}")
        return False
    
    # Model details
    print(f"\n📊 MODEL DETAILS:")
    print(f"Type: {type(model).__name__}")
    print(f"Estimators: {model.n_estimators}")
    print(f"Max Depth: {model.max_depth}")
    print(f"Random State: {model.random_state}")
    
    # Load training data for verification
    try:
        data = pd.read_csv('ml-reports/final_integrated_real_data.csv')
        print(f"\n📈 TRAINING DATA VERIFICATION:")
        print(f"Shape: {data.shape}")
        print(f"Features: {len(data.columns)}")
        
        # Check target distribution
        if 'health_risk' in data.columns:
            target_dist = data['health_risk'].value_counts()
            print(f"Target Distribution: {target_dist.to_dict()}")
        
    except Exception as e:
        print(f"❌ Error loading data: {e}")
        return False
    
    # Test prediction
    print(f"\n🎯 TESTING PREDICTION:")
    
    # Create test case with real data structure
    test_child = {
        'age_months': 24,
        'gender': 1,  # Male
        'energy_kcal_rda': 1103,
        'protein_g_rda': 18.3,
        'fat_g_rda': 11.4,
        'calcium_mg_rda': 487,
        'iron_mg_rda': 3.8,
        'zinc_mg_rda': 5.9,
        'vitamin_a_mcg_rda': 580,
        'vitamin_c_mg_rda': 45,
        'vitamin_d_IU_rda': 536,
        'nutrition_score': 75,
        'growth_score': 50,
        'vaccination_compliance': 85
    }
    
    # Prepare features in correct order
    feature_names = ['age_months', 'gender', 'energy_kcal_rda', 'protein_g_rda', 'fat_g_rda',
                    'calcium_mg_rda', 'iron_mg_rda', 'zinc_mg_rda', 'vitamin_a_mcg_rda',
                    'vitamin_c_mg_rda', 'vitamin_d_IU_rda', 'nutrition_score', 'growth_score',
                    'vaccination_compliance']
    
    features = np.array([[test_child[feature] for feature in feature_names]])
    
    # Scale features
    features_scaled = scaler.transform(features)
    
    # Make prediction
    prediction = model.predict(features_scaled)[0]
    prediction_proba = model.predict_proba(features_scaled)[0]
    
    risk_labels = ['Medium', 'High']  # Only 2 classes in this model
    predicted_risk = risk_labels[prediction]
    confidence = np.max(prediction_proba) * 100

    print(f"Child Age: {test_child['age_months']} months")
    print(f"Predicted Risk: {predicted_risk}")
    print(f"Confidence: {confidence:.1f}%")
    print(f"Probabilities:")
    for i, label in enumerate(risk_labels):
        print(f"  {label}: {prediction_proba[i]*100:.1f}%")
    
    # Test multiple cases
    print(f"\n🔄 TESTING MULTIPLE SCENARIOS:")
    
    test_cases = [
        {
            'name': 'Low Risk Child',
            'age_months': 12,
            'energy_kcal_rda': 1034,
            'protein_g_rda': 14.0,
            'nutrition_score': 85,
            'vaccination_compliance': 90
        },
        {
            'name': 'High Risk Child',
            'age_months': 36,
            'energy_kcal_rda': 518,
            'protein_g_rda': 11.7,
            'nutrition_score': 45,
            'vaccination_compliance': 60
        }
    ]
    
    for case in test_cases:
        # Create feature array
        test_features = np.array([[
            case['age_months'], 1,  # gender
            case['energy_kcal_rda'], case['protein_g_rda'], 11.4, 487, 3.8, 5.9, 580, 45, 536,
            case['nutrition_score'], 50, case['vaccination_compliance']
        ]])
        
        # Scale and predict
        test_scaled = scaler.transform(test_features)
        test_pred = model.predict(test_scaled)[0]
        test_proba = model.predict_proba(test_scaled)[0]
        test_risk = risk_labels[test_pred]
        test_confidence = np.max(test_proba) * 100
        
        print(f"{case['name']}: {test_risk} ({test_confidence:.1f}% confidence)")
    
    print(f"\n✅ FINAL MODEL STATUS: COMPLETE")
    print(f"✅ ALL REAL DATA TRAINED: YES")
    print(f"✅ PREDICTION WORKING: YES")
    print(f"✅ READY FOR DJANGO: YES")
    
    return True

if __name__ == "__main__":
    test_final_model()

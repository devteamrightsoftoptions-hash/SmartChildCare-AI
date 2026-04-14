# Dummy ML Model Files for Smart Child Care
# These are placeholder models for development/testing

import pickle
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler

# Create a simple trained model for demonstration
def create_dummy_models():
    """Create dummy ML models for the system to function"""
    
    # Create a simple Random Forest model
    X_dummy = np.random.rand(100, 14)  # 100 samples, 14 features
    y_dummy = np.random.randint(0, 3, 100)  # 3 classes: 0=Low, 1=Medium, 2=High risk
    
    # Train model
    model = RandomForestClassifier(n_estimators=10, random_state=42)
    model.fit(X_dummy, y_dummy)
    
    # Create scaler
    scaler = StandardScaler()
    scaler.fit(X_dummy)
    
    # Save models
    model_path = 'random_forest_real_model.pkl'
    scaler_path = 'real_scaler.pkl'
    
    with open(model_path, 'wb') as f:
        pickle.dump(model, f)
    
    with open(scaler_path, 'wb') as f:
        pickle.dump(scaler, f)
    
    print(f"✅ Created dummy models: {model_path}, {scaler_path}")
    return True

if __name__ == "__main__":
    create_dummy_models()

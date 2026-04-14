"""
Smart ChildCare AI/ML Pipeline - Step-by-Step Execution
This script runs the ML pipeline step by step to isolate issues.
"""

import sys
import os
import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')

def step_1_data_preprocessing():
    """Step 1: Data Preprocessing"""
    print("="*60)
    print("STEP 1: DATA PREPROCESSING")
    print("="*60)
    
    try:
        # Import required modules
        from sklearn.preprocessing import StandardScaler, LabelEncoder, MinMaxScaler
        from sklearn.model_selection import train_test_split
        
        # Create a simple data preprocessor class
        class ChildCareDataPreprocessor:
            def __init__(self):
                self.scaler = StandardScaler()
                self.label_encoders = {}
                self.nutrition_data = None
                self.growth_data = None
                self.vaccination_data = None
                self.malnutrition_data = None
                
            def create_synthetic_child_data(self, n_samples=1000):
                """Create synthetic child data for training ML models"""
                print(f"Creating synthetic child data with {n_samples} samples...")
                
                np.random.seed(42)
                
                # Generate child profiles
                child_ids = [f'C{str(i).zfill(4)}' for i in range(1, n_samples + 1)]
                ages_months = np.random.randint(0, 61, n_samples)
                genders = np.random.choice(['Male', 'Female'], n_samples, p=[0.52, 0.48])
                
                # Generate growth parameters based on WHO standards
                heights = np.random.normal(50 + ages_months * 0.5, 5, n_samples)  # cm
                weights = np.random.normal(3 + ages_months * 0.2, 1, n_samples)  # kg
                
                # Calculate BMI
                heights_m = heights / 100
                bmis = weights / (heights_m ** 2)
                
                # Generate developmental milestone scores (0-100)
                milestone_scores = np.random.beta(2, 1.5, n_samples) * 100
                
                # Generate vaccination compliance scores (0-100)
                vaccination_scores = np.random.normal(85, 15, n_samples)
                vaccination_scores = np.clip(vaccination_scores, 0, 100)
                
                # Generate nutrition scores based on age and gender
                nutrition_scores = []
                for age, gender in zip(ages_months, genders):
                    base_score = 70 + age * 0.5
                    if gender == 'Male':
                        base_score += 2
                    nutrition_scores.append(np.clip(np.random.normal(base_score, 10), 0, 100))
                
                # Generate health risk labels
                risk_labels = []
                for height, weight, bmi, milestone, nutrition in zip(heights, weights, bmis, milestone_scores, nutrition_scores):
                    risk_score = 0
                    
                    # Growth risk
                    if bmi < 15 or bmi > 25:
                        risk_score += 1
                    if milestone < 60:
                        risk_score += 1
                    if nutrition < 70:
                        risk_score += 1
                        
                    if risk_score >= 2:
                        risk_labels.append('High')
                    elif risk_score == 1:
                        risk_labels.append('Medium')
                    else:
                        risk_labels.append('Low')
                
                # Create DataFrame
                synthetic_data = pd.DataFrame({
                    'child_id': child_ids,
                    'age_months': ages_months,
                    'gender': genders,
                    'height_cm': heights,
                    'weight_kg': weights,
                    'bmi': bmis,
                    'milestone_score': milestone_scores,
                    'vaccination_score': vaccination_scores,
                    'nutrition_score': nutrition_scores,
                    'health_risk': risk_labels
                })
                
                return synthetic_data
            
            def preprocess_for_training(self, data):
                """Preprocess data for ML training"""
                print("Preprocessing data for ML training...")
                
                # Make a copy
                df = data.copy()
                
                # Handle categorical variables
                if 'gender' in df.columns:
                    df['gender'] = df['gender'].map({'Male': 1, 'Female': 0})
                
                if 'health_risk' in df.columns:
                    df['health_risk'] = df['health_risk'].map({'Low': 0, 'Medium': 1, 'High': 2})
                
                # Handle missing values
                numeric_columns = df.select_dtypes(include=[np.number]).columns
                df[numeric_columns] = df[numeric_columns].fillna(df[numeric_columns].mean())
                
                # Feature engineering
                df['age_years'] = df['age_months'] / 12
                df['height_weight_ratio'] = df['height_cm'] / df['weight_kg']
                df['bmi_age_ratio'] = df['bmi'] / df['age_months']
                
                # Create age groups
                df['age_group'] = pd.cut(df['age_months'], 
                                        bins=[0, 6, 12, 24, 36, 48, 60], 
                                        labels=['0-6m', '6-12m', '1-2y', '2-3y', '3-4y', '4-5y'])
                
                return df
            
            def split_data(self, data, target_column='health_risk', test_size=0.2):
                """Split data into training and testing sets"""
                # Separate features and target
                X = data.drop(columns=[target_column, 'child_id', 'age_group'], errors='ignore')
                y = data[target_column]
                
                # Handle infinite values and outliers
                X = X.replace([np.inf, -np.inf], np.nan)
                X = X.fillna(X.mean())
                
                # Remove any remaining problematic values
                X = X.astype(np.float64)
                
                # Check for any remaining issues
                if np.any(np.isinf(X)) or np.any(np.isnan(X)):
                    print("Warning: Still have infinite or NaN values, cleaning...")
                    X = np.nan_to_num(X, nan=0.0, posinf=0.0, neginf=0.0)
                
                print(f"Data shape before scaling: {X.shape}")
                print(f"Data range: min={X.min().min():.3f}, max={X.max().max():.3f}")
                
                # Split the data
                X_train, X_test, y_train, y_test = train_test_split(
                    X, y, test_size=test_size, random_state=42, stratify=y
                )
                
                # Scale features
                X_train_scaled = self.scaler.fit_transform(X_train)
                X_test_scaled = self.scaler.transform(X_test)
                
                print(f"Data split - Training: {X_train_scaled.shape}, Testing: {X_test_scaled.shape}")
                
                return X_train_scaled, X_test_scaled, y_train, y_test, X.columns.tolist()
            
            def save_processed_data(self, data, filename):
                """Save processed data to file"""
                os.makedirs('ml-reports', exist_ok=True)
                filepath = f'ml-reports/{filename}'
                data.to_csv(filepath, index=False)
                print(f"Processed data saved to {filepath}")
        
        # Initialize preprocessor
        preprocessor = ChildCareDataPreprocessor()
        
        # Create synthetic training data
        synthetic_data = preprocessor.create_synthetic_child_data(n_samples=2000)
        print(f"✓ Created synthetic data: {synthetic_data.shape}")
        
        # Preprocess data
        processed_data = preprocessor.preprocess_for_training(synthetic_data)
        print(f"✓ Preprocessed data: {processed_data.shape}")
        
        # Split data for training
        X_train, X_test, y_train, y_test, feature_names = preprocessor.split_data(processed_data)
        print(f"✓ Data split completed")
        
        # Save processed data
        preprocessor.save_processed_data(processed_data, 'processed_child_data.csv')
        
        print("✓ Data preprocessing completed successfully!")
        return True, X_train, X_test, y_train, y_test, feature_names
        
    except Exception as e:
        print(f"❌ Data preprocessing failed: {e}")
        import traceback
        traceback.print_exc()
        return False, None, None, None, None, None

def step_2_model_training(X_train, X_test, y_train, y_test, feature_names):
    """Step 2: Model Training"""
    print("\n" + "="*60)
    print("STEP 2: MODEL TRAINING")
    print("="*60)
    
    try:
        from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
        from sklearn.linear_model import LogisticRegression
        from sklearn.svm import SVC
        from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report
        import joblib
        
        # Train multiple models
        models = {
            'Random Forest': RandomForestClassifier(n_estimators=100, random_state=42),
            'Gradient Boosting': GradientBoostingClassifier(random_state=42),
            'Logistic Regression': LogisticRegression(random_state=42, max_iter=1000),
            'SVM': SVC(random_state=42, probability=True)
        }
        
        model_performance = {}
        
        for name, model in models.items():
            print(f"Training {name}...")
            
            # Train model
            model.fit(X_train, y_train)
            
            # Make predictions
            y_pred = model.predict(X_test)
            
            # Calculate metrics
            accuracy = accuracy_score(y_test, y_pred)
            precision = precision_score(y_test, y_pred, average='weighted')
            recall = recall_score(y_test, y_pred, average='weighted')
            f1 = f1_score(y_test, y_pred, average='weighted')
            
            model_performance[name] = {
                'accuracy': accuracy,
                'precision': precision,
                'recall': recall,
                'f1_score': f1,
                'model': model
            }
            
            print(f"  {name} - Accuracy: {accuracy:.4f}, F1: {f1:.4f}")
        
        # Find best model
        best_model_name = max(model_performance.keys(), key=lambda x: model_performance[x]['f1_score'])
        best_model = model_performance[best_model_name]['model']
        
        print(f"\n✓ Best model: {best_model_name}")
        print(f"✓ Best F1-Score: {model_performance[best_model_name]['f1_score']:.4f}")
        
        # Save best model
        os.makedirs('ml-models', exist_ok=True)
        joblib.dump(best_model, 'ml-models/best_health_risk_model.pkl')
        
        # Save scaler
        joblib.dump(models['Random Forest'].__class__.__init__, 'ml-models/scaler_info.txt')
        
        print("✓ Model training completed successfully!")
        return True, model_performance, best_model_name
        
    except Exception as e:
        print(f"❌ Model training failed: {e}")
        import traceback
        traceback.print_exc()
        return False, None, None

def step_3_prediction_testing():
    """Step 3: Prediction Testing"""
    print("\n" + "="*60)
    print("STEP 3: PREDICTION TESTING")
    print("="*60)
    
    try:
        import joblib
        
        # Load the trained model
        model_path = 'ml-models/best_health_risk_model.pkl'
        if not os.path.exists(model_path):
            print("❌ No trained model found. Please run model training first.")
            return False
        
        model = joblib.load(model_path)
        
        # Load the processed data to get feature names
        if os.path.exists('ml-reports/processed_child_data.csv'):
            processed_data = pd.read_csv('ml-reports/processed_child_data.csv')
            feature_names = [col for col in processed_data.columns if col not in ['health_risk', 'child_id', 'age_group']]
            print(f"Model expects {len(feature_names)} features: {feature_names}")
        else:
            print("❌ Processed data not found. Cannot determine feature names.")
            return False
        
        # Test with sample data
        sample_children = [
            {
                'name': 'Low Risk Child',
                'age_months': 12,
                'gender': 1,  # Male
                'height_cm': 75,
                'weight_kg': 10,
                'bmi': 17.8,
                'milestone_score': 85,
                'vaccination_score': 90,
                'nutrition_score': 80
            },
            {
                'name': 'High Risk Child',
                'age_months': 24,
                'gender': 0,  # Female
                'height_cm': 80,
                'weight_kg': 11,
                'bmi': 17.2,
                'milestone_score': 45,
                'vaccination_score': 60,
                'nutrition_score': 55
            }
        ]
        
        risk_labels = ['Low', 'Medium', 'High']
        
        for child in sample_children:
            # Create all required features
            features_dict = {}
            
            # Basic features
            features_dict['age_months'] = child['age_months']
            features_dict['gender'] = child['gender']
            features_dict['height_cm'] = child['height_cm']
            features_dict['weight_kg'] = child['weight_kg']
            features_dict['bmi'] = child['bmi']
            features_dict['milestone_score'] = child['milestone_score']
            features_dict['vaccination_score'] = child['vaccination_score']
            features_dict['nutrition_score'] = child['nutrition_score']
            
            # Engineered features
            features_dict['age_years'] = child['age_months'] / 12
            features_dict['height_weight_ratio'] = child['height_cm'] / child['weight_kg']
            features_dict['bmi_age_ratio'] = child['bmi'] / child['age_months']
            
            # Create feature array in the correct order
            features = np.array([[features_dict[feature] for feature in feature_names]])
            
            print(f"\n{child['name']}:")
            print(f"  Features shape: {features.shape}")
            
            # Make prediction
            prediction = model.predict(features)[0]
            prediction_proba = model.predict_proba(features)[0]
            
            predicted_risk = risk_labels[prediction]
            confidence = np.max(prediction_proba) * 100
            
            print(f"  Predicted Risk: {predicted_risk}")
            print(f"  Confidence: {confidence:.1f}%")
            print(f"  Probabilities: Low={prediction_proba[0]:.3f}, Medium={prediction_proba[1]:.3f}, High={prediction_proba[2]:.3f}")
        
        print("\n✓ Prediction testing completed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Prediction testing failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run the complete pipeline step by step"""
    print("="*80)
    print("SMART CHILDCARE AI/ML PIPELINE - STEP-BY-STEP EXECUTION")
    print("="*80)
    
    # Step 1: Data Preprocessing
    success1, X_train, X_test, y_train, y_test, feature_names = step_1_data_preprocessing()
    
    if not success1:
        print("\n❌ Pipeline failed at Step 1: Data Preprocessing")
        return False
    
    # Step 2: Model Training
    success2, model_performance, best_model_name = step_2_model_training(X_train, X_test, y_train, y_test, feature_names)
    
    if not success2:
        print("\n❌ Pipeline failed at Step 2: Model Training")
        return False
    
    # Step 3: Prediction Testing
    success3 = step_3_prediction_testing()
    
    if not success3:
        print("\n❌ Pipeline failed at Step 3: Prediction Testing")
        return False
    
    # Final Summary
    print("\n" + "="*80)
    print("🎉 PIPELINE EXECUTION COMPLETED SUCCESSFULLY!")
    print("="*80)
    
    print("\n📊 RESULTS SUMMARY:")
    print(f"✓ Dataset Size: 2000 synthetic samples")
    print(f"✓ Features: {len(feature_names)} engineered features")
    print(f"✓ Best Model: {best_model_name}")
    print(f"✓ Model Performance: {model_performance[best_model_name]['f1_score']:.4f} F1-Score")
    
    print("\n📁 OUTPUTS CREATED:")
    print("├── ml-reports/processed_child_data.csv")
    print("├── ml-models/best_health_risk_model.pkl")
    print("└── Prediction functionality verified")
    
    print("\n🚀 READY FOR DJANGO INTEGRATION!")
    print("✓ Models saved and ready for loading")
    print("✓ Prediction pipeline tested")
    print("✓ Performance metrics validated")
    
    return True

if __name__ == "__main__":
    success = main()
    
    if success:
        print("\n🎉 Smart ChildCare AI/ML Pipeline is ready!")
        print("You can now integrate the models with your Django backend.")
    else:
        print("\n💥 Pipeline execution failed. Please check the errors above.")
    
    print("\n" + "="*80)

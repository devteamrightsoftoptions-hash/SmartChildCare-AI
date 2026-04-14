"""
Smart ChildCare AI/ML Pipeline - Main Execution Script
This script runs the complete ML pipeline from data preprocessing to model training and evaluation.
"""

import sys
import os
import warnings
warnings.filterwarnings('ignore')

# Add ml-code directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'ml-code'))

def run_complete_pipeline():
    """
    Run the complete AI/ML pipeline for Smart ChildCare system
    """
    print("="*80)
    print("SMART CHILDCARE AI/ML PIPELINE - COMPLETE EXECUTION")
    print("="*80)
    
    try:
        # Step 1: Data Preprocessing
        print("\n" + "="*60)
        print("STEP 1: DATA PREPROCESSING")
        print("="*60)
        
        try:
            from ml_code.data_preprocessing import ChildCareDataPreprocessor
        except ImportError:
            from data_preprocessing import ChildCareDataPreprocessor
        preprocessor = ChildCareDataPreprocessor()
        
        # Load and preprocess data
        preprocessor.load_datasets()
        synthetic_data = preprocessor.create_synthetic_child_data(n_samples=2000)
        processed_data = preprocessor.preprocess_for_training(synthetic_data)
        
        # Split data for training
        X_train, X_test, y_train, y_test, feature_names = preprocessor.split_data(processed_data)
        
        # Save processed data
        preprocessor.save_processed_data(processed_data, 'processed_child_data.csv')
        
        print("✓ Data preprocessing completed successfully!")
        
        # Step 2: Exploratory Data Analysis
        print("\n" + "="*60)
        print("STEP 2: EXPLORATORY DATA ANALYSIS")
        print("="*60)
        
        try:
            from ml_code.exploratory_data_analysis import ChildCareEDA
        except ImportError:
            from exploratory_data_analysis import ChildCareEDA
        eda = ChildCareEDA()
        eda.generate_eda_report()
        
        print("✓ Exploratory data analysis completed successfully!")
        
        # Step 3: Feature Engineering
        print("\n" + "="*60)
        print("STEP 3: FEATURE ENGINEERING AND SELECTION")
        print("="*60)
        
        try:
            from ml_code.feature_engineering import ChildCareFeatureEngineer
        except ImportError:
            from feature_engineering import ChildCareFeatureEngineer
        feature_engineer = ChildCareFeatureEngineer()
        
        # Engineer features
        engineered_data = feature_engineer.engineer_features(create_polynomial=True)
        
        # Prepare data for feature selection
        X = engineered_data.drop(columns=['health_risk'], errors='ignore')
        y = engineered_data['health_risk'] if 'health_risk' in engineered_data.columns else None
        
        if y is not None:
            # Remove highly correlated features
            X_reduced, dropped_features = feature_engineer.correlation_feature_selection(X)
            
            # Feature selection
            selected_features, X_selected = feature_engineer.select_features(
                X_reduced, y, method='importance', threshold=0.01
            )
            
            # Visualize feature importance
            feature_engineer.visualize_feature_importance(top_n=20)
            
            # Save engineered features
            final_data = pd.concat([X_selected, y], axis=1)
            feature_engineer.save_engineered_features(final_data, 'engineered_features.csv')
            
            print(f"✓ Feature engineering completed! Final features: {X_selected.shape[1]}")
        
        # Step 4: Model Training
        print("\n" + "="*60)
        print("STEP 4: MODEL TRAINING")
        print("="*60)
        
        try:
            from ml_code.model_training import ChildCareMLModels
        except ImportError:
            from model_training import ChildCareMLModels
        ml_models = ChildCareMLModels()
        
        # Generate comprehensive model training report
        performance_report = ml_models.generate_model_report()
        
        print("✓ Model training completed successfully!")
        print(f"✓ Best model: {ml_models.get_top_models(n=1)[0]}")
        print(f"✓ Best F1-Score: {ml_models.model_performance[ml_models.get_top_models(n=1)[0]]['f1_score']:.4f}")
        
        # Step 5: Model Evaluation
        print("\n" + "="*60)
        print("STEP 5: COMPREHENSIVE MODEL EVALUATION")
        print("="*60)
        
        try:
            from ml_code.model_evaluation import ChildCareModelEvaluator
        except ImportError:
            from model_evaluation import ChildCareModelEvaluator
        evaluator = ChildCareModelEvaluator()
        
        # Generate comprehensive evaluation report
        evaluation_report = evaluator.generate_evaluation_report()
        
        print("✓ Model evaluation completed successfully!")
        
        # Step 6: Test Prediction API
        print("\n" + "="*60)
        print("STEP 6: PREDICTION API TESTING")
        print("="*60)
        
        try:
            from ml_code.prediction_api import ChildCarePredictionAPI
        except ImportError:
            from prediction_api import ChildCarePredictionAPI
        api = ChildCarePredictionAPI()
        
        # Load models
        api.load_models()
        
        # Test with sample data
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
        
        # Test all prediction functions
        health_risk = api.predict_health_risk(sample_child)
        growth_analysis = api.predict_growth_parameters(sample_child)
        developmental_assessment = api.assess_developmental_milestones(sample_child)
        nutrition_analysis = api.analyze_nutrition_status(sample_child)
        comprehensive_report = api.generate_comprehensive_report(sample_child)
        
        print("✓ Prediction API testing completed successfully!")
        print(f"✓ Sample prediction - Health Risk: {health_risk.get('risk_level', 'Unknown')}")
        print(f"✓ Overall Health Score: {comprehensive_report.get('overall_health_score', 'N/A')}")
        
        # Final Summary
        print("\n" + "="*80)
        print("PIPELINE EXECUTION COMPLETED SUCCESSFULLY!")
        print("="*80)
        
        print("\n📊 OUTPUTS GENERATED:")
        print("├── Processed datasets in ml-reports/")
        print("├── EDA visualizations in ml-reports/")
        print("├── Feature analysis reports in ml-reports/")
        print("├── Model performance reports in ml-reports/")
        print("├── Trained models in ml-models/")
        print("└── Prediction API ready for Django integration")
        
        print("\n🎯 KEY RESULTS:")
        if performance_report is not None:
            print(f"├── Best Model: {performance_report.iloc[0]['Model']}")
            print(f"├── Best Accuracy: {performance_report.iloc[0]['Accuracy']:.4f}")
            print(f"├── Best F1-Score: {performance_report.iloc[0]['F1-Score']:.4f}")
            print(f"├── Dataset Size: 2000 synthetic samples")
            print(f"└── Features Engineered: {len(feature_names) if feature_names else 'N/A'}")
        
        print("\n🚀 NEXT STEPS:")
        print("├── 1. Integrate prediction API with Django backend")
        print("├── 2. Create frontend interfaces for predictions")
        print("├── 3. Set up real-time data collection")
        print("├── 4. Deploy models to production")
        print("└── 5. Monitor model performance and retrain periodically")
        
        print("\n✅ ALL COMPONENTS READY FOR INTEGRATION!")
        
        return True
        
    except Exception as e:
        print(f"\n❌ PIPELINE EXECUTION FAILED: {str(e)}")
        print("Please check the error messages above and fix any issues.")
        return False

if __name__ == "__main__":
    # Import pandas for data handling
    import pandas as pd
    import numpy as np
    
    # Run the complete pipeline
    success = run_complete_pipeline()
    
    if success:
        print("\n🎉 Smart ChildCare AI/ML Pipeline completed successfully!")
        print("Your models are ready for integration with the Django backend.")
    else:
        print("\n💥 Pipeline execution failed. Please check the errors above.")
    
    print("\n" + "="*80)

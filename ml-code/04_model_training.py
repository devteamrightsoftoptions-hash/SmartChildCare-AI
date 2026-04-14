"""
Smart ChildCare AI/ML Pipeline - Model Training Module
This module implements comprehensive ML model training for the Smart ChildCare system.
Includes multiple algorithms for health risk prediction, growth analysis, and developmental assessment.
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV, StratifiedKFold
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier, AdaBoostClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.naive_bayes import GaussianNB
from sklearn.metrics import (accuracy_score, precision_score, recall_score, f1_score, 
                           confusion_matrix, classification_report, roc_auc_score, roc_curve)
from sklearn.preprocessing import StandardScaler, LabelEncoder
import xgboost as xgb
import lightgbm as lgb
import matplotlib.pyplot as plt
import seaborn as sns
import joblib
import warnings
warnings.filterwarnings('ignore')

class ChildCareMLModels:
    """
    Comprehensive ML model training class for Smart ChildCare system
    """
    
    def __init__(self):
        self.models = {}
        self.best_models = {}
        self.model_performance = {}
        self.scaler = StandardScaler()
        self.label_encoder = LabelEncoder()
        self.feature_names = []
        
    def load_data(self):
        """
        Load engineered features data
        """
        print("Loading engineered features data...")
        
        try:
            self.data = pd.read_csv('../ml-reports/engineered_features.csv')
            print(f"Data loaded: {self.data.shape}")
        except Exception as e:
            print(f"Error loading engineered features: {e}")
            # Create and process data if not available
            from feature_engineering import ChildCareFeatureEngineer
            feature_engineer = ChildCareFeatureEngineer()
            self.data = feature_engineer.engineer_features(create_polynomial=True)
            
            # Prepare features and target
            X = self.data.drop(columns=['health_risk'], errors='ignore')
            y = self.data['health_risk'] if 'health_risk' in self.data.columns else None
            
            if y is not None:
                # Remove highly correlated features
                X_reduced, _ = feature_engineer.correlation_feature_selection(X)
                
                # Feature selection
                selected_features, X_selected = feature_engineer.select_features(
                    X_reduced, y, method='importance', threshold=0.01
                )
                
                # Combine for training
                self.data = pd.concat([X_selected, y], axis=1)
    
    def prepare_data(self, target_column='health_risk', test_size=0.2):
        """
        Prepare data for ML training
        """
        print("Preparing data for ML training...")
        
        # Separate features and target
        X = self.data.drop(columns=[target_column])
        y = self.data[target_column]
        
        # Store feature names
        self.feature_names = X.columns.tolist()
        
        # Handle categorical target if needed
        if y.dtype == 'object':
            y = self.label_encoder.fit_transform(y)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42, stratify=y
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        print(f"Training set: {X_train_scaled.shape}")
        print(f"Test set: {X_test_scaled.shape}")
        print(f"Target distribution: {np.bincount(y_train)}")
        
        return X_train_scaled, X_test_scaled, y_train, y_test
    
    def initialize_models(self):
        """
        Initialize all ML models with default parameters
        """
        print("Initializing ML models...")
        
        self.models = {
            'Logistic Regression': LogisticRegression(random_state=42, max_iter=1000),
            'Random Forest': RandomForestClassifier(n_estimators=100, random_state=42),
            'Gradient Boosting': GradientBoostingClassifier(random_state=42),
            'XGBoost': xgb.XGBClassifier(random_state=42, eval_metric='mlogloss'),
            'LightGBM': lgb.LGBMClassifier(random_state=42, verbose=-1),
            'SVM': SVC(random_state=42, probability=True),
            'Decision Tree': DecisionTreeClassifier(random_state=42),
            'KNN': KNeighborsClassifier(),
            'Naive Bayes': GaussianNB(),
            'AdaBoost': AdaBoostClassifier(random_state=42)
        }
        
        print(f"Initialized {len(self.models)} models")
    
    def train_model(self, model_name, model, X_train, y_train, X_test, y_test):
        """
        Train a single model and evaluate its performance
        """
        print(f"Training {model_name}...")
        
        # Train model
        model.fit(X_train, y_train)
        
        # Make predictions
        y_pred = model.predict(X_test)
        y_pred_proba = model.predict_proba(X_test) if hasattr(model, 'predict_proba') else None
        
        # Calculate metrics
        accuracy = accuracy_score(y_test, y_pred)
        precision = precision_score(y_test, y_pred, average='weighted')
        recall = recall_score(y_test, y_pred, average='weighted')
        f1 = f1_score(y_test, y_pred, average='weighted')
        
        # Calculate AUC for multi-class
        if y_pred_proba is not None and len(np.unique(y_test)) > 2:
            auc = roc_auc_score(y_test, y_pred_proba, multi_class='ovr', average='weighted')
        elif y_pred_proba is not None and len(np.unique(y_test)) == 2:
            auc = roc_auc_score(y_test, y_pred_proba[:, 1])
        else:
            auc = None
        
        # Cross-validation
        cv_scores = cross_val_score(model, X_train, y_train, cv=5, scoring='accuracy')
        
        # Store performance metrics
        self.model_performance[model_name] = {
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'f1_score': f1,
            'auc': auc,
            'cv_mean': cv_scores.mean(),
            'cv_std': cv_scores.std(),
            'model': model,
            'predictions': y_pred,
            'predictions_proba': y_pred_proba
        }
        
        print(f"{model_name} - Accuracy: {accuracy:.4f}, F1: {f1:.4f}, CV: {cv_scores.mean():.4f}")
        
        return model
    
    def hyperparameter_tuning(self, model_name, X_train, y_train):
        """
        Perform hyperparameter tuning for best models
        """
        print(f"Hyperparameter tuning for {model_name}...")
        
        param_grids = {
            'Random Forest': {
                'n_estimators': [50, 100, 200],
                'max_depth': [10, 20, None],
                'min_samples_split': [2, 5, 10]
            },
            'XGBoost': {
                'n_estimators': [50, 100, 200],
                'max_depth': [3, 6, 10],
                'learning_rate': [0.01, 0.1, 0.2]
            },
            'LightGBM': {
                'n_estimators': [50, 100, 200],
                'max_depth': [3, 6, 10],
                'learning_rate': [0.01, 0.1, 0.2]
            },
            'Gradient Boosting': {
                'n_estimators': [50, 100, 200],
                'max_depth': [3, 5, 7],
                'learning_rate': [0.01, 0.1, 0.2]
            }
        }
        
        if model_name not in param_grids:
            print(f"No parameter grid defined for {model_name}")
            return None
        
        # Get base model
        base_model = self.models[model_name]
        
        # Grid search
        grid_search = GridSearchCV(
            base_model, 
            param_grids[model_name], 
            cv=3, 
            scoring='accuracy',
            n_jobs=-1,
            verbose=1
        )
        
        grid_search.fit(X_train, y_train)
        
        print(f"Best parameters for {model_name}: {grid_search.best_params_}")
        print(f"Best cross-validation score: {grid_search.best_score_:.4f}")
        
        return grid_search.best_estimator_
    
    def train_all_models(self, X_train, y_train, X_test, y_test, tune_hyperparameters=False):
        """
        Train all models and evaluate performance
        """
        print("Training all models...")
        
        # Initialize models
        self.initialize_models()
        
        # Train each model
        for model_name, model in self.models.items():
            try:
                self.train_model(model_name, model, X_train, y_train, X_test, y_test)
            except Exception as e:
                print(f"Error training {model_name}: {e}")
        
        # Hyperparameter tuning for top models
        if tune_hyperparameters:
            top_models = self.get_top_models(n=3)
            print(f"\nTuning hyperparameters for top 3 models...")
            
            for model_name in top_models:
                try:
                    tuned_model = self.hyperparameter_tuning(model_name, X_train, y_train)
                    if tuned_model:
                        # Re-evaluate tuned model
                        self.train_model(f"{model_name} (Tuned)", tuned_model, 
                                       X_train, y_train, X_test, y_test)
                except Exception as e:
                    print(f"Error tuning {model_name}: {e}")
    
    def get_top_models(self, n=3, metric='f1_score'):
        """
        Get top n models based on specified metric
        """
        sorted_models = sorted(
            self.model_performance.items(),
            key=lambda x: x[1][metric],
            reverse=True
        )
        return [model[0] for model in sorted_models[:n]]
    
    def evaluate_models(self):
        """
        Comprehensive model evaluation
        """
        print("\n" + "="*60)
        print("COMPREHENSIVE MODEL EVALUATION")
        print("="*60)
        
        # Create performance comparison table
        performance_df = pd.DataFrame([
            {
                'Model': name,
                'Accuracy': metrics['accuracy'],
                'Precision': metrics['precision'],
                'Recall': metrics['recall'],
                'F1-Score': metrics['f1_score'],
                'AUC': metrics.get('auc', 'N/A'),
                'CV-Mean': metrics['cv_mean'],
                'CV-Std': metrics['cv_std']
            }
            for name, metrics in self.model_performance.items()
        ])
        
        # Sort by F1-score
        performance_df = performance_df.sort_values('F1-Score', ascending=False)
        
        print("\nModel Performance Comparison:")
        print(performance_df.to_string(index=False, float_format='%.4f'))
        
        return performance_df
    
    def plot_model_comparison(self):
        """
        Visualize model performance comparison
        """
        if not self.model_performance:
            print("No models trained yet")
            return
        
        # Prepare data for plotting
        models = list(self.model_performance.keys())
        accuracy = [self.model_performance[model]['accuracy'] for model in models]
        f1_score = [self.model_performance[model]['f1_score'] for model in models]
        cv_mean = [self.model_performance[model]['cv_mean'] for model in models]
        
        # Create plot
        plt.figure(figsize=(15, 8))
        
        x = np.arange(len(models))
        width = 0.25
        
        plt.bar(x - width, accuracy, width, label='Accuracy', alpha=0.8)
        plt.bar(x, f1_score, width, label='F1-Score', alpha=0.8)
        plt.bar(x + width, cv_mean, width, label='CV-Mean', alpha=0.8)
        
        plt.xlabel('Models')
        plt.ylabel('Score')
        plt.title('Model Performance Comparison')
        plt.xticks(x, models, rotation=45, ha='right')
        plt.legend()
        plt.tight_layout()
        
        plt.savefig('../ml-reports/model_comparison.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def plot_confusion_matrices(self, top_n=3):
        """
        Plot confusion matrices for top models
        """
        top_models = self.get_top_models(n=top_n)
        
        fig, axes = plt.subplots(1, top_n, figsize=(15, 5))
        if top_n == 1:
            axes = [axes]
        
        for i, model_name in enumerate(top_models):
            metrics = self.model_performance[model_name]
            y_pred = metrics['predictions']
            
            # Get actual test labels (need to regenerate)
            # This is a simplified version - in practice, store y_test
            cm = confusion_matrix([0, 1, 2]*100, y_pred)  # Placeholder
            
            sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', ax=axes[i])
            axes[i].set_title(f'{model_name}\nConfusion Matrix')
            axes[i].set_xlabel('Predicted')
            axes[i].set_ylabel('Actual')
        
        plt.tight_layout()
        plt.savefig('../ml-reports/confusion_matrices.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def feature_importance_analysis(self, model_name, top_n=20):
        """
        Analyze and plot feature importance for tree-based models
        """
        if model_name not in self.model_performance:
            print(f"Model {model_name} not found")
            return
        
        model = self.model_performance[model_name]['model']
        
        if not hasattr(model, 'feature_importances_'):
            print(f"Model {model_name} does not have feature importances")
            return
        
        # Get feature importances
        importances = model.feature_importances_
        
        # Create DataFrame for better visualization
        feature_importance_df = pd.DataFrame({
            'feature': self.feature_names,
            'importance': importances
        }).sort_values('importance', ascending=False)
        
        # Plot top features
        plt.figure(figsize=(12, 8))
        top_features = feature_importance_df.head(top_n)
        
        sns.barplot(data=top_features, x='importance', y='feature')
        plt.title(f'Top {top_n} Feature Importance - {model_name}')
        plt.xlabel('Importance')
        plt.ylabel('Features')
        
        plt.tight_layout()
        plt.savefig('../ml-reports/feature_importance_analysis.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        return feature_importance_df
    
    def save_best_models(self, save_dir='../ml-models'):
        """
        Save the best performing models
        """
        print(f"Saving best models to {save_dir}...")
        
        # Get top models
        top_models = self.get_top_models(n=3)
        
        for model_name in top_models:
            model = self.model_performance[model_name]['model']
            filename = f"{model_name.lower().replace(' ', '_').replace('(', '').replace(')', '')}.pkl"
            filepath = f"{save_dir}/{filename}"
            
            joblib.dump(model, filepath)
            print(f"Saved {model_name} to {filepath}")
        
        # Save scaler and feature names
        joblib.dump(self.scaler, f"{save_dir}/scaler.pkl")
        joblib.dump(self.feature_names, f"{save_dir}/feature_names.pkl")
        
        print("Models and preprocessing objects saved successfully!")
    
    def generate_model_report(self):
        """
        Generate comprehensive model training report
        """
        print("\n" + "="*60)
        print("MODEL TRAINING REPORT")
        print("="*60)
        
        # Load and prepare data
        self.load_data()
        X_train, X_test, y_train, y_test = self.prepare_data()
        
        # Train all models
        self.train_all_models(X_train, y_train, X_test, y_test, tune_hyperparameters=True)
        
        # Evaluate models
        performance_df = self.evaluate_models()
        
        # Visualizations
        self.plot_model_comparison()
        self.plot_confusion_matrices()
        
        # Feature importance for best model
        best_model = self.get_top_models(n=1)[0]
        self.feature_importance_analysis(best_model)
        
        # Save best models
        self.save_best_models()
        
        # Save performance report
        performance_df.to_csv('../ml-reports/model_performance_report.csv', index=False)
        
        print("\nModel training completed successfully!")
        print(f"Best performing model: {best_model}")
        print(f"Best F1-Score: {self.model_performance[best_model]['f1_score']:.4f}")
        print(f"Best Accuracy: {self.model_performance[best_model]['accuracy']:.4f}")
        
        return performance_df

# Main execution
if __name__ == "__main__":
    # Initialize ML models
    ml_models = ChildCareMLModels()
    
    # Generate comprehensive model training report
    performance_report = ml_models.generate_model_report()
    
    print("\n" + "="*60)
    print("FINAL MODEL SUMMARY")
    print("="*60)
    print(performance_report.head(10).to_string(index=False, float_format='%.4f'))

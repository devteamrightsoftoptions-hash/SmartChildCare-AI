"""
Smart ChildCare AI/ML Pipeline - Model Evaluation Module
This module provides comprehensive evaluation metrics and analysis for trained ML models.
"""

import pandas as pd
import numpy as np
from sklearn.metrics import (accuracy_score, precision_score, recall_score, f1_score, 
                           confusion_matrix, classification_report, roc_auc_score, roc_curve,
                           precision_recall_curve, average_precision_score, log_loss,
                           matthews_corrcoef, cohen_kappa_score)
from sklearn.model_selection import learning_curve, validation_curve
import matplotlib.pyplot as plt
import seaborn as sns
import joblib
import warnings
warnings.filterwarnings('ignore')

class ChildCareModelEvaluator:
    """
    Comprehensive model evaluation class for Smart ChildCare system
    """
    
    def __init__(self):
        self.models = {}
        self.evaluation_results = {}
        self.feature_names = []
        
    def load_models_and_data(self):
        """
        Load trained models and evaluation data
        """
        print("Loading models and data for evaluation...")
        
        # Load models
        try:
            model_files = [
                'random_forest.pkl',
                'xgboost.pkl', 
                'lightgbm.pkl',
                'gradient_boosting.pkl'
            ]
            
            for model_file in model_files:
                try:
                    model_path = f'../ml-models/{model_file}'
                    model = joblib.load(model_path)
                    model_name = model_file.replace('.pkl', '').replace('_', ' ').title()
                    self.models[model_name] = model
                    print(f"Loaded {model_name}")
                except Exception as e:
                    print(f"Could not load {model_file}: {e}")
        except Exception as e:
            print(f"Error loading models: {e}")
        
        # Load feature names and scaler
        try:
            self.feature_names = joblib.load('../ml-models/feature_names.pkl')
            self.scaler = joblib.load('../ml-models/scaler.pkl')
        except Exception as e:
            print(f"Error loading preprocessing objects: {e}")
        
        # Load test data
        try:
            self.data = pd.read_csv('../ml-reports/engineered_features.csv')
            print(f"Test data loaded: {self.data.shape}")
        except Exception as e:
            print(f"Error loading test data: {e}")
    
    def prepare_evaluation_data(self, target_column='health_risk'):
        """
        Prepare data for evaluation
        """
        if not hasattr(self, 'data'):
            print("No data available for evaluation")
            return None, None, None, None
        
        # Separate features and target
        X = self.data.drop(columns=[target_column])
        y = self.data[target_column]
        
        # Split data for evaluation
        from sklearn.model_selection import train_test_split
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        # Scale features
        X_train_scaled = self.scaler.transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        return X_train_scaled, X_test_scaled, y_train, y_test
    
    def calculate_comprehensive_metrics(self, y_true, y_pred, y_pred_proba=None):
        """
        Calculate comprehensive evaluation metrics
        """
        metrics = {}
        
        # Basic metrics
        metrics['accuracy'] = accuracy_score(y_true, y_pred)
        metrics['precision'] = precision_score(y_true, y_pred, average='weighted')
        metrics['recall'] = recall_score(y_true, y_pred, average='weighted')
        metrics['f1_score'] = f1_score(y_true, y_pred, average='weighted')
        
        # Additional metrics
        metrics['matthews_corrcoef'] = matthews_corrcoef(y_true, y_pred)
        metrics['cohen_kappa'] = cohen_kappa_score(y_true, y_pred)
        
        # Per-class metrics
        metrics['precision_per_class'] = precision_score(y_true, y_pred, average=None)
        metrics['recall_per_class'] = recall_score(y_true, y_pred, average=None)
        metrics['f1_per_class'] = f1_score(y_true, y_pred, average=None)
        
        # AUC metrics
        if y_pred_proba is not None:
            n_classes = len(np.unique(y_true))
            if n_classes == 2:
                metrics['auc_roc'] = roc_auc_score(y_true, y_pred_proba[:, 1])
                metrics['auc_pr'] = average_precision_score(y_true, y_pred_proba[:, 1])
            else:
                metrics['auc_roc'] = roc_auc_score(y_true, y_pred_proba, multi_class='ovr', average='weighted')
                metrics['auc_pr'] = average_precision_score(y_true, y_pred_proba, average='weighted')
            
            # Log loss
            metrics['log_loss'] = log_loss(y_true, y_pred_proba)
        
        return metrics
    
    def evaluate_all_models(self):
        """
        Evaluate all loaded models
        """
        print("Evaluating all models...")
        
        # Prepare data
        X_train, X_test, y_train, y_test = self.prepare_evaluation_data()
        
        if X_test is None:
            print("Could not prepare evaluation data")
            return
        
        # Evaluate each model
        for model_name, model in self.models.items():
            print(f"Evaluating {model_name}...")
            
            try:
                # Make predictions
                y_pred = model.predict(X_test)
                y_pred_proba = model.predict_proba(X_test) if hasattr(model, 'predict_proba') else None
                
                # Calculate metrics
                metrics = self.calculate_comprehensive_metrics(y_test, y_pred, y_pred_proba)
                
                # Store results
                self.evaluation_results[model_name] = {
                    'metrics': metrics,
                    'predictions': y_pred,
                    'predictions_proba': y_pred_proba,
                    'y_true': y_test
                }
                
                print(f"  Accuracy: {metrics['accuracy']:.4f}")
                print(f"  F1-Score: {metrics['f1_score']:.4f}")
                print(f"  AUC-ROC: {metrics.get('auc_roc', 'N/A')}")
                
            except Exception as e:
                print(f"Error evaluating {model_name}: {e}")
    
    def create_evaluation_table(self):
        """
        Create comprehensive evaluation table
        """
        if not self.evaluation_results:
            print("No evaluation results available")
            return None
        
        evaluation_data = []
        
        for model_name, results in self.evaluation_results.items():
            metrics = results['metrics']
            
            row = {
                'Model': model_name,
                'Accuracy': metrics['accuracy'],
                'Precision': metrics['precision'],
                'Recall': metrics['recall'],
                'F1-Score': metrics['f1_score'],
                'Matthews Corr': metrics['matthews_corrcoef'],
                'Cohen Kappa': metrics['cohen_kappa'],
                'AUC-ROC': metrics.get('auc_roc', 'N/A'),
                'AUC-PR': metrics.get('auc_pr', 'N/A'),
                'Log Loss': metrics.get('log_loss', 'N/A')
            }
            
            evaluation_data.append(row)
        
        df = pd.DataFrame(evaluation_data)
        df = df.sort_values('F1-Score', ascending=False)
        
        return df
    
    def plot_confusion_matrices(self):
        """
        Plot confusion matrices for all models
        """
        if not self.evaluation_results:
            print("No evaluation results available")
            return
        
        n_models = len(self.evaluation_results)
        fig, axes = plt.subplots(2, (n_models + 1) // 2, figsize=(15, 10))
        axes = axes.flatten()
        
        for i, (model_name, results) in enumerate(self.evaluation_results.items()):
            y_true = results['y_true']
            y_pred = results['predictions']
            
            cm = confusion_matrix(y_true, y_pred)
            
            sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', ax=axes[i])
            axes[i].set_title(f'{model_name}\nConfusion Matrix')
            axes[i].set_xlabel('Predicted')
            axes[i].set_ylabel('Actual')
        
        # Hide unused subplots
        for i in range(len(self.evaluation_results), len(axes)):
            axes[i].set_visible(False)
        
        plt.tight_layout()
        plt.savefig('../ml-reports/evaluation_confusion_matrices.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def plot_roc_curves(self):
        """
        Plot ROC curves for all models
        """
        if not self.evaluation_results:
            print("No evaluation results available")
            return
        
        plt.figure(figsize=(12, 8))
        
        for model_name, results in self.evaluation_results.items():
            y_true = results['y_true']
            y_pred_proba = results['predictions_proba']
            
            if y_pred_proba is not None:
                n_classes = len(np.unique(y_true))
                
                if n_classes == 2:
                    # Binary classification
                    fpr, tpr, _ = roc_curve(y_true, y_pred_proba[:, 1])
                    auc = results['metrics']['auc_roc']
                    plt.plot(fpr, tpr, label=f'{model_name} (AUC = {auc:.3f})')
                else:
                    # Multi-class - use one-vs-rest
                    from sklearn.preprocessing import label_binarize
                    y_true_bin = label_binarize(y_true, classes=np.unique(y_true))
                    
                    # Calculate macro-average ROC curve
                    fpr = dict()
                    tpr = dict()
                    roc_auc = dict()
                    
                    for i in range(n_classes):
                        fpr[i], tpr[i], _ = roc_curve(y_true_bin[:, i], y_pred_proba[:, i])
                        roc_auc[i] = roc_auc_score(y_true_bin[:, i], y_pred_proba[:, i])
                    
                    # Compute macro-average ROC curve
                    all_fpr = np.unique(np.concatenate([fpr[i] for i in range(n_classes)]))
                    mean_tpr = np.zeros_like(all_fpr)
                    
                    for i in range(n_classes):
                        mean_tpr += np.interp(all_fpr, fpr[i], tpr[i])
                    
                    mean_tpr /= n_classes
                    
                    auc = results['metrics']['auc_roc']
                    plt.plot(all_fpr, mean_tpr, label=f'{model_name} (AUC = {auc:.3f})')
        
        plt.plot([0, 1], [0, 1], 'k--', label='Random')
        plt.xlim([0.0, 1.0])
        plt.ylim([0.0, 1.05])
        plt.xlabel('False Positive Rate')
        plt.ylabel('True Positive Rate')
        plt.title('ROC Curves Comparison')
        plt.legend()
        plt.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('../ml-reports/roc_curves.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def plot_precision_recall_curves(self):
        """
        Plot Precision-Recall curves for all models
        """
        if not self.evaluation_results:
            print("No evaluation results available")
            return
        
        plt.figure(figsize=(12, 8))
        
        for model_name, results in self.evaluation_results.items():
            y_true = results['y_true']
            y_pred_proba = results['predictions_proba']
            
            if y_pred_proba is not None:
                n_classes = len(np.unique(y_true))
                
                if n_classes == 2:
                    # Binary classification
                    precision, recall, _ = precision_recall_curve(y_true, y_pred_proba[:, 1])
                    ap = results['metrics']['auc_pr']
                    plt.plot(recall, precision, label=f'{model_name} (AP = {ap:.3f})')
                else:
                    # Multi-class - use macro-average
                    from sklearn.preprocessing import label_binarize
                    y_true_bin = label_binarize(y_true, classes=np.unique(y_true))
                    
                    precision = dict()
                    recall = dict()
                    average_precision = dict()
                    
                    for i in range(n_classes):
                        precision[i], recall[i], _ = precision_recall_curve(y_true_bin[:, i], y_pred_proba[:, i])
                        average_precision[i] = average_precision_score(y_true_bin[:, i], y_pred_proba[:, i])
                    
                    # Compute macro-average PR curve
                    precision_grid = np.linspace(0, 1, 100)
                    recall_grid = np.zeros_like(precision_grid)
                    
                    for i in range(n_classes):
                        recall_grid += np.interp(precision_grid, precision[i][::-1], recall[i][::-1])
                    
                    recall_grid /= n_classes
                    
                    ap = results['metrics']['auc_pr']
                    plt.plot(recall_grid, precision_grid, label=f'{model_name} (AP = {ap:.3f})')
        
        plt.xlim([0.0, 1.0])
        plt.ylim([0.0, 1.05])
        plt.xlabel('Recall')
        plt.ylabel('Precision')
        plt.title('Precision-Recall Curves Comparison')
        plt.legend()
        plt.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('../ml-reports/pr_curves.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def plot_learning_curves(self):
        """
        Plot learning curves for the best model
        """
        if not self.models:
            print("No models available for learning curve analysis")
            return
        
        # Get best model
        best_model_name = list(self.models.keys())[0]  # Assuming first model is best
        best_model = self.models[best_model_name]
        
        # Prepare data
        X_train, X_test, y_train, y_test = self.prepare_evaluation_data()
        
        if X_train is None:
            return
        
        # Calculate learning curve
        train_sizes, train_scores, val_scores = learning_curve(
            best_model, X_train, y_train, cv=5, 
            train_sizes=np.linspace(0.1, 1.0, 10),
            scoring='accuracy', n_jobs=-1
        )
        
        # Calculate means and standard deviations
        train_mean = np.mean(train_scores, axis=1)
        train_std = np.std(train_scores, axis=1)
        val_mean = np.mean(val_scores, axis=1)
        val_std = np.std(val_scores, axis=1)
        
        # Plot learning curve
        plt.figure(figsize=(10, 6))
        plt.plot(train_sizes, train_mean, 'o-', color='blue', label='Training Score')
        plt.fill_between(train_sizes, train_mean - train_std, train_mean + train_std, alpha=0.1, color='blue')
        
        plt.plot(train_sizes, val_mean, 'o-', color='red', label='Validation Score')
        plt.fill_between(train_sizes, val_mean - val_std, val_mean + val_std, alpha=0.1, color='red')
        
        plt.xlabel('Training Set Size')
        plt.ylabel('Accuracy Score')
        plt.title(f'Learning Curve - {best_model_name}')
        plt.legend()
        plt.grid(True, alpha=0.3)
        
        plt.tight_layout()
        plt.savefig('../ml-reports/learning_curve.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def analyze_class_performance(self):
        """
        Analyze performance per class
        """
        if not self.evaluation_results:
            print("No evaluation results available")
            return
        
        # Create class performance table
        class_performance = []
        
        for model_name, results in self.evaluation_results.items():
            metrics = results['metrics']
            
            for class_idx in range(len(metrics['precision_per_class'])):
                class_performance.append({
                    'Model': model_name,
                    'Class': f'Class {class_idx}',
                    'Precision': metrics['precision_per_class'][class_idx],
                    'Recall': metrics['recall_per_class'][class_idx],
                    'F1-Score': metrics['f1_per_class'][class_idx]
                })
        
        df = pd.DataFrame(class_performance)
        
        # Plot class performance
        plt.figure(figsize=(15, 8))
        
        # Create subplots for each metric
        metrics_to_plot = ['Precision', 'Recall', 'F1-Score']
        
        for i, metric in enumerate(metrics_to_plot):
            plt.subplot(1, 3, i + 1)
            
            # Pivot data for plotting
            pivot_df = df[df['Metric'] == metric] if 'Metric' in df.columns else df.pivot(index='Class', columns='Model', values=metric)
            
            pivot_df.plot(kind='bar', ax=plt.gca())
            plt.title(f'{metric} by Class')
            plt.ylabel(metric)
            plt.xticks(rotation=45)
        
        plt.tight_layout()
        plt.savefig('../ml-reports/class_performance.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        return df
    
    def generate_evaluation_report(self):
        """
        Generate comprehensive evaluation report
        """
        print("\n" + "="*60)
        print("COMPREHENSIVE MODEL EVALUATION REPORT")
        print("="*60)
        
        # Load models and data
        self.load_models_and_data()
        
        # Evaluate all models
        self.evaluate_all_models()
        
        # Create evaluation table
        evaluation_table = self.create_evaluation_table()
        
        if evaluation_table is not None:
            print("\nModel Evaluation Summary:")
            print(evaluation_table.to_string(index=False, float_format='%.4f'))
            
            # Save evaluation table
            evaluation_table.to_csv('../ml-reports/comprehensive_evaluation.csv', index=False)
        
        # Generate visualizations
        print("\nGenerating evaluation visualizations...")
        self.plot_confusion_matrices()
        self.plot_roc_curves()
        self.plot_precision_recall_curves()
        self.plot_learning_curves()
        
        # Analyze class performance
        class_performance = self.analyze_class_performance()
        
        print("\nEvaluation completed successfully!")
        print("All evaluation reports and visualizations saved in '../ml-reports/' directory")
        
        return evaluation_table

# Main execution
if __name__ == "__main__":
    # Initialize evaluator
    evaluator = ChildCareModelEvaluator()
    
    # Generate comprehensive evaluation report
    evaluation_report = evaluator.generate_evaluation_report()
    
    if evaluation_report is not None:
        print("\n" + "="*60)
        print("EVALUATION SUMMARY")
        print("="*60)
        print("Top 3 Models:")
        print(evaluation_report.head(3).to_string(index=False, float_format='%.4f'))

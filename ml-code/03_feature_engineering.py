"""
Smart ChildCare AI/ML Pipeline - Feature Engineering and Selection Module
This module handles feature engineering, selection, and transformation for the Smart ChildCare system.
"""

import pandas as pd
import numpy as np
from sklearn.feature_selection import SelectKBest, f_classif, RFE, chi2
from sklearn.ensemble import RandomForestClassifier, ExtraTreesClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import PolynomialFeatures, StandardScaler
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
import warnings
warnings.filterwarnings('ignore')

class ChildCareFeatureEngineer:
    """
    Feature Engineering and Selection class for Smart ChildCare system
    """
    
    def __init__(self):
        self.scaler = StandardScaler()
        self.feature_importance = {}
        self.selected_features = []
        self.feature_scores = {}
        
    def load_data(self):
        """
        Load processed data for feature engineering
        """
        print("Loading data for feature engineering...")
        
        try:
            self.data = pd.read_csv('../ml-reports/processed_child_data.csv')
            print(f"Data loaded: {self.data.shape}")
        except Exception as e:
            print(f"Error loading data: {e}")
            # Create synthetic data if not available
            from data_preprocessing import ChildCareDataPreprocessor
            preprocessor = ChildCareDataPreprocessor()
            synthetic_data = preprocessor.create_synthetic_child_data(n_samples=2000)
            self.data = preprocessor.preprocess_for_training(synthetic_data)
    
    def create_growth_features(self, df):
        """
        Create growth-related features
        """
        print("Creating growth features...")
        
        # Height and weight percentiles (simulated)
        df['height_percentile'] = stats.rankdata(df['height_cm']) / len(df) * 100
        df['weight_percentile'] = stats.rankdata(df['weight_kg']) / len(df) * 100
        df['bmi_percentile'] = stats.rankdata(df['bmi']) / len(df) * 100
        
        # Growth velocity features
        df['height_weight_ratio'] = df['height_cm'] / df['weight_kg']
        df['bmi_age_ratio'] = df['bmi'] / (df['age_months'] + 1)
        df['weight_age_ratio'] = df['weight_kg'] / (df['age_months'] + 1)
        df['height_age_ratio'] = df['height_cm'] / (df['age_months'] + 1)
        
        # Growth z-scores (simulated based on WHO standards)
        df['height_z_score'] = (df['height_cm'] - df['height_cm'].mean()) / df['height_cm'].std()
        df['weight_z_score'] = (df['weight_kg'] - df['weight_kg'].mean()) / df['weight_kg'].std()
        df['bmi_z_score'] = (df['bmi'] - df['bmi'].mean()) / df['bmi'].std()
        
        # Growth categories
        df['growth_category'] = pd.cut(df['bmi_percentile'], 
                                      bins=[0, 5, 85, 95, 100], 
                                      labels=['Underweight', 'Normal', 'Overweight', 'Obese'])
        
        return df
    
    def create_developmental_features(self, df):
        """
        Create developmental milestone features
        """
        print("Creating developmental features...")
        
        # Milestone age appropriateness
        age_expected_milestone = df['age_months'] * 1.5  # Expected milestone score
        df['milestone_age_appropriateness'] = df['milestone_score'] / (age_expected_milestone + 1)
        
        # Developmental delay indicators
        df['developmental_delay_risk'] = (df['milestone_score'] < 60).astype(int)
        df['severe_delay_risk'] = (df['milestone_score'] < 40).astype(int)
        
        # Milestone categories
        df['milestone_category'] = pd.cut(df['milestone_score'], 
                                         bins=[0, 40, 60, 80, 100], 
                                         labels=['Severe Delay', 'Mild Delay', 'Normal', 'Advanced'])
        
        # Developmental composite score
        df['developmental_composite'] = (df['milestone_score'] + df['vaccination_score']) / 2
        
        return df
    
    def create_nutrition_features(self, df):
        """
        Create nutrition-related features
        """
        print("Creating nutrition features...")
        
        # Nutrition adequacy ratios
        df['nutrition_adequacy'] = df['nutrition_score'] / 100
        df['nutrition_risk'] = (df['nutrition_score'] < 70).astype(int)
        df['severe_malnutrition_risk'] = (df['nutrition_score'] < 50).astype(int)
        
        # Nutrition categories
        df['nutrition_category'] = pd.cut(df['nutrition_score'], 
                                          bins=[0, 50, 70, 85, 100], 
                                          labels=['Severe', 'Moderate', 'Mild', 'Adequate'])
        
        # Caloric needs estimation
        df['estimated_caloric_needs'] = 100 + df['age_months'] * 5  # Simplified formula
        if df['gender'].dtype == 'object':
            df['estimated_caloric_needs'] = np.where(df['gender'] == 'Male', 
                                                   df['estimated_caloric_needs'] * 1.1, 
                                                   df['estimated_caloric_needs'])
        else:
            df['estimated_caloric_needs'] = np.where(df['gender'] == 1, 
                                                   df['estimated_caloric_needs'] * 1.1, 
                                                   df['estimated_caloric_needs'])
        
        return df
    
    def create_vaccination_features(self, df):
        """
        Create vaccination-related features
        """
        print("Creating vaccination features...")
        
        # Vaccination compliance
        df['vaccination_compliance'] = df['vaccination_score'] / 100
        df['vaccination_risk'] = (df['vaccination_score'] < 80).astype(int)
        df['severe_vaccination_delay'] = (df['vaccination_score'] < 60).astype(int)
        
        # Vaccination categories
        df['vaccination_category'] = pd.cut(df['vaccination_score'], 
                                            bins=[0, 60, 80, 90, 100], 
                                            labels=['Severe Delay', 'Moderate Delay', 'On Track', 'Complete'])
        
        # Age-appropriate vaccination score
        expected_vaccination = np.minimum(df['age_months'] * 1.5, 100)
        df['age_appropriate_vaccination'] = df['vaccination_score'] / (expected_vaccination + 1)
        
        return df
    
    def create_interaction_features(self, df):
        """
        Create interaction features between different variables
        """
        print("Creating interaction features...")
        
        # Growth-Nutrition interactions
        df['growth_nutrition_interaction'] = df['bmi_percentile'] * df['nutrition_adequacy']
        df['weight_nutrition_ratio'] = df['weight_kg'] / (df['nutrition_score'] + 1)
        
        # Development-Nutrition interactions
        df['development_nutrition_interaction'] = df['milestone_score'] * df['nutrition_adequacy']
        
        # Age-based interactions
        df['age_nutrition_interaction'] = df['age_months'] * df['nutrition_adequacy']
        df['age_development_interaction'] = df['age_months'] * df['milestone_score']
        
        # Gender-based interactions
        if df['gender'].dtype == 'object':
            df['gender_nutrition_interaction'] = np.where(df['gender'] == 'Male', 
                                                         df['nutrition_score'] * 1.1, 
                                                         df['nutrition_score'])
        else:
            df['gender_nutrition_interaction'] = np.where(df['gender'] == 1, 
                                                         df['nutrition_score'] * 1.1, 
                                                         df['nutrition_score'])
        
        # Risk composite features
        df['total_risk_score'] = (df['nutrition_risk'] + df['developmental_delay_risk'] + 
                                  df['vaccination_risk'])
        
        return df
    
    def create_polynomial_features(self, df, degree=2):
        """
        Create polynomial features for important numerical columns
        """
        print(f"Creating polynomial features (degree {degree})...")
        
        # Select important numerical features
        numerical_features = ['age_months', 'height_cm', 'weight_kg', 'bmi', 
                             'milestone_score', 'vaccination_score', 'nutrition_score']
        
        # Create polynomial features
        poly = PolynomialFeatures(degree=degree, include_bias=False)
        poly_features = poly.fit_transform(df[numerical_features])
        
        # Create feature names
        feature_names = poly.get_feature_names_out(numerical_features)
        
        # Create DataFrame with polynomial features
        poly_df = pd.DataFrame(poly_features, columns=feature_names, index=df.index)
        
        # Select only interaction terms (not squares)
        interaction_features = [name for name in feature_names if ' ' in name]
        poly_df = poly_df[interaction_features]
        
        # Add prefix to avoid column name conflicts
        poly_df.columns = [f'poly_{col}' for col in poly_df.columns]
        
        return pd.concat([df, poly_df], axis=1)
    
    def encode_categorical_features(self, df):
        """
        Encode categorical features
        """
        print("Encoding categorical features...")
        
        categorical_columns = df.select_dtypes(include=['object', 'category']).columns
        
        for col in categorical_columns:
            if col not in ['child_id', 'age_group']:  # Skip ID and grouping columns
                df[f'{col}_encoded'] = pd.factorize(df[col])[0]
        
        return df
    
    def select_features_univariate(self, X, y, k=20):
        """
        Select features using univariate statistical tests
        """
        print(f"Selecting top {k} features using univariate tests...")
        
        # SelectKBest with f_classif
        selector = SelectKBest(score_func=f_classif, k=k)
        X_selected = selector.fit_transform(X, y)
        
        # Get selected feature names
        selected_features = X.columns[selector.get_support()].tolist()
        
        # Get feature scores
        feature_scores = selector.scores_[selector.get_support()]
        
        self.feature_scores['univariate'] = dict(zip(selected_features, feature_scores))
        
        print(f"Selected {len(selected_features)} features using univariate tests")
        return selected_features, X_selected
    
    def select_features_rfe(self, X, y, n_features=15):
        """
        Select features using Recursive Feature Elimination
        """
        print(f"Selecting top {n_features} features using RFE...")
        
        # Use Random Forest as estimator
        estimator = RandomForestClassifier(n_estimators=100, random_state=42)
        selector = RFE(estimator=estimator, n_features_to_select=n_features)
        X_selected = selector.fit_transform(X, y)
        
        # Get selected feature names
        selected_features = X.columns[selector.support_].tolist()
        
        # Get feature rankings
        feature_rankings = selector.ranking_
        
        self.feature_scores['rfe'] = dict(zip(X.columns, feature_rankings))
        
        print(f"Selected {len(selected_features)} features using RFE")
        return selected_features, X_selected
    
    def select_features_importance(self, X, y, threshold=0.01):
        """
        Select features based on feature importance from Random Forest
        """
        print(f"Selecting features based on importance (threshold={threshold})...")
        
        # Train Random Forest
        rf = RandomForestClassifier(n_estimators=100, random_state=42)
        rf.fit(X, y)
        
        # Get feature importances
        importances = rf.feature_importances_
        
        # Select features above threshold
        selected_mask = importances >= threshold
        selected_features = X.columns[selected_mask].tolist()
        
        # Store feature importances
        self.feature_importance = dict(zip(X.columns, importances))
        
        print(f"Selected {len(selected_features)} features based on importance")
        return selected_features, X[selected_features]
    
    def visualize_feature_importance(self, top_n=20):
        """
        Visualize feature importance
        """
        if not self.feature_importance:
            print("No feature importance data available")
            return
        
        # Sort features by importance
        sorted_features = sorted(self.feature_importance.items(), 
                                key=lambda x: x[1], reverse=True)
        
        # Get top features
        top_features = sorted_features[:top_n]
        features, importances = zip(*top_features)
        
        # Create plot
        plt.figure(figsize=(12, 8))
        sns.barplot(x=list(importances), y=list(features))
        plt.title(f'Top {top_n} Feature Importance')
        plt.xlabel('Importance')
        plt.ylabel('Features')
        
        plt.tight_layout()
        plt.savefig('../ml-reports/feature_importance.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def correlation_feature_selection(self, X, threshold=0.8):
        """
        Remove highly correlated features
        """
        print(f"Removing features with correlation > {threshold}...")
        
        # Calculate correlation matrix
        corr_matrix = X.corr().abs()
        
        # Find highly correlated features
        upper = corr_matrix.where(np.triu(np.ones(corr_matrix.shape), k=1).astype(bool))
        to_drop = [column for column in upper.columns if any(upper[column] > threshold)]
        
        # Drop highly correlated features
        X_reduced = X.drop(columns=to_drop)
        
        print(f"Dropped {len(to_drop)} highly correlated features")
        print(f"Dropped features: {to_drop}")
        
        return X_reduced, to_drop
    
    def engineer_features(self, create_polynomial=False):
        """
        Complete feature engineering pipeline
        """
        print("Starting comprehensive feature engineering...")
        df = self.create_interaction_features(df)
        
        # Create polynomial features if requested
        if create_polynomial:
            df = self.create_polynomial_features(df, degree=2)
        
        # Encode categorical features
        df = self.encode_categorical_features(df)
        
        # Remove non-numeric columns for ML
        numeric_columns = df.select_dtypes(include=[np.number]).columns
        df = df[numeric_columns]
        
        # Handle missing values
        df = df.fillna(df.mean())
        
        print(f"Feature engineering completed. Final shape: {df.shape}")
        return df
    
    def select_features(self, X, y, method='importance', **kwargs):
        """
        Feature selection using specified method
        """
        methods = {
            'univariate': self.select_features_univariate,
            'rfe': self.select_features_rfe,
            'importance': self.select_features_importance
        }
        
        if method not in methods:
            raise ValueError(f"Method {method} not supported. Use {list(methods.keys())}")
        
        return methods[method](X, y, **kwargs)
    
    def save_engineered_features(self, df, filename):
        """
        Save engineered features to file
        """
        filepath = f'../ml-reports/{filename}'
        df.to_csv(filepath, index=False)
        print(f"Engineered features saved to {filepath}")

# Main execution
if __name__ == "__main__":
    # Initialize feature engineer
    feature_engineer = ChildCareFeatureEngineer()
    
    # Engineer features
    engineered_data = feature_engineer.engineer_features(create_polynomial=True)
    
    # Prepare data for feature selection
    X = engineered_data.drop(columns=['health_risk'], errors='ignore')
    y = engineered_data['health_risk'] if 'health_risk' in engineered_data.columns else None
    
    if y is not None:
        # Remove highly correlated features
        X_reduced, dropped_features = feature_engineer.correlation_feature_selection(X)
        
        # Feature selection using importance
        selected_features, X_selected = feature_engineer.select_features(
            X_reduced, y, method='importance', threshold=0.01
        )
        
        # Visualize feature importance
        feature_engineer.visualize_feature_importance(top_n=20)
        
        # Save selected features
        final_data = pd.concat([X_selected, y], axis=1)
        feature_engineer.save_engineered_features(final_data, 'engineered_features.csv')
        
        print(f"Final feature set: {X_selected.shape[1]} features")
        print(f"Selected features: {selected_features}")
    
    print("Feature engineering completed successfully!")

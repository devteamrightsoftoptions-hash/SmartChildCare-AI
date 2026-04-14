

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.preprocessing import StandardScaler, LabelEncoder, MinMaxScaler
from sklearn.model_selection import train_test_split
import warnings
warnings.filterwarnings('ignore')

class ChildCareDataPreprocessor:
    """
    Comprehensive data preprocessing class for Smart ChildCare system
    """
    
    def __init__(self):
        self.scaler = StandardScaler()
        self.label_encoders = {}
        self.nutrition_data = None
        self.growth_data = None
        self.vaccination_data = None
        self.malnutrition_data = None
        
    def load_datasets(self):
        """
        Load all datasets from the dataset folder
        """
        print("Loading datasets...")
        
        # Load nutrition data
        try:
            self.nutrition_data = pd.read_csv('../dataset/india_child_nutrition_rda_ 5.csv')
            print(f"Nutrition data loaded: {self.nutrition_data.shape}")
        except Exception as e:
            print(f"Error loading nutrition data: {e}")
            
        # Load malnutrition indicators
        try:
            self.malnutrition_data = pd.read_csv('../dataset/Poshan Tracker - Malnutrition Indicators (0-5 Years).csv')
            print(f"Malnutrition data loaded: {self.malnutrition_data.shape}")
        except Exception as e:
            print(f"Error loading malnutrition data: {e}")
            
        # Load vaccination data
        try:
            self.vaccination_data = pd.read_excel('../dataset/Vaccination schedule for India 2026-12-02 07-14 UTC.xlsx')
            print(f"Vaccination data loaded: {self.vaccination_data.shape}")
        except Exception as e:
            print(f"Error loading vaccination data: {e}")
            
        # Load WHO growth standards
        try:
            self.growth_data = self._load_growth_standards()
            print("WHO growth standards loaded successfully")
        except Exception as e:
            print(f"Error loading growth standards: {e}")
    
    def _load_growth_standards(self):
        """
        Load WHO growth standard data from multiple Excel files
        """
        growth_files = [
            '../dataset/wfa_boys_0-to-5-years_zscores.xlsx',
            '../dataset/wfa_girls_0-to-5-years (1).xlsx',
            '../dataset/lhfa_boys_0-to-2-years_zscores.xlsx',
            '../dataset/lhfa_boys_2-to-5-years_zscores.xlsx',
            '../dataset/lhfa_girls_0-to-2-years_zscores.xlsx',
            '../dataset/lhfa_girls_2-to-5-years_zscores.xlsx',
            '../dataset/bmi_boys_0-to-2-years_zcores.xlsx',
            '../dataset/bmi_boys_2-to-5-years_zscores.xlsx',
            '../dataset/bmi_girls_0-to-2-years_zscores.xlsx',
            '../dataset/bmi_girls_2-to-5-years_zscores.xlsx'
        ]
        
        growth_data = {}
        for file_path in growth_files:
            try:
                df = pd.read_excel(file_path)
                file_name = file_path.split('/')[-1].replace('.xlsx', '').replace(' ', '_')
                growth_data[file_name] = df
            except Exception as e:
                print(f"Error loading {file_path}: {e}")
                
        return growth_data
    
    def clean_nutrition_data(self):
        """
        Clean and preprocess nutrition data
        """
        if self.nutrition_data is None:
            return None
            
        print("Cleaning nutrition data...")
        
        # Make a copy
        df = self.nutrition_data.copy()
        
        # Handle missing values
        df = df.fillna(df.mean())
        
        # Convert gender to numeric
        df['gender'] = df['gender'].map({'Male': 1, 'Female': 0})
        
        # Create age groups
        df['age_group'] = pd.cut(df['age_months'], 
                                bins=[0, 6, 12, 24, 36, 48, 60], 
                                labels=['0-6m', '6-12m', '1-2y', '2-3y', '3-4y', '4-5y'])
        
        # Calculate nutrition scores
        nutrition_columns = ['energy_kcal_rda', 'protein_g_rda', 'fat_g_rda', 
                           'calcium_mg_rda', 'iron_mg_rda', 'zinc_mg_rda',
                           'vitamin_a_mcg_rda', 'vitamin_c_mg_rda', 'vitamin_d_IU_rda']
        
        df['nutrition_score'] = df[nutrition_columns].sum(axis=1)
        
        # Normalize nutrition score
        df['nutrition_score_normalized'] = (df['nutrition_score'] - df['nutrition_score'].min()) / \
                                           (df['nutrition_score'].max() - df['nutrition_score'].min())
        
        return df
    
    def clean_malnutrition_data(self):
        """
        Clean and preprocess malnutrition indicator data
        """
        if self.malnutrition_data is None:
            return None
            
        print("Cleaning malnutrition data...")
        
        df = self.malrition_data.copy()
        
        # Remove total row if exists
        df = df[df['State/UT'] != 'Total']
        
        # Create malnutrition risk categories
        def categorize_risk(value, indicator):
            if indicator == 'Stunted %':
                if value < 20: return 'Low'
                elif value < 30: return 'Medium'
                else: return 'High'
            elif indicator == 'Wasted %':
                if value < 5: return 'Low'
                elif value < 10: return 'Medium'
                else: return 'High'
            elif indicator == 'Underweight %':
                if value < 10: return 'Low'
                elif value < 20: return 'Medium'
                else: return 'High'
        
        # Apply risk categorization
        for indicator in ['Stunted %', 'Wasted %', 'Underweight %']:
            df[f'{indicator}_risk'] = df[indicator].apply(lambda x: categorize_risk(x, indicator))
        
        # Calculate overall malnutrition score
        df['malnutrition_score'] = (df['Stunted %'] + df['Wasted %'] + df['Underweight %']) / 3
        
        return df
    
    def create_synthetic_child_data(self, n_samples=1000):
        """
        Create synthetic child data for training ML models
        """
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
        """
        Preprocess data for ML training
        """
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
        """
        Split data into training and testing sets
        """
        # Separate features and target
        X = data.drop(columns=[target_column, 'child_id', 'age_group'], errors='ignore')
        y = data[target_column]
        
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
        """
        Save processed data to file
        """
        filepath = f'../ml-reports/{filename}'
        data.to_csv(filepath, index=False)
        print(f"Processed data saved to {filepath}")

# Main execution
if __name__ == "__main__":
    # Initialize preprocessor
    preprocessor = ChildCareDataPreprocessor()
    
    # Load datasets
    preprocessor.load_datasets()
    
    # Create synthetic training data
    synthetic_data = preprocessor.create_synthetic_child_data(n_samples=2000)
    
    # Preprocess data
    processed_data = preprocessor.preprocess_for_training(synthetic_data)
    
    # Split data for training
    X_train, X_test, y_train, y_test, feature_names = preprocessor.split_data(processed_data)
    
    # Save processed data
    preprocessor.save_processed_data(processed_data, 'processed_child_data.csv')
    
    print("Data preprocessing completed successfully!")

"""
Smart ChildCare AI/ML Pipeline - Exploratory Data Analysis Module
This module performs comprehensive EDA with visualizations for the Smart ChildCare system.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
import warnings
warnings.filterwarnings('ignore')

# Set style for better visualizations
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")

class ChildCareEDA:
    """
    Exploratory Data Analysis class for Smart ChildCare system
    """
    
    def __init__(self):
        self.data = None
        self.nutrition_data = None
        self.malnutrition_data = None
        
    def load_data(self):
        """
        Load processed data and raw datasets for analysis
        """
        print("Loading data for EDA...")
        
        # Load processed synthetic data
        try:
            self.data = pd.read_csv('../ml-reports/processed_child_data.csv')
            print(f"Processed data loaded: {self.data.shape}")
        except Exception as e:
            print(f"Error loading processed data: {e}")
            # Create synthetic data if not available
            from data_preprocessing import ChildCareDataPreprocessor
            preprocessor = ChildCareDataPreprocessor()
            self.data = preprocessor.create_synthetic_child_data(n_samples=2000)
            self.data = preprocessor.preprocess_for_training(self.data)
        
        # Load nutrition data
        try:
            self.nutrition_data = pd.read_csv('../dataset/india_child_nutrition_rda_ 5.csv')
        except Exception as e:
            print(f"Error loading nutrition data: {e}")
    
    def basic_statistics(self):
        """
        Display basic statistics of the dataset
        """
        print("\n" + "="*50)
        print("BASIC STATISTICS")
        print("="*50)
        
        print(f"Dataset Shape: {self.data.shape}")
        print(f"Number of Children: {self.data['child_id'].nunique()}")
        print(f"Age Range: {self.data['age_months'].min()} - {self.data['age_months'].max()} months")
        
        print("\nNumerical Columns Statistics:")
        print(self.data.describe())
        
        print("\nCategorical Columns Summary:")
        categorical_cols = self.data.select_dtypes(include=['object']).columns
        for col in categorical_cols:
            print(f"\n{col}:")
            print(self.data[col].value_counts())
    
    def visualize_age_distribution(self):
        """
        Visualize age distribution of children
        """
        plt.figure(figsize=(15, 5))
        
        plt.subplot(1, 3, 1)
        sns.histplot(self.data['age_months'], bins=20, kde=True)
        plt.title('Age Distribution (Months)')
        plt.xlabel('Age (Months)')
        plt.ylabel('Frequency')
        
        plt.subplot(1, 3, 2)
        sns.boxplot(x=self.data['age_months'])
        plt.title('Age Distribution Boxplot')
        plt.xlabel('Age (Months)')
        
        plt.subplot(1, 3, 3)
        age_groups = pd.cut(self.data['age_months'], bins=[0, 12, 24, 36, 48, 60], 
                           labels=['0-1y', '1-2y', '2-3y', '3-4y', '4-5y'])
        age_groups.value_counts().plot(kind='pie', autopct='%1.1f%%')
        plt.title('Age Group Distribution')
        plt.ylabel('')
        
        plt.tight_layout()
        plt.savefig('../ml-reports/age_distribution.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def visualize_gender_distribution(self):
        """
        Visualize gender distribution
        """
        plt.figure(figsize=(12, 4))
        
        plt.subplot(1, 2, 1)
        gender_counts = self.data['gender'].value_counts()
        gender_labels = ['Male' if g == 1 else 'Female' for g in gender_counts.index]
        plt.pie(gender_counts.values, labels=gender_labels, autopct='%1.1f%%', 
                colors=['lightblue', 'pink'])
        plt.title('Gender Distribution')
        
        plt.subplot(1, 2, 2)
        sns.countplot(data=self.data, x='gender', hue='health_risk')
        plt.title('Gender vs Health Risk')
        plt.xlabel('Gender (0=Female, 1=Male)')
        plt.ylabel('Count')
        plt.legend(title='Health Risk')
        
        plt.tight_layout()
        plt.savefig('../ml-reports/gender_distribution.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def visualize_growth_parameters(self):
        """
        Visualize growth parameters (height, weight, BMI)
        """
        plt.figure(figsize=(18, 12))
        
        # Height distribution
        plt.subplot(3, 3, 1)
        sns.histplot(self.data['height_cm'], bins=30, kde=True)
        plt.title('Height Distribution')
        plt.xlabel('Height (cm)')
        
        plt.subplot(3, 3, 2)
        sns.boxplot(x=self.data['height_cm'])
        plt.title('Height Boxplot')
        plt.xlabel('Height (cm)')
        
        # Weight distribution
        plt.subplot(3, 3, 4)
        sns.histplot(self.data['weight_kg'], bins=30, kde=True)
        plt.title('Weight Distribution')
        plt.xlabel('Weight (kg)')
        
        plt.subplot(3, 3, 5)
        sns.boxplot(x=self.data['weight_kg'])
        plt.title('Weight Boxplot')
        plt.xlabel('Weight (kg)')
        
        # BMI distribution
        plt.subplot(3, 3, 7)
        sns.histplot(self.data['bmi'], bins=30, kde=True)
        plt.title('BMI Distribution')
        plt.xlabel('BMI')
        
        plt.subplot(3, 3, 8)
        sns.boxplot(x=self.data['bmi'])
        plt.title('BMI Boxplot')
        plt.xlabel('BMI')
        
        # Height vs Weight scatter plot
        plt.subplot(3, 3, 3)
        sns.scatterplot(data=self.data, x='height_cm', y='weight_kg', hue='health_risk', alpha=0.6)
        plt.title('Height vs Weight by Health Risk')
        plt.xlabel('Height (cm)')
        plt.ylabel('Weight (kg)')
        
        # BMI by age groups
        plt.subplot(3, 3, 6)
        self.data['age_group'] = pd.cut(self.data['age_months'], 
                                       bins=[0, 12, 24, 36, 48, 60], 
                                       labels=['0-1y', '1-2y', '2-3y', '3-4y', '4-5y'])
        sns.boxplot(data=self.data, x='age_group', y='bmi')
        plt.title('BMI by Age Group')
        plt.xlabel('Age Group')
        plt.ylabel('BMI')
        plt.xticks(rotation=45)
        
        # Growth scores by health risk
        plt.subplot(3, 3, 9)
        growth_score = (self.data['height_cm'].rank() + self.data['weight_kg'].rank()) / 2
        sns.boxplot(x=self.data['health_risk'], y=growth_score)
        plt.title('Growth Score by Health Risk')
        plt.xlabel('Health Risk')
        plt.ylabel('Growth Score (Percentile)')
        
        plt.tight_layout()
        plt.savefig('../ml-reports/growth_parameters.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def visualize_developmental_scores(self):
        """
        Visualize developmental milestone scores
        """
        plt.figure(figsize=(15, 10))
        
        # Milestone score distribution
        plt.subplot(2, 3, 1)
        sns.histplot(self.data['milestone_score'], bins=20, kde=True)
        plt.title('Milestone Score Distribution')
        plt.xlabel('Milestone Score')
        
        # Milestone score by age
        plt.subplot(2, 3, 2)
        sns.scatterplot(data=self.data, x='age_months', y='milestone_score', alpha=0.6)
        plt.title('Milestone Score vs Age')
        plt.xlabel('Age (Months)')
        plt.ylabel('Milestone Score')
        
        # Milestone score by health risk
        plt.subplot(2, 3, 3)
        sns.boxplot(data=self.data, x='health_risk', y='milestone_score')
        plt.title('Milestone Score by Health Risk')
        plt.xlabel('Health Risk')
        plt.ylabel('Milestone Score')
        
        # Vaccination score distribution
        plt.subplot(2, 3, 4)
        sns.histplot(self.data['vaccination_score'], bins=20, kde=True)
        plt.title('Vaccination Score Distribution')
        plt.xlabel('Vaccination Score')
        
        # Nutrition score distribution
        plt.subplot(2, 3, 5)
        sns.histplot(self.data['nutrition_score'], bins=20, kde=True)
        plt.title('Nutrition Score Distribution')
        plt.xlabel('Nutrition Score')
        
        # All scores correlation heatmap
        plt.subplot(2, 3, 6)
        score_columns = ['milestone_score', 'vaccination_score', 'nutrition_score']
        correlation_matrix = self.data[score_columns].corr()
        sns.heatmap(correlation_matrix, annot=True, cmap='coolwarm', center=0)
        plt.title('Score Correlations')
        
        plt.tight_layout()
        plt.savefig('../ml-reports/developmental_scores.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def visualize_health_risk_analysis(self):
        """
        Visualize health risk analysis
        """
        plt.figure(figsize=(15, 8))
        
        # Health risk distribution
        plt.subplot(2, 3, 1)
        risk_counts = self.data['health_risk'].value_counts()
        risk_labels = ['Low', 'Medium', 'High']
        plt.pie(risk_counts.values, labels=risk_labels, autopct='%1.1f%%', 
                colors=['green', 'orange', 'red'])
        plt.title('Health Risk Distribution')
        
        # Health risk by age group
        plt.subplot(2, 3, 2)
        risk_by_age = pd.crosstab(self.data['age_group'], self.data['health_risk'])
        risk_by_age.plot(kind='bar', stacked=True)
        plt.title('Health Risk by Age Group')
        plt.xlabel('Age Group')
        plt.ylabel('Count')
        plt.legend(title='Health Risk')
        plt.xticks(rotation=45)
        
        # Health risk by gender
        plt.subplot(2, 3, 3)
        risk_by_gender = pd.crosstab(self.data['gender'], self.data['health_risk'])
        risk_by_gender.index = ['Female', 'Male']
        risk_by_gender.plot(kind='bar')
        plt.title('Health Risk by Gender')
        plt.xlabel('Gender')
        plt.ylabel('Count')
        plt.legend(title='Health Risk')
        
        # BMI by health risk
        plt.subplot(2, 3, 4)
        sns.boxplot(data=self.data, x='health_risk', y='bmi')
        plt.title('BMI by Health Risk')
        plt.xlabel('Health Risk')
        plt.ylabel('BMI')
        
        # Milestone score by health risk
        plt.subplot(2, 3, 5)
        sns.boxplot(data=self.data, x='health_risk', y='milestone_score')
        plt.title('Milestone Score by Health Risk')
        plt.xlabel('Health Risk')
        plt.ylabel('Milestone Score')
        
        # Nutrition score by health risk
        plt.subplot(2, 3, 6)
        sns.boxplot(data=self.data, x='health_risk', y='nutrition_score')
        plt.title('Nutrition Score by Health Risk')
        plt.xlabel('Health Risk')
        plt.ylabel('Nutrition Score')
        
        plt.tight_layout()
        plt.savefig('../ml-reports/health_risk_analysis.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def correlation_analysis(self):
        """
        Perform correlation analysis
        """
        plt.figure(figsize=(12, 8))
        
        # Select numeric columns
        numeric_cols = self.data.select_dtypes(include=[np.number]).columns
        correlation_matrix = self.data[numeric_cols].corr()
        
        # Create heatmap
        mask = np.triu(np.ones_like(correlation_matrix, dtype=bool))
        sns.heatmap(correlation_matrix, mask=mask, annot=True, cmap='coolwarm', 
                   center=0, square=True, fmt='.2f')
        plt.title('Feature Correlation Matrix')
        plt.tight_layout()
        plt.savefig('../ml-reports/correlation_matrix.png', dpi=300, bbox_inches='tight')
        plt.show()
        
        # Print strong correlations
        print("\n" + "="*50)
        print("STRONG CORRELATIONS (|r| > 0.5)")
        print("="*50)
        
        strong_correlations = []
        for i in range(len(correlation_matrix.columns)):
            for j in range(i+1, len(correlation_matrix.columns)):
                corr_value = correlation_matrix.iloc[i, j]
                if abs(corr_value) > 0.5:
                    strong_correlations.append({
                        'Feature1': correlation_matrix.columns[i],
                        'Feature2': correlation_matrix.columns[j],
                        'Correlation': corr_value
                    })
        
        if strong_correlations:
            for corr in strong_correlations:
                print(f"{corr['Feature1']} - {corr['Feature2']}: {corr['Correlation']:.3f}")
        else:
            print("No strong correlations found (|r| > 0.5)")
    
    def outlier_detection(self):
        """
        Detect and visualize outliers
        """
        print("\n" + "="*50)
        print("OUTLIER DETECTION")
        print("="*50)
        
        numeric_columns = ['height_cm', 'weight_kg', 'bmi', 'milestone_score', 
                          'vaccination_score', 'nutrition_score']
        
        outlier_info = {}
        
        for col in numeric_columns:
            Q1 = self.data[col].quantile(0.25)
            Q3 = self.data[col].quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR
            
            outliers = self.data[(self.data[col] < lower_bound) | (self.data[col] > upper_bound)]
            outlier_info[col] = {
                'count': len(outliers),
                'percentage': (len(outliers) / len(self.data)) * 100,
                'lower_bound': lower_bound,
                'upper_bound': upper_bound
            }
            
            print(f"{col}: {len(outliers)} outliers ({(len(outliers)/len(self.data))*100:.2f}%)")
        
        # Visualize outliers
        plt.figure(figsize=(15, 10))
        for i, col in enumerate(numeric_columns, 1):
            plt.subplot(2, 3, i)
            sns.boxplot(y=self.data[col])
            plt.title(f'{col} Outliers')
            plt.ylabel(col)
        
        plt.tight_layout()
        plt.savefig('../ml-reports/outlier_detection.png', dpi=300, bbox_inches='tight')
        plt.show()
    
    def generate_eda_report(self):
        """
        Generate comprehensive EDA report
        """
        print("\n" + "="*60)
        print("GENERATING COMPREHENSIVE EDA REPORT")
        print("="*60)
        
        # Load data
        self.load_data()
        
        # Basic statistics
        self.basic_statistics()
        
        # Visualizations
        print("\nGenerating visualizations...")
        self.visualize_age_distribution()
        self.visualize_gender_distribution()
        self.visualize_growth_parameters()
        self.visualize_developmental_scores()
        self.visualize_health_risk_analysis()
        self.correlation_analysis()
        self.outlier_detection()
        
        print("\nEDA Report Generated Successfully!")
        print("All visualizations saved in '../ml-reports/' directory")

# Main execution
if __name__ == "__main__":
    # Initialize EDA
    eda = ChildCareEDA()
    
    # Generate comprehensive EDA report
    eda.generate_eda_report()

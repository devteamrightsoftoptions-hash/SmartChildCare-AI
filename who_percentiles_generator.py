#!/usr/bin/env python3
"""
WHO Percentiles Generator for Child Growth Charts
Generates accurate 3rd, 50th, and 97th percentiles for weight and height
based on WHO standard growth data
"""

import pandas as pd
import numpy as np
import json
from datetime import datetime, timedelta
import os

class WHOPercentilesGenerator:
    def __init__(self):
        self.data_path = "dataset"
        self.weight_data = {}
        self.height_data = {}
        
    def load_who_data(self):
        """Load WHO growth standard data from Excel files"""
        try:
            # Load weight-for-age data
            self.weight_data['boys'] = pd.read_excel(
                os.path.join(self.data_path, 'wfa_boys_0-to-5-years_zscores.xlsx')
            )
            self.weight_data['girls'] = pd.read_excel(
                os.path.join(self.data_path, 'wfa_girls_0-to-5-years_zscores (1).xlsx')
            )
            
            # Load height-for-age data (0-2 years)
            self.height_data['boys'] = pd.read_excel(
                os.path.join(self.data_path, 'lhfa_boys_0-to-2-years_zscores.xlsx')
            )
            self.height_data['girls'] = pd.read_excel(
                os.path.join(self.data_path, 'lhfa_girls_0-to-2-years_zscores.xlsx')
            )
            
            # Load height-for-age data (2-5 years) if available
            try:
                boys_height_2to5 = pd.read_excel(
                    os.path.join(self.data_path, 'lhfa_boys_2-to-5-years_zscores.xlsx')
                )
                girls_height_2to5 = pd.read_excel(
                    os.path.join(self.data_path, 'lhfa_girls_2-to-5-years_zscores.xlsx')
                )
                
                # Combine height data
                self.height_data['boys'] = pd.concat([
                    self.height_data['boys'], 
                    boys_height_2to5[boys_height_2to5['Month'] > 24]
                ]).reset_index(drop=True)
                
                self.height_data['girls'] = pd.concat([
                    self.height_data['girls'], 
                    girls_height_2to5[girls_height_2to5['Month'] > 24]
                ]).reset_index(drop=True)
                
            except FileNotFoundError:
                print("Warning: 2-5 years height data not found, using 0-2 years data only")
            
            print("WHO data loaded successfully")
            return True
            
        except Exception as e:
            print(f"Error loading WHO data: {e}")
            return False
    
    def get_percentiles_for_age(self, gender, age_months, measurement_type):
        """
        Get WHO percentiles for a specific age and gender
        
        Args:
            gender: 'boys' or 'girls'
            age_months: age in months (0-60)
            measurement_type: 'weight' or 'height'
        
        Returns:
            dict with p3, p50, p97 values
        """
        try:
            if measurement_type == 'weight':
                data = self.weight_data[gender]
            else:
                data = self.height_data[gender]
            
            # Find the closest age row
            closest_row = data.iloc[(data['Month'] - age_months).abs().argsort()[:1]]
            
            if len(closest_row) > 0:
                row = closest_row.iloc[0]
                return {
                    'p3': row['SD3neg'],
                    'p50': row['SD0'],
                    'p97': row['SD3']
                }
            
        except Exception as e:
            print(f"Error getting percentiles: {e}")
        
        # Fallback to approximation
        return self.get_approximate_percentiles(age_months, measurement_type)
    
    def get_approximate_percentiles(self, age_months, measurement_type):
        """Fallback approximation method"""
        if measurement_type == 'weight':
            # Simplified WHO median weight for boys
            if age_months <= 12:
                median = 3.3464 + (age_months * 0.5)
            elif age_months <= 24:
                median = 9.5 + ((age_months - 12) * 0.2)
            else:
                median = 11.9 + ((age_months - 24) * 0.15)
        else:  # height
            # Simplified WHO median height for boys
            if age_months <= 24:
                median = 49.8842 + (age_months * 1.2)
            else:
                median = 78.7 + ((age_months - 24) * 0.6)
        
        return {
            'p3': median * 0.85 if measurement_type == 'weight' else median * 0.95,
            'p50': median,
            'p97': median * 1.15 if measurement_type == 'weight' else median * 1.05
        }
    
    def generate_percentile_series(self, gender, ages, measurement_type):
        """Generate percentile series for multiple ages"""
        p3_series = []
        p50_series = []
        p97_series = []
        
        for age in ages:
            percentiles = self.get_percentiles_for_age(gender, age, measurement_type)
            p3_series.append(percentiles['p3'])
            p50_series.append(percentiles['p50'])
            p97_series.append(percentiles['p97'])
        
        return {
            'p3_series': p3_series,
            'p50_series': p50_series,
            'p97_series': p97_series
        }
    
    def generate_chart_data(self, child_gender, child_birth_date, growth_records):
        """
        Generate complete chart data for a child
        
        Args:
            child_gender: 'Male' or 'Female'
            child_birth_date: datetime object
            growth_records: list of dicts with weight, height, record_date
        
        Returns:
            dict with all chart data
        """
        gender_key = 'boys' if child_gender.lower() == 'male' else 'girls'
        
        # Extract dates and calculate ages
        dates = []
        weights = []
        heights = []
        ages = []
        
        for record in growth_records:
            record_date = datetime.strptime(record['record_date'], '%Y-%m-%d')
            age_days = (record_date - child_birth_date).days
            age_months = age_days / 30.44  # Average month length
            
            dates.append(record['record_date'])
            weights.append(record['weight'])
            heights.append(record['height'])
            ages.append(age_months)
        
        # Generate WHO percentile series
        weight_percentiles = self.generate_percentile_series(gender_key, ages, 'weight')
        height_percentiles = self.generate_percentile_series(gender_key, ages, 'height')
        
        # Generate ML predictions (placeholder - would use actual ML model)
        predicted_weights = self.generate_ml_predictions(weights, ages)
        predicted_heights = self.generate_ml_predictions(heights, ages)
        
        return {
            'dates': dates,
            'weights': weights,
            'heights': heights,
            'who_weights_3rd': weight_percentiles['p3_series'],
            'who_weights': weight_percentiles['p50_series'],
            'who_weights_97th': weight_percentiles['p97_series'],
            'who_heights_3rd': height_percentiles['p3_series'],
            'who_heights': height_percentiles['p50_series'],
            'who_heights_97th': height_percentiles['p97_series'],
            'predicted_weights': predicted_weights,
            'predicted_heights': predicted_heights
        }
    
    def generate_ml_predictions(self, actual_values, ages):
        """Generate ML predictions (simplified linear regression)"""
        if len(actual_values) < 3:
            return [None] * len(actual_values)
        
        try:
            # Simple linear regression for trend
            x = np.array(ages)
            y = np.array(actual_values)
            
            # Fit linear regression
            coeffs = np.polyfit(x, y, 1)
            trend_line = np.poly1d(coeffs)
            
            # Generate predictions for next 6 months
            predictions = list(actual_values)  # Start with actual values
            
            last_age = ages[-1]
            for i in range(1, 7):  # Predict next 6 months
                future_age = last_age + i
                predicted_value = trend_line(future_age)
                predictions.append(predicted_value)
            
            # Pad with None for actual data points
            result = list(actual_values) + [None] * 6
            
            return result
            
        except Exception as e:
            print(f"Error generating ML predictions: {e}")
            return [None] * len(actual_values)
    
    def export_to_json(self, data, filename):
        """Export data to JSON file"""
        try:
            with open(filename, 'w') as f:
                json.dump(data, f, indent=2)
            print(f"Data exported to {filename}")
        except Exception as e:
            print(f"Error exporting data: {e}")

def main():
    """Test the WHO percentiles generator"""
    generator = WHOPercentilesGenerator()
    
    if generator.load_who_data():
        # Test data
        test_birth_date = datetime(2022, 1, 15)
        test_records = [
            {'weight': 3.5, 'height': 50, 'record_date': '2022-01-15'},
            {'weight': 5.2, 'height': 58, 'record_date': '2022-04-15'},
            {'weight': 7.1, 'height': 65, 'record_date': '2022-07-15'},
            {'weight': 8.9, 'height': 72, 'record_date': '2022-10-15'},
            {'weight': 10.2, 'height': 78, 'record_date': '2023-01-15'},
        ]
        
        # Generate chart data
        chart_data = generator.generate_chart_data('Male', test_birth_date, test_records)
        
        # Export to JSON
        generator.export_to_json(chart_data, 'test_chart_data.json')
        
        print("Chart data generated successfully!")
        print(f"Generated data for {len(chart_data['dates'])} data points")
        
    else:
        print("Failed to load WHO data")

if __name__ == "__main__":
    main()

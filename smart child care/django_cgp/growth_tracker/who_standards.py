# Comprehensive WHO Growth Standards Data
# Based on WHO Child Growth Standards (2006)
# Data represents median values for 50th percentile

WHO_GROWTH_STANDARDS = {
    'male': {
        # Weight in kg by month
        'weight': {
            0: 3.3, 1: 4.5, 2: 5.6, 3: 6.4, 4: 7.0, 5: 7.5, 6: 7.9, 7: 8.3, 8: 8.6, 9: 8.9, 10: 9.2, 11: 9.4, 12: 9.6,
            13: 9.8, 14: 10.0, 15: 10.2, 16: 10.4, 17: 10.6, 18: 10.9, 19: 11.1, 20: 11.3, 21: 11.5, 22: 11.7, 23: 11.9, 24: 12.2,
            25: 12.4, 26: 12.6, 27: 12.8, 28: 13.0, 29: 13.2, 30: 13.4, 31: 13.6, 32: 13.8, 33: 14.0, 34: 14.2, 35: 14.4, 36: 14.5,
            37: 14.7, 38: 14.9, 39: 15.1, 40: 15.3, 41: 15.5, 42: 15.7, 43: 15.9, 44: 16.1, 45: 16.3, 46: 16.5, 47: 16.7, 48: 16.8,
            49: 17.0, 50: 17.2, 51: 17.4, 52: 17.6, 53: 17.8, 54: 18.0, 55: 18.2, 56: 18.4, 57: 18.6, 58: 18.8, 59: 19.0, 60: 19.2
        },
        # Height/Length in cm by month
        'height': {
            0: 49.9, 1: 54.7, 2: 58.4, 3: 61.4, 4: 63.9, 5: 65.9, 6: 67.6, 7: 69.2, 8: 70.6, 9: 72.0, 10: 73.3, 11: 74.5, 12: 75.7,
            13: 76.9, 14: 78.0, 15: 79.1, 16: 80.2, 17: 81.2, 18: 82.3, 19: 83.2, 20: 84.2, 21: 85.1, 22: 86.0, 23: 86.9, 24: 87.8,
            25: 88.6, 26: 89.5, 27: 90.3, 28: 91.1, 29: 91.9, 30: 92.7, 31: 93.5, 32: 94.3, 33: 95.0, 34: 95.8, 35: 96.5, 36: 97.2,
            37: 98.0, 38: 98.7, 39: 99.4, 40: 100.1, 41: 100.8, 42: 101.5, 43: 102.2, 44: 102.8, 45: 103.5, 46: 104.2, 47: 104.8, 48: 105.5,
            49: 106.1, 50: 106.8, 51: 107.4, 52: 108.1, 53: 108.7, 54: 109.3, 55: 109.9, 56: 110.5, 57: 111.1, 58: 111.7, 59: 112.3, 60: 112.9
        }
    },
    'female': {
        # Weight in kg by month
        'weight': {
            0: 3.2, 1: 4.2, 2: 5.1, 3: 5.8, 4: 6.4, 5: 6.9, 6: 7.3, 7: 7.6, 8: 7.9, 9: 8.2, 10: 8.5, 11: 8.7, 12: 8.9,
            13: 9.1, 14: 9.3, 15: 9.5, 16: 9.7, 17: 9.9, 18: 10.2, 19: 10.4, 20: 10.6, 21: 10.8, 22: 11.0, 23: 11.2, 24: 11.5,
            25: 11.7, 26: 11.9, 27: 12.1, 28: 12.3, 29: 12.5, 30: 12.7, 31: 12.9, 32: 13.1, 33: 13.3, 34: 13.5, 35: 13.7, 36: 13.9,
            37: 14.1, 38: 14.3, 39: 14.5, 40: 14.7, 41: 14.9, 42: 15.1, 43: 15.3, 44: 15.5, 45: 15.7, 46: 15.9, 47: 16.1, 48: 16.3,
            49: 16.5, 50: 16.7, 51: 16.9, 52: 17.1, 53: 17.3, 54: 17.5, 55: 17.7, 56: 17.9, 57: 18.1, 58: 18.3, 59: 18.5, 60: 18.7
        },
        # Height/Length in cm by month
        'height': {
            0: 49.1, 1: 53.7, 2: 57.1, 3: 59.9, 4: 62.1, 5: 64.0, 6: 65.7, 7: 67.3, 8: 68.7, 9: 70.1, 10: 71.4, 11: 72.6, 12: 73.8,
            13: 75.0, 14: 76.1, 15: 77.2, 16: 78.3, 17: 79.3, 18: 80.3, 19: 81.3, 20: 82.3, 21: 83.2, 22: 84.1, 23: 85.0, 24: 85.9,
            25: 86.7, 26: 87.6, 27: 88.4, 28: 89.2, 29: 90.0, 30: 90.8, 31: 91.6, 32: 92.4, 33: 93.1, 34: 93.9, 35: 94.6, 36: 95.3,
            37: 96.1, 38: 96.8, 39: 97.5, 40: 98.2, 41: 98.9, 42: 99.6, 43: 100.3, 44: 101.0, 45: 101.6, 46: 102.3, 47: 103.0, 48: 103.6,
            49: 104.3, 50: 104.9, 51: 105.6, 52: 106.2, 53: 106.9, 54: 107.5, 55: 108.1, 56: 108.7, 57: 109.3, 58: 109.9, 59: 110.5, 60: 111.1
        }
    }
}

def get_who_standard_for_age(gender, measurement_type, age_months):
    """
    Get WHO standard value for specific age and gender with interpolation
    """
    gender_key = gender.lower()
    if gender_key not in WHO_GROWTH_STANDARDS:
        return None
    
    if measurement_type not in WHO_GROWTH_STANDARDS[gender_key]:
        return None
    
    standards = WHO_GROWTH_STANDARDS[gender_key][measurement_type]
    
    # If exact age exists, return it
    if age_months in standards:
        return standards[age_months]
    
    # Otherwise, interpolate between nearest values
    available_ages = sorted(standards.keys())
    
    # Handle edge cases
    if age_months <= available_ages[0]:
        return standards[available_ages[0]]
    if age_months >= available_ages[-1]:
        return standards[available_ages[-1]]
    
    # Find surrounding ages for interpolation
    lower_age = max([age for age in available_ages if age <= age_months])
    upper_age = min([age for age in available_ages if age > age_months])
    
    # Linear interpolation
    lower_value = standards[lower_age]
    upper_value = standards[upper_age]
    
    ratio = (age_months - lower_age) / (upper_age - lower_age)
    interpolated_value = lower_value + (upper_value - lower_value) * ratio
    
    return round(interpolated_value, 2)

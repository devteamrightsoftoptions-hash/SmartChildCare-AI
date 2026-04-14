import numpy as np
import pandas as pd
from datetime import datetime, date, timedelta
from django.utils import timezone
from .models import Child, GrowthRecord


class NutritionAIService:
    """AI-powered nutrition and diet planning service"""
    
    def __init__(self):
        # WHO/FAO recommended daily allowances for children
        self.nutrition_standards = {
            # Age groups: (min_calories, max_calories, protein_g, calcium_mg, iron_mg, vitamin_a_mcg, vitamin_c_mg)
            '0-6m': (550, 650, 9.1, 210, 0.27, 400, 40),
            '6-12m': (650, 750, 13.5, 260, 11, 500, 50),
            '1-3y': (1000, 1400, 13.0, 700, 7, 300, 30),
            '4-6y': (1200, 1600, 20.0, 1000, 10, 400, 45),
            '7-9y': (1500, 2000, 28.0, 1300, 16, 600, 65),
            '10-12y': (1800, 2200, 36.0, 1300, 23, 600, 75),
            '13-15y': (2200, 2600, 46.0, 1300, 25, 900, 100),
            '16-18y': (2400, 3000, 52.0, 1300, 29, 900, 100),
        }
        
        # Food database with nutritional information
        self.food_database = {
            'cereals': {
                'rice': {'calories_per_100g': 130, 'protein': 2.7, 'carbs': 28, 'fat': 0.3, 'fiber': 0.4, 'calcium': 10, 'iron': 0.8, 'vitamin_a': 0, 'vitamin_c': 0},
                'wheat': {'calories_per_100g': 339, 'protein': 13.2, 'carbs': 71, 'fat': 2.5, 'fiber': 12.2, 'calcium': 34, 'iron': 3.5, 'vitamin_a': 9, 'vitamin_c': 0},
                'oats': {'calories_per_100g': 389, 'protein': 16.9, 'carbs': 66, 'fat': 6.9, 'fiber': 10.6, 'calcium': 54, 'iron': 4.7, 'vitamin_a': 0, 'vitamin_c': 0.2},
                'ragi': {'calories_per_100g': 378, 'protein': 7.7, 'carbs': 73, 'fat': 1.5, 'fiber': 3.6, 'calcium': 344, 'iron': 3.9, 'vitamin_a': 0, 'vitamin_c': 0},
            },
            'vegetables': {
                'spinach': {'calories_per_100g': 23, 'protein': 2.9, 'carbs': 3.6, 'fat': 0.4, 'fiber': 2.2, 'calcium': 99, 'iron': 2.7, 'vitamin_a': 469, 'vitamin_c': 28.1},
                'carrot': {'calories_per_100g': 41, 'protein': 0.9, 'carbs': 10, 'fat': 0.2, 'fiber': 2.8, 'calcium': 33, 'iron': 0.3, 'vitamin_a': 835, 'vitamin_c': 5.9},
                'broccoli': {'calories_per_100g': 34, 'protein': 2.8, 'carbs': 7, 'fat': 0.4, 'fiber': 2.6, 'calcium': 47, 'iron': 0.7, 'vitamin_a': 31, 'vitamin_c': 89.2},
                'tomato': {'calories_per_100g': 18, 'protein': 0.9, 'carbs': 3.9, 'fat': 0.2, 'fiber': 1.2, 'calcium': 10, 'iron': 0.3, 'vitamin_a': 833, 'vitamin_c': 13.7},
                'potato': {'calories_per_100g': 77, 'protein': 2.0, 'carbs': 17, 'fat': 0.1, 'fiber': 2.2, 'calcium': 12, 'iron': 0.8, 'vitamin_a': 3, 'vitamin_c': 19.7},
            },
            'fruits': {
                'banana': {'calories_per_100g': 89, 'protein': 1.1, 'carbs': 23, 'fat': 0.3, 'fiber': 2.6, 'calcium': 5, 'iron': 0.3, 'vitamin_a': 3, 'vitamin_c': 8.7},
                'apple': {'calories_per_100g': 52, 'protein': 0.3, 'carbs': 14, 'fat': 0.2, 'fiber': 2.4, 'calcium': 6, 'iron': 0.1, 'vitamin_a': 3, 'vitamin_c': 4.6},
                'orange': {'calories_per_100g': 47, 'protein': 0.9, 'carbs': 12, 'fat': 0.1, 'fiber': 2.4, 'calcium': 40, 'iron': 0.1, 'vitamin_a': 11, 'vitamin_c': 53.2},
                'mango': {'calories_per_100g': 60, 'protein': 0.8, 'carbs': 15, 'fat': 0.4, 'fiber': 1.6, 'calcium': 11, 'iron': 0.2, 'vitamin_a': 54, 'vitamin_c': 36.4},
                'papaya': {'calories_per_100g': 43, 'protein': 0.5, 'carbs': 11, 'fat': 0.3, 'fiber': 1.7, 'calcium': 20, 'iron': 0.3, 'vitamin_a': 47, 'vitamin_c': 61.8},
            },
            'proteins': {
                'egg': {'calories_per_100g': 155, 'protein': 13, 'carbs': 1.1, 'fat': 11, 'fiber': 0, 'calcium': 56, 'iron': 1.8, 'vitamin_a': 160, 'vitamin_c': 0},
                'chicken': {'calories_per_100g': 165, 'protein': 31, 'carbs': 0, 'fat': 3.6, 'fiber': 0, 'calcium': 15, 'iron': 1.0, 'vitamin_a': 40, 'vitamin_c': 0},
                'fish': {'calories_per_100g': 208, 'protein': 20, 'carbs': 0, 'fat': 13, 'fiber': 0, 'calcium': 120, 'iron': 1.0, 'vitamin_a': 40, 'vitamin_c': 0},
                'lentils': {'calories_per_100g': 116, 'protein': 9.0, 'carbs': 20, 'fat': 0.4, 'fiber': 7.9, 'calcium': 19, 'iron': 3.3, 'vitamin_a': 2, 'vitamin_c': 4.5},
                'beans': {'calories_per_100g': 347, 'protein': 21, 'carbs': 63, 'fat': 1.5, 'fiber': 15, 'calcium': 135, 'iron': 5.2, 'vitamin_a': 0, 'vitamin_c': 6.9},
                'paneer': {'calories_per_100g': 265, 'protein': 18, 'carbs': 1.2, 'fat': 21, 'fiber': 0, 'calcium': 208, 'iron': 0.2, 'vitamin_a': 0, 'vitamin_c': 0},
            },
            'dairy': {
                'milk': {'calories_per_100g': 42, 'protein': 3.4, 'carbs': 5, 'fat': 1, 'fiber': 0, 'calcium': 125, 'iron': 0.1, 'vitamin_a': 46, 'vitamin_c': 0},
                'yogurt': {'calories_per_100g': 59, 'protein': 10, 'carbs': 3.6, 'fat': 0.4, 'fiber': 0, 'calcium': 110, 'iron': 0.1, 'vitamin_a': 27, 'vitamin_c': 0.5},
                'cheese': {'calories_per_100g': 402, 'protein': 25, 'carbs': 1.3, 'fat': 33, 'fiber': 0, 'calcium': 721, 'iron': 0.7, 'vitamin_a': 945, 'vitamin_c': 0},
                'butter': {'calories_per_100g': 717, 'protein': 0.9, 'carbs': 0.1, 'fat': 81, 'fiber': 0, 'calcium': 24, 'iron': 0.5, 'vitamin_a': 684, 'vitamin_c': 0},
            },
            'nuts_seeds': {
                'almonds': {'calories_per_100g': 579, 'protein': 21, 'carbs': 22, 'fat': 50, 'fiber': 12.5, 'calcium': 269, 'iron': 3.7, 'vitamin_a': 0, 'vitamin_c': 0},
                'walnuts': {'calories_per_100g': 654, 'protein': 15, 'carbs': 14, 'fat': 65, 'fiber': 6.7, 'calcium': 98, 'iron': 2.9, 'vitamin_a': 20, 'vitamin_c': 1.3},
                'cashews': {'calories_per_100g': 553, 'protein': 18, 'carbs': 30, 'fat': 44, 'fiber': 3.3, 'calcium': 37, 'iron': 6.7, 'vitamin_a': 0, 'vitamin_c': 0.3},
                'peanuts': {'calories_per_100g': 567, 'protein': 25, 'carbs': 16, 'fat': 49, 'fiber': 8.5, 'calcium': 92, 'iron': 4.6, 'vitamin_a': 0, 'vitamin_c': 0},
            }
        }
        
        # Common allergens
        self.allergens = {
            'milk': ['milk', 'yogurt', 'cheese', 'butter', 'paneer'],
            'egg': ['egg'],
            'nuts': ['almonds', 'walnuts', 'cashews', 'peanuts'],
            'gluten': ['wheat', 'oats'],
            'soy': [],
            'fish': ['fish'],
            'shellfish': [],
        }
        
        # Age-appropriate meal patterns
        self.meal_patterns = {
            '0-6m': {'meals': 6, 'frequency': 'every 2-3 hours', 'solids': False},
            '6-12m': {'meals': 5, 'frequency': 'every 3 hours', 'solids': True, 'texture': 'pureed'},
            '1-3y': {'meals': 4, 'frequency': 'every 3-4 hours', 'solids': True, 'texture': 'soft'},
            '4-6y': {'meals': 4, 'frequency': 'every 4 hours', 'solids': True, 'texture': 'normal'},
            '7-12y': {'meals': 3, 'frequency': 'every 4-5 hours', 'solids': True, 'texture': 'normal'},
            '13-18y': {'meals': 3, 'frequency': 'every 4-5 hours', 'solids': True, 'texture': 'normal'},
        }
    
    def get_age_group(self, age_months):
        """Determine age group for nutrition standards"""
        if age_months <= 6:
            return '0-6m'
        elif age_months <= 12:
            return '6-12m'
        elif age_months <= 36:
            return '1-3y'
        elif age_months <= 72:
            return '4-6y'
        elif age_months <= 108:
            return '7-9y'
        elif age_months <= 144:
            return '10-12y'
        elif age_months <= 180:
            return '13-15y'
        else:
            return '16-18y'
    
    def calculate_daily_requirements(self, child):
        """Calculate daily nutritional requirements based on age and growth"""
        age_months = child.get_age_in_months()
        age_group = self.get_age_group(age_months)
        
        # Get base requirements
        min_cal, max_cal, protein, calcium, iron, vitamin_a, vitamin_c = self.nutrition_standards[age_group]
        
        # Adjust based on growth patterns
        growth_records = GrowthRecord.objects.filter(child=child).order_by('-record_date')[:5]
        growth_adjustment = self._calculate_growth_adjustment(growth_records, age_group)
        
        # Adjust based on activity level (default moderate)
        activity_multiplier = 1.1  # Can be customized based on child's activity
        
        # Calculate final requirements
        requirements = {
            'calories': {
                'min': int(min_cal * growth_adjustment * activity_multiplier),
                'max': int(max_cal * growth_adjustment * activity_multiplier),
                'optimal': int((min_cal + max_cal) / 2 * growth_adjustment * activity_multiplier)
            },
            'protein': int(protein * growth_adjustment),
            'calcium': int(calcium * growth_adjustment),
            'iron': int(iron * growth_adjustment),
            'vitamin_a': int(vitamin_a * growth_adjustment),
            'vitamin_c': int(vitamin_c * growth_adjustment),
            'fiber': self._calculate_fiber_requirement(age_months),
            'water': self._calculate_water_requirement(age_months, child.current_weight or 10)
        }
        
        return requirements
    
    def _calculate_growth_adjustment(self, growth_records, age_group):
        """Calculate adjustment factor based on growth patterns"""
        if len(growth_records) < 2:
            return 1.0
        
        # Calculate growth velocity
        weights = [float(record.weight) for record in growth_records if record.weight]
        if len(weights) < 2:
            return 1.0
        
        # Simple growth rate calculation
        recent_growth = (weights[0] - weights[-1]) / len(weights)
        
        # Adjust based on growth rate
        if recent_growth > 0.5:  # Fast growth
            return 1.1
        elif recent_growth < 0.1:  # Slow growth
            return 0.95
        else:
            return 1.0
    
    def _calculate_fiber_requirement(self, age_months):
        """Calculate fiber requirement based on age"""
        if age_months <= 12:
            return 0  # No fiber needed for infants
        elif age_months <= 36:
            return 19  # 19g for toddlers
        elif age_months <= 72:
            return 25  # 25g for young children
        else:
            return 26  # 26g for older children
    
    def _calculate_water_requirement(self, age_months, weight_kg):
        """Calculate daily water requirement"""
        if age_months <= 6:
            return int(weight_kg * 150)  # 150ml/kg for infants
        elif age_months <= 12:
            return int(weight_kg * 120)  # 120ml/kg for older infants
        elif age_months <= 36:
            return int(weight_kg * 100)  # 100ml/kg for toddlers
        else:
            return int(weight_kg * 75)   # 75ml/kg for children
    
    def generate_meal_plan(self, child, allergies=None, preferences=None):
        """Generate personalized meal plan"""
        age_months = child.get_age_in_months()
        age_group = self.get_age_group(age_months)
        requirements = self.calculate_daily_requirements(child)
        meal_pattern = self.meal_patterns[age_group]
        
        # Filter foods based on allergies
        allowed_foods = self._filter_allergens(allergies or [])
        
        # Generate meal distribution
        meal_distribution = self._distribute_calories(requirements['calories']['optimal'], meal_pattern['meals'])
        
        # Generate meals
        meal_plan = []
        meal_names = self._get_meal_names(age_group)
        
        for i, meal_name in enumerate(meal_names[:meal_pattern['meals']]):
            meal_calories = meal_distribution[i]
            meal = self._generate_single_meal(meal_name, meal_calories, allowed_foods, age_group)
            meal_plan.append(meal)
        
        return {
            'child_name': child.child_name,
            'age_months': age_months,
            'age_group': age_group,
            'meal_pattern': meal_pattern,
            'requirements': requirements,
            'meal_plan': meal_plan,
            'allergies_considered': allergies or [],
            'total_calories': sum(meal['calories'] for meal in meal_plan),
            'total_protein': sum(meal['protein'] for meal in meal_plan),
            'generated_date': timezone.now().date().isoformat()
        }
    
    def _filter_allergens(self, allergies):
        """Filter out foods based on allergies"""
        allowed_foods = {}
        
        for category, foods in self.food_database.items():
            allowed_foods[category] = {}
            for food_name, nutrition in foods.items():
                is_safe = True
                
                for allergy in allergies:
                    if allergy.lower() in self.allergens:
                        allergen_foods = self.allergens[allergy.lower()]
                        if food_name.lower() in [af.lower() for af in allergen_foods]:
                            is_safe = False
                            break
                
                if is_safe:
                    allowed_foods[category][food_name] = nutrition
        
        return allowed_foods
    
    def _distribute_calories(self, total_calories, num_meals):
        """Distribute calories across meals"""
        if num_meals == 6:  # Infant pattern
            return [total_calories // 6] * 6
        elif num_meals == 5:  # 6-12 months
            return [total_calories // 5] * 5
        elif num_meals == 4:  # 1-6 years
            # Breakfast, lunch, dinner, snack
            return [total_calories * 0.25, total_calories * 0.3, total_calories * 0.3, total_calories * 0.15]
        else:  # 3 meals pattern
            return [total_calories * 0.3, total_calories * 0.4, total_calories * 0.3]
    
    def _get_meal_names(self, age_group):
        """Get appropriate meal names for age group"""
        if age_group in ['0-6m', '6-12m']:
            return ['Feeding 1', 'Feeding 2', 'Feeding 3', 'Feeding 4', 'Feeding 5', 'Feeding 6']
        elif age_group in ['1-3y', '4-6y']:
            return ['Breakfast', 'Mid-Morning Snack', 'Lunch', 'Afternoon Snack', 'Dinner', 'Bedtime Snack']
        else:
            return ['Breakfast', 'Lunch', 'Dinner']
    
    def _generate_single_meal(self, meal_name, target_calories, allowed_foods, age_group):
        """Generate a single meal with appropriate foods"""
        meal = {
            'name': meal_name,
            'calories': 0,
            'protein': 0,
            'carbs': 0,
            'fat': 0,
            'fiber': 0,
            'items': []
        }
        
        # Select food items based on meal type and age
        if 'Breakfast' in meal_name or 'Feeding' in meal_name:
            food_combination = self._select_breakfast_foods(target_calories, allowed_foods, age_group)
        elif 'Lunch' in meal_name:
            food_combination = self._select_lunch_foods(target_calories, allowed_foods, age_group)
        elif 'Dinner' in meal_name:
            food_combination = self._select_dinner_foods(target_calories, allowed_foods, age_group)
        else:  # Snack
            food_combination = self._select_snack_foods(target_calories, allowed_foods, age_group)
        
        # Calculate meal nutrition
        for food, quantity in food_combination:
            nutrition = self._calculate_food_nutrition(food, quantity, allowed_foods)
            meal['items'].append({
                'food': food,
                'quantity': quantity,
                'calories': nutrition['calories'],
                'protein': nutrition['protein'],
                'carbs': nutrition['carbs'],
                'fat': nutrition['fat'],
                'fiber': nutrition['fiber']
            })
            
            meal['calories'] += nutrition['calories']
            meal['protein'] += nutrition['protein']
            meal['carbs'] += nutrition['carbs']
            meal['fat'] += nutrition['fat']
            meal['fiber'] += nutrition['fiber']
        
        return meal
    
    def _select_breakfast_foods(self, target_calories, allowed_foods, age_group):
        """Select appropriate breakfast foods"""
        foods = []
        
        if age_group in ['0-6m']:
            # Only milk/formula for infants
            foods.append(('milk', target_calories // 42 * 100))  # Convert to grams
        else:
            # Include cereals, fruits, dairy
            if 'cereals' in allowed_foods:
                foods.append(('rice', 50))
            if 'fruits' in allowed_foods:
                foods.append(('banana', 50))
            if 'dairy' in allowed_foods:
                foods.append(('milk', 200))
        
        return foods
    
    def _select_lunch_foods(self, target_calories, allowed_foods, age_group):
        """Select appropriate lunch foods"""
        foods = []
        
        if age_group in ['0-6m']:
            foods.append(('milk', target_calories // 42 * 100))
        else:
            # Include cereals, proteins, vegetables
            if 'cereals' in allowed_foods:
                foods.append(('rice', 80))
            if 'proteins' in allowed_foods:
                foods.append(('lentils', 50))
            if 'vegetables' in allowed_foods:
                foods.append(('spinach', 50))
            if 'dairy' in allowed_foods:
                foods.append(('yogurt', 100))
        
        return foods
    
    def _select_dinner_foods(self, target_calories, allowed_foods, age_group):
        """Select appropriate dinner foods"""
        foods = []
        
        if age_group in ['0-6m']:
            foods.append(('milk', target_calories // 42 * 100))
        else:
            # Include cereals, proteins, vegetables
            if 'cereals' in allowed_foods:
                foods.append(('wheat', 60))
            if 'proteins' in allowed_foods:
                foods.append(('chicken', 50))
            if 'vegetables' in allowed_foods:
                foods.append(('carrot', 50))
            if 'dairy' in allowed_foods:
                foods.append(('paneer', 30))
        
        return foods
    
    def _select_snack_foods(self, target_calories, allowed_foods, age_group):
        """Select appropriate snack foods"""
        foods = []
        
        if age_group in ['0-6m']:
            foods.append(('milk', target_calories // 42 * 100))
        else:
            # Include fruits, nuts, dairy
            if 'fruits' in allowed_foods:
                foods.append(('apple', 100))
            if 'nuts_seeds' in allowed_foods and age_group not in ['0-6m', '6-12m']:
                foods.append(('almonds', 10))
            if 'dairy' in allowed_foods:
                foods.append(('milk', 150))
        
        return foods
    
    def _calculate_food_nutrition(self, food, quantity_grams, allowed_foods):
        """Calculate nutrition for a specific food quantity"""
        nutrition = {
            'calories': 0,
            'protein': 0,
            'carbs': 0,
            'fat': 0,
            'fiber': 0
        }
        
        # Find food in database
        for category, foods in allowed_foods.items():
            if food in foods:
                base_nutrition = foods[food]
                multiplier = quantity_grams / 100  # Convert from per 100g
                
                nutrition['calories'] = base_nutrition['calories_per_100g'] * multiplier
                nutrition['protein'] = base_nutrition['protein'] * multiplier
                nutrition['carbs'] = base_nutrition['carbs'] * multiplier
                nutrition['fat'] = base_nutrition['fat'] * multiplier
                nutrition['fiber'] = base_nutrition.get('fiber', 0) * multiplier
                break
        
        return nutrition
    
    def analyze_nutritional_status(self, child, daily_intake):
        """Analyze nutritional status based on daily intake"""
        requirements = self.calculate_daily_requirements(child)
        
        analysis = {
            'calories': {
                'intake': daily_intake.get('calories', 0),
                'required': requirements['calories']['optimal'],
                'percentage': (daily_intake.get('calories', 0) / requirements['calories']['optimal']) * 100,
                'status': self._get_nutrient_status(daily_intake.get('calories', 0), requirements['calories']['optimal'])
            },
            'protein': {
                'intake': daily_intake.get('protein', 0),
                'required': requirements['protein'],
                'percentage': (daily_intake.get('protein', 0) / requirements['protein']) * 100,
                'status': self._get_nutrient_status(daily_intake.get('protein', 0), requirements['protein'])
            },
            'calcium': {
                'intake': daily_intake.get('calcium', 0),
                'required': requirements['calcium'],
                'percentage': (daily_intake.get('calcium', 0) / requirements['calcium']) * 100,
                'status': self._get_nutrient_status(daily_intake.get('calcium', 0), requirements['calcium'])
            },
            'iron': {
                'intake': daily_intake.get('iron', 0),
                'required': requirements['iron'],
                'percentage': (daily_intake.get('iron', 0) / requirements['iron']) * 100,
                'status': self._get_nutrient_status(daily_intake.get('iron', 0), requirements['iron'])
            },
            'vitamin_a': {
                'intake': daily_intake.get('vitamin_a', 0),
                'required': requirements['vitamin_a'],
                'percentage': (daily_intake.get('vitamin_a', 0) / requirements['vitamin_a']) * 100,
                'status': self._get_nutrient_status(daily_intake.get('vitamin_a', 0), requirements['vitamin_a'])
            },
            'vitamin_c': {
                'intake': daily_intake.get('vitamin_c', 0),
                'required': requirements['vitamin_c'],
                'percentage': (daily_intake.get('vitamin_c', 0) / requirements['vitamin_c']) * 100,
                'status': self._get_nutrient_status(daily_intake.get('vitamin_c', 0), requirements['vitamin_c'])
            }
        }
        
        # Calculate overall status
        overall_score = sum(nutrient['percentage'] for nutrient in analysis.values()) / len(analysis)
        analysis['overall'] = {
            'score': overall_score,
            'status': self._get_overall_status(overall_score),
            'recommendations': self._generate_recommendations(analysis)
        }
        
        return analysis
    
    def _get_nutrient_status(self, intake, required):
        """Get status for a single nutrient"""
        percentage = (intake / required) * 100 if required > 0 else 0
        
        if percentage >= 90:
            return 'excellent'
        elif percentage >= 75:
            return 'good'
        elif percentage >= 60:
            return 'adequate'
        elif percentage >= 40:
            return 'insufficient'
        else:
            return 'deficient'
    
    def _get_overall_status(self, score):
        """Get overall nutritional status"""
        if score >= 90:
            return 'excellent'
        elif score >= 75:
            return 'good'
        elif score >= 60:
            return 'adequate'
        elif score >= 40:
            return 'needs_improvement'
        else:
            return 'poor'
    
    def _generate_recommendations(self, analysis):
        """Generate nutritional recommendations"""
        recommendations = []
        
        for nutrient, data in analysis.items():
            if nutrient == 'overall':
                continue
                
            status = data['status']
            if status == 'deficient':
                recommendations.append(f"Increase {nutrient} intake significantly")
            elif status == 'insufficient':
                recommendations.append(f"Increase {nutrient} intake")
            elif status == 'excellent':
                recommendations.append(f"Maintain current {nutrient} intake")
        
        return recommendations
    
    def get_growth_based_recommendations(self, child):
        """Get nutrition recommendations based on growth patterns"""
        growth_records = GrowthRecord.objects.filter(child=child).order_by('-record_date')[:10]
        
        if len(growth_records) < 2:
            return {
                'status': 'insufficient_data',
                'message': 'Need more growth records for analysis',
                'recommendations': ['Record height and weight measurements regularly']
            }
        
        # Analyze growth patterns
        weights = [float(record.weight) for record in growth_records if record.weight]
        heights = [float(record.height) for record in growth_records if record.height]
        
        # Calculate growth velocity
        if len(weights) >= 2:
            weight_velocity = (weights[0] - weights[-1]) / len(weights)
        else:
            weight_velocity = 0
        
        if len(heights) >= 2:
            height_velocity = (heights[0] - heights[-1]) / len(heights)
        else:
            height_velocity = 0
        
        # Generate recommendations
        recommendations = []
        
        if weight_velocity < 0.1:  # Slow weight gain
            recommendations.extend([
                'Increase calorie-dense foods',
                'Add healthy fats like nuts and avocado',
                'Include more protein-rich foods',
                'Consider frequent small meals'
            ])
        elif weight_velocity > 0.5:  # Rapid weight gain
            recommendations.extend([
                'Focus on balanced nutrition',
                'Limit empty calories',
                'Emphasize fruits and vegetables',
                'Ensure adequate physical activity'
            ])
        
        if height_velocity < 0.2:  # Slow height growth
            recommendations.extend([
                'Ensure adequate protein intake',
                'Include calcium-rich foods',
                'Add vitamin D sources',
                'Consider dairy or fortified alternatives'
            ])
        
        return {
            'status': 'analyzed',
            'weight_velocity': weight_velocity,
            'height_velocity': height_velocity,
            'recommendations': recommendations,
            'last_measurement': growth_records[0].record_date.date().isoformat()
        }

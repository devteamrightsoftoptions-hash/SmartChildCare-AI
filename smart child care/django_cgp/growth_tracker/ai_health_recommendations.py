"""
AI-Powered Health Recommendations System
Uses Hugging Face API for personalized child health recommendations
"""

import requests
import json
from django.conf import settings
from typing import Dict, List, Any
import logging

logger = logging.getLogger(__name__)

class AIHealthRecommendationEngine:
    """
    AI-powered health recommendation engine using Hugging Face API
    """
    
    def __init__(self):
        self.huggingface_api_url = "https://api-inference.huggingface.co/models/"
        # Use configured model from settings
        self.model_name = getattr(settings, 'HUGGINGFACE_MODEL_NAME', 'mistralai/Mistral-7B-Instruct-v0.1')
        self.api_token = getattr(settings, 'HUGGINGFACE_API_TOKEN', None)
        self.ai_enabled = getattr(settings, 'AI_RECOMMENDATIONS_ENABLED', True)
        self.fallback_enabled = getattr(settings, 'AI_RECOMMENDATIONS_FALLBACK', True)
        
    def _call_huggingface_api(self, prompt: str, max_tokens: int = 500) -> str:
        """
        Call Hugging Face API for AI-generated recommendations
        """
        try:
            headers = {
                "Authorization": f"Bearer {self.api_token}" if self.api_token else None,
                "Content-Type": "application/json"
            }
            
            payload = {
                "inputs": prompt,
                "parameters": {
                    "max_new_tokens": max_tokens,
                    "temperature": 0.7,
                    "return_full_text": False,
                    "do_sample": True,
                    "top_p": 0.9,
                    "top_k": 50
                }
            }
            
            # Remove None values from headers
            headers = {k: v for k, v in headers.items() if v is not None}
            
            response = requests.post(
                f"{self.huggingface_api_url}{self.model_name}",
                headers=headers,
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                if isinstance(result, list) and len(result) > 0:
                    return result[0].get('generated_text', '').strip()
                elif isinstance(result, dict):
                    return result.get('generated_text', '').strip()
            else:
                logger.error(f"Hugging Face API error: {response.status_code} - {response.text}")
                
        except Exception as e:
            logger.error(f"Error calling Hugging Face API: {str(e)}")
            
        return None
    
    def generate_health_recommendations(self, child_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate AI-powered health recommendations based on child's data
        """
        # Check if AI is enabled
        if not self.ai_enabled:
            return self._get_fallback_response(child_data)
            
        age_months = child_data.get('age_months', 0)
        gender = child_data.get('gender', 'unknown')
        height_cm = child_data.get('height_cm', 0)
        weight_kg = child_data.get('weight_kg', 0)
        height_z_score = child_data.get('height_z_score', 0)
        weight_z_score = child_data.get('weight_z_score', 0)
        height_category = child_data.get('height_category', 'NORMAL')
        weight_category = child_data.get('weight_category', 'NORMAL')
        
        # Calculate BMI
        bmi = round(weight_kg / ((height_cm / 100) ** 2), 2) if height_cm > 0 else 0
        
        # Create detailed prompts for AI
        height_prompt = self._create_height_prompt(
            age_months, gender, height_cm, height_z_score, height_category, bmi
        )
        
        weight_prompt = self._create_weight_prompt(
            age_months, gender, weight_kg, weight_z_score, weight_category, bmi
        )
        
        # Get AI recommendations
        height_ai_response = self._call_huggingface_api(height_prompt)
        weight_ai_response = self._call_huggingface_api(weight_prompt)
        
        # Parse AI responses and format
        height_recommendations = self._parse_ai_response(height_ai_response, 'height', height_category)
        weight_recommendations = self._parse_ai_response(weight_ai_response, 'weight', weight_category)
        
        return {
            'height_box': {
                'category': height_category,
                'z_score': round(height_z_score, 2),
                'points': height_recommendations[:3],  # Ensure exactly 3 points
                'ai_generated': True
            },
            'weight_box': {
                'category': weight_category,
                'z_score': round(weight_z_score, 2),
                'points': weight_recommendations[:3],  # Ensure exactly 3 points
                'ai_generated': True
            }
        }
    
    def _create_height_prompt(self, age_months: int, gender: str, height_cm: float, 
                            z_score: float, category: str, bmi: float) -> str:
        """
        Create a detailed prompt for height-related recommendations
        """
        age_years = age_months / 12
        
        prompt = f"""As a pediatric healthcare specialist, provide 3 detailed, evidence-based recommendations for a {age_years:.1f}-year-old {gender} child with the following growth profile:

Height Analysis:
- Current height: {height_cm} cm
- Age: {age_months} months ({age_years:.1f} years)
- Height Z-score: {z_score:.2f}
- Height category: {category}
- BMI: {bmi:.1f}

WHO Growth Standards Context:
- Z-score < -2: Stunted (requires immediate attention)
- Z-score -2 to -1: Below average (monitor closely)
- Z-score -1 to 1: Normal range
- Z-score > 1: Above average (monitor for proportionality)
- Z-score > 2: Tall (ensure proportional development)

Provide 3 specific, actionable recommendations focusing on:
1. Nutrition interventions specific to height growth
2. Lifestyle and environmental factors
3. Medical/monitoring recommendations

Each recommendation should be:
- Specific and measurable
- Age-appropriate
- Evidence-based
- Practical for parents to implement
- 15-25 words per recommendation

Format as a numbered list (1., 2., 3.) with each recommendation on a new line."""

        return prompt
    
    def _create_weight_prompt(self, age_months: int, gender: str, weight_kg: float,
                            z_score: float, category: str, bmi: float) -> str:
        """
        Create a detailed prompt for weight-related recommendations
        """
        age_years = age_months / 12
        
        prompt = f"""As a pediatric nutrition specialist, provide 3 detailed, evidence-based recommendations for a {age_years:.1f}-year-old {gender} child with the following growth profile:

Weight Analysis:
- Current weight: {weight_kg} kg
- Age: {age_months} months ({age_years:.1f} years)
- Weight Z-score: {z_score:.2f}
- Weight category: {category}
- BMI: {bmi:.1f}

WHO Growth Standards Context:
- Z-score < -2: Underweight (requires nutritional intervention)
- Z-score -2 to -1: Below average (increase caloric density)
- Z-score -1 to 1: Normal range (maintain healthy habits)
- Z-score 1 to 2: Above average (monitor for overweight risk)
- Z-score > 2: Overweight (intervention needed)

Provide 3 specific, actionable recommendations focusing on:
1. Dietary modifications and meal planning
2. Physical activity and lifestyle changes
3. Monitoring and follow-up strategies

Each recommendation should be:
- Specific and measurable
- Age-appropriate
- Evidence-based
- Practical for parents to implement
- 15-25 words per recommendation

Format as a numbered list (1., 2., 3.) with each recommendation on a new line."""

        return prompt
    
    def _parse_ai_response(self, ai_response: str, recommendation_type: str, 
                          category: str) -> List[str]:
        """
        Parse AI response and extract recommendations
        """
        if not ai_response:
            # Fallback to hardcoded recommendations if AI fails
            return self._get_fallback_recommendations(recommendation_type, category)
        
        try:
            # Try to extract numbered list from AI response
            lines = ai_response.split('\n')
            recommendations = []
            
            for line in lines:
                line = line.strip()
                # Look for numbered items (1., 2., 3.)
                if line and (line.startswith(('1.', '2.', '3.', '4.', '5.', '6.', '7.', '8.', '9.'))):
                    # Remove the number and clean up
                    recommendation = line[line.find('.') + 1:].strip()
                    # Remove any bullet points or extra formatting
                    recommendation = recommendation.lstrip('-*•').strip()
                    if recommendation:
                        recommendations.append(recommendation)
            
            # If we couldn't parse numbered list, try to extract sentences
            if len(recommendations) < 3:
                sentences = ai_response.split('.')
                recommendations = []
                for sentence in sentences:
                    sentence = sentence.strip()
                    if len(sentence) > 10 and len(sentence) < 100:  # Reasonable length
                        recommendations.append(sentence)
                    if len(recommendations) >= 3:
                        break
            
            # Ensure we have exactly 3 recommendations
            if len(recommendations) >= 3:
                return recommendations[:3]
            elif len(recommendations) > 0:
                # Pad with fallback recommendations if needed
                fallback = self._get_fallback_recommendations(recommendation_type, category)
                return recommendations + fallback[:3-len(recommendations)]
            
        except Exception as e:
            logger.error(f"Error parsing AI response: {str(e)}")
        
        # If all else fails, return fallback recommendations
        return self._get_fallback_recommendations(recommendation_type, category)
    
    def _get_fallback_response(self, child_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Get fallback response using hardcoded recommendations
        """
        height_category = child_data.get('height_category', 'NORMAL')
        weight_category = child_data.get('weight_category', 'NORMAL')
        height_z_score = child_data.get('height_z_score', 0)
        weight_z_score = child_data.get('weight_z_score', 0)
        
        height_recommendations = self._get_fallback_recommendations('height', height_category)
        weight_recommendations = self._get_fallback_recommendations('weight', weight_category)
        
        return {
            'height_box': {
                'category': height_category,
                'z_score': round(height_z_score, 2),
                'points': height_recommendations[:3],
                'ai_generated': False
            },
            'weight_box': {
                'category': weight_category,
                'z_score': round(weight_z_score, 2),
                'points': weight_recommendations[:3],
                'ai_generated': False
            }
        }
    
    def _get_fallback_recommendations(self, recommendation_type: str, category: str) -> List[str]:
        """
        Get fallback recommendations when AI fails
        """
        if recommendation_type == 'height':
            fallback_height = {
                "NORMAL": [
                    "Ensure adequate protein intake for growth.",
                    "Maintain consistent sleep schedule (10-13 hours).",
                    "Monitor height growth every 3 months."
                ],
                "STUNTED": [
                    "Increase protein-rich foods in daily meals.",
                    "Ensure adequate vitamin D and calcium intake.",
                    "Consult pediatrician for growth evaluation."
                ],
                "TALL": [
                    "Maintain balanced diet for proportional growth.",
                    "Monitor for developmental milestones.",
                    "Ensure appropriate physical activities."
                ]
            }
            return fallback_height.get(category, fallback_height["NORMAL"])
        
        else:  # weight
            fallback_weight = {
                "NORMAL": [
                    "Maintain balanced and nutritious meals.",
                    "Encourage 60 minutes of daily activity.",
                    "Monitor weight trends monthly."
                ],
                "UNDERWEIGHT": [
                    "Provide energy-dense nutritious foods.",
                    "Offer 5-6 small meals throughout day.",
                    "Include healthy fats in diet."
                ],
                "OVERWEIGHT": [
                    "Limit sugary drinks and processed snacks.",
                    "Increase vegetable and fruit intake.",
                    "Ensure daily physical activity."
                ]
            }
            return fallback_weight.get(category, fallback_weight["NORMAL"])

# Global instance
ai_recommendation_engine = AIHealthRecommendationEngine()

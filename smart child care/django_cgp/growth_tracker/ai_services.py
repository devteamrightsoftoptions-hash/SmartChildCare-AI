import numpy as np
import pandas as pd
from datetime import datetime, date, timedelta
from django.utils import timezone
import json
import random
import requests
from decouple import config
from .models import (
    Child, GrowthRecord, MilestoneQuestion, MilestoneRecord, ParentNote, 
    AgeBasedVaccineSchedule, ChildVaccinationRecord, VaccinationAlert, 
    DoctorVisit, MedicalReport, NutritionPlan, DailyNutritionIntake, 
    AllergyProfile, NutritionGoal, DigitalPrescription, MedicationAdherence, 
    LabResult, EmergencyContact, HealthAlert
)

class SmartReminderAI:
    """Advanced AI-powered smart reminder system"""
    
    def __init__(self):
        self.vaccine_priority_weights = {
            'critical': 1.0,  # BCG, Hepatitis B at birth
            'high': 0.8,      # DTP, Polio, Hib
            'medium': 0.6,    # MMR, Varicella
            'low': 0.4        # Flu, Typhoid
        }
    
    def generate_smart_vaccination_reminders(self, child):
        today = timezone.now().date()
        reminders = []
        vaccine_records = ChildVaccinationRecord.objects.filter(child=child, status__in=['due', 'overdue'])
        
        for record in vaccine_records:
            days_until = (record.scheduled_date - today).days
            urgency = 1.0 if days_until < 0 else (1.0 - min(days_until, 30)/30)
            
            reminders.append({
                'id': record.id,
                'message': f"{record.vaccine_schedule.vaccine_name} is {'OVERDUE' if days_until < 0 else 'due soon'}.",
                'urgency_score': urgency,
                'scheduled_date': record.scheduled_date,
                'type': 'vaccination'
            })
        return sorted(reminders, key=lambda x: x['urgency_score'], reverse=True)

class MilestoneAI:
    """Consolidated AI-powered milestone analysis and parent note generation"""
    
    def __init__(self):
        self.api_key = config('HUGGINGFACE_API_KEY')
        self.api_url = "https://router.huggingface.co/v1/chat/completions"

    def _get_age_group(self, age_months):
        if age_months <= 6: return '0-6_months'
        if age_months <= 12: return '6-12_months'
        if age_months <= 24: return '1-2_years'
        if age_months <= 36: return '2-3_years'
        return '3-5_years'

    def _call_ai_api(self, system_prompt, user_prompt, max_tokens=500):
        try:
            headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
            payload = {
                "model": "meta-llama/Llama-3.1-8B-Instruct",
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                "max_tokens": max_tokens,
                "temperature": 0.1
            }
            response = requests.post(self.api_url, headers=headers, json=payload, timeout=25)
            if response.status_code == 200:
                return response.json()['choices'][0]['message']['content']
            print(f"AI API Error {response.status_code}: {response.text}")
        except Exception as e:
            print(f"AI Connection Error: {e}")
        return None

    def generate_ai_structured_note(self, child, milestone_record):
        """Generate dynamic, personalized analysis in the style of the user's image content"""
        milestone_text = milestone_record.question.question
        age_months = child.get_age_in_months()
        
        system_prompt = "You are a pediatric clinical assistant. Write a warm, single-sentence clinical insight."
        user_prompt = f"""
        Child: {child.child_name} ({age_months} months)
        Milestone: {milestone_text}
        
        TASK: Complete this sentence in a personalized way:
        "Congratulations! {child.child_name} has achieved: {milestone_text}. [One warm, professional sentence about why this matters for their age]."
        
        STRICT RULE: Only return the final text. No extra words. Max 30 words total.
        """
        
        content = self._call_ai_api(system_prompt, user_prompt, max_tokens=100)
        
        if not content:
            content = f"Congratulations! {child.child_name} has achieved: {milestone_text}. This is wonderful progress in their development journey."
            
        return {
            'note_type': 'milestone_insight',
            'title': 'Milestone Achieved!',
            'content': content,
            'priority': 'medium'
        }

    def generate_encouragement_notes(self, child):
        """Restore the specific encouragement notes from the user's provided image"""
        return [
            {
                'note_type': 'milestone_insight',
                'title': 'Celebrate Small Wins',
                'content': f"Take time to celebrate {child.child_name}'s progress, no matter how small. Each achievement is a step in their unique developmental journey.",
                'priority': 'low'
            },
            {
                'note_type': 'milestone_insight',
                'title': "You're Doing Great!",
                'content': f"Parenting is a journey, and you're doing a wonderful job supporting {child.child_name}'s development. Remember that every child develops at their own unique pace.",
                'priority': 'low'
            }
        ]

    def generate_parent_note_from_quiz(self, child_name, age_months, quiz_results, achieved_milestones=None):
        """Generate exactly 3 AI analysis notes using Hugging Face API"""
        if not achieved_milestones:
            return []
            
        milestones_text = ", ".join(achieved_milestones)
        total_achieved = len(achieved_milestones)
        
        system_prompt = "You are a pediatric developmental specialist. Provide text-based analysis."
        user_prompt = f"""
        Child: {child_name} ({age_months} months)
        Recent Achievements: {milestones_text}
        
        TASK: Generate exactly 3 personalized notes in the following format:
        [TITLE]: [CONTENT]
        
        REQUIRED TITLES:
        1. Milestone Achieved!
        2. DEVELOPMENTAL TIP
        3. Parenting is a journey
        
        Rules:
        - Max 25 words per content.
        - Use ONLY plain text. No JSON, no quotes around the whole thing, no braces.
        - For "Milestone Achieved!", mention: {milestones_text}
        - For "Parenting is a journey", mention that {total_achieved} milestones were achieved.
        """
        
        content = self._call_ai_api(system_prompt, user_prompt, max_tokens=400)
        
        import re
        notes = []
        
        if content:
            # Look for patterns like "Title: Content" or "1. Title: Content"
            # Using regex to find the specific required titles
            target_titles = ["Milestone Achieved!", "DEVELOPMENTAL TIP", "Parenting is a journey"]
            
            for title in target_titles:
                # Search for the title and the content following it until the next newline or title
                pattern = f"{re.escape(title)}[:\-]*\s*(.*?)(?=\\n(?:\\d\\.|{re.escape('|'.join(target_titles))})|$)"
                match = re.search(pattern, content, re.IGNORECASE | re.DOTALL)
                
                if match:
                    note_content = match.group(1).strip()
                    # Clean up any leftover artifacts
                    note_content = note_content.strip('"').strip('}').strip('{').strip(']').strip('[').strip('*').strip(':').strip()
                    notes.append({'title': title.upper(), 'content': note_content})

        fallback_notes = [
            {'title': 'MILESTONE ACHIEVED!', 'content': f"Congratulations! {child_name} has achieved: {milestones_text}. This is wonderful progress!"},
            {'title': 'DEVELOPMENTAL TIP', 'content': f"Focus on simple daily play that helps {child_name} practice these new skills with confidence."},
            {'title': 'PARENTING IS A JOURNEY', 'content': f"You're doing a wonderful job. Seeing {total_achieved} milestones achieved shows your consistent support."}
        ]

        # Fallback if AI fails or parsing is messy
        if len(notes) < 3:
            notes = fallback_notes

        # Normalize: required titles, no duplicates, and milestone-specific content
        required = ['MILESTONE ACHIEVED!', 'DEVELOPMENTAL TIP', 'PARENTING IS A JOURNEY']
        by_title = {}
        for n in notes:
            title_key = (n.get('title') or '').strip().upper()
            content_val = (n.get('content') or '').strip()
            if not title_key:
                continue
            by_title[title_key] = content_val

        normalized_notes = []
        used = set()
        for i, title in enumerate(required):
            content_val = by_title.get(title) or by_title.get(title.replace('!', '')) or fallback_notes[i]['content']
            if not content_val:
                content_val = fallback_notes[i]['content']

            if title == 'MILESTONE ACHIEVED!':
                if milestones_text and milestones_text.lower() not in content_val.lower():
                    content_val = f"Congratulations! {child_name} has achieved: {milestones_text}. Great progress for their age."

            norm_key = " ".join(content_val.lower().split())
            if norm_key in used:
                content_val = fallback_notes[i]['content']
                norm_key = " ".join(content_val.lower().split())
            used.add(norm_key)

            normalized_notes.append({'title': title, 'content': content_val})

        return normalized_notes

    def _interpret_quiz(self, results):
        def score(val):
            return "excellent" if val >= 80 else "good" if val >= 60 else "monitor"
        total = results.get('total_questions', 1)
        return {
            "gross_motor": score((results.get('gross_motor_score',0)/total)*100),
            "fine_motor": score((results.get('fine_motor_score',0)/total)*100),
            "language": score((results.get('language_score',0)/total)*100),
            "social": score((results.get('social_score',0)/total)*100)
        }

    def _fallback_quiz_note(self, name, achieved_milestones):
        milestones = ", ".join(achieved_milestones) if achieved_milestones else "key developmental steps"
        return f"Congratulations! {name} has successfully achieved: {milestones}. This demonstrates wonderful progress in their unique developmental journey."

    def generate_personalized_milestones(self, child, num_questions=15):
        age_months = child.get_age_in_months()
        mapped_group = self._get_age_group(age_months)
        
        from .utils import DEFAULT_QUESTIONS
        questions = []
        if mapped_group in DEFAULT_QUESTIONS:
            base_questions = DEFAULT_QUESTIONS[mapped_group][:num_questions]
            for text in base_questions:
                db_q, _ = MilestoneQuestion.objects.get_or_create(
                    question=text, age_group=mapped_group,
                    defaults={'category': 'Behavioral'}
                )
                record = MilestoneRecord.objects.filter(child=child, question=db_q).first()
                questions.append({
                    'question_id': db_q.id,
                    'question': db_q.question,
                    'status': record.status if record else 'pending',
                    'category': db_q.category
                })
        return questions

    def analyze_milestone_progress(self, child):
        records = MilestoneRecord.objects.filter(child=child, status__in=['achieved', 'yes', 'observed'])
        achieved = records.count()
        total = 15
        percent = int((achieved/total)*100) if total > 0 else 0
        
        return {
            'overall_progress': {
                'achieved': achieved,
                'total_questions': total,
                'percent': percent,
                'percentage': percent
            },
            'group_label': self._get_age_group(child.get_age_in_months())
        }

    def get_developmental_insights(self, child):
        """Get developmental insights for a child"""
        age_months = child.get_age_in_months()
        records = MilestoneRecord.objects.filter(child=child, status__in=['achieved', 'yes', 'observed'])
        achieved_count = records.count()
        
        insights = []
        
        if achieved_count > 0:
            insights.append({
                'type': 'positive',
                'message': f'Great progress! {child.child_name} has achieved {achieved_count} milestone(s).'
            })
        
        if age_months < 6:
            insights.append({
                'type': 'area_for_focus',
                'message': 'Focus on tummy time and sensory activities for healthy development.'
            })
        elif age_months < 12:
            insights.append({
                'type': 'strength', 
                'message': 'Continue encouraging exploration and safe mobility practices.'
            })
        
        return {'insights': insights}
    
    def suggest_activities(self, child, focus_category=None):
        """Suggest activities for child development"""
        age_months = child.get_age_in_months()
        age_group = self._get_age_group(age_months)
        
        activities = {
            '0-6_months': [
                'Tummy time while supervised',
                'Reading colorful books together',
                'Gentle baby massage',
                'Playing with soft toys',
                'Making eye contact and smiling'
            ],
            '6-12_months': [
                'Peek-a-boo games',
                'Stacking blocks',
                'Exploring safe household items',
                'Crawling obstacle courses',
                'Simple finger foods practice'
            ],
            '1-2_years': [
                'Shape sorting toys',
                'Simple puzzles',
                'Drawing with crayons',
                'Dancing to music',
                'Naming objects around the house'
            ],
            '2-3_years': [
                'Role-playing games',
                'Building with blocks',
                'Story time with questions',
                'Counting games',
                'Simple science experiments'
            ],
            '3-5_years': [
                'Board games',
                'Arts and crafts',
                'Sports basics',
                'Reading comprehension',
                'Social play with peers'
            ]
        }
        
        return {
            'activities': {
                'Developmental Activities': activities.get(age_group, activities['0-6_months'])[:5]
            },
            'age_group': age_group.replace('_', ' '),
            'focus_category': focus_category
        }
    
    def get_question_variations(self):
        """Get question variations (for caching purposes)"""
        return {}  # Simple cache implementation
    
    def set_question_variations(self, variations):
        """Set question variations (for caching purposes)"""
        pass  # Simple cache implementation

def generate_ai_insights(child):
    # Backward compatibility
    return {"status": "Analysis in progress"}

def create_parent_notes(child, milestone_record=None, milestone_titles=None):
    ai = MilestoneAI()
    notes = []
    
    if milestone_titles:
        milestone_titles = milestone_titles[:5]
        quiz_results = {
            'gross_motor_score': 0,
            'fine_motor_score': 0,
            'language_score': 0,
            'social_score': 0,
            'cognitive_score': 0,
            'total_questions': len(milestone_titles)
        }
        ai_notes = ai.generate_parent_note_from_quiz(child.child_name, child.get_age_in_months(), quiz_results, achieved_milestones=milestone_titles)
        if isinstance(ai_notes, list):
            for note in ai_notes:
                notes.append({
                    'note_type': 'developmental_tracking',
                    'title': note.get('title', 'Milestone Update'),
                    'content': note.get('content', ''),
                    'priority': 'medium'
                })
        else:
            title = 'Milestone Achieved!'
            completion_text = ai_notes or ", ".join(milestone_titles[:3])
            notes.append({
                'note_type': 'developmental_tracking',
                'title': title,
                'content': completion_text,
                'priority': 'medium'
            })
            note_tip = f"Focus on activities that reinforce {milestone_titles[0]} and related skills."
            notes.append({
                'note_type': 'developmental_tracking',
                'title': 'DEVELOPMENTAL TIP',
                'content': note_tip,
                'priority': 'medium'
            })
            journey_note = f"You're doing a wonderful job. Seeing {len(milestone_titles)} new milestones shows consistent support."
            notes.append({
                'note_type': 'developmental_tracking',
                'title': 'PARENTING IS A JOURNEY',
                'content': journey_note,
                'priority': 'medium'
            })
    elif milestone_record:
        # Standard achievement note
        main_note = ai.generate_ai_structured_note(child, milestone_record)
        if main_note:
            notes.append(main_note)
    
    # Occasionally add encouragement notes if they don't exist
    # if random.random() > 0.5 or not milestone_record:
    #     encouragements = ai.generate_encouragement_notes(child)
    #     for enc in encouragements:
    #         # Check for title existence to prevent spam
    #         if not ParentNote.objects.filter(child=child, title=enc['title']).exists():
    #             notes.append(enc)
    
    created_notes = []
    note_types_to_reset = set(
        note_data.get('note_type') for note_data in notes if note_data.get('note_type')
    )
    if note_types_to_reset:
        ParentNote.objects.filter(child=child, note_type__in=note_types_to_reset).delete()
    for note_data in notes:
        n = ParentNote.objects.create(
            child=child, 
            milestone_record=milestone_record, 
            **note_data
        )
        created_notes.append(n)
        
    return created_notes

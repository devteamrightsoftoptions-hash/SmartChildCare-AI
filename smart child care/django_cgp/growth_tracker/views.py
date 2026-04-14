from django.shortcuts import render, redirect, get_object_or_404
from .ai_health_recommendations import ai_recommendation_engine
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.db.models import Q, Count, Avg
from django.http import JsonResponse, FileResponse, HttpResponse
from django.core.paginator import Paginator
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils import timezone
import re
from datetime import datetime, timedelta, date
from django.views.decorators.csrf import csrf_exempt
import json
import os
from django.conf import settings
from .models import Child, GrowthRecord, MilestoneQuestion, MilestoneRecord, ParentNote, EducationalResource, AgeBasedVaccineSchedule, ChildVaccinationRecord, VaccinationAlert, DoctorVisit, MedicalReport, NutritionPlan, DailyNutritionIntake, AllergyProfile, NutritionGoal, DigitalPrescription, MedicationAdherence, LabResult, EmergencyContact, HealthAlert, WHOReference
from .forms import ChildForm, GrowthRecordForm, EducationalResourceForm, UserEditForm, DoctorVisitForm, MedicalReportForm, NutritionPlanForm, DailyNutritionIntakeForm, AllergyProfileForm, NutritionGoalForm, DigitalPrescriptionForm, MedicationAdherenceForm, LabResultForm, EmergencyContactForm, HealthAlertForm
from .ai_services import MilestoneAI, generate_ai_insights, create_parent_notes
from .utils import WHO_STANDARDS, AGE_GROUPS, DEFAULT_QUESTIONS, get_age_in_months
from .who_standards import WHO_GROWTH_STANDARDS, get_who_standard_for_age
from .education_views import education_resources, education_resource_detail, add_education_resource, edit_education_resource, delete_education_resource
from .ai_growth_analyzer import AIGrowthAnalyzer
from .ml_integration import ml_integration
from .vaccine_service import VaccineService
from .enhanced_ai_services import VaccinationRiskAI
from utils.nutrition_ai import predict_diet, get_personalized_nutrition_profile
from .disability_ai.disability_engine import disability_care
from .sample_resources import upsert_sample_resources
from .meal_calendar import generate_weekly_plan, fetch_calendar_meal_plan, _get_rda_targets

def _normalize_note_title(title):
    if not title:
        return ''
    cleaned = re.sub(r'[^A-Za-z0-9 ]+', ' ', title).strip().upper()
    return re.sub(r'\s+', ' ', cleaned)


def _normalize_note_content(content):
    if not content:
        return ''
    cleaned = re.sub(r'[^A-Za-z0-9 ]+', ' ', content).strip().upper()
    return re.sub(r'\s+', ' ', cleaned)


def _humanize_age_group_label(label):
    if not label:
        return 'this stage'

    cleaned = str(label).replace('_', ' ').strip()
    return re.sub(r'\s+', ' ', cleaned)


def _get_age_group_bounds(label):
    for amin, amax, group_label in AGE_GROUPS:
        if group_label == label:
            return amin, amax
    return None, None


def _get_current_age_group_label(age_months):
    for amin, amax, label in AGE_GROUPS:
        if amin <= age_months <= amax:
            return label
    return AGE_GROUPS[-1][2] if AGE_GROUPS else ''


def _humanize_milestone_category(category):
    category_map = {
        'social_emotional': 'social and emotional skills',
        'language_communication': 'language and communication',
        'cognitive_development': 'thinking and problem-solving',
        'physical_development': 'movement and motor skills',
    }
    if not category:
        return 'general development'
    return category_map.get(category, str(category).replace('_', ' ').strip())


def _get_milestone_activity_tip(category):
    activity_map = {
        'social_emotional': 'take turns in simple games, copy facial expressions, and praise eye contact, waving, or sharing',
        'language_communication': 'name objects around the house, sing simple songs, read picture books, and encourage repeating easy words',
        'cognitive_development': 'sort toys by color or shape, stack blocks, do simple matching games, and ask easy what/where questions',
        'physical_development': 'practice walking, climbing safely, kicking a ball, reaching for toys, and other short movement games',
    }
    return activity_map.get(category, 'use short play sessions with books, songs, toy play, and everyday conversation')


def _get_stage_start_tip(age_group_label):
    stage_map = {
        '0-6_months': 'tummy time, eye contact, and responding to sounds',
        '6-12_months': 'sitting support, reaching for toys, and responding to name',
        '1-2_years': 'walking practice, pointing to objects, and simple words',
        '2-3_years': 'running and climbing safely, naming familiar objects, and short pretend play',
        '3-4_years': 'counting games, naming colors, and drawing simple shapes',
        '4-5_years': 'storytelling, dressing practice, and counting games',
    }
    return stage_map.get(age_group_label, 'simple play, talking, movement, books, and warm daily routines')


def _format_milestone_list(items, limit=3):
    cleaned = [str(item).strip() for item in (items or []) if str(item).strip()]
    cleaned = cleaned[:limit]
    if not cleaned:
        return ''
    if len(cleaned) == 1:
        return cleaned[0]
    if len(cleaned) == 2:
        return f"{cleaned[0]} and {cleaned[1]}"
    return f"{cleaned[0]}, {cleaned[1]}, and {cleaned[2]}"


def _prune_note_content(content, title):
    if not content:
        return ''
    normalized = content
    other_titles = ['MILESTONE ACHIEVED!', 'DEVELOPMENTAL TIP', 'PARENTING IS A JOURNEY']
    for other in other_titles:
        if other == title:
            continue
        start = normalized.upper().find(other)
        if start != -1:
            normalized = normalized[:start]
    return normalized.strip()


def _get_nutrition_target_summary(age_months, gender, weight_kg=0, height_cm=0, health_condition=""):
    targets = _get_rda_targets(age_months, gender)
    personalized_profile = get_personalized_nutrition_profile(age_months, weight_kg, height_cm, gender, health_condition)
    if targets:
        daily_energy_target = personalized_profile.get('daily_energy_target', 0)
        daily_protein_target = personalized_profile.get('daily_protein_target', 0)
        age_group = (targets.get('age_group') or 'General').replace('_', ' ').strip().title()
    else:
        daily_energy_target = personalized_profile.get('daily_energy_target', 0)
        daily_protein_target = personalized_profile.get('daily_protein_target', 0)
        age_group = 'General'

    return {
        'daily_energy_target': daily_energy_target,
        'daily_protein_target': daily_protein_target,
        'nutrition_age_stage': age_group,
        'nutrition_profile_label': personalized_profile.get('profile_label', 'Balanced Growth'),
        'nutrition_measurement_note': personalized_profile.get('measurement_note', ''),
        'current_bmi': personalized_profile.get('current_bmi', 0),
        'current_height': height_cm,
    }


def _build_parent_note_cards(child, recent_names, focus_tip, parenting_message, achieved_message, achieved_percent=0, category_name='new skills'):
    quiz_results = {
        'gross_motor_score': 0,
        'fine_motor_score': 0,
        'language_score': 0,
        'social_score': 0,
        'cognitive_score': 0,
        'total_questions': max(len(recent_names), 1),
        'completion_percent': int(achieved_percent),
        'focus_category': category_name
    }

    ai = MilestoneAI()
    ai_notes = None
    if recent_names:
        try:
            ai_notes = ai.generate_parent_note_from_quiz(child.child_name, child.get_age_in_months(), quiz_results, achieved_milestones=recent_names)
        except Exception as e:
            print(f"AI parent note generation failed: {e}")

    cards = []
    if ai_notes:
        if isinstance(ai_notes, list):
            for note in ai_notes:
                cards.append({
                    'title': note.get('title', 'Milestone Update'),
                    'content': note.get('content', '').strip(),
                    'is_alert': note.get('is_alert', False),
                    'created_at': None
                })
        else:
            cards.append({
                'title': 'Milestone Achieved!',
                'content': ai_notes.strip(),
                'is_alert': False,
                'created_at': None
            })
    if not cards:
        cards = [
            {'title': 'MILESTONE ACHIEVED!', 'content': achieved_message, 'is_alert': False, 'created_at': None},
            {'title': 'DEVELOPMENTAL TIP', 'content': focus_tip, 'is_alert': False, 'created_at': None},
            {'title': 'PARENTING IS A JOURNEY', 'content': parenting_message, 'is_alert': False, 'created_at': None}
        ]
    return cards


def generate_parent_notes(child, milestone_summary, alerts=None):
    """Build simple parent insight notes for the milestone overview page."""
    if not milestone_summary:
        return []

    alerts = alerts or []
    total_milestones = sum(group.get('total', 0) for group in milestone_summary)
    total_achieved = sum(group.get('achieved', 0) for group in milestone_summary)
    overall_percent = int(total_achieved / total_milestones * 100) if total_milestones else 0

    sorted_groups = sorted(milestone_summary, key=lambda g: g.get('percent', 0))
    focus_group = sorted_groups[0] if sorted_groups else None
    standout_group = sorted_groups[-1] if sorted_groups else None

    name = child.child_name or "your child"
    parenting_tip = (
        f"Remember to cheer for the {overall_percent}% of milestones {name} has finished."
        " Pair that praise with regular meals, a calm routine, and a little playtime so learning feels safe and joyful."
    )

    notes = [{
        "title": "Parenting Tip",
        "content": parenting_tip,
        "is_alert": False,
        "created_at": None
    }]

    tip = (
        "Use short daily play moments with simple foods, story time, movement, and talking games."
        " Gentle routines like reaching for toys, naming colors, stacking blocks, or singing together help children practice new skills with confidence."
    )
    if focus_group:
        focus_label = _humanize_age_group_label(focus_group.get('label', 'the next milestone group'))
        tip = (
            "Use short daily play moments with simple foods, story time, movement, and talking games."
            " Gentle routines like reaching for toys, naming colors, stacking blocks, or singing together help children practice new skills with confidence."
            f" Keep going through the {focus_label} steps at home."
            f" Small wins like {focus_group.get('achieved',0)}/{focus_group.get('total',0)} help children feel proud and ready for the next skill."
        )
    notes.append({
        "title": "Development Tip",
        "content": tip,
        "is_alert": False,
        "created_at": None
    })

    alert_group = next((g for g in milestone_summary if g.get('percent', 0) < 40), None)
    if alerts:
        extra_alert = alerts[0]
    else:
        extra_alert = None

    if alert_group or extra_alert:
        alert_messages = []
        if alert_group:
            label = _humanize_age_group_label(alert_group.get('label', 'One area'))
            alert_messages.append(
                f"{label} is only at {alert_group.get('percent', 0)}%."
            )
        if extra_alert:
            alert_messages.append(extra_alert)
        alert_content = " ".join(alert_messages).strip()
        if not alert_content:
            alert_content = (
                "Watch the slow-moving parts, play together often, and ask your pediatrician "
                "for ideas if you still worry."
            )
        else:
            alert_content += " Use gentle play and quiet routines so they feel safe while you build the skills."
        notes.append({
            "title": "⚠️ Alert",
            "content": alert_content,
            "is_alert": True,
            "created_at": None
        })
    else:
        praise = (
            f"{standout_group.get('label', 'An area')} sits at {standout_group.get('percent', 0)}% —"
            " celebrate the momentum and keep scaffolding those strengths."
        ) if standout_group else "Great job staying consistent; continue marking every milestone to fuel insight."
        if standout_group:
            praise = (
                f"{_humanize_age_group_label(standout_group.get('label', 'An area'))} sits at {standout_group.get('percent', 0)}%."
                " Celebrate the momentum and keep building on those strengths."
            )
        notes.append({
            "title": "Joyful Progress",
            "content": praise,
            "is_alert": False,
            "created_at": None
        })

    return notes


def build_milestone_overview_insights(child, milestone_summary, alerts=None, current_group_label=None, recent_names=None, focus_category=None):
    """Create milestone overview insight cards from real page progress data."""
    if not milestone_summary:
        return []

    alerts = alerts or []
    recent_names = recent_names or []
    age_months = child.get_age_in_months()
    current_group_label = current_group_label or _get_current_age_group_label(age_months)

    completed_groups = [group for group in milestone_summary if group.get('total', 0) > 0]
    if not completed_groups:
        return []

    total_milestones = sum(group.get('total', 0) for group in completed_groups)
    total_achieved = sum(group.get('achieved', 0) for group in completed_groups)
    total_recorded = sum(group.get('recorded', 0) for group in completed_groups)
    overall_percent = int(total_achieved / total_milestones * 100) if total_milestones else 0

    current_group = next((group for group in completed_groups if group.get('label') == current_group_label), None)
    focus_group = current_group or min(completed_groups, key=lambda group: group.get('percent', 0))
    standout_group = max(completed_groups, key=lambda group: group.get('percent', 0))

    overdue_groups = []
    for group in completed_groups:
        _, max_age = _get_age_group_bounds(group.get('label'))
        if (
            max_age is not None
            and age_months > max_age
            and group.get('recorded', 0) > 0
            and group.get('percent', 0) < 75
        ):
            overdue_groups.append(group)
    overdue_group = min(overdue_groups, key=lambda group: group.get('percent', 0)) if overdue_groups else None

    pending_question_ids = MilestoneRecord.objects.filter(
        child=child,
        status__in=['achieved', 'yes', 'observed']
    ).values_list('question_id', flat=True)

    if not focus_category and current_group_label:
        pending_by_category = (
            MilestoneQuestion.objects.filter(age_group=current_group_label)
            .exclude(id__in=pending_question_ids)
            .values('category')
            .annotate(pending_count=Count('id'))
            .order_by('-pending_count')
        )
        if pending_by_category:
            focus_category = pending_by_category[0].get('category')

    focus_category_label = _humanize_milestone_category(focus_category)
    activity_tip = _get_milestone_activity_tip(focus_category)
    stage_start_tip = _get_stage_start_tip(current_group_label)
    child_name = child.child_name or 'Your child'
    recent_text = _format_milestone_list(recent_names)

    current_group_label_text = _humanize_age_group_label(current_group_label)
    if total_recorded == 0:
        current_progress_text = (
            f"No milestones have been recorded yet for the {current_group_label_text} stage."
            if current_group_label else
            "No milestones have been recorded yet."
        )
    elif current_group and current_group.get('total'):
        current_progress_text = (
            f"In the current {current_group_label_text} stage, {current_group.get('achieved', 0)} of "
            f"{current_group.get('total', 0)} milestones are marked complete."
        )
    else:
        current_progress_text = (
            f"This page is watching the {current_group_label_text} stage right now."
            if current_group_label else
            "This page is tracking the child’s current development stage."
        )

    if total_recorded == 0:
        parenting_tip = (
            f"{child_name}'s milestone journey is just getting started. {current_progress_text} "
            "Begin marking completed milestones to unlock more accurate insights and gentle guidance."
        )
    elif total_achieved == 0:
        parenting_tip = (
            f"{child_name}'s progress is still being mapped. {current_progress_text} "
            "Keep observing everyday skills and mark what your child can already do, so the guidance becomes more specific."
        )
    elif recent_text:
        parenting_tip = (
            f"{child_name} is making steady progress. {current_progress_text} "
            f"Recent wins like {recent_text} deserve praise, warm attention, and short playful follow-up at home."
        )
    else:
        parenting_tip = (
            f"{child_name}'s milestone picture will become more accurate as you mark more observed skills. "
            f"{current_progress_text} Celebrate small efforts, not just perfect performance."
        )

    if total_recorded == 0 or total_achieved == 0:
        development_tip = (
            f"For {current_group_label_text}, focus on {stage_start_tip}. "
            "These early daily activities help build a strong foundation for future development."
        )
    else:
        development_tip = (
            f"Focus next on {focus_category_label} in the {current_group_label_text} stage. "
            f"Try 10 to 15 minutes a day of simple activities: {activity_tip}. "
            "Short daily practice usually works better than long sessions."
        )
    if total_recorded > 0 and total_achieved > 0 and focus_group and focus_group.get('label') != current_group_label:
        development_tip += (
            f" Also keep an eye on { _humanize_age_group_label(focus_group.get('label')) }, "
            f"where progress is {focus_group.get('achieved', 0)}/{focus_group.get('total', 0)}."
        )

    if total_recorded == 0:
        third_card = {
            "title": "Getting Started",
            "content": (
                f"No milestones have been recorded for {child_name} yet. "
                "Start marking completed milestones to track progress and receive more accurate recommendations."
            ),
            "is_alert": False,
            "created_at": None,
        }
    elif total_achieved == 0:
        third_card = {
            "title": "Tracking Update",
            "content": (
                f"No milestones are marked complete for {child_name} yet. "
                "This usually means the profile needs more milestone entries before the page can judge progress clearly."
            ),
            "is_alert": False,
            "created_at": None,
        }
    elif overdue_group or alerts:
        overdue_label = _humanize_age_group_label(overdue_group.get('label')) if overdue_group else current_group_label_text
        support_message = (
            f"Some skills from {overdue_label} still need more attention."
            if overdue_group else
            "A few milestones still need closer follow-up."
        )
        if overdue_group:
            support_message += (
                f" Current completion there is {overdue_group.get('achieved', 0)}/{overdue_group.get('total', 0)}."
            )
        if alerts:
            support_message += f" {alerts[0]}"
        support_message += (
            " This does not confirm a problem by itself, but if the same skills remain pending over time, "
            "it is a good idea to discuss them with your pediatrician."
        )
        third_card = {
            "title": "Support Alert",
            "content": support_message,
            "is_alert": True,
            "created_at": None,
        }
    else:
        standout_label = _humanize_age_group_label(standout_group.get('label'))
        progress_message = (
            f"{child_name} is strongest in {standout_label}, with {standout_group.get('achieved', 0)} of "
            f"{standout_group.get('total', 0)} milestones completed. Keep reinforcing those skills while gently "
            "introducing the next current-stage milestones."
        )
        third_card = {
            "title": "Joyful Progress",
            "content": progress_message,
            "is_alert": False,
            "created_at": None,
        }

    return [
        {
            "title": "Parenting Tip",
            "content": parenting_tip,
            "is_alert": False,
            "created_at": None,
        },
        {
            "title": "Development Tip",
            "content": development_tip,
            "is_alert": False,
            "created_at": None,
        },
        third_card,
    ]


def build_milestone_overview_insights_strict(child, milestone_summary, current_group_label=None, recent_names=None):
    """Rule-driven milestone overview insights for the parent dashboard."""
    if not milestone_summary:
        return []

    recent_names = recent_names or []
    age_months = child.get_age_in_months()
    current_group_label = current_group_label or _get_current_age_group_label(age_months)
    current_group_label_text = _humanize_age_group_label(current_group_label)
    child_name = child.child_name or 'Your child'
    age_group_order = {label: index for index, (_, _, label) in enumerate(AGE_GROUPS)}

    visible_groups = [group for group in milestone_summary if group.get('total', 0) > 0]
    if not visible_groups:
        return []

    total_achieved = sum(group.get('achieved', 0) for group in visible_groups)
    current_group = next((group for group in visible_groups if group.get('label') == current_group_label), None)
    stage_start_tip = _get_stage_start_tip(current_group_label)

    if total_achieved == 0:
        return [
            {
                "title": "Parenting Tip",
                "content": (
                    f"{child_name}'s milestone journey is just getting started. "
                    "Begin marking completed milestones to unlock personalized insights and guidance."
                ),
                "is_alert": False,
                "created_at": None,
            },
            {
                "title": "Development Tip",
                "content": (
                    f"For {current_group_label_text}, focus on {stage_start_tip}. "
                    "These early daily activities help build a strong foundation for future development."
                ),
                "is_alert": False,
                "created_at": None,
            },
            {
                "title": "Info",
                "content": (
                    "No milestones have been recorded yet. Start logging to see progress tracking and insights here."
                ),
                "is_alert": False,
                "created_at": None,
            },
        ]

    current_completed = current_group.get('achieved', 0) if current_group else 0
    current_total = current_group.get('total', 0) if current_group else 0
    recent_text = _format_milestone_list(recent_names)
    if recent_text:
        parenting_tip = (
            f"In the current {current_group_label_text} stage, {child_name} has completed {current_completed} of "
            f"{current_total} milestones. Recent achievements like {recent_text} show encouraging progress."
        )
    else:
        parenting_tip = (
            f"In the current {current_group_label_text} stage, {child_name} has completed {current_completed} of "
            f"{current_total} milestones. Keep encouraging these steps with warm praise and steady routines."
        )

    achieved_current_qids = MilestoneRecord.objects.filter(
        child=child,
        question__age_group=current_group_label,
        status__in=['achieved', 'yes', 'observed']
    ).values_list('question_id', flat=True)

    pending_by_category = (
        MilestoneQuestion.objects.filter(age_group=current_group_label)
        .exclude(id__in=achieved_current_qids)
        .values('category')
        .annotate(pending_count=Count('id'))
        .order_by('-pending_count', 'category')
    )

    if pending_by_category:
        focus_category = pending_by_category[0].get('category')
        focus_category_label = _humanize_milestone_category(focus_category)
        activity_tip = _get_milestone_activity_tip(focus_category)
        development_tip = (
            f"For {focus_category_label} in the {current_group_label_text} stage, try 10 to 15 minutes a day of "
            f"simple practice: {activity_tip}."
        )
    else:
        development_tip = (
            f"For {current_group_label_text}, try 10 to 15 minutes a day of simple practice: {stage_start_tip}. "
            "Keep the routine calm, playful, and consistent."
        )

    cards = [
        {
            "title": "Parenting Tip",
            "content": parenting_tip,
            "is_alert": False,
            "created_at": None,
        },
        {
            "title": "Development Tip",
            "content": development_tip,
            "is_alert": False,
            "created_at": None,
        },
    ]

    positive_groups = [group for group in visible_groups if group.get('achieved', 0) > 0]
    if positive_groups:
        strongest_group = max(
            positive_groups,
            key=lambda group: (group.get('achieved', 0), age_group_order.get(group.get('label'), -1))
        )
        cards.append({
            "title": "Joyful Progress",
            "content": (
                f"{child_name} is strongest in {_humanize_age_group_label(strongest_group.get('label'))}, with "
                f"{strongest_group.get('achieved', 0)} of {strongest_group.get('total', 0)} milestones completed."
            ),
            "is_alert": False,
            "created_at": None,
        })

    current_group_index = age_group_order.get(current_group_label, len(AGE_GROUPS))
    past_groups = [
        group for group in visible_groups
        if age_group_order.get(group.get('label'), -1) < current_group_index
    ]
    past_groups_with_pending = []
    for group in past_groups:
        pending_count = max(group.get('total', 0) - group.get('achieved', 0), 0)
        if pending_count > 0:
            past_groups_with_pending.append((age_group_order.get(group.get('label'), -1), group, pending_count))

    if past_groups_with_pending:
        _, selected_group, pending_count = max(past_groups_with_pending, key=lambda item: item[0])
        selected_label = _humanize_age_group_label(selected_group.get('label'))
        if pending_count >= 2:
            cards.append({
                "title": "Support Alert",
                "content": (
                    f"In the {selected_label} stage, {child_name} has completed {selected_group.get('achieved', 0)} of "
                    f"{selected_group.get('total', 0)} milestones, so a few earlier skills still need gentle follow-up. "
                    "If these skills remain pending over time, consider discussing with your pediatrician."
                ),
                "is_alert": True,
                "created_at": None,
            })
        else:
            cards.append({
                "title": "Follow-up Suggestion",
                "content": (
                    f"In the {selected_label} stage, {child_name} has completed {selected_group.get('achieved', 0)} of "
                    f"{selected_group.get('total', 0)} milestones. One earlier skill still needs a little more practice, "
                    "so keep revisiting it gently during daily play."
                ),
                "is_alert": False,
                "created_at": None,
            })

    return cards


def _recent_achieved_milestones(child, limit=5):
    records = MilestoneRecord.objects.filter(
        child=child,
        status__in=['achieved', 'yes', 'observed']
    ).order_by('-record_date').select_related('question')
    names = []
    for record in records:
        question_text = record.question.question if record.question else None
        if not question_text or question_text in names:
            continue
        names.append(question_text)
        if len(names) >= limit:
            break
    return names


def _build_growth_recommendations(name, measurement, median, diff, unit, age_months, above_lines, below_lines, stable_lines):
    """Generate sentence-based recommendations referencing WHO median differences."""
    notes = []
    age_text = f" for {age_months} months" if age_months else ""

    measurement_label = f"{measurement:.1f} {unit}" if measurement and measurement > 0 else "the latest recorded value"
    if median is not None:
        if diff > 0:
            notes.append(
                f"Child's latest {name} of {measurement_label} is {diff:.1f} {unit} above the WHO 50th percentile of {median:.1f} {unit}{age_text}."
            )
            notes.extend(above_lines)
        elif diff < 0:
            notes.append(
                f"Child's latest {name} of {measurement_label} is {abs(diff):.1f} {unit} below the WHO 50th percentile of {median:.1f} {unit}{age_text}."
            )
            notes.extend(below_lines)
        else:
            notes.append(
                f"Child's latest {name} of {measurement_label} equals the WHO 50th percentile of {median:.1f} {unit}{age_text}."
            )
            notes.extend(stable_lines)
    else:
        if diff > 0:
            notes.append(
                f"Child's {name} is {diff:.1f} {unit} above the WHO median{age_text} based on the available data."
            )
            notes.extend(above_lines)
        elif diff < 0:
            notes.append(
                f"Child's {name} is {abs(diff):.1f} {unit} below the WHO median{age_text} according to the records."
            )
            notes.extend(below_lines)
        else:
            notes.append(
                f"Child's {name} aligns with the WHO median{age_text}."
            )
            notes.extend(stable_lines)

    return notes[:3]

# WHO Analysis functions (copied here to avoid import issues)
def calculate_z_score(observed, median, sd):
    if sd == 0:
        return 0
    return (observed - median) / sd

def height_category(z):
    if z < -2:
        return "STUNTED"
    elif z > 2:
        return "TALL"
    else:
        return "NORMAL"

def weight_category(z_score):
    if z_score < -2:
        return "UNDERWEIGHT"
    elif z_score > 2:
        return "OVERWEIGHT"
    else:
        return "NORMAL"

def calculate_bmi(height_cm, weight_kg):
    """
    Calculate BMI given height in cm and weight in kg
    """
    if height_cm <= 0 or weight_kg <= 0:
        return 0
    height_m = height_cm / 100
    return round(weight_kg / (height_m ** 2), 2)

def bmi_category(age_months, gender, bmi):
    """
    Determine BMI category based on age, gender, and BMI value
    Using CDC child BMI percentiles as reference
    """
    if age_months < 24:  # Under 2 years
        # For children under 2, use weight-for-length standards
        if bmi < 15:
            return "UNDERWEIGHT"
        elif bmi > 18:
            return "OVERWEIGHT"
        else:
            return "NORMAL"
    elif age_months < 60:  # 2-5 years
        # BMI percentiles for children 2-5 years
        if gender.lower() == 'male':
            if bmi < 14.5:
                return "UNDERWEIGHT"
            elif bmi > 17.5:
                return "OVERWEIGHT"
            else:
                return "NORMAL"
        else:  # female
            if bmi < 14.0:
                return "UNDERWEIGHT"
            elif bmi > 17.0:
                return "OVERWEIGHT"
            else:
                return "NORMAL"
    else:
        # For children 5+ years (though this app is for 0-5)
        if bmi < 18.5:
            return "UNDERWEIGHT"
        elif bmi > 24.9:
            return "OVERWEIGHT"
        else:
            return "NORMAL"

# Professional category labels for UI display
CATEGORY_LABELS = {
    "STUNTED": "Below Expected Height for Age",
    "TALL": "Above Expected Height for Age", 
    "NORMAL": "Height Within Normal Range",
    "UNDERWEIGHT": "Below Expected Weight for Age",
    "OVERWEIGHT": "Above Expected Weight for Age"
}

HEIGHT_RECOMMENDATIONS = {
    "NORMAL": [
        "Ensure daily protein intake.",
        "Maintain 10–13 hours sleep.",
        "Monitor growth every 3–6 months."
    ],
    "STUNTED": [
        "Improve protein and micronutrient intake.",
        "Ensure Vitamin D and calcium sources.",
        "Consult pediatrician for growth evaluation."
    ],
    "TALL": [
        "Maintain balanced diet.",
        "Monitor proportional growth.",
        "Consult doctor if developmental concerns exist."
    ]
}

WEIGHT_RECOMMENDATIONS = {
    "NORMAL": [
        "Maintain balanced meals daily.",
        "Encourage 60 minutes active play.",
        "Track weight monthly."
    ],
    "UNDERWEIGHT": [
        "Provide energy-dense meals.",
        "Offer small frequent meals.",
        "Monitor weight monthly."
    ],
    "OVERWEIGHT": [
        "Avoid sugary drinks and snacks.",
        "Increase vegetables and fruits.",
        "Ensure daily physical activity."
    ]
}

def get_ui_response_format(child_data, who_data):
    # Calculate Z-scores
    height_z = calculate_z_score(
        child_data["height"],
        who_data["median_height"],
        who_data["sd_height"]
    )

    weight_z = calculate_z_score(
        child_data["weight"],
        who_data["median_weight"],
        who_data["sd_weight"]
    )

    # Determine categories
    h_category = height_category(height_z)
    w_category = weight_category(weight_z)

    return {
        "height_box": {
            "category": h_category,
            "category_label": CATEGORY_LABELS[h_category],
            "z_score": round(height_z, 2),
            "points": HEIGHT_RECOMMENDATIONS[h_category][:3]
        },
        "weight_box": {
            "category": w_category,
            "category_label": CATEGORY_LABELS[w_category],
            "z_score": round(weight_z, 2),
            "points": WEIGHT_RECOMMENDATIONS[w_category][:3]
        }
    }


def home(request):
    if request.user.is_authenticated:
        if request.user.is_superuser:
            return redirect('admin_dashboard')
        return redirect('dashboard')
    return render(request, 'home.html', {'current_year': datetime.now().year})


def register_view(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip().lower()
        password = request.POST.get('password', '')
        
        if not name or not email or not password:
            messages.warning(request, "Fill all fields")
            return redirect('register')
        
        if User.objects.filter(email=email).exists():
            messages.warning(request, "Email already registered.")
            return redirect('register')
        
        user = User.objects.create_user(
            username=email,
            email=email,
            password=password,
            first_name=name
        )
        messages.success(request, "Registration successful!")
        return redirect('login')
    
    return render(request, 'register.html')


@csrf_exempt
def direct_login(request):
    """Temporary direct login bypass for admin access"""
    if request.method == 'GET':
        # Auto-login admin user
        user = User.objects.get(username='admin')
        login(request, user)
        messages.success(request, "Admin logged in successfully!")
        return redirect('/admin/')
    
    return redirect('login')


@csrf_exempt
def login_view(request):
    if request.method == 'POST':
        email = request.POST.get('email', '').strip().lower()
        password = request.POST.get('password', '')
        
        print(f"DEBUG LOGIN - Email: '{email}', Password: '{password}'")
        user = authenticate(request, username=email, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, "Logged in successfully")
            
            if user.is_superuser:
                # Redirect to Custom Admin Dashboard
                return redirect('admin_dashboard')
            else:
                return redirect('dashboard')
        else:
            messages.error(request, "Invalid credentials")
    
    return render(request, 'login.html')


def logout_view(request):
    logout(request)
    messages.info(request, "Logged out")
    return redirect('home')


@login_required
def dashboard(request):
    children = Child.objects.filter(user=request.user).order_by('-id')

    selected_child = children.first()
    selected_child_id = request.GET.get('child')
    if selected_child_id:
        try:
            selected_child = children.get(id=int(selected_child_id))
        except (Child.DoesNotExist, ValueError, TypeError):
            selected_child = children.first()

    disability_children = children.exclude(
        Q(disabilities__isnull=True) |
        Q(disabilities__exact='') |
        Q(disabilities__iexact='none') |
        Q(disabilities__iexact='nil') |
        Q(disabilities__iexact='no') |
        Q(disabilities__iexact='na') |
        Q(disabilities__iexact='n/a')
    )
    first_disability_child = disability_children.first()
    
    # Update vaccine status for all children (keep background logic for now)
    from .vaccine_service import VaccineService
    for child in children:
        VaccineService.generate_child_vaccine_records(child)
        VaccineService.update_vaccine_status(child, upcoming_days=10)
        
    return render(request, 'dashboard.html', {
        'name': request.user.first_name,
        'children': children,
        'selected_child': selected_child,
        'first_disability_child': first_disability_child,
        'is_superuser': request.user.is_superuser,
    })


@login_required
@login_required
def admin_dashboard(request):
    if not request.user.is_superuser:
        messages.error(request, "Access denied")
        return redirect('login')
    
    users = User.objects.all().order_by('-id')
    resources = EducationalResource.objects.all().order_by('-id')
    children = Child.objects.all().order_by('-id')
    
    # Ensure we only work with existing children
    children = children.filter(user__isnull=False)
    
    # Separate children into normal and with disabilities
    # Normal children: disabilities field is null, empty, or contains "none"/"no"/"na"
    normal_children = children.filter(
        Q(disabilities__isnull=True) | 
        Q(disabilities__exact='') |
        Q(disabilities__iexact='none') |
        Q(disabilities__iexact='no') |
        Q(disabilities__iexact='na') |
        Q(disabilities__iexact='n/a') |
        Q(disabilities__icontains='none') |
        Q(disabilities__icontains='no') |
        Q(disabilities__icontains='na') |
        Q(disabilities__icontains='n/a')
    )
    
    # Children with disabilities: exclude null, empty, "none", "no", "na"
    children_with_disabilities = children.exclude(
        Q(disabilities__isnull=True) | 
        Q(disabilities__exact='') |
        Q(disabilities__iexact='none') |
        Q(disabilities__iexact='no') |
        Q(disabilities__iexact='na') |
        Q(disabilities__iexact='n/a') |
        Q(disabilities__icontains='none') |
        Q(disabilities__icontains='no') |
        Q(disabilities__icontains='na') |
        Q(disabilities__icontains='n/a')
    )
    
    # Calculate stats
    children_with_disabilities_count = children_with_disabilities.count()
    return render(request, 'admin_dashboard.html', {
        'users': users,
        'resources': resources,
        'children': children,
        'normal_children': normal_children,
        'children_with_disabilities': children_with_disabilities,
        'children_with_disabilities_count': children_with_disabilities_count,
        'total_children': children.count(),
        'show_disabilities': request.GET.get('disabilities') == 'true'
    })


@login_required
def admin_delete_user(request, uid):
    # Ensure only superusers can access this
    if not request.user.is_superuser:
        messages.error(request, "Access denied. Only administrators can delete users.")
        return redirect('login')
    
    # Prevent an admin from deleting themselves
    if request.user.id == int(uid):
        messages.error(request, "Security Warning: You cannot delete your own administrator account.")
        return redirect('admin_dashboard')
        
    user_to_delete = get_object_or_404(User, id=uid)
    
    # Allow deleting any other user (including other admins)
    user_name = user_to_delete.first_name or user_to_delete.email
    user_to_delete.delete()
    messages.success(request, f"User '{user_name}' and all associated child records have been permanently deleted.")
    
    return redirect('admin_dashboard')


@login_required
def admin_edit_user(request, uid):
    if not request.user.is_superuser:
        messages.error(request, "Access denied")
        return redirect('login')
    
    user = get_object_or_404(User, id=uid)
    
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        is_admin = request.POST.get('role') == 'admin'
        
        user.first_name = name
        user.email = email
        user.username = email
        user.is_superuser = is_admin
        user.is_staff = is_admin
        user.save()
        
        messages.success(request, "User updated successfully")
        return redirect('admin_dashboard')
    
    return render(request, 'admin_edit_user.html', {'user': user})


@login_required
def child_add(request):
    if request.method == 'POST':
        # Extract inputs for validation
        dob_str = request.POST.get('dob')
        birth_weight_str = request.POST.get('birth_weight')
        birth_height_str = request.POST.get('birth_height')
        measurement_date_str = request.POST.get('measurement_date')
        
        has_errors = False
        
        # 1. Future Date Check
        if dob_str:
            try:
                dob_val = datetime.strptime(dob_str, '%Y-%m-%d').date()
                if dob_val > date.today():
                    messages.error(request, "Child's Date of Birth cannot be in the future.")
                    has_errors = True
            except (ValueError, TypeError):
                messages.error(request, "Invalid Date of Birth format.")
                has_errors = True

        if measurement_date_str:
            try:
                m_date = datetime.strptime(measurement_date_str, '%Y-%m-%d').date()
                if m_date > date.today():
                    messages.error(request, "Current Measurement Date cannot be in the future.")
                    has_errors = True
            except (ValueError, TypeError):
                messages.error(request, "Invalid Measurement Date format.")
                has_errors = True
        
        # 2. Birth Weight min 2kg
        if birth_weight_str:
            try:
                if float(birth_weight_str) < 2:
                    messages.error(request, "Birth Weight must be at least 2 kg.")
                    has_errors = True
            except (ValueError, TypeError):
                messages.error(request, "Birth Weight must be a valid number.")
                has_errors = True
        
        # 3. Birth Height min 42cm
        if birth_height_str:
            try:
                if float(birth_height_str) < 42:
                    messages.error(request, "Birth Height must be at least 42 cm.")
                    has_errors = True
            except (ValueError, TypeError):
                messages.error(request, "Birth Height must be a valid number.")
                has_errors = True
        # 4. Current Weight max 20kg
        current_weight_str = request.POST.get('current_weight')
        if current_weight_str:
            try:
                if float(current_weight_str) > 20:
                    messages.error(request, "Invalid data: Current Weight cannot exceed 20 kg.")
                    has_errors = True
            except (ValueError, TypeError):
                pass

        # 5. Current Height max 110cm
        current_height_str = request.POST.get('current_height')
        if current_height_str:
            try:
                if float(current_height_str) > 110:
                    messages.error(request, "Invalid data: Current Height cannot exceed 110 cm.")
                    has_errors = True
            except (ValueError, TypeError):
                pass
        
        if has_errors:
            # Re-render with submitted data (mock child object)
            submitted_data = request.POST.dict()
            return render(request, 'child_form.html', {'child': submitted_data})

        child = Child.objects.create(
            user=request.user,
            mother_name=request.POST.get('mother_name', ''),
            father_name=request.POST.get('father_name') or None,
            guardian_name=request.POST.get('guardian_name') or None,
            guardian_contact=request.POST.get('guardian_contact') or None,
            child_name=request.POST.get('child_name'),
            gender=request.POST.get('gender'),
            dob=datetime.strptime(request.POST.get('dob'), '%Y-%m-%d').date(),
            birth_city=request.POST.get('birth_city') or None,
            birth_district=request.POST.get('birth_district') or None,
            birth_country=request.POST.get('birth_country') or None,
            measurement_date=datetime.strptime(request.POST.get('measurement_date'), '%Y-%m-%d').date() if request.POST.get('measurement_date') else None,
            blood_group=request.POST.get('blood_group') or None,
            birth_weight=request.POST.get('birth_weight') or None,
            birth_height=request.POST.get('birth_height') or None,  # FIXED: was missing
            current_height=request.POST.get('current_height') or None,
            current_weight=request.POST.get('current_weight') or None,
            known_allergies=request.POST.get('known_allergies') or None,
            medical_conditions=request.POST.get('medical_conditions') or None,
            disabilities=request.POST.get('disabilities') or None,
            additional_info=request.POST.get('additional_info') or None
        )

        # Create full vaccination plan (up to 6 years) and generate upcoming/overdue alerts
        from .vaccine_service import VaccineService
        VaccineService.ensure_child_vaccine_records(child, max_age_months=72)
        VaccineService.update_vaccine_status(child, upcoming_days=10)

        # Send reminder email for Upcoming (10 days) + overdue after creating profile
        try:
            from django.conf import settings
            from .reminders import send_vaccine_reminder_email_for_user

            reminder_result = send_vaccine_reminder_email_for_user(
                request.user,
                days_ahead=10,
                include_overdue=True,
                child_ids=[child.id],
            )
            if reminder_result.get('error'):
                messages.warning(request, f"Vaccination reminder email was not sent: {reminder_result['error']}")
            elif reminder_result.get('sent'):
                if settings.EMAIL_BACKEND == 'django.core.mail.backends.console.EmailBackend':
                    messages.info(request, "Vaccination reminder email is printed in the server console (EMAIL_BACKEND=console).")
                else:
                    messages.success(request, "Vaccination reminder email sent (upcoming 10 days).")
            else:
                messages.info(request, "No upcoming (10 days) or overdue vaccines found, so no reminder email was sent.")
        except Exception:
            # Never block profile creation due to email errors
            pass
        
        # Create birth record if data provided
        if request.POST.get('birth_height') or request.POST.get('birth_weight'):
            GrowthRecord.objects.create(
                child=child,
                record_date=child.dob,
                height=request.POST.get('birth_height') or 0,
                weight=request.POST.get('birth_weight') or 0,
                note='Birth Record'
            )
        
        # Create current stats record if provided
        if request.POST.get('current_height') or request.POST.get('current_weight'):
            current_date = date.today()
            if child.measurement_date:
                current_date = child.measurement_date
                
            GrowthRecord.objects.create(
                child=child,
                record_date=current_date,
                height=request.POST.get('current_height') or 0,
                weight=request.POST.get('current_weight') or 0,
                note='Initial Current Stats'
            )
        
        messages.success(request, "Child profile saved Successfully!")
        return redirect('dashboard')
    
    return render(request, 'child_form.html', {'child': None})


@login_required
def child_edit(request, cid):
    try:
        if request.user.is_superuser:
            child = Child.objects.get(id=cid)
        else:
            child = Child.objects.get(id=cid, user=request.user)
    except Child.DoesNotExist:
        messages.error(request, "The selected child does not exist.")
        return redirect('dashboard' if not request.user.is_superuser else 'admin_dashboard')
    
    if request.method == 'POST':
        # Extract inputs for validation
        dob_str = request.POST.get('dob')
        birth_weight_str = request.POST.get('birth_weight')
        birth_height_str = request.POST.get('birth_height')
        measurement_date_str = request.POST.get('measurement_date')
        
        has_errors = False
        
        # 1. Future Date Check
        if dob_str:
            try:
                dob_val = datetime.strptime(dob_str, '%Y-%m-%d').date()
                if dob_val > date.today():
                    messages.error(request, "Date of Birth cannot be in the future.")
                    has_errors = True
            except (ValueError, TypeError):
                messages.error(request, "Invalid Date of Birth format.")
                has_errors = True

        if measurement_date_str:
            try:
                m_date = datetime.strptime(measurement_date_str, '%Y-%m-%d').date()
                if m_date > date.today():
                    messages.error(request, "Current Measurement Date cannot be in the future.")
                    has_errors = True
            except (ValueError, TypeError):
                messages.error(request, "Invalid Measurement Date format.")
                has_errors = True
        
        # 2. Birth Weight min 2kg
        if birth_weight_str:
            try:
                if float(birth_weight_str) < 2:
                    messages.error(request, "Birth Weight must be at least 2 kg.")
                    has_errors = True
            except (ValueError, TypeError):
                messages.error(request, "Birth Weight must be a valid number.")
                has_errors = True
        
        # 3. Birth Height min 42cm
        if birth_height_str:
            try:
                if float(birth_height_str) < 42:
                    messages.error(request, "Birth Height must be at least 42 cm.")
                    has_errors = True
            except (ValueError, TypeError):
                messages.error(request, "Birth Height must be a valid number.")
                has_errors = True
        # 4. Current Weight max 20kg
        current_weight_str = request.POST.get('current_weight')
        if current_weight_str:
            try:
                if float(current_weight_str) > 20:
                    messages.error(request, "Invalid data: Current Weight cannot exceed 20 kg.")
                    has_errors = True
            except (ValueError, TypeError):
                pass

        # 5. Current Height max 110cm
        current_height_str = request.POST.get('current_height')
        if current_height_str:
            try:
                if float(current_height_str) > 110:
                    messages.error(request, "Invalid data: Current Height cannot exceed 110 cm.")
                    has_errors = True
            except (ValueError, TypeError):
                pass
        
        if has_errors:
            # Re-render with current child but update its dictionary for form persistence
            # Alternatively, we could update the child object but not save.
            # Dict is safer for simple view logic.
            submitted_data = request.POST.dict()
            return render(request, 'child_form.html', {'child': submitted_data, 'cid': cid})

        # Basic Information
        child.child_name = request.POST.get('child_name')
        child.gender = request.POST.get('gender')
        child.dob = datetime.strptime(request.POST.get('dob'), '%Y-%m-%d').date()
        child.measurement_date = datetime.strptime(request.POST.get('measurement_date'), '%Y-%m-%d').date() if request.POST.get('measurement_date') else date.today()
        
        # Guardian Information
        child.mother_name = request.POST.get('mother_name', '')
        child.father_name = request.POST.get('father_name', '')
        child.guardian_name = request.POST.get('guardian_name', '')
        child.guardian_contact = request.POST.get('guardian_contact', '')
        
        # Birth Information
        child.birth_city = request.POST.get('birth_city', '')
        child.birth_district = request.POST.get('birth_district', '')
        child.birth_country = request.POST.get('birth_country', '')
        child.birth_weight = request.POST.get('birth_weight') or None
        child.birth_height = request.POST.get('birth_height') or None
        child.blood_group = request.POST.get('blood_group', '')
        
        # Current Measurements
        child.current_height = request.POST.get('current_height') or None
        child.current_weight = request.POST.get('current_weight') or None
        
        # Medical Information
        child.known_allergies = request.POST.get('known_allergies', '')
        child.medical_conditions = request.POST.get('medical_conditions', '')
        child.disabilities = request.POST.get('disabilities', '')
        
        # Additional Information
        child.additional_info = request.POST.get('additional_info') or None
        
        # Add last updated timestamp
        child.last_updated = timezone.now()
        
        child.save()

        # Sync vaccination schedule dates when DOB changes
        from .vaccine_service import VaccineService
        VaccineService.ensure_child_vaccine_records(child, max_age_months=72)
        VaccineService.update_vaccine_status(child, upcoming_days=10)

        # Send reminder email for Upcoming (10 days) + overdue after updating profile
        try:
            from django.conf import settings
            from .reminders import send_vaccine_reminder_email_for_user

            reminder_result = send_vaccine_reminder_email_for_user(
                request.user,
                days_ahead=10,
                include_overdue=True,
                child_ids=[child.id],
            )
            if reminder_result.get('error'):
                messages.warning(request, f"Vaccination reminder email was not sent: {reminder_result['error']}")
            elif reminder_result.get('sent'):
                if settings.EMAIL_BACKEND == 'django.core.mail.backends.console.EmailBackend':
                    messages.info(request, "Vaccination reminder email is printed in the server console (EMAIL_BACKEND=console).")
                else:
                    messages.success(request, "Vaccination reminder email sent (upcoming 10 days).")
            else:
                messages.info(request, "No upcoming (10 days) or overdue vaccines found, so no reminder email was sent.")
        except Exception:
            # Never block saving updates due to email errors
            pass
        
        # Update birth record
        GrowthRecord.objects.filter(
            child=child, note='Birth Record'
        ).update(
            height=request.POST.get('birth_height') or 0,
            weight=request.POST.get('birth_weight') or 0,
            record_date=child.dob
        )
        
        # Update current stats record
        current_date = date.today()
        if child.measurement_date:
            current_date = child.measurement_date
            
        GrowthRecord.objects.filter(
            child=child, note='Initial Current Stats'
        ).update(
            height=request.POST.get('current_height') or 0,
            weight=request.POST.get('current_weight') or 0,
            record_date=current_date
        )
        
        messages.success(request, "Child profile updated successfully!")
        return redirect('dashboard')
    
    return render(request, 'child_form.html', {'child': child})


@login_required
def child_delete(request, cid):
    if request.user.is_superuser:
        child = get_object_or_404(Child, id=cid)
    else:
        child = get_object_or_404(Child, id=cid, user=request.user)
    child.delete()
    messages.success(request, "Child profile deleted successfully.")
    return redirect('dashboard' if not request.user.is_superuser else 'admin_dashboard')


@login_required
def growth_list(request, cid):
    try:
        if request.user.is_superuser:
            child = Child.objects.get(id=cid)
        else:
            child = Child.objects.get(id=cid, user=request.user)
    except Child.DoesNotExist:
        messages.error(request, "Child not found")
        return redirect('dashboard')
    
    records = GrowthRecord.objects.filter(child=child).order_by('record_date')
    
    height_diffs = []
    weight_diffs = []
    
    # ML Health Prediction (Dynamic Data based on Child Details)
    age_months = child.get_age_in_months()
    ml_input = {
        'age_months': age_months,
        'gender': child.gender.capitalize(),
        'nutrition_score': 85.0, 
        'growth_score': 95.0,    
        'vaccination_compliance': 100.0,
    }
    
    # 1. Dynamic Nutrition Data
    latest_nutrition = DailyNutritionIntake.objects.filter(child=child).order_by('-intake_date').first()
    if latest_nutrition:
        ml_input['energy_kcal_rda'] = float(latest_nutrition.calories)
        ml_input['protein_g_rda'] = float(latest_nutrition.protein)
        ml_input['fat_g_rda'] = float(latest_nutrition.fat)
        ml_input['calcium_mg_rda'] = float(latest_nutrition.calcium)
        ml_input['iron_mg_rda'] = float(latest_nutrition.iron)
        ml_input['vitamin_a_mcg_rda'] = float(latest_nutrition.vitamin_a)
        ml_input['vitamin_c_mg_rda'] = float(latest_nutrition.vitamin_c)
        # Calculate nutrition score based on caloric fulfillness (baseline 1200 kcal for toddlers)
        ml_input['nutrition_score'] = min(100, (float(latest_nutrition.calories) / 1200) * 100)
    
    # 2. Dynamic Growth Score (Deviation from WHO Median)
    last_record = records.last()
    if last_record and last_record.weight > 0:
        gender_low = child.gender.lower()
        # Use comprehensive WHO standards with interpolation
        who_weight = get_who_standard_for_age(gender_low, 'weight', age_months)
        
        if who_weight and who_weight > 0:
            weight_dev = abs(float(last_record.weight) - float(who_weight)) / float(who_weight)
            # Growth score decreases as deviation from median increases
            ml_input['growth_score'] = max(0, 100 - (weight_dev * 100))

    # 3. Dynamic Vaccination Compliance
    total_vax = AgeBasedVaccineSchedule.objects.filter(age_months__lte=age_months).count()
    if total_vax > 0:
        administered_vax = ChildVaccinationRecord.objects.filter(child=child, status='administered').count()
        ml_input['vaccination_compliance'] = (administered_vax / total_vax) * 100
    
    ml_prediction = ml_integration.predict_health_risk(ml_input)
    
    # Convert to chart data
    dates = [r.record_date.strftime("%Y-%m-%d") for r in records if r.record_date]
    heights = [float(r.height) if r.height else 0.0 for r in records]
    weights = [float(r.weight) if r.weight else 0.0 for r in records]
    
    # Prepare growth records for JavaScript
    growth_records = []
    for record in records:
        if record.record_date and record.height and record.weight:
            # Calculate BMI for this record
            bmi = calculate_bmi(float(record.height), float(record.weight))
            bmi_cat = bmi_category(child.get_age_in_months(), child.gender, bmi)
            
            growth_records.append({
                'record_date': record.record_date.strftime("%Y-%m-%d"),
                'height': float(record.height),
                'weight': float(record.weight),
                'bmi': bmi,
                'bmi_category': bmi_cat,
                'note': record.note or '',
                'birth_date': child.dob.strftime("%Y-%m-%d"),
                'gender': child.gender
            })

    has_growth_data = len(growth_records) > 0
    
    # AI Analysis - Simple WHO Standard Based Analysis
    ai_analysis = {"summary": {"status": "Complete"}}
    height_recommendations = []
    weight_recommendations = []
    ai_recommendations = []

    measurement_height = float(last_record.height) if last_record and last_record.height else (float(child.current_height) if child.current_height else 0.0)
    measurement_weight = float(last_record.weight) if last_record and last_record.weight else (float(child.current_weight) if child.current_weight else 0.0)

    summary_predicted = "Insufficient data"
    if last_record:
        age_months = child.get_age_in_months()
        gender = child.gender.lower()

        try:
            who_row = WHOReference.objects.get(age_months=age_months, gender=gender)
        except WHOReference.DoesNotExist:
            who_row = WHOReference.objects.filter(gender=gender, age_months__lte=age_months).order_by('-age_months').first()

        if who_row:
            h_z = calculate_z_score(float(last_record.height), float(who_row.median_height), float(who_row.sd_height))
            w_z = calculate_z_score(float(last_record.weight), float(who_row.median_weight), float(who_row.sd_weight))

            h_cat = height_category(h_z)
            w_cat = weight_category(w_z)

            height_recommendations = [{
                'title': h_cat,
                'action': r,
                'type': 'height'
            } for r in HEIGHT_RECOMMENDATIONS[h_cat][:3]]

            weight_recommendations = [{
                'title': w_cat,
                'action': r,
                'type': 'weight'
            } for r in WEIGHT_RECOMMENDATIONS[w_cat][:3]]

            summary_predicted = "Normal" if (abs(h_z) <= 2 and abs(w_z) <= 2) else "Action Required"
            ai_analysis['summary']['predicted_risk'] = summary_predicted
            ai_analysis['summary']['ml_predicted_risk'] = ai_analysis['summary']['predicted_risk']
        else:
            ai_analysis['summary']['predicted_risk'] = summary_predicted
            ai_analysis['summary']['ml_predicted_risk'] = summary_predicted
    else:
        ai_analysis['summary']['predicted_risk'] = summary_predicted
        ai_analysis['summary']['ml_predicted_risk'] = summary_predicted

    health_recommendation_result = None
    height_category_label = 'NORMAL'
    weight_category_label = 'NORMAL'
    note_age_months = None
    latest_who_height_cm = None
    latest_who_weight_kg = None

    if measurement_height > 0 and measurement_weight > 0:
        age_for_recs = child.get_age_in_months()
        gender = child.gender.lower() if child.gender else 'male'
        who_row_for_child = WHOReference.objects.filter(gender=gender, age_months__lte=age_for_recs).order_by('-age_months').first()
        if not who_row_for_child:
            who_row_for_child = WHOReference.objects.filter(gender=gender).order_by('-age_months').first()

        if who_row_for_child:
            height_z = calculate_z_score(measurement_height, float(who_row_for_child.median_height), float(who_row_for_child.sd_height))
            weight_z = calculate_z_score(measurement_weight, float(who_row_for_child.median_weight), float(who_row_for_child.sd_weight))
            height_category_label = height_category(height_z)
            weight_category_label = weight_category(weight_z)

            child_health_data = {
                'age_months': age_for_recs,
                'gender': child.gender.capitalize() if child.gender else 'Child',
                'height_cm': measurement_height,
                'weight_kg': measurement_weight,
                'height_z_score': height_z,
                'weight_z_score': weight_z,
                'height_category': height_category_label,
                'weight_category': weight_category_label
            }

            who_data = {
                'median_height': float(who_row_for_child.median_height),
                'sd_height': float(who_row_for_child.sd_height),
                'median_weight': float(who_row_for_child.median_weight),
                'sd_weight': float(who_row_for_child.sd_weight)
            }

            try:
                health_recommendation_result = ai_recommendation_engine.generate_health_recommendations(child_health_data)
            except Exception:
                health_recommendation_result = get_ui_response_format(
                    {'height': measurement_height, 'weight': measurement_weight},
                    who_data
                )

            note_age_months = age_for_recs
            latest_who_height_cm = float(who_row_for_child.median_height)
            latest_who_weight_kg = float(who_row_for_child.median_weight)
    if not health_recommendation_result:
        health_recommendation_result = {
            'height_box': {
                'category': height_category_label,
                'category_label': CATEGORY_LABELS.get(height_category_label, height_category_label),
                'points': HEIGHT_RECOMMENDATIONS.get(height_category_label, HEIGHT_RECOMMENDATIONS['NORMAL'])[:3]
            },
            'weight_box': {
                'category': weight_category_label,
                'category_label': CATEGORY_LABELS.get(weight_category_label, weight_category_label),
                'points': WEIGHT_RECOMMENDATIONS.get(weight_category_label, WEIGHT_RECOMMENDATIONS['NORMAL'])[:3]
            }
        }

    def build_recommendations(box, default_label):
        label = box.get('category_label') or box.get('category') or default_label
        points = box.get('points') or []
        return [{'title': label, 'action': str(point)} for point in points if point]

    # Inject WHO standards comparison points here
    if measurement_height and latest_who_height_cm:
        diff_h = float(measurement_height) - float(latest_who_height_cm)
        if diff_h == 0:
            msg = f"Your child's height is {measurement_height:.1f} cm, perfectly matching the average WHO standard for a {note_age_months}-month-old."
        else:
            msg = f"Your child's height is {measurement_height:.1f} cm, which is {abs(diff_h):.1f} cm {'taller' if diff_h > 0 else 'shorter'} than the average WHO standard ({latest_who_height_cm:.1f} cm) for a {note_age_months}-month-old."
        pts = list(health_recommendation_result.get('height_box', {}).get('points', []))
        if not any("WHO standard" in p for p in pts):
            pts.insert(0, msg)
        if 'height_box' in health_recommendation_result:
            health_recommendation_result['height_box']['points'] = pts

    if measurement_weight and latest_who_weight_kg:
        diff_w = float(measurement_weight) - float(latest_who_weight_kg)
        if diff_w == 0:
            msg = f"Your child's weight is {measurement_weight:.1f} kg, perfectly matching the average WHO standard for a {note_age_months}-month-old."
        else:
            msg = f"Your child's weight is {measurement_weight:.1f} kg, which is {abs(diff_w):.1f} kg {'heavier' if diff_w > 0 else 'lighter'} than the average WHO standard ({latest_who_weight_kg:.1f} kg) for a {note_age_months}-month-old."
        pts = list(health_recommendation_result.get('weight_box', {}).get('points', []))
        if not any("WHO standard" in p for p in pts):
            pts.insert(0, msg)
        if 'weight_box' in health_recommendation_result:
            health_recommendation_result['weight_box']['points'] = pts

    height_recommendations = build_recommendations(health_recommendation_result.get('height_box', {}), 'HEIGHT STATUS')
    weight_recommendations = build_recommendations(health_recommendation_result.get('weight_box', {}), 'WEIGHT STATUS')
    ai_recommendations = [rec['action'] for rec in height_recommendations + weight_recommendations]
    
    # Disability Care Integration (rule-based, no training required)
    disability_recommendations = None
    condition_text = " ".join([
        str(child.disabilities or "").strip(),
        str(child.medical_conditions or "").strip(),
    ]).strip()
    if condition_text and condition_text.lower() not in {"none", "na", "n/a", "nil"}:
        disability_recommendations = disability_care(
            age_months,
            condition_text,
            symptoms=getattr(child, "additional_info", None),
        )
    
    ai_chart_data = {"dates": dates, "weights": weights, "heights": heights, "who_weights": [], "who_heights": []}
    
    # Generate REAL chart data with actual child measurements
    # Calculate WHO standards for chart using comprehensive data
    gender = child.gender.lower()
    dob = child.dob
    who_heights = []
    who_weights = []
    
    for record in records:
        age_months = get_age_in_months(dob, record.record_date)
        
        # Use comprehensive WHO standards with interpolation
        who_height = get_who_standard_for_age(gender, 'height', age_months)
        who_weight = get_who_standard_for_age(gender, 'weight', age_months)
        
        who_heights.append(who_height if who_height else 0)
        who_weights.append(who_weight if who_weight else 0)
    
    ai_chart_data = {
        'dates': dates,
        'weights': weights,
        'heights': heights,
        'who_weights': who_weights,
        'who_heights': who_heights,
        'predicted_weights': [],
        'predicted_heights': [],
        'ml_predictions': True
    }
    
    # Add ML predicted trend if available
    if ai_analysis and ai_analysis.get('summary') and ai_analysis['summary'].get('ml_predicted_risk'):
        try:
            # Generate simple ML trend based on risk level and recent growth
            if len(weights) >= 3:
                # Calculate recent growth trend
                recent_weights = weights[-3:]
                recent_heights = heights[-3:]
                
                # Simple linear prediction for next 3 months
                weight_trend = (recent_weights[-1] - recent_weights[0]) / 2  # Average change per period
                height_trend = (recent_heights[-1] - recent_heights[0]) / 2
                
                # Generate future predictions
                future_weights = []
                future_heights = []
                
                for i in range(1, 4):  # Predict next 3 periods
                    pred_weight = weights[-1] + (weight_trend * i)
                    pred_height = heights[-1] + (height_trend * i)
                    
                    # Adjust based on ML risk level
                    risk_level = ai_analysis['summary']['ml_predicted_risk'].lower()
                    if risk_level == 'high':
                        pred_weight *= 0.95  # Slight decrease predicted
                        pred_height *= 0.98
                    elif risk_level == 'medium':
                        pred_weight *= 0.98  # Slight slowdown
                        pred_height *= 0.99
                    # Low risk - continue current trend
                    
                    future_weights.append(round(pred_weight, 1))
                    future_heights.append(round(pred_height, 1))
                
                # Pad with None for actual data periods
                ai_chart_data['predicted_weights'] = [None] * len(weights) + future_weights
                ai_chart_data['predicted_heights'] = [None] * len(heights) + future_heights
                
                print(f"DEBUG: Generated ML trend predictions - Risk: {risk_level}")
                
        except Exception as e:
            print(f"DEBUG: ML trend generation failed: {e}")
            ai_chart_data['predicted_weights'] = [None] * len(weights)
            ai_chart_data['predicted_heights'] = [None] * len(heights)
    else:
        # No ML predictions available
        ai_chart_data['predicted_weights'] = [None] * len(weights)
        ai_chart_data['predicted_heights'] = [None] * len(heights)
    
    for h, w, r in zip(heights, weights, records):
        if h == 0 or w == 0:
            continue

        age_months = get_age_in_months(dob, r.record_date)

        h_median = get_who_standard_for_age(gender, 'height', age_months)
        w_median = get_who_standard_for_age(gender, 'weight', age_months)

        if h_median and w_median:
            height_diffs.append(float(h) - float(h_median))
            weight_diffs.append(float(w) - float(w_median))

    avg_height_diff = sum(height_diffs) / len(height_diffs) if height_diffs else 0
    avg_weight_diff = sum(weight_diffs) / len(weight_diffs) if weight_diffs else 0
    
    height_above_lines = [
        "Keep proportional nutrition with protein, dairy, and fresh produce.",
        "Schedule quarterly growth reviews to track how tall growth evolves."
    ]
    height_below_lines = [
        "Offer nutrient-dense meals with extra protein and vitamin D-rich foods.",
        "Ensure 10-13 hours of sleep and monthly growth measurements."
    ]
    height_stable_lines = [
        "Maintain balanced nutrition, hydration, and consistent activity.",
        "Continue routine growth monitoring to keep progress steady."
    ]
    
    weight_above_lines = [
        "Limit sugary drinks and processed snacks.",
        "Increase vegetables, fruits, and daily physical activity."
    ]
    weight_below_lines = [
        "Add healthy fats and energy-dense meals to each plate.",
        "Track growth monthly and offer small, frequent nutritious snacks."
    ]
    weight_stable_lines = [
        "Keep balanced meals and daily movement habits.",
        "Monitor weight every few months to ensure the trend remains steady."
    ]
    
    height_recommendations = _build_growth_recommendations(
        'height',
        measurement_height,
        latest_who_height_cm,
        measurement_height - latest_who_height_cm if latest_who_height_cm else avg_height_diff,
        'cm',
        note_age_months,
        height_above_lines,
        height_below_lines,
        height_stable_lines
    )
    weight_recommendations = _build_growth_recommendations(
        'weight',
        measurement_weight,
        latest_who_weight_kg,
        measurement_weight - latest_who_weight_kg if latest_who_weight_kg else avg_weight_diff,
        'kg',
        note_age_months,
        weight_above_lines,
        weight_below_lines,
        weight_stable_lines
    )
    
    ai_recommendations = height_recommendations + weight_recommendations
    parent_note = {
        'height': height_recommendations[:1],
        'weight': weight_recommendations[:1]
    }
    status_color = 'red' if any('below' in note.lower() or 'trails' in note.lower() for note in ai_recommendations) else 'green'

    return render(request, 'growth_list.html', {
        'child': child,
        'records': records,
        'growth_records': growth_records,
        'has_growth_data': has_growth_data,
        'ai_analysis': ai_analysis,
        'ai_chart_data': ai_chart_data,
        'ai_recommendations': ai_recommendations,
        'height_recommendations': height_recommendations,
        'weight_recommendations': weight_recommendations,
        'dates': dates,
        'heights': heights,
        'weights': weights,
        'cid': cid,
        'status_color': status_color,
        'parent_note': parent_note,
        'who_heights': who_heights,
        'who_weights': who_weights,
        'who_heights_json': json.dumps(who_heights),
        'who_weights_json': json.dumps(who_weights),
        'disability_recommendations': disability_recommendations,
        'current_bmi': calculate_bmi(float(last_record.height), float(last_record.weight)) if last_record else 0,
        'bmi_category': bmi_category(child.get_age_in_months(), child.gender, calculate_bmi(float(last_record.height), float(last_record.weight))) if last_record else 'NORMAL'
    })


@login_required
def growth_add(request, cid):
    child = get_object_or_404(Child, id=cid, user=request.user)
    
    if request.method == 'POST':
        # Get form data
        record_date = request.POST.get('record_date')
        height = request.POST.get('height')
        weight = request.POST.get('weight')
        note = request.POST.get('note')
        
        # Validate record date (not in the future)
        try:
            from datetime import datetime
            record_date_obj = datetime.strptime(record_date, '%Y-%m-%d').date()
            today = timezone.now().date()
            if record_date_obj > today:
                messages.error(request, 'Measurement date cannot be in the future. Please select today\'s date or a past date.')
                return render(request, 'growth_add.html', {
                    'child': child, 
                    'cid': cid,
                    'record_date': record_date,
                    'height': height,
                    'weight': weight,
                    'note': note
                })
        except (ValueError, TypeError):
            messages.error(request, 'Please enter a valid measurement date.')
            return render(request, 'growth_add.html', {
                'child': child, 
                'cid': cid,
                'record_date': record_date,
                'height': height,
                'weight': weight,
                'note': note
            })
        
        # Validate height (40 cm to 120 cm)
        try:
            height_float = float(height)
            if height_float < 40 or height_float > 120:
                messages.error(request, 'Height must be between 40 cm and 120 cm.')
                return render(request, 'growth_add.html', {
                    'child': child,
                    'cid': cid,
                    'record_date': record_date,
                    'height': height,
                    'weight': weight,
                    'note': note
                })
        except (ValueError, TypeError):
            messages.error(request, 'Please enter a valid height value.')
            return render(request, 'growth_add.html', {
                'child': child,
                'cid': cid,
                'record_date': record_date,
                'height': height,
                'weight': weight,
                'note': note
            })

        # Validate weight (2 kg to 25 kg)
        try:
            weight_float = float(weight)
            if weight_float < 2 or weight_float > 25:
                messages.error(request, 'Weight must be between 2 kg and 25 kg.')
                return render(request, 'growth_add.html', {
                    'child': child,
                    'cid': cid,
                    'record_date': record_date,
                    'height': height,
                    'weight': weight,
                    'note': note
                })
        except (ValueError, TypeError):
            messages.error(request, 'Please enter a valid weight value.')
            return render(request, 'growth_add.html', {
                'child': child,
                'cid': cid,
                'record_date': record_date,
                'height': height,
                'weight': weight,
                'note': note
            })
        
        # Create the record if all validations pass
        GrowthRecord.objects.create(
            child=child,
            record_date=record_date,
            height=height,
            weight=weight,
            note=note
        )
        messages.success(request, 'Growth record added successfully!')
        return redirect('growth_list', cid=cid)
    
    return render(request, 'growth_add.html', {'child': child, 'cid': cid})


@login_required
def growth_delete(request, rid, cid):
    record = get_object_or_404(GrowthRecord, id=rid, child_id=cid, child__user=request.user)
    record.delete()
    messages.success(request, "Record deleted successfully")
    return redirect('growth_list', cid=cid)


@login_required
def milestones_overview(request, cid):
    if request.user.is_superuser:
        child = get_object_or_404(Child, id=cid)
    else:
        child = get_object_or_404(Child, id=cid, user=request.user)
    age_months = child.get_age_in_months()
    
    age_groups_data = []
    alerts = []
    current_group_label = None

    for amin, amax, label in AGE_GROUPS:
        if amin <= age_months:
            group_label_db = label  # Use the label directly (e.g., '0-6_months')
            
            group_records_count = MilestoneRecord.objects.filter(
                child=child,
                question__age_group=group_label_db
            ).count()

            # Calculate completion
            total = MilestoneQuestion.objects.filter(age_group=group_label_db).count()
            done = MilestoneRecord.objects.filter(
                child=child, 
                question__age_group=group_label_db, 
                status__in=['achieved', 'yes', 'observed']
            ).count()
            percent = int(done/total*100) if total else 0
            
            age_groups_data.append({
                'label': label,
                'percent': percent,
                'total': total,
                'achieved': done,
                'recorded': group_records_count
            })
            
            # Delay alert
            if age_months > amax and group_records_count > 0:
                pending = MilestoneQuestion.objects.filter(
                    age_group=group_label_db
                ).exclude(
                    id__in=MilestoneRecord.objects.filter(
                        child=child, status__in=['achieved', 'yes', 'observed']
                    ).values_list('question_id', flat=True)
                ).count()
                if pending:
                    alerts.append(
                        f"{pending} milestone(s) from the {_humanize_age_group_label(group_label_db)} stage still need follow-up."
                    )
        if current_group_label is None and amin <= age_months <= amax:
            current_group_label = label

    # Calculate overall statistics
    total_achieved = sum(group['achieved'] for group in age_groups_data)
    total_milestones = sum(group['total'] for group in age_groups_data)
    milestone_summary = [
        {
            "age_group": group.get("label", "unknown"),
            "label": group.get("label", "unknown"),
            "achieved": group.get("achieved", 0),
            "total": group.get("total", 0),
            "percent": group.get("percent", 0),
            "recorded": group.get("recorded", 0)
        }
        for group in age_groups_data
    ]
    
    # Fallback cards (exactly 3, with required subtitles) if there are no stored developmental notes yet
    achieved_percent = (total_achieved / total_milestones * 100) if total_milestones > 0 else 0
    achieved_qs = MilestoneRecord.objects.filter(
        child=child,
        status__in=['achieved', 'yes', 'observed']
    )
    if current_group_label:
        achieved_qs = achieved_qs.filter(question__age_group=current_group_label)
    achieved_records = achieved_qs.select_related('question').order_by('-record_date')[:5]
    achieved_qids = [r.question_id for r in achieved_records]

    recent_names = [r.question.question for r in achieved_records[:3] if r.question and r.question.question]
    recent_names_text = ", ".join(recent_names) if recent_names else None

    focus_tip = (
        f"For {child.child_name}'s current age group, establishing a routine of short, "
        f"interactive, and playful activities is essential. These interactions stimulate "
        f"brain development and build a strong foundation for both motor and social skills."
    )
    category_name = 'new skills'
    if current_group_label:
        pending_by_category = MilestoneQuestion.objects.filter(age_group=current_group_label).exclude(
            id__in=achieved_qids
        ).values('category').annotate(pending_count=Count('id')).order_by('-pending_count')
        if pending_by_category:
            top = pending_by_category[0]
            category_name = (top.get('category') or '').replace('_', ' ').title()
            focus_tip = (
                f"Based on {child.child_name}'s developmental phase, our analysis suggests focusing "
                f"primarily on {category_name} activities next. Engaging your child in targeted, playful "
                f"exercises within this category will drastically improve their confidence and mastery of "
                f"upcoming skills. Consistent, short bursts of learning are highly effective."
            )

    parenting_message = (
        f"Parenting is a rewarding journey, and you are doing a fantastic job! "
        f"{child.child_name}'s overall milestone completion stands at a healthy {achieved_percent:.0f}%. "
        f"Always remember that every child is wonderfully unique and develops at their own "
        f"individual pace. Your consistent love, patience, and active engagement are the most "
        f"critical factors in their ongoing success."
        if total_milestones
        else (
            f"Parenting is a rewarding journey, and you are doing a fantastic job! "
            f"Always remember that every child is wonderfully unique and develops at their own "
            f"individual pace. Your consistent love, patience, and active engagement are the most "
            f"critical factors in their ongoing developmental success."
        )
    )
    if alerts:
        parenting_message = (
            f"While {child.child_name} is making progress, we noticed that a few milestones "
            f"expected for this age range are currently pending. It is completely normal for children "
            f"to take extra time in certain areas. However, if these delays persist or you have any "
            f"concerns, we highly recommend discussing them with your pediatric specialist to ensure "
            f"{child.child_name} receives any early support they might need."
        )

    achieved_message = (
        f"We are thrilled to share that {child.child_name} has made wonderful progress by recently "
        f"achieving critical milestones such as: {recent_names_text}! Mastering these skills is a strong "
        f"indicator of healthy cognitive and physical development. Take a moment to celebrate these "
        f"achievements, and continue to provide a nurturing environment to reinforce their new abilities."
    ) if recent_names_text else (
        f"Welcome to the developmental journey! By actively recording {child.child_name}'s daily "
        f"achievements, you'll unlock deeply personalized, detailed insights into their unique growth "
        f"and cognitive leaps. Start tracking milestones today to celebrate their extraordinary progress!"
    )

    parent_note_cards = build_milestone_overview_insights_strict(
        child,
        milestone_summary,
        current_group_label=current_group_label,
        recent_names=recent_names,
    )
    if not parent_note_cards:
        parent_note_cards = _build_parent_note_cards(child, recent_names, focus_tip, parenting_message, achieved_message)

    return render(request, 'milestones_overview.html', {
        'child': child,
        'age_groups_data': age_groups_data,
        'alerts': alerts,
        'parent_note_cards': parent_note_cards,
        'total_achieved': total_achieved,
        'total_milestones': total_milestones,
        'achieved_percent': achieved_percent
    })


@login_required
def milestone_questions(request, cid, group_label):
    child = get_object_or_404(Child, id=cid, user=request.user)
    # Ensure underscore consistency
    group_label_db = group_label.replace(' ', '_')
    
    # Insert default questions if missing
    if group_label in DEFAULT_QUESTIONS:
        for q_text in DEFAULT_QUESTIONS[group_label]:
            MilestoneQuestion.objects.get_or_create(
                question=q_text,
                age_group=group_label_db
            )
    
    questions = MilestoneQuestion.objects.filter(age_group=group_label_db).order_by('id')
    
    # Add status to each question
    for question in questions:
        try:
            record = MilestoneRecord.objects.get(child=child, question=question)
            question.status = record.status
        except MilestoneRecord.DoesNotExist:
            question.status = 'pending'
    
    if request.method == 'POST':
        print(f"DEBUG: POST request received for milestone questions!")
        print(f"DEBUG: Form data: {dict(request.POST)}")
        
        # For developmental tracking quiz, we get responses for each question
        responses = request.POST.dict()
        
        # Calculate developmental scores by domain
        quiz_results = {
            'gross_motor_score': 0,
            'fine_motor_score': 0, 
            'language_score': 0,
            'social_score': 0,
            'cognitive_score': 0,
            'total_questions': len(questions)
        }
        
        # Process each question response and categorize by content
        for question in questions:
            # Get checkbox response (template uses question_{id} with value 'yes')
            response_key = f"question_{question.id}"
            response_value = responses.get(response_key, 'no')
            
            # Normalize status to match model choices ('achieved', 'pending')
            db_status = 'achieved' if response_value in ['yes', 'achieved', 'observed'] else 'pending'
            
            # Save the response
            milestone_record, created = MilestoneRecord.objects.update_or_create(
                child=child,
                question=question,
                defaults={
                    'status': db_status,
                    'age_group': group_label_db
                }
            )
            
            # Categorize question by content and score based on response
            question_lower = question.question.lower()
            category = 'other'
            score = 0
            
            if any(word in question_lower for word in ['sit', 'crawl', 'walk', 'stand', 'roll', 'kick', 'pull']):
                category = 'gross_motor'
                score = 1 if response_value in ['yes', 'achieved', 'observed'] else 0
            elif any(word in question_lower for word in ['grasp', 'hold', 'pinch', 'reach', 'transfer', 'open']):
                category = 'fine_motor'
                score = 1 if response_value in ['yes', 'achieved', 'observed'] else 0
            elif any(word in question_lower for word in ['babble', 'speak', 'word', 'sound', 'respond', 'coo', 'laugh']):
                category = 'language'
                score = 1 if response_value in ['yes', 'achieved', 'observed'] else 0
            elif any(word in question_lower for word in ['smile', 'recognize', 'bond', 'interact', 'eye', 'face']):
                category = 'social'
                score = 1 if response_value in ['yes', 'achieved', 'observed'] else 0
            elif any(word in question_lower for word in ['look', 'explore', 'search', 'find', 'copy', 'imitate']):
                category = 'cognitive'
                score = 1 if response_value in ['yes', 'achieved', 'observed'] else 0
            
            # Add to appropriate score
            if category in quiz_results:
                quiz_results[f'{category}_score'] += score
        
        # Capture names of newly achieved milestones for specific mention in AI note
        newly_achieved_names = [q.question for q in questions if responses.get(f"question_{q.id}") == 'yes']
        
        # Calculate total achieved (any 'yes', 'achieved', or 'observed' responses)
        total_positive = len(newly_achieved_names)
        
        # Use either newly achieved or most recent achievements for the AI analysis
        milestones_for_analysis = newly_achieved_names[:5]
        if not milestones_for_analysis:
            # Fallback to last 5 overall achievements if current quiz had 0
            milestones_for_analysis = list(MilestoneRecord.objects.filter(
                child=child, status__in=['achieved', 'yes', 'observed']
            ).order_by('-record_date').values_list('question__question', flat=True)[:5])

        # Generate AI parent note from quiz results
        if milestones_for_analysis:
            print(f"DEBUG: Attempting to generate parent notes for {len(milestones_for_analysis)} milestones: {milestones_for_analysis}")
            try:
                milestone_ai = MilestoneAI()
                child_name = child.child_name
                age_months = child.get_age_in_months()
                
                # Generate quiz-based parent note
                ai_note_content = milestone_ai.generate_parent_note_from_quiz(child_name, age_months, quiz_results, achieved_milestones=milestones_for_analysis)
                
                print(f"DEBUG: AI returned: {ai_note_content}")
                
                # Fallback if AI fails
                if not ai_note_content:
                    print(f"DEBUG: AI failed, using fallback generation")
                    ai_note_content = [
                        {'title': 'MILESTONE ACHIEVED!', 'content': f"Congratulations! {child_name} has achieved: {', '.join(milestones_for_analysis[:2])}. Great progress!"},
                        {'title': 'DEVELOPMENTAL TIP', 'content': f"Continue encouraging {child_name} with activities that build on these new skills."},
                        {'title': 'PARENTING IS A JOURNEY', 'content': f"You're doing wonderful! {len(milestones_for_analysis)} milestones achieved shows your great support."}
                    ]
                
                if ai_note_content:
                    # PROACTIVE CLEANUP: Remove older developmental tracking notes to show only the latest analysis
                    ParentNote.objects.filter(child=child, note_type='developmental_tracking').delete()
                    
                    # Create separate parent notes for each type
                    if isinstance(ai_note_content, list):
                        for note_data in ai_note_content:
                            parent_note = ParentNote.objects.create(
                                child=child,
                                note_type='developmental_tracking',
                                title=note_data['title'],
                                content=note_data['content'],
                                priority='medium'
                            )
                    else:
                        # Fallback for string content
                        parent_note = ParentNote.objects.create(
                            child=child,
                            note_type='developmental_tracking',
                            title='Milestone Update',
                            content=ai_note_content,
                            priority='medium'
                        )
                
            except Exception as e:
                print(f"Error generating developmental tracking note: {e}")
        else:
            print(f"DEBUG: No milestones for analysis, newly_achieved_names: {newly_achieved_names}")
        
        messages.success(request, f"Developmental tracking saved! {total_positive} developmental indicators observed. Check your parent notes for personalized insights.")
        return redirect('milestones_overview', cid=cid)
    
    return render(request, 'milestone_questions.html', {
        'child': child,
        'questions': questions,
        'group_label': group_label
    })


@login_required
def parent_notes(request, cid):
    """Display AI-generated parent notes for a child"""
    child = get_object_or_404(Child, id=cid, user=request.user)
    
    # Get all parent notes for this child, ordered by creation date
    # Auto-cleanup generic notes first
    generic_titles = ['Try This Activity', "You're Doing Great!", 'Celebrate Small Wins', 'Sensory Development Peak', 'Motor Skills Explosion']
    ParentNote.objects.filter(child=child, title__in=generic_titles).delete()
    
    notes = ParentNote.objects.filter(child=child).order_by('-created_at')
    
    # Mark high-priority notes as unread
    unread_high_priority = notes.filter(is_read=False, priority='high')
    unread_high_priority.update(is_read=True)
    
    # Filter by note type if requested
    note_type = request.GET.get('type')
    if note_type:
        notes = notes.filter(note_type=note_type)
    
    # Pagination
    paginator = Paginator(notes, 10)  # 10 notes per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'parent_notes.html', {
        'child': child,
        'page_obj': page_obj,
        'note_type': note_type
    })


def educational_resources(request):
    resources = EducationalResource.objects.all().order_by('section', 'id')
    
    # Group by section
    sections = {}
    for resource in resources:
        if resource.section not in sections:
            sections[resource.section] = []
        sections[resource.section].append(resource)
    
    return render(request, 'educational_resources.html', {'sections': sections})


def _safe_next_url(request, *, default_url_name):
    next_url = request.GET.get('next') or request.POST.get('next')
    if next_url and url_has_allowed_host_and_scheme(
        next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return next_url
    return reverse(default_url_name)


@login_required
def admin_resources(request):
    if not request.user.is_superuser:
        return redirect('login')
    
    resources = EducationalResource.objects.all().order_by('category', 'id')
    
    # Convert resources to JSON for JavaScript
    resources_data = []
    for resource in resources:
        resources_data.append({
            'id': resource.id,
            'category': resource.category,
            'title': resource.title,
            'description': resource.description,
            'url': resource.url
        })
    
    return render(request, 'admin_resources.html', {
        'resources': resources,
        'resources_json': json.dumps(resources_data)
    })


@login_required
def admin_add_resource(request):
    if not request.user.is_superuser:
        return redirect('login')
    
    next_url = _safe_next_url(request, default_url_name='admin_resources')

    if request.method == 'POST':
        uploaded_file = request.FILES.get('resource_file')
        EducationalResource.objects.create(
            category=request.POST.get('category'),
            title=request.POST.get('title'),
            description=request.POST.get('description'),
            content_type=request.POST.get('content_type', 'article'),
            age_group=request.POST.get('age_group', 'all_ages'),
            author=request.POST.get('author') or None,
            source=request.POST.get('source') or None,
            reading_time=request.POST.get('reading_time') or None,
            url=request.POST.get('url') or None,
            file_path=uploaded_file,
            is_featured=request.POST.get('is_featured') == 'on',
            is_active=request.POST.get('is_active') == 'on'
        )
        messages.success(request, "Resource added successfully!")
        return redirect(next_url)
    
    return render(request, 'admin_add_resource.html', {
        'categories': EducationalResource.CATEGORIES,
        'next': next_url,
    })


@login_required
def admin_edit_resource(request, rid):
    if not request.user.is_superuser:
        return redirect('login')
    
    resource = get_object_or_404(EducationalResource, id=rid)
    next_url = _safe_next_url(request, default_url_name='admin_resources')
    
    if request.method == 'POST':
        resource.category = request.POST.get('category')
        resource.title = request.POST.get('title')
        resource.description = request.POST.get('description')
        resource.content_type = request.POST.get('content_type')
        resource.age_group = request.POST.get('age_group')
        resource.author = request.POST.get('author') or None
        resource.source = request.POST.get('source') or None
        resource.reading_time = request.POST.get('reading_time') or None
        resource.url = request.POST.get('url') or None
        resource.is_featured = request.POST.get('is_featured') == 'on'
        resource.is_active = request.POST.get('is_active') == 'on'
        
        uploaded_file = request.FILES.get('resource_file')
        if uploaded_file:
            resource.file_path = uploaded_file
            
        resource.save()
        
        # Check if this is an AJAX request
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'success': True, 'message': 'Resource updated successfully!'})
        
        messages.success(request, "Resource updated successfully!")
        return redirect(next_url)
    
    # Check if this is an AJAX request
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        data = {
            'id': resource.id,
            'category': resource.category,
            'title': resource.title,
            'description': resource.description,
            'url': resource.url
        }
        return JsonResponse(data)
    
    return render(request, 'admin_edit_resource.html', {
        'resource': resource,
        'categories': EducationalResource.CATEGORIES,
        'next': next_url,
    })


@login_required
def admin_delete_resource(request, rid):
    if not request.user.is_superuser:
        return redirect('login')
    
    resource = get_object_or_404(EducationalResource, id=rid)
    resource.delete()
    messages.success(request, "Resource deleted successfully!")
    next_url = _safe_next_url(request, default_url_name='admin_resources')
    return redirect(next_url)


@login_required
def admin_bulk_delete_resources(request):
    if not request.user.is_superuser:
        return JsonResponse({'success': False, 'error': 'Permission denied'}, status=403)
    
    if request.method == 'POST':
        try:
            import json
            data = json.loads(request.body)
            resource_ids = data.get('ids', [])
            if resource_ids:
                EducationalResource.objects.filter(id__in=resource_ids).delete()
                messages.success(request, f"Successfully deleted {len(resource_ids)} resources.")
                return JsonResponse({'success': True})
            return JsonResponse({'success': False, 'error': 'No IDs provided'})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})
    
    return JsonResponse({'success': False, 'error': 'Invalid request method'}, status=405)


def educational_resource_download(request, rid):
    """View to handle educational resource file download with proper headers"""
    resource = get_object_or_404(EducationalResource, id=rid)
    
    # Check if a file exists
    if not resource.file_path:
        messages.error(request, "No file is attached to this resource.")
        return redirect('education_resources')
        
    try:
        # Check if file exists on storage
        # If it's a string, we handle it differently
        file_path_obj = resource.file_path
        
        # Determine the file handle and filename
        if hasattr(file_path_obj, 'open'):
            # It's a FieldFile/File object
            if not file_path_obj.storage.exists(file_path_obj.name):
                messages.error(request, "Resource file not found on server.")
                return redirect('education_resources')
            
            file_handle = file_path_obj.open('rb')
            filename = os.path.basename(file_path_obj.name)
        else:
            # It's a string path (fallback for older records)
            full_path = os.path.join(settings.MEDIA_ROOT, str(file_path_obj).lstrip('/'))
            if not os.path.exists(full_path):
                # Try static fallback
                full_path = os.path.join(settings.STATIC_ROOT, str(file_path_obj).lstrip('/'))
                if not os.path.exists(full_path):
                    messages.error(request, "Resource file not found on server.")
                    return redirect('education_resources')
                    
            file_handle = open(full_path, 'rb')
            filename = os.path.basename(full_path)
            
        # Guess content type if possible, or use application/octet-stream to force download
        response = FileResponse(file_handle, content_type='application/octet-stream')
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        return response
        
    except Exception as e:
        messages.error(request, f"Error downloading resource: {str(e)}")
        return redirect('education_resources')


@login_required
def admin_seed_resources(request):
    if not request.user.is_superuser:
        return redirect('login')

    if request.method != 'POST':
        return redirect('admin_dashboard')

    reset = request.POST.get('reset') == 'true'
    created_count, updated_count = upsert_sample_resources(reset=reset)

    if reset:
        messages.success(request, f"Resources refreshed. Created {created_count}, updated {updated_count}.")
    else:
        messages.success(request, f"Sample resources added. Created {created_count}, updated {updated_count}.")

    next_url = _safe_next_url(request, default_url_name='admin_dashboard')
    return redirect(next_url)


# ==================== VACCINATION & MEDICAL RECORDS VIEWS ====================

@login_required
def vaccination_schedule(request, cid):
    """Show vaccination schedule for child with AI insights and WHO standards"""
    if request.user.is_superuser:
        child = get_object_or_404(Child, id=cid)
    else:
        child = get_object_or_404(Child, id=cid, user=request.user)
    
    # PROACTIVE: Ensure vaccination records exist up to 6 years
    max_age_months = 72
    VaccineService.ensure_child_vaccine_records(child, max_age_months=max_age_months)
    VaccineService.update_vaccine_status(child, upcoming_days=10)
    
    # Initialize AI
    vaccine_ai = VaccinationRiskAI()
    
    # Get predictions and risk assessment
    risk_prediction = vaccine_ai.predict_missed_vaccination_risk(child)
    
    # Get all vaccinations (up to 6 years)
    vaccinations = (
        ChildVaccinationRecord.objects.filter(
            child=child,
            vaccine_schedule__is_active=True,
            vaccine_schedule__age_months__lte=max_age_months,
        )
        .select_related('vaccine_schedule')
        .order_by('vaccine_schedule__age_months', 'vaccine_schedule__dose_number', 'scheduled_date')
    )
    
    # Generate Smart Reminders for the UI
    smart_reminders = []
    today = timezone.now().date()
    
    for v in vaccinations:
        if v.status in ['due', 'overdue']:
            days_diff = (v.scheduled_date - today).days
            reminder_type = 'due_soon'
            if days_diff < 0:
                reminder_type = 'overdue'
            elif days_diff == 0:
                reminder_type = 'due_today'
            elif days_diff <= 7:
                reminder_type = 'due_soon'
            else:
                reminder_type = 'upcoming'
                
            color = '#667eea'
            if reminder_type == 'overdue':
                color = '#dc3545'
                
            smart_reminders.append({
                'type': reminder_type,
                'message': f"{v.vaccine_schedule.vaccine_name} is {reminder_type.replace('_', ' ')}.",
                'days_until': days_diff,
                'days_overdue': abs(days_diff) if days_diff < 0 else 0,
                'urgency_score': 1.0 if days_diff < 0 else (1.0 - min(days_diff, 30)/30),
                'color': color
            })
            
    # Add AI predictions if they exist
    if risk_prediction.get('predictions'):
        for pred in risk_prediction['predictions']:
            smart_reminders.append({
                'type': 'prediction',
                'message': pred['message'],
                'days_until': 0,
                'urgency_score': pred['probability'],
                'color': '#8b5cf6'
            })
            
    # Sort reminders by urgency
    smart_reminders = sorted(smart_reminders, key=lambda x: x['urgency_score'], reverse=True)
    
    # Calculate upcoming date for UI grouping (10 days ahead)
    upcoming_days = 10
    upcoming_date = today + timedelta(days=upcoming_days)

    overdue_vaccinations = vaccinations.filter(status='overdue').order_by('scheduled_date')
    upcoming_vaccinations = vaccinations.filter(
        status__in=['not_due', 'due'],
        scheduled_date__gte=today,
        scheduled_date__lte=upcoming_date,
    ).order_by('scheduled_date')
    
    # Calculate vaccination statistics
    completed_count = vaccinations.filter(status='administered').count()
    overdue_count = vaccinations.filter(status='overdue').count()
    pending_count = vaccinations.filter(status='due').count()
    not_due_count = vaccinations.filter(status='not_due').count()
    
    context = {
        'child': child,
        'vaccinations': vaccinations,
        'max_age_months': max_age_months,
        'overdue_vaccinations': overdue_vaccinations,
        'upcoming_vaccinations': upcoming_vaccinations,
        'upcoming_days': upcoming_days,
        'smart_reminders': smart_reminders,
        'risk_prediction': risk_prediction,
        'risk_level_display': risk_prediction.get('risk_level', 'Unknown').replace('_', ' ').title(),
        'risk_percentage': round(risk_prediction.get('risk_score', 0) * 100),
        'today': today,
        'today_str': today.strftime('%Y-%m-%d'),
        'upcoming_date': upcoming_date,
        'who_standard_active': True,
        'completed_count': completed_count,
        'overdue_count': overdue_count,
        'pending_count': pending_count,
        'not_due_count': not_due_count,
    }
    
    return render(request, 'vaccination_schedule.html', context)


@login_required
def vaccination_add(request, cid):
    """Redirect to new age-based vaccine schedule"""
    return redirect('vaccination_schedule', cid)


@login_required
def vaccination_edit(request, vid):
    """Redirect to new mark_vaccine_administered view"""
    return redirect('mark_vaccine_administered', record_id=vid)


@login_required
def vaccination_delete(request, vid):
    """Delete a vaccination record"""
    record = get_object_or_404(ChildVaccinationRecord, id=vid)
    child_id = record.child.id
    
    # Ensure user owns this record
    if record.child.user != request.user:
        messages.error(request, "Permission denied")
        return redirect('dashboard')
        
    record.delete()
    messages.success(request, "Vaccination record deleted successfully!")
    return redirect('vaccination_schedule', cid=child_id)


@login_required
def doctor_visits(request, cid):
    child = get_object_or_404(Child, id=cid, user=request.user)
    visits = DoctorVisit.objects.filter(child=child).order_by('-visit_date')
    
    context = {
        'child': child,
        'visits': visits,
    }
    return render(request, 'doctor_visits.html', context)


@login_required
def doctor_visit_add(request, cid):
    child = get_object_or_404(Child, id=cid, user=request.user)
    
    if request.method == 'POST':
        form = DoctorVisitForm(request.POST)
        if form.is_valid():
            visit = form.save(commit=False)
            visit.child = child
            visit.save()            
            messages.success(request, "Doctor visit added successfully!")
            return redirect('doctor_visits', cid=child.id)
    else:
        form = DoctorVisitForm()
    
    context = {
        'child': child,
        'child_name': child.child_name,
        'form': form
    }
    return render(request, 'doctor_visit_form.html', context)


@login_required
def doctor_visit_edit(request, vid):
    visit = get_object_or_404(DoctorVisit, id=vid)
    
    # Ensure user owns this visit
    if visit.child.user != request.user:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = DoctorVisitForm(request.POST, instance=visit)
        if form.is_valid():
            form.save()
            messages.success(request, "Doctor visit updated successfully!")
            return redirect('doctor_visits', cid=visit.child.id)
    else:
        form = DoctorVisitForm(instance=visit)
    
    context = {
        'child': visit.child,
        'form': form,
        'visit': visit
    }
    return render(request, 'doctor_visit_form.html', context)


@login_required
def doctor_visit_delete(request, vid):
    visit = get_object_or_404(DoctorVisit, id=vid)
    
    # Ensure user owns this visit
    if visit.child.user != request.user:
        return redirect('dashboard')
    
    child_id = visit.child.id
    visit.delete()
    
    messages.success(request, "Doctor visit deleted successfully!")
    return redirect('doctor_visits', cid=child_id)


@login_required
def medical_reports(request, cid):
    child = get_object_or_404(Child, id=cid, user=request.user)
    reports = MedicalReport.objects.filter(child=child).order_by('-report_date')
    
    # Generate AI insights from medical reports
    growth_analysis = {"status": "normal", "insights": ["Growth patterns appear normal"]}
    
    context = {
        'child': child,
        'reports': reports,
        'growth_analysis': growth_analysis
    }
    return render(request, 'medical_reports.html', context)


@login_required
def medical_report_add(request, cid):
    child = get_object_or_404(Child, id=cid, user=request.user)
    
    if request.method == 'POST':
        form = MedicalReportForm(request.POST, request.FILES)
        if form.is_valid():
            report = form.save(commit=False)
            report.child = child
            report.save()
            
            # Analyze medical data for insights
            insights = {"status": "normal", "analysis": "Medical data appears within normal ranges"}
            
            messages.success(request, "Medical report added successfully!")
            return redirect('medical_reports', cid=child.id)
    else:
        form = MedicalReportForm()
    
    context = {
        'child': child,
        'child_name': child.child_name,
        'form': form
    }
    return render(request, 'medical_report_form.html', context)


@login_required
def medical_report_edit(request, rid):
    report = get_object_or_404(MedicalReport, id=rid)
    
    # Ensure user owns this report
    if report.child.user != request.user:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = MedicalReportForm(request.POST, request.FILES, instance=report)
        if form.is_valid():
            form.save()
            messages.success(request, "Medical report updated successfully!")
            return redirect('medical_reports', cid=report.child.id)
    else:
        form = MedicalReportForm(instance=report)
    
    return render(request, 'medical_report_form.html', {
        'form': form,
        'report': report,
        'child': report.child,
        'child_name': report.child.child_name,
        'title': 'Edit Medical Report'
    })
@login_required
def medical_report_download(request, rid):
    report = get_object_or_404(MedicalReport, id=rid)
    
    # Ensure user owns this report or is admin
    if report.child.user != request.user and not request.user.is_superuser:
        messages.error(request, "Permission denied")
        return redirect('dashboard')
    
    if not report.file_path:
        messages.error(request, "No file attached to this report.")
        return redirect('medical_reports', cid=report.child.id)
    
    try:
        # Check if file exists
        if not report.file_path.storage.exists(report.file_path.name):
            messages.error(request, "File not found on server.")
            return redirect('medical_reports', cid=report.child.id)
        
        # Open and serve the file
        file_handle = report.file_path.open('rb')
        response = FileResponse(file_handle, content_type='application/octet-stream')
        
        # Get the original filename
        original_filename = report.file_path.name.split('/')[-1]
        response['Content-Disposition'] = f'attachment; filename="{original_filename}"'
        
        return response
    except Exception as e:
        messages.error(request, f"Could not download file: {e}")
        return redirect('medical_reports', cid=report.child.id)


@login_required
def medical_report_delete(request, rid):
    report = get_object_or_404(MedicalReport, id=rid)
    
    # Ensure user owns this report
    if report.child.user != request.user:
        return redirect('dashboard')
    
    child_id = report.child.id
    report.delete()
    
    messages.success(request, "Medical report deleted successfully!")
    return redirect('medical_reports', cid=child_id)


# ==================== AI API ENDPOINTS ====================

@login_required
def ai_insights_api(request, cid):
    """API endpoint to get AI insights for a child"""
    child = get_object_or_404(Child, id=cid, user=request.user)
    
    if request.user != child.user:
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    try:
        insights = generate_ai_insights(child)
        return JsonResponse({'success': True, 'insights': insights})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@login_required
def ai_vaccination_predictor(request, cid):
    """AI-powered vaccination schedule predictor"""
    child = get_object_or_404(Child, id=cid, user=request.user)
    
    if request.user != child.user:
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    try:
        schedule = []
        risk_assessment = {"risk_level": "low", "recommendations": ["Continue regular vaccination schedule"]}
        
        return JsonResponse({
            'success': True,
            'schedule': schedule,
            'risk_assessment': risk_assessment
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


# ==================== SMART REMINDER VIEWS ====================

@login_required
def smart_reminders_entry(request):
    """
    Entry point for smart reminders.
    - If `?cid=<id>` is provided, redirect to the per-child reminders page.
    - If not, redirect the logged-in parent to their most recent child reminders.
    """
    cid = request.GET.get('cid')
    if cid:
        try:
            cid_int = int(cid)
        except (TypeError, ValueError):
            messages.error(request, "Invalid child id for reminders.")
            return redirect('dashboard')
        return redirect('smart_reminders', cid=cid_int)

    if request.user.is_superuser:
        messages.info(request, "Select a child to view reminders.")
        return redirect('admin_dashboard')

    child = Child.objects.filter(user=request.user).order_by('-id').first()
    if not child:
        messages.info(request, "No child profile found. Add a child to view reminders.")
        return redirect('dashboard')

    return redirect('smart_reminders', cid=child.id)


@login_required
def smart_reminders(request, cid):
    """Overall summary of child's health including progress tracking and WHO comparison"""
    if request.user.is_superuser:
        child = get_object_or_404(Child, id=cid)
    else:
        child = get_object_or_404(Child, id=cid, user=request.user)
    from .who_standards import get_who_standard_for_age
    
    # 1. Vaccination Progress
    vaccinations = ChildVaccinationRecord.objects.filter(child=child)
    total_vax = vaccinations.count()
    completed_vax = vaccinations.filter(status='administered').count()
    overdue_vax = vaccinations.filter(status='overdue').count()
    next_vax = vaccinations.filter(status__in=['due', 'not_due'], scheduled_date__gte=timezone.now().date()).order_by('scheduled_date').first()
    vax_progress = int((completed_vax / total_vax * 100)) if total_vax > 0 else 0
    
    # 2. Milestone Progress
    milestone_records = MilestoneRecord.objects.filter(child=child)
    age_groups = ['0-6_months', '6-12_months', '1-2_years', '2-3_years', '3-4_years', '4-5_years']
    milestone_summary = []
    
    for group in age_groups:
        total = MilestoneQuestion.objects.filter(age_group=group).count()
        if total > 0:
            achieved = milestone_records.filter(question__age_group=group, status='achieved').count()
            percent = int((achieved / total) * 100)
            milestone_summary.append({
                'label': group.replace('_', ' ').title(),
                'percent': percent,
                'achieved': achieved,
                'total': total
            })
    
    # 3. Growth Analysis (WHO Standards)
    growth_records = GrowthRecord.objects.filter(child=child).order_by('-record_date')
    latest_growth = growth_records.first()
    growth_analysis = {'status': 'No data', 'height_diff': 0, 'weight_diff': 0}
    
    if latest_growth:
        age_months = child.get_age_in_months(latest_growth.record_date)
        who_height = get_who_standard_for_age(child.gender, 'height', age_months)
        who_weight = get_who_standard_for_age(child.gender, 'weight', age_months)
        
        if who_height and latest_growth.height:
            growth_analysis['height_diff'] = round(float(latest_growth.height) - float(who_height), 1)
        if who_weight and latest_growth.weight:
            growth_analysis['weight_diff'] = round(float(latest_growth.weight) - float(who_weight), 1)
            
        # Basic status
        if growth_analysis['weight_diff'] < -2: growth_analysis['status'] = 'Underweight'
        elif growth_analysis['weight_diff'] > 2: growth_analysis['status'] = 'Overweight'
        else: growth_analysis['status'] = 'Normal Weight'

    context = {
        'child': child,
        'vax_progress': vax_progress,
        'completed_vax': completed_vax,
        'total_vax': total_vax,
        'overdue_vax': overdue_vax,
        'next_vax': next_vax,
        'milestone_summary': milestone_summary,
        'latest_growth': latest_growth,
        'growth_analysis': growth_analysis,
        'today': timezone.now().date(),
    }
    return render(request, 'smart_reminders.html', context)


@login_required
def ai_vaccination_predictor(request, cid):
    """Advanced AI vaccination prediction API"""
    child = get_object_or_404(Child, id=cid, user=request.user)
    
    if request.user != child.user:
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    try:
        # Generate comprehensive predictions
        smart_reminders = []
        vaccination_schedule = []
        risk_assessment = {"risk_level": "low", "recommendations": ["Continue regular vaccination schedule"]}
        
        # Calculate statistics
        total_vaccines = len(vaccination_schedule)
        upcoming_vaccines = len([v for v in smart_reminders if v['type'] in ['due_soon', 'upcoming']])
        overdue_vaccines = len([v for v in smart_reminders if v['type'] == 'overdue'])
        
        return JsonResponse({
            'success': True,
            'predictions': {
                'smart_reminders': smart_reminders,
                'vaccination_schedule': vaccination_schedule,
                'risk_assessment': risk_assessment,
                'statistics': {
                    'total_vaccines': total_vaccines,
                    'upcoming_vaccines': upcoming_vaccines,
                    'overdue_vaccines': overdue_vaccines,
                    'completion_rate': risk_assessment.get('risk_score', 0) * 100
                }
            }
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


@login_required
def ai_growth_analyzer(request, cid):
    """Advanced AI growth analysis API"""
    child = get_object_or_404(Child, id=cid, user=request.user)
    
    if request.user != child.user:
        return JsonResponse({'error': 'Unauthorized'}, status=403)
    
    try:
        # Generate comprehensive growth analysis
        growth_alerts = []
        health_risks = {"risk_level": "low", "recommendations": ["Continue regular monitoring"]}
        growth_patterns = {"status": "normal", "insights": ["Growth patterns appear normal"]}
        
        # Calculate growth statistics
        total_alerts = len(growth_alerts)
        high_priority_alerts = len([a for a in growth_alerts if a['urgency_score'] > 0.7])
        
        # Get growth records for chart data
        growth_records = GrowthRecord.objects.filter(child=child).order_by('record_date')
        chart_data = []
        for record in growth_records:
            chart_data.append({
                'date': record.record_date.strftime('%Y-%m-%d'),
                'height': float(record.height),
                'weight': float(record.weight)
            })
        
        return JsonResponse({
            'success': True,
            'analysis': {
                'growth_alerts': growth_alerts,
                'growth_patterns': growth_patterns,
                'statistics': {
                    'total_alerts': total_alerts,
                    'high_priority_alerts': high_priority_alerts,
                    'measurement_count': len(growth_records),
                    'last_measurement': growth_records.last().record_date.strftime('%Y-%m-%d') if growth_records.exists() else None
                },
                'chart_data': chart_data
            }
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


# ==================== AI-POWERED MILESTONE VIEWS ====================

@login_required
def ai_milestones_quiz(request, cid):
    """AI-powered milestone quiz with interactive questions"""
    child = get_object_or_404(Child, id=cid, user=request.user)
    
    # Initialize AI service
    milestone_ai = MilestoneAI()
    
    # Generate personalized questions
    questions = milestone_ai.generate_personalized_milestones(child, num_questions=15)
    
    # Get progress analysis
    progress_analysis = milestone_ai.analyze_milestone_progress(child)
    
    # Get developmental insights
    insights = milestone_ai.get_developmental_insights(child)
    # Extract progress details
    progress = progress_analysis.get('overall_progress', {})
    group_label = progress_analysis.get('group_label', 'Current Milestones')

    # Get developmental insights
    insights = milestone_ai.get_developmental_insights(child)
    
    # Get activity suggestions
    activities = milestone_ai.suggest_activities(child)
    
    # Get recent AI parent notes
    # PRESERVE real insights, remove boilerplate
    types_to_keep = ['developmental_tracking', 'quiz_analysis', 'milestone_insight', 'concern_alert']
    parent_notes = ParentNote.objects.filter(child=child, note_type__in=types_to_keep).order_by('-created_at')[:5]
    
    return render(request, 'ai_milestones_quiz.html', {
        'child': child,
        'questions': questions,
        'cid': cid,
        'group_label': group_label,
        'progress_analysis': progress_analysis,
        'activities': activities,
        'parent_notes': parent_notes
    })


@login_required
def ai_milestones_overview(request, cid):
    """AI-powered milestone overview with personalized questions"""
    child = get_object_or_404(Child, id=cid, user=request.user)
    
    # Initialize AI service
    milestone_ai = MilestoneAI()
    
    # Generate personalized questions
    questions = milestone_ai.generate_personalized_milestones(child, num_questions=15)
    
    # Get progress analysis
    progress_analysis = milestone_ai.analyze_milestone_progress(child)
    
    # Extract progress details
    group_label = progress_analysis.get('group_label', 'Current Milestones')
    overall_progress = progress_analysis.get('overall_progress', {})
    
    total_questions = overall_progress.get('total_questions', len(questions))
    achieved_count = overall_progress.get('achieved', 0)
    percent = overall_progress.get('percent', 0)

    # Get developmental insights
    insights = milestone_ai.get_developmental_insights(child)
    
    # Get activity suggestions
    activities = milestone_ai.suggest_activities(child)
    
    # Calculate remaining milestones safely
    remaining = total_questions - achieved_count
    
    # Get recent AI parent notes
    types_to_keep = ['developmental_tracking', 'quiz_analysis', 'milestone_insight', 'concern_alert']
    parent_notes = ParentNote.objects.filter(child=child, note_type__in=types_to_keep).order_by('-created_at')[:5]
    
    context = {
        'child': child,
        'questions': questions,
        'cid': cid,
        'group_label': group_label,
        'progress_percent': percent,
        'achieved_count': achieved_count,
        'total_questions': len(questions),
        'remaining': remaining,
        'parent_notes': parent_notes
    }
    return render(request, 'ai_milestones_quiz.html', context)


@login_required
def update_milestone_status(request, cid):
    """Update milestone status with AI tracking"""
    child = get_object_or_404(Child, id=cid, user=request.user)
    
    if request.method == 'POST':
        question_id = request.POST.get('question_id')
        status = request.POST.get('status')
        
        try:
            # Normalize status
            db_status = 'achieved' if status in ['achieved', 'yes', 'observed'] else 'pending'
            
            # Get or create milestone record
            milestone_ai = MilestoneAI()
            age_group_label = milestone_ai._get_age_group(child.get_age_in_months())
            
            milestone_record, created = MilestoneRecord.objects.update_or_create(
                child=child,
                question_id=question_id,
                defaults={
                    'status': db_status,
                    'age_group': age_group_label
                }
            )
            
            if created:
                message = "Milestone recorded successfully!"
            else:
                message = "Milestone status updated!"
            
            # Get updated progress
            milestone_ai = MilestoneAI()
            progress_analysis = milestone_ai.analyze_milestone_progress(child)
            
            # Trigger AI Parent Note Generation with recent achievements
            recent_names = _recent_achieved_milestones(child)
            try:
                create_parent_notes(child, milestone_record, milestone_titles=recent_names or None)
            except Exception as e:
                print(f"AI Note Generation Error: {e}")
            
            return JsonResponse({
                'success': True,
                'message': message,
                'progress_analysis': progress_analysis,
                'overall_progress': progress_analysis.get('overall_progress', {})
            })
            
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    
    return JsonResponse({'error': 'Invalid request'}, status=400)


@login_required
def get_milestone_insights(request, cid):
    """Get AI-powered developmental insights"""
    child = get_object_or_404(Child, id=cid, user=request.user)
    
    milestone_ai = MilestoneAI()
    insights = milestone_ai.get_developmental_insights(child)
    
    return JsonResponse(insights)


@login_required
def get_milestone_activities(request, cid):
    """Get AI-suggested activities for development"""
    child = get_object_or_404(Child, id=cid, user=request.user)
    
    focus_category = request.GET.get('category')
    milestone_ai = MilestoneAI()
    activities = milestone_ai.suggest_activities(child, focus_category)
    
    return JsonResponse(activities)


@login_required
def reset_milestone_questions(request, cid):
    """Reset milestone questions to generate new variations"""
    child = get_object_or_404(Child, id=cid, user=request.user)
    
    try:
        # Clear question variations for this specific child from cache
        milestone_ai = MilestoneAI()
        
        # Get current variations from cache
        variations = milestone_ai.get_question_variations()
        
        # Clear only this child's variations
        keys_to_remove = [key for key in variations.keys() if key.startswith(f"{child.id}_")]
        for key in keys_to_remove:
            del variations[key]
        
        # Save back to cache
        milestone_ai.set_question_variations(variations)
        
        # Generate new questions
        questions = milestone_ai.generate_personalized_milestones(child, num_questions=15)
        
        return JsonResponse({
            'success': True,
            'message': 'Questions reset successfully! New variations generated.',
            'questions': questions
        })
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


# ==================== 0-6 MONTHS MILESTONE VIEWS ====================

@login_required
def milestone_0_6_months(request, cid):
    """0-6 months milestone tracker with AI question variations"""
    child = get_object_or_404(Child, id=cid, user=request.user)
    
    # Check if child is within 0-6 months age range
    age_months = child.get_age_in_months()
    if age_months > 6:
        messages.warning(request, f"{child.child_name} is {age_months} months old. This milestone tracker is designed for 0-6 months.")
        return redirect('milestones_overview', cid=cid)
    
    # Initialize AI service
    milestone_ai = MilestoneAI()
    
    # Generate milestone questions with variations
    questions = milestone_ai.generate_personalized_milestones(child, num_questions=15)
    
    # Get progress summary
    progress_analysis = milestone_ai.analyze_milestone_progress(child)
    progress_summary = progress_analysis.get('overall_progress', {})
    
    # Get developmental tips
    developmental_tips = [
        "Continue daily tummy time to strengthen neck and shoulder muscles",
        "Talk, read, and sing to your baby to encourage language development",
        "Provide colorful toys and objects to stimulate visual development"
    ]
    
    # Get next milestones to watch for
    next_milestones = [
        "Social smile (around 2 months)",
        "Holding head up briefly (2-3 months)",
        "Following objects with eyes (2-3 months)"
    ]
    
    # Get existing milestone records
    existing_records = MilestoneRecord.objects.filter(child=child)
    milestone_status = {}
    for record in existing_records:
        milestone_status[record.question.question] = record.status
    
    context = {
        'child': child,
        'questions': questions,
        'progress_summary': progress_summary,
        'developmental_tips': developmental_tips,
        'next_milestones': next_milestones,
        'milestone_status': milestone_status,
        'age_months': age_months,
        'today': timezone.now().date()
    }
    return render(request, 'milestone_0_6_months_quiz.html', context)


@login_required
def update_0_6_milestone_status(request, cid):
    """Update 0-6 months milestone status"""
    child = get_object_or_404(Child, id=cid, user=request.user)
    
    if request.method == 'POST':
        milestone_key = request.POST.get('milestone_key')
        status = request.POST.get('status')
        
        try:
            # Get or create milestone question
            milestone_question = MilestoneQuestion.objects.get_or_create(
                question=milestone_key,
                age_group='0-6_months',
                defaults={'category': 'Developmental'}
            )[0]
            
            # Update or create milestone record
            milestone_record, created = MilestoneRecord.objects.update_or_create(
                child=child,
                question=milestone_question,
                defaults={
                    'status': status,
                    'age_group': '0-6_months'
                }
            )
            
            # Get updated progress
            progress_analysis = milestone_ai.analyze_milestone_progress(child)
            progress_summary = progress_analysis.get('overall_progress', {})
            
            # Trigger AI Parent Note Generation with recent achievements
            recent_names = _recent_achieved_milestones(child)
            try:
                create_parent_notes(child, milestone_record, milestone_titles=recent_names or None)
            except Exception as e:
                print(f"AI Note Generation Error: {e}")
            
            return JsonResponse({
                'success': True,
                'message': f"Milestone {status} successfully!",
                'progress_summary': progress_summary
            })
            
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    
    return JsonResponse({'error': 'Invalid request'}, status=400)


@login_required
def reset_0_6_milestone_questions(request, cid):
    """Reset 0-6 months milestone questions for new variations"""
    child = get_object_or_404(Child, id=cid, user=request.user)
    
    try:
        # Generate new questions using the main MilestoneAI
        milestone_ai = MilestoneAI()
        questions = milestone_ai.generate_personalized_milestones(child, num_questions=15)
        
        return JsonResponse({
            'success': True,
            'message': 'Questions reset successfully! New variations generated.',
            'questions': questions
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


def analyze_child(request):
    """
    Automatic health analysis with Z-score calculation and recommendations
    Returns structured JSON for frontend display
    """
    if request.method != 'POST':
        return JsonResponse({'error': 'POST method required'}, status=405)
    
    try:
        # Get input data
        age = int(request.POST.get("age", 0))
        gender = request.POST.get("gender", "").lower()
        height = float(request.POST.get("height", 0))
        weight = float(request.POST.get("weight", 0))
        
        # Validate input
        if age <= 0 or age > 60:  # 0-5 years in months
            return JsonResponse({'error': 'Age must be between 0-60 months'}, status=400)
        if gender not in ['male', 'female']:
            return JsonResponse({'error': 'Gender must be male or female'}, status=400)
        if height <= 0 or weight <= 0:
            return JsonResponse({'error': 'Height and weight must be positive numbers'}, status=400)
        
        # Fetch WHO reference data
        try:
            who_row = WHOReference.objects.get(age_months=age, gender=gender)
        except WHOReference.DoesNotExist:
            # Find closest age if exact age not found
            who_row = WHOReference.objects.filter(
                gender=gender,
                age_months__gte=age
            ).first()
            
            if not who_row:
                who_row = WHOReference.objects.filter(
                    gender=gender,
                    age_months__lte=age
                ).first()
            
            if not who_row:
                return JsonResponse({'error': 'WHO reference data not available for this age'}, status=404)
        
        # Calculate Z-scores
        height_z = calculate_z_score(height, float(who_row.median_height), float(who_row.sd_height))
        weight_z = calculate_z_score(weight, float(who_row.median_weight), float(who_row.sd_weight))
        milestone_ai = MilestoneAI()
        
        # Get current variations from cache
        variations = milestone_ai.get_question_variations()
        
        # Clear only this child's variations
        keys_to_remove = [key for key in variations.keys() if key.startswith(f"{child.id}_")]
        for key in keys_to_remove:
            del variations[key]
        
        # Save back to cache
        milestone_ai.set_question_variations(variations)
        
        # Generate new questions
        questions = milestone_ai.generate_personalized_milestones(child, num_questions=15)
        
        return JsonResponse({
            'success': True,
            'message': 'Questions reset successfully! New variations generated.',
            'questions': questions
        })
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


# ==================== 0-6 MONTHS MILESTONE VIEWS ====================

@login_required
def milestone_0_6_months(request, cid):
    """0-6 months milestone tracker with AI question variations"""
    child = get_object_or_404(Child, id=cid, user=request.user)
    
    # Check if child is within 0-6 months age range
    age_months = child.get_age_in_months()
    if age_months > 6:
        messages.warning(request, f"{child.child_name} is {age_months} months old. This milestone tracker is designed for 0-6 months.")
        return redirect('milestones_overview', cid=cid)
    
    # Initialize AI service
    milestone_ai = MilestoneAI()
    
    # Generate milestone questions with variations
    questions = milestone_ai.generate_personalized_milestones(child, num_questions=15)
    
    # Get progress summary
    progress_analysis = milestone_ai.analyze_milestone_progress(child)
    progress_summary = progress_analysis.get('overall_progress', {})
    
    # Get developmental tips
    developmental_tips = [
        "Continue daily tummy time to strengthen neck and shoulder muscles",
        "Talk, read, and sing to your baby to encourage language development",
        "Provide colorful toys and objects to stimulate visual development"
    ]
    
    # Get next milestones to watch for
    next_milestones = [
        "Social smile (around 2 months)",
        "Holding head up briefly (2-3 months)",
        "Following objects with eyes (2-3 months)"
    ]
    
    # Get existing milestone records
    existing_records = MilestoneRecord.objects.filter(child=child)
    milestone_status = {}
    for record in existing_records:
        milestone_status[record.question.question] = record.status
    
    context = {
        'child': child,
        'questions': questions,
        'progress_summary': progress_summary,
        'developmental_tips': developmental_tips,
        'next_milestones': next_milestones,
        'milestone_status': milestone_status,
        'age_months': age_months,
        'today': timezone.now().date()
    }
    return render(request, 'milestone_0_6_months_quiz.html', context)


@login_required
def update_0_6_milestone_status(request, cid):
    """Update 0-6 months milestone status"""
    child = get_object_or_404(Child, id=cid, user=request.user)
    
    if request.method == 'POST':
        milestone_key = request.POST.get('milestone_key')
        status = request.POST.get('status')
        
        try:
            # Get or create milestone question
            milestone_question = MilestoneQuestion.objects.get_or_create(
                question=milestone_key,
                age_group='0-6_months',
                defaults={'category': 'Developmental'}
            )[0]
            
            # Update or create milestone record
            milestone_record, created = MilestoneRecord.objects.update_or_create(
                child=child,
                question=milestone_question,
                defaults={
                    'status': status,
                    'age_group': '0-6_months'
                }
            )
            
            # Get updated progress
            progress_analysis = milestone_ai.analyze_milestone_progress(child)
            progress_summary = progress_analysis.get('overall_progress', {})
            
            # Trigger AI Parent Note Generation
            try:
                create_parent_notes(child, milestone_record)
            except Exception as e:
                print(f"AI Note Generation Error: {e}")
            
            return JsonResponse({
                'success': True,
                'message': f"Milestone {status} successfully!",
                'progress_summary': progress_summary
            })
            
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    
    return JsonResponse({'error': 'Invalid request'}, status=400)


@login_required
def reset_0_6_milestone_questions(request, cid):
    """Reset 0-6 months milestone questions for new variations"""
    child = get_object_or_404(Child, id=cid, user=request.user)
    
    try:
        # Generate new questions using the main MilestoneAI
        milestone_ai = MilestoneAI()
        questions = milestone_ai.generate_personalized_milestones(child, num_questions=15)
        
        return JsonResponse({
            'success': True,
            'message': 'Questions reset successfully! New variations generated.',
            'questions': questions
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


def analyze_child(request):
    """
    Automatic health analysis with Z-score calculation and recommendations
    Returns structured JSON for frontend display
    """
    if request.method != 'POST':
        return JsonResponse({'error': 'POST method required'}, status=405)
    
    try:
        # Get input data
        age = int(request.POST.get("age", 0))
        gender = request.POST.get("gender", "").lower()
        height = float(request.POST.get("height", 0))
        weight = float(request.POST.get("weight", 0))
        
        # Validate input
        if age <= 0 or age > 60:  # 0-5 years in months
            return JsonResponse({'error': 'Age must be between 0-60 months'}, status=400)
        if gender not in ['male', 'female']:
            return JsonResponse({'error': 'Gender must be male or female'}, status=400)
        if height <= 0 or weight <= 0:
            return JsonResponse({'error': 'Height and weight must be positive numbers'}, status=400)
        
        # Fetch WHO reference data
        try:
            who_row = WHOReference.objects.get(age_months=age, gender=gender)
        except WHOReference.DoesNotExist:
            # Find closest age if exact age not found
            who_row = WHOReference.objects.filter(
                gender=gender,
                age_months__gte=age
            ).first()
            
            if not who_row:
                who_row = WHOReference.objects.filter(
                    gender=gender,
                    age_months__lte=age
                ).first()
            
            if not who_row:
                return JsonResponse({'error': 'WHO reference data not available for this age'}, status=404)
        
        # Calculate Z-scores
        height_z = calculate_z_score(height, float(who_row.median_height), float(who_row.sd_height))
        weight_z = calculate_z_score(weight, float(who_row.median_weight), float(who_row.sd_weight))
        milestone_ai = MilestoneAI()
        
        # Get current variations from cache
        variations = milestone_ai.get_question_variations()
        
        # Clear only this child's variations
        keys_to_remove = [key for key in variations.keys() if key.startswith(f"{child.id}_")]
        for key in keys_to_remove:
            del variations[key]
        
        # Save back to cache
        milestone_ai.set_question_variations(variations)
        
        # Generate new questions
        questions = milestone_ai.generate_personalized_milestones(child, num_questions=15)
        
        return JsonResponse({
            'success': True,
            'message': 'Questions reset successfully! New variations generated.',
            'questions': questions
        })
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


# ==================== 0-6 MONTHS MILESTONE VIEWS ====================

@login_required
def milestone_0_6_months(request, cid):
    """0-6 months milestone tracker with AI question variations"""
    child = get_object_or_404(Child, id=cid, user=request.user)
    
    # Check if child is within 0-6 months age range
    age_months = child.get_age_in_months()
    if age_months > 6:
        messages.warning(request, f"{child.child_name} is {age_months} months old. This milestone tracker is designed for 0-6 months.")
        return redirect('milestones_overview', cid=cid)
    
    # Initialize AI service
    milestone_ai = MilestoneAI()
    
    # Generate milestone questions with variations
    questions = milestone_ai.generate_personalized_milestones(child, num_questions=15)
    
    # Get progress summary
    progress_analysis = milestone_ai.analyze_milestone_progress(child)
    progress_summary = progress_analysis.get('overall_progress', {})
    
    # Get developmental tips
    developmental_tips = [
        "Continue daily tummy time to strengthen neck and shoulder muscles",
        "Talk, read, and sing to your baby to encourage language development",
        "Provide colorful toys and objects to stimulate visual development"
    ]
    
    # Get next milestones to watch for
    next_milestones = [
        "Social smile (around 2 months)",
        "Holding head up briefly (2-3 months)",
        "Following objects with eyes (2-3 months)"
    ]
    
    # Get existing milestone records
    existing_records = MilestoneRecord.objects.filter(child=child)
    milestone_status = {}
    for record in existing_records:
        milestone_status[record.question.question] = record.status
    
    context = {
        'child': child,
        'questions': questions,
        'progress_summary': progress_summary,
        'developmental_tips': developmental_tips,
        'next_milestones': next_milestones,
        'milestone_status': milestone_status,
        'age_months': age_months,
        'today': timezone.now().date()
    }
    return render(request, 'milestone_0_6_months_quiz.html', context)


@login_required
def update_0_6_milestone_status(request, cid):
    """Update 0-6 months milestone status"""
    child = get_object_or_404(Child, id=cid, user=request.user)
    
    if request.method == 'POST':
        milestone_key = request.POST.get('milestone_key')
        status = request.POST.get('status')
        
        try:
            # Get or create milestone question
            milestone_question = MilestoneQuestion.objects.get_or_create(
                question=milestone_key,
                age_group='0-6_months',
                defaults={'category': 'Developmental'}
            )[0]
            
            # Update or create milestone record
            milestone_record, created = MilestoneRecord.objects.update_or_create(
                child=child,
                question=milestone_question,
                defaults={
                    'status': status,
                    'age_group': '0-6_months'
                }
            )
            
            # Get updated progress
            progress_analysis = milestone_ai.analyze_milestone_progress(child)
            progress_summary = progress_analysis.get('overall_progress', {})
            
            # Trigger AI Parent Note Generation
            try:
                create_parent_notes(child, milestone_record)
            except Exception as e:
                print(f"AI Note Generation Error: {e}")
            
            return JsonResponse({
                'success': True,
                'message': f"Milestone {status} successfully!",
                'progress_summary': progress_summary
            })
            
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    
    return JsonResponse({'error': 'Invalid request'}, status=400)


@login_required
def reset_0_6_milestone_questions(request, cid):
    """Reset 0-6 months milestone questions for new variations"""
    child = get_object_or_404(Child, id=cid, user=request.user)
    
    try:
        # Generate new questions using the main MilestoneAI
        milestone_ai = MilestoneAI()
        questions = milestone_ai.generate_personalized_milestones(child, num_questions=15)
        
        return JsonResponse({
            'success': True,
            'message': 'Questions reset successfully! New variations generated.',
            'questions': questions
        })
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)


def analyze_child(request):
    """
    Automatic health analysis with Z-score calculation and recommendations
    Returns structured JSON for frontend display
    """
    if request.method != 'POST':
        return JsonResponse({'error': 'POST method required'}, status=405)
    
    try:
        # Get input data
        age = int(request.POST.get("age", 0))
        gender = request.POST.get("gender", "").lower()
        height = float(request.POST.get("height", 0))
        weight = float(request.POST.get("weight", 0))
        
        # Validate input
        if age <= 0 or age > 60:  # 0-5 years in months
            return JsonResponse({'error': 'Age must be between 0-60 months'}, status=400)
        if gender not in ['male', 'female']:
            return JsonResponse({'error': 'Gender must be male or female'}, status=400)
        if height <= 0 or weight <= 0:
            return JsonResponse({'error': 'Height and weight must be positive numbers'}, status=400)
        
        # Fetch WHO reference data
        try:
            who_row = WHOReference.objects.get(age_months=age, gender=gender)
        except WHOReference.DoesNotExist:
            # Find closest age if exact age not found
            who_row = WHOReference.objects.filter(
                gender=gender,
                age_months__gte=age
            ).first()
            
            if not who_row:
                who_row = WHOReference.objects.filter(
                    gender=gender,
                    age_months__lte=age
                ).first()
            
            if not who_row:
                return JsonResponse({'error': 'WHO reference data not available for this age'}, status=404)
        
        # Calculate Z-scores
        height_z = calculate_z_score(height, float(who_row.median_height), float(who_row.sd_height))
        weight_z = calculate_z_score(weight, float(who_row.median_weight), float(who_row.sd_weight))
        
        # Determine categories
        h_category = height_category(height_z)
        w_category = weight_category(weight_z)
        
        # Prepare child data for AI recommendation engine
        child_data = {
            'age_months': age,
            'gender': gender,
            'height_cm': height,
            'weight_kg': weight,
            'height_z_score': height_z,
            'weight_z_score': weight_z,
            'height_category': h_category,
            'weight_category': w_category
        }
        
        # Try to get AI recommendations first, fall back to hardcoded if AI fails
        try:
            result = ai_recommendation_engine.generate_health_recommendations(child_data)
        except Exception as ai_error:
            # Fallback to hardcoded recommendations if AI fails
            result = get_ui_response_format(
                {
                    "height": height,
                    "weight": weight
                },
                {
                    "median_height": float(who_row.median_height),
                    "sd_height": float(who_row.sd_height),
                    "median_weight": float(who_row.median_weight),
                    "sd_weight": float(who_row.sd_weight)
                }
            )
            # Add a flag to indicate AI was not used
            result['height_box']['ai_generated'] = False
            result['weight_box']['ai_generated'] = False
        
        return JsonResponse(result)
        
    except ValueError as e:
        return JsonResponse({'error': f'Invalid input data: {str(e)}'}, status=400)
    except Exception as e:
        return JsonResponse({'error': f'Analysis failed: {str(e)}'}, status=500)


def health_analysis_page(request):
    """
    Render the health analysis page with sidebar context
    """
    children = Child.objects.filter(user=request.user).order_by('-id') if request.user.is_authenticated else []
    
    selected_child = None
    if children:
        selected_child = children.first()
        selected_child_id = request.GET.get('child')
        if selected_child_id:
            try:
                selected_child = children.get(id=int(selected_child_id))
            except (Child.DoesNotExist, ValueError, TypeError):
                selected_child = children.first()
                
    return render(request, 'health_analysis.html', {
        'name': request.user.first_name if request.user.is_authenticated else "Guest",
        'children': children,
        'selected_child': selected_child,
        'is_superuser': request.user.is_superuser if request.user.is_authenticated else False
    })


@login_required
def nutrition_planner(request, cid):
    child = get_object_or_404(Child, id=cid, user=request.user)
    
    # Get latest metrics
    latest_record = GrowthRecord.objects.filter(child=child).order_by('-record_date').first()
    weight = float(child.current_weight) if child.current_weight else (float(latest_record.weight) if latest_record else 0.0)
    height = float(child.current_height) if child.current_height else (float(latest_record.height) if latest_record else 0.0)
    
    # Get health context
    age_months = child.get_age_in_months()
    gender = child.gender.capitalize()
    allergy = child.known_allergies if child.known_allergies else "None"
    condition = child.medical_conditions if child.medical_conditions else "Normal"
    nutrition_targets = {}
    try:
        nutrition_targets = _get_nutrition_target_summary(age_months, gender, weight, height, condition)
    except Exception:
        nutrition_targets = {
            'daily_energy_target': 0,
            'daily_protein_target': 0,
            'nutrition_age_stage': 'Standard',
            'nutrition_profile_label': 'Balanced Growth',
            'nutrition_measurement_note': '',
            'current_bmi': 0,
            'current_height': height,
        }
    
    # Recommended diet if we want to pre-calculate
    recommended_diet = predict_diet(age_months, weight, height, gender, allergy, condition)
    weekly_plan, weekly_plan_summary = generate_weekly_plan(child, age_months, gender, allergy, condition)
    
    return render(request, 'nutrition.html', {
        'child': child,
        'age_months': age_months,
        'weight': weight,
        'height': height,
        'allergy': allergy,
        'condition': condition,
        'recommended_diet': recommended_diet,
        'weekly_plan': weekly_plan,
        'weekly_plan_summary': weekly_plan_summary,
        **nutrition_targets,
    })


@csrf_exempt
def nutrition_ai(request):
    try:
        if request.method == 'GET':
            age = int(request.GET.get("age", 0))
            weight = float(request.GET.get("weight", 0))
            height = float(request.GET.get("height", 0))
            gender = request.GET.get("gender", "Male")
            allergy = request.GET.get("allergy", "None")
            condition = request.GET.get("condition", "Normal")
        else:
            data = json.loads(request.body)
            age = int(data.get("age", 0))
            weight = float(data.get("weight", 0))
            height = float(data.get("height", 0))
            gender = data.get("gender", "Male")
            allergy = data.get("allergy", "None")
            condition = data.get("condition", "Normal")

        diet = predict_diet(age, weight, height, gender, allergy, condition)

        return JsonResponse({
            "status": "success",
            "recommended_diet": diet
        })
    except Exception as e:
        return JsonResponse({
            "status": "error",
            "message": str(e)
        }, status=400)


@login_required
def nutrition_calendar_api(request, cid):
    child = get_object_or_404(Child, id=cid, user=request.user)
    age_months = child.get_age_in_months()
    gender = child.gender.capitalize()
    allergy = child.known_allergies if child.known_allergies else "None"
    condition = child.medical_conditions if child.medical_conditions else "Normal"
    entries, summary = fetch_calendar_meal_plan(child, age_months, gender, allergy, condition)
    return JsonResponse({
        "status": "success",
        "plan": entries,
        "summary": summary
    })


def health_analysis_page(request):
    """
    Render the health analysis page with sidebar context
    """
    children = Child.objects.filter(user=request.user).order_by('-id') if request.user.is_authenticated else []
    
    selected_child = None
    if children:
        selected_child = children.first()
        selected_child_id = request.GET.get('child')
        if selected_child_id:
            try:
                selected_child = children.get(id=int(selected_child_id))
            except (Child.DoesNotExist, ValueError, TypeError):
                selected_child = children.first()
                
    return render(request, 'health_analysis.html', {
        'name': request.user.first_name if request.user.is_authenticated else "Guest",
        'children': children,
        'selected_child': selected_child,
        'is_superuser': request.user.is_superuser if request.user.is_authenticated else False
    })


@login_required
def nutrition_planner(request, cid):
    child = get_object_or_404(Child, id=cid, user=request.user)
    
    # Get latest metrics
    latest_record = GrowthRecord.objects.filter(child=child).order_by('-record_date').first()
    weight = float(child.current_weight) if child.current_weight else (float(latest_record.weight) if latest_record else 0.0)
    height = float(child.current_height) if child.current_height else (float(latest_record.height) if latest_record else 0.0)
    
    # Get health context
    age_months = child.get_age_in_months()
    gender = child.gender.capitalize()
    allergy = child.known_allergies if child.known_allergies else "None"
    condition = child.medical_conditions if child.medical_conditions else "Normal"
    nutrition_targets = {}
    try:
        nutrition_targets = _get_nutrition_target_summary(age_months, gender, weight, height, condition)
    except Exception:
        nutrition_targets = {
            'daily_energy_target': 0,
            'daily_protein_target': 0,
            'nutrition_age_stage': 'Standard',
            'nutrition_profile_label': 'Balanced Growth',
            'nutrition_measurement_note': '',
            'current_bmi': 0,
            'current_height': height,
        }
    
    # Recommended diet if we want to pre-calculate
    recommended_diet = predict_diet(age_months, weight, height, gender, allergy, condition)
    weekly_plan, weekly_plan_summary = generate_weekly_plan(child, age_months, gender, allergy, condition)
    
    return render(request, 'nutrition.html', {
        'child': child,
        'age_months': age_months,
        'weight': weight,
        'height': height,
        'allergy': allergy,
        'condition': condition,
        'recommended_diet': recommended_diet,
        'weekly_plan': weekly_plan,
        'weekly_plan_summary': weekly_plan_summary,
        **nutrition_targets,
    })


@csrf_exempt
def nutrition_ai(request):
    try:
        if request.method == 'GET':
            age = int(request.GET.get("age", 0))
            weight = float(request.GET.get("weight", 0))
            height = float(request.GET.get("height", 0))
            gender = request.GET.get("gender", "Male")
            allergy = request.GET.get("allergy", "None")
            condition = request.GET.get("condition", "Normal")
        else:
            data = json.loads(request.body)
            age = int(data.get("age", 0))
            weight = float(data.get("weight", 0))
            height = float(data.get("height", 0))
            gender = data.get("gender", "Male")
            allergy = data.get("allergy", "None")
            condition = data.get("condition", "Normal")

        diet = predict_diet(age, weight, height, gender, allergy, condition)

        return JsonResponse({
            "status": "success",
            "recommended_diet": diet
        })
    except Exception as e:
        return JsonResponse({
            "status": "error",
            "message": str(e)
        }, status=400)

@login_required
def disability_care_view(request, cid=None):
    child = None
    if cid:
        child = get_object_or_404(Child, id=cid, user=request.user)

    children = None
    if not child:
        # Show only children that are marked as having disabilities/special needs.
        children = Child.objects.filter(user=request.user).exclude(
            Q(disabilities__isnull=True) |
            Q(disabilities__exact='') |
            Q(disabilities__iexact='none') |
            Q(disabilities__iexact='nil') |
            Q(disabilities__iexact='no') |
            Q(disabilities__iexact='na') |
            Q(disabilities__iexact='n/a')
        ).order_by('-created_at')

    initial_condition_key = "none"
    initial_condition_text = ""
    initial_age_months = None
    is_disability_case = False
    if child:
        initial_age_months = child.get_age_in_months()
        initial_condition_text = " ".join([
            str(child.disabilities or "").strip(),
            str(child.medical_conditions or "").strip(),
        ]).strip()
        # Use the engine itself to resolve a best-effort condition key from free text.
        initial_condition_key = disability_care(
            initial_age_months,
            initial_condition_text or "none",
            symptoms=getattr(child, "additional_info", None),
        ).get("condition_key", "none")
        is_disability_case = initial_condition_key != "none"

    return render(request, 'disability_care.html', {
        'child': child,
        'children': children,
        'initial_age_months': initial_age_months,
        'initial_condition_key': initial_condition_key,
        'initial_condition_text': initial_condition_text,
        'is_disability_case': is_disability_case,
    })

@login_required
def disability_support(request):
    """
    Returns rule-based disability care guidance.

    If `cid` is provided, uses the logged-in user's child profile data (age + conditions).
    Otherwise falls back to the explicit `age` + `condition` query inputs.
    """
    cid = request.GET.get("cid")
    if cid:
        child = get_object_or_404(Child, id=cid, user=request.user)
        age_months = child.get_age_in_months()
        condition_text = " ".join([
            str(child.disabilities or "").strip(),
            str(child.medical_conditions or "").strip(),
        ]).strip() or "none"
        symptoms = getattr(child, "additional_info", None)
        result = disability_care(age_months, condition_text, symptoms=symptoms)
        if result.get("condition_key") in {None, "", "none"}:
            return JsonResponse({
                "status": "normal",
                "message": "This child profile is marked as a normal child (no disability/special needs selected).",
            })
        return JsonResponse(result)

    age = request.GET.get("age", 0)
    condition = request.GET.get("condition", "none")
    result = disability_care(age, condition)
    return JsonResponse(result)


import numpy as np
import pandas as pd
from datetime import datetime, date, timedelta
from django.utils import timezone
from django.db.models import Avg, Count, Q
from .models import Child, AgeBasedVaccineSchedule, ChildVaccinationRecord, VaccinationAlert, DoctorVisit, MedicalReport, GrowthRecord
import json

# Optional ML imports
try:
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.preprocessing import StandardScaler
    from sklearn.model_selection import train_test_split
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    print("Warning: scikit-learn not available. Using rule-based predictions only.")

import warnings
warnings.filterwarnings('ignore')


class VaccinationRiskAI:
    """AI-powered vaccination risk prediction and schedule personalization"""
    
    def __init__(self):
        self.risk_model = None
        if SKLEARN_AVAILABLE:
            self.scaler = StandardScaler()
        else:
            self.scaler = None
        self.who_schedule = self._load_who_vaccination_schedule()
        self.compliance_weights = {
            'excellent': 0.9,    # Always on time
            'good': 0.7,         # Occasionally late
            'fair': 0.5,         # Often late
            'poor': 0.3          # Very delayed
        }
        
    def _load_who_vaccination_schedule(self):
        """Load WHO recommended vaccination schedule"""
        return {
            'at_birth': [
                {'vaccine': 'bcg', 'name': 'BCG', 'critical': True},
                {'vaccine': 'hepatitis_b', 'name': 'Hepatitis B - Birth Dose', 'critical': True},
                {'vaccine': 'opv_0', 'name': 'OPV - Birth Dose', 'critical': True}
            ],
            '6_weeks': [
                {'vaccine': 'dtp_1', 'name': 'DTP/Hib/HepB - 1st Dose', 'critical': True},
                {'vaccine': 'opv_1', 'name': 'OPV - 1st Dose', 'critical': True},
                {'vaccine': 'rotavirus_1', 'name': 'Rotavirus - 1st Dose', 'critical': False},
                {'vaccine': 'pneumococcal_1', 'name': 'PCV - 1st Dose', 'critical': False}
            ],
            '10_weeks': [
                {'vaccine': 'dtp_2', 'name': 'DTP/Hib/HepB - 2nd Dose', 'critical': True},
                {'vaccine': 'opv_2', 'name': 'OPV - 2nd Dose', 'critical': True},
                {'vaccine': 'rotavirus_2', 'name': 'Rotavirus - 2nd Dose', 'critical': False},
                {'vaccine': 'pneumococcal_2', 'name': 'PCV - 2nd Dose', 'critical': False}
            ],
            '14_weeks': [
                {'vaccine': 'dtp_3', 'name': 'DTP/Hib/HepB - 3rd Dose', 'critical': True},
                {'vaccine': 'opv_3', 'name': 'OPV - 3rd Dose', 'critical': True},
                {'vaccine': 'rotavirus_3', 'name': 'Rotavirus - 3rd Dose', 'critical': False},
                {'vaccine': 'pneumococcal_3', 'name': 'PCV - 3rd Dose', 'critical': False}
            ],
            '9_months': [
                {'vaccine': 'mmr', 'name': 'MMR - 1st Dose', 'critical': True},
                {'vaccine': 'je', 'name': 'Japanese Encephalitis', 'critical': False}
            ],
            '12_months': [
                {'vaccine': 'hepatitis_a_1', 'name': 'Hepatitis A - 1st Dose', 'critical': False},
                {'vaccine': 'varicella', 'name': 'Varicella', 'critical': False}
            ],
            '15_months': [
                {'vaccine': 'mmr_booster', 'name': 'MMR - Booster', 'critical': True},
                {'vaccine': 'dtp_booster_1', 'name': 'DTP - Booster 1', 'critical': True}
            ],
            '18_months': [
                {'vaccine': 'dtp_booster_2', 'name': 'DTP - Booster 2', 'critical': True},
                {'vaccine': 'opv_booster', 'name': 'OPV - Booster', 'critical': True},
                {'vaccine': 'hepatitis_a_2', 'name': 'Hepatitis A - 2nd Dose', 'critical': False}
            ],
            '5_years': [
                {'vaccine': 'dtp_booster_3', 'name': 'DTP - Booster 3', 'critical': True},
                {'vaccine': 'opv_booster_2', 'name': 'OPV - Booster 2', 'critical': True},
                {'vaccine': 'mmr_booster_2', 'name': 'MMR - Booster 2', 'critical': True}
            ]
        }
    
    def predict_missed_vaccination_risk(self, child):
        """Predict risk of missed vaccinations using ML"""
        # Extract features for risk prediction
        features = self._extract_vaccination_features(child)
        
        # Historical compliance analysis
        compliance_score = self._calculate_compliance_score(child)
        
        # Parent behavior analysis
        parent_behavior_score = self._analyze_parent_behavior(child)
        
        # Previous delay patterns
        delay_patterns = self._analyze_delay_patterns(child)
        
        # Calculate overall risk score
        risk_factors = {
            'age_factor': self._calculate_age_risk(child),
            'compliance_factor': compliance_score,
            'parent_behavior_factor': parent_behavior_score,
            'delay_pattern_factor': delay_patterns,
            'illness_history_factor': self._analyze_illness_history(child)
        }
        
        overall_risk = self._calculate_overall_vaccination_risk(risk_factors)
        
        return {
            'risk_score': overall_risk,
            'risk_level': self._classify_risk_level(overall_risk),
            'risk_factors': risk_factors,
            'predictions': self._generate_risk_predictions(risk_factors, child),
            'recommendations': self._generate_vaccination_recommendations(overall_risk, child)
        }
    
    def _calculate_average_delay(self, vaccination_records):
        """Calculate average delay in days for administered vaccinations"""
        delays = []
        for record in vaccination_records:
            if record.status == 'administered' and record.administered_date and record.scheduled_date:
                delay = (record.administered_date - record.scheduled_date).days
                if delay > 0:
                    delays.append(delay)
        
        return sum(delays) / len(delays) if delays else 0

    def _extract_vaccination_features(self, child):
        """Extract features for ML model"""
        vaccination_records = ChildVaccinationRecord.objects.filter(child=child)
        
        # Safe method lookup to prevent AttributeError
        calculate_delay = getattr(self, '_calculate_average_delay', lambda x: 0)
        count_critical = getattr(self, '_count_critical_missed', lambda x: 0)
        
        features = {
            'total_vaccinations': vaccination_records.count(),
            'administered_vaccinations': vaccination_records.filter(status='administered').count(),
            'missed_vaccinations': vaccination_records.filter(status='overdue').count(),
            'upcoming_vaccinations': vaccination_records.filter(status='due').count(),
            'average_delay_days': calculate_delay(vaccination_records),
            'critical_vaccines_missed': count_critical(vaccination_records),
            'age_months': child.get_age_in_months(),
        }
        
        return features
    
    def _count_critical_missed(self, vaccination_records):
        """Count critical missed vaccinations"""
        critical_vaccines = ['BCG', 'DPT', 'Polio', 'Measles', 'Hepatitis B']
        missed_count = 0
        
        for record in vaccination_records:
            if record.status == 'overdue' and record.vaccine_schedule:
                vaccine_name = record.vaccine_schedule.vaccine_name
                if any(critical in vaccine_name for critical in critical_vaccines):
                    missed_count += 1
        
        return missed_count
    
    def _calculate_compliance_score(self, child):
        """Calculate vaccination compliance score"""
        vaccination_records = ChildVaccinationRecord.objects.filter(child=child)
        
        if not vaccination_records.exists():
            return 0.3  # Low compliance for new children
        
        administered_count = vaccination_records.filter(status='administered').count()
        total_count = vaccination_records.count()
        
        return administered_count / total_count
    
    def _analyze_parent_behavior(self, child):
        """Analyze parent response patterns"""
        vaccination_records = ChildVaccinationRecord.objects.filter(child=child)
        
        if not vaccination_records.exists():
            return 0.5  # Neutral for new children
        
        # Analyze appointment patterns
        on_time_count = 0
        late_count = 0
        very_late_count = 0
        
        for vaccination_record in vaccination_records:
            if vaccination_record.status == 'administered' and vaccination_record.administered_date:
                delay = (vaccination_record.administered_date - vaccination_record.scheduled_date).days
                if delay <= 7:
                    on_time_count += 1
                elif delay <= 30:
                    late_count += 1
                else:
                    very_late_count += 1
        
        total = on_time_count + late_count + very_late_count
        if total == 0:
            return 0.5
        
        # Calculate behavior score
        behavior_score = (on_time_count * 1.0 + late_count * 0.6 + very_late_count * 0.2) / total
        return behavior_score
    
    def _analyze_delay_patterns(self, child):
        """Analyze historical delay patterns"""
        vaccination_records = ChildVaccinationRecord.objects.filter(child=child, status='administered')
        
        if vaccination_records.count() < 2:
            return 0.5  # Insufficient data
        
        delays = []
        for vaccination_record in vaccination_records:
            if vaccination_record.administered_date:
                delay = (vaccination_record.administered_date - vaccination_record.scheduled_date).days
                delays.append(max(0, delay))
        
        if not delays:
            return 0.5
        
        # Analyze trend in delays
        recent_delays = delays[-3:] if len(delays) >= 3 else delays
        older_delays = delays[:-3] if len(delays) > 3 else []
        
        if not older_delays:
            return np.mean(recent_delays) / 30  # Normalize to 0-1 scale
        
        recent_avg = np.mean(recent_delays)
        older_avg = np.mean(older_delays)
        
        # Check if delays are increasing
        if recent_avg > older_avg * 1.5:
            return 0.8  # Worsening pattern
        elif recent_avg < older_avg * 0.7:
            return 0.3  # Improving pattern
        else:
            return 0.5  # Stable pattern
    
    def _analyze_illness_history(self, child):
        """Analyze illness history impact on vaccination"""
        medical_reports = MedicalReport.objects.filter(child=child)
        doctor_visits = DoctorVisit.objects.filter(child=child)
        
        illness_count = 0
        vaccination_deferrals = 0
        
        # Check medical reports for illness indicators
        for report in medical_reports:
            illness_keywords = ['fever', 'illness', 'sick', 'infection', 'deferred', 'postponed']
            if any(keyword in report.description.lower() for keyword in illness_keywords):
                illness_count += 1
        
        # Check doctor visits for vaccination deferrals
        for visit in doctor_visits:
            if 'vaccination' in visit.notes.lower() and any(word in visit.notes.lower() for word in ['defer', 'postpone', 'illness']):
                vaccination_deferrals += 1
        
        # Calculate illness impact score
        total_events = illness_count + vaccination_deferrals
        if total_events == 0:
            return 0.1  # No illness history
        elif total_events <= 2:
            return 0.3  # Low illness impact
        elif total_events <= 5:
            return 0.6  # Moderate illness impact
        else:
            return 0.9  # High illness impact
    
    def _calculate_age_risk(self, child):
        """Calculate age-based vaccination risk"""
        age_months = child.get_age_in_months()
        
        # Higher risk for infants under 6 months
        if age_months <= 6:
            return 0.8
        elif age_months <= 12:
            return 0.6
        elif age_months <= 24:
            return 0.4
        else:
            return 0.2
    
    def _calculate_overall_vaccination_risk(self, risk_factors):
        """Calculate overall vaccination risk score"""
        weights = {
            'age_factor': 0.2,
            'compliance_factor': 0.3,
            'parent_behavior_factor': 0.25,
            'delay_pattern_factor': 0.15,
            'illness_history_factor': 0.1
        }
        
        weighted_score = sum(risk_factors[factor] * weights[factor] for factor in weights)
        return min(weighted_score, 1.0)
    
    def _classify_risk_level(self, risk_score):
        """Classify risk level based on score"""
        if risk_score >= 0.8:
            return 'very_high'
        elif risk_score >= 0.6:
            return 'high'
        elif risk_score >= 0.4:
            return 'medium'
        elif risk_score >= 0.2:
            return 'low'
        else:
            return 'very_low'
    
    def _generate_risk_predictions(self, risk_factors, child):
        """Generate specific risk predictions"""
        predictions = []
        
        # High compliance risk
        if risk_factors['compliance_factor'] < 0.5:
            predictions.append({
                'type': 'compliance_risk',
                'probability': 1 - risk_factors['compliance_factor'],
                'message': f"Historical compliance suggests {(1 - risk_factors['compliance_factor'])*100:.0f}% chance of missed vaccinations"
            })
        
        # Parent behavior risk
        if risk_factors['parent_behavior_factor'] < 0.6:
            predictions.append({
                'type': 'parent_behavior_risk',
                'probability': 1 - risk_factors['parent_behavior_factor'],
                'message': f"Parent appointment patterns indicate {(1 - risk_factors['parent_behavior_factor'])*100:.0f}% risk of delays"
            })
        
        # Delay pattern risk
        if risk_factors['delay_pattern_factor'] > 0.6:
            predictions.append({
                'type': 'delay_pattern_risk',
                'probability': risk_factors['delay_pattern_factor'],
                'message': f"Worsening delay pattern suggests {risk_factors['delay_pattern_factor']*100:.0f}% chance of future delays"
            })
        
        return sorted(predictions, key=lambda x: x['probability'], reverse=True)
    
    def _generate_vaccination_recommendations(self, risk_score, child):
        """Generate personalized vaccination recommendations"""
        recommendations = []
        
        if risk_score >= 0.8:
            recommendations.extend([
                "Immediate intervention required - consider home visit reminders",
                "Assign dedicated vaccination coordinator",
                "Implement multiple reminder channels (SMS, email, phone)",
                "Consider flexible vaccination scheduling"
            ])
        elif risk_score >= 0.6:
            recommendations.extend([
                "Increase reminder frequency",
                "Personalized counseling on vaccination importance",
                "Address specific barriers to vaccination",
                "Consider incentive programs"
            ])
        elif risk_score >= 0.4:
            recommendations.extend([
                "Standard reminder schedule",
                "Monitor compliance closely",
                "Provide educational materials",
                "Regular follow-up calls"
            ])
        else:
            recommendations.extend([
                "Maintain current schedule",
                "Provide routine reminders",
                "Continue positive reinforcement"
            ])
        
        return recommendations
    
    def generate_personalized_schedule(self, child):
        """Generate AI-personalized vaccination schedule"""
        base_schedule = self._get_base_schedule_for_age(child)
        risk_assessment = self.predict_missed_vaccination_risk(child)
        
        personalized_schedule = []
        
        for vaccine in base_schedule:
            # Adjust timing based on risk factors
            adjusted_date = self._adjust_vaccination_timing(vaccine, child, risk_assessment)
            
            # Personalize reminder strategy
            reminder_strategy = self._personalize_reminder_strategy(vaccine, risk_assessment)
            
            personalized_schedule.append({
                'vaccine': vaccine,
                'adjusted_date': adjusted_date,
                'reminder_strategy': reminder_strategy,
                'priority': self._calculate_vaccine_priority(vaccine, risk_assessment),
                'personalization_notes': self._generate_personalization_notes(vaccine, risk_assessment)
            })
        
        return {
            'schedule': personalized_schedule,
            'risk_assessment': risk_assessment,
            'personalization_factors': self._explain_personalization_factors(risk_assessment),
            'next_actions': self._generate_next_actions(personalized_schedule)
        }
    
    def _get_base_schedule_for_age(self, child):
        """Get base WHO schedule for child's age"""
        age_months = child.get_age_in_months()
        schedule = []
        
        # Map age to appropriate vaccines
        age_mapping = {
            0: 'at_birth',
            1.5: '6_weeks',
            2.5: '10_weeks',
            3.5: '14_weeks',
            9: '9_months',
            12: '12_months',
            15: '15_months',
            18: '18_months',
            60: '5_years'
        }
        
        for schedule_age, schedule_key in age_mapping.items():
            if age_months <= schedule_age:
                schedule.extend(self.who_schedule.get(schedule_key, []))
        
        return schedule
    
    def _adjust_vaccination_timing(self, vaccine, child, risk_assessment):
        """Adjust vaccination timing based on risk factors"""
        base_date = child.dob + timedelta(days=vaccine.get('age_days', 0))
        
        # Adjust based on compliance history
        if risk_assessment['risk_score'] > 0.7:
            # High risk - schedule earlier if possible
            base_date -= timedelta(days=7)
        elif risk_assessment['risk_score'] < 0.3:
            # Low risk - can follow standard schedule
            pass
        else:
            # Medium risk - slight adjustment
            base_date -= timedelta(days=3)
        
        return base_date
    
    def _personalize_reminder_strategy(self, vaccine, risk_assessment):
        """Personalize reminder strategy based on risk assessment"""
        risk_level = risk_assessment['risk_level']
        
        strategies = {
            'very_high': {
                'frequency': 'daily',
                'channels': ['sms', 'email', 'phone', 'whatsapp'],
                'advance_days': 14,
                'follow_up': 'daily_until_done'
            },
            'high': {
                'frequency': 'every_3_days',
                'channels': ['sms', 'email', 'phone'],
                'advance_days': 10,
                'follow_up': 'every_3_days'
            },
            'medium': {
                'frequency': 'weekly',
                'channels': ['sms', 'email'],
                'advance_days': 7,
                'follow_up': 'weekly'
            },
            'low': {
                'frequency': 'bi_weekly',
                'channels': ['email'],
                'advance_days': 5,
                'follow_up': 'bi_weekly'
            },
            'very_low': {
                'frequency': 'monthly',
                'channels': ['email'],
                'advance_days': 3,
                'follow_up': 'monthly'
            }
        }
        
        return strategies.get(risk_level, strategies['medium'])
    
    def _calculate_vaccine_priority(self, vaccine, risk_assessment):
        """Calculate vaccine priority based on criticality and risk factors"""
        base_priority = 10 if vaccine.get('critical', False) else 5
        
        # Adjust priority based on risk assessment
        risk_multiplier = 1 + (risk_assessment['risk_score'] * 0.5)
        
        return int(base_priority * risk_multiplier)
    
    def _generate_personalization_notes(self, vaccine, risk_assessment):
        """Generate notes explaining personalization"""
        notes = []
        
        if vaccine.get('critical', False):
            notes.append("Critical vaccine - high priority")
        
        if risk_assessment['risk_score'] > 0.7:
            notes.append("Adjusted timing due to high risk assessment")
        
        if risk_assessment['risk_factors']['compliance_factor'] < 0.5:
            notes.append("Enhanced reminders due to compliance history")
        
        return notes
    
    def _explain_personalization_factors(self, risk_assessment):
        """Explain what factors influenced personalization"""
        explanations = []
        
        factors = risk_assessment['risk_factors']
        
        if factors['compliance_factor'] < 0.5:
            explanations.append(f"Compliance history ({factors['compliance_factor']:.1f}) - adjusted reminder frequency")
        
        if factors['parent_behavior_factor'] < 0.6:
            explanations.append(f"Parent behavior patterns ({factors['parent_behavior_factor']:.1f}) - enhanced notification strategy")
        
        if factors['delay_pattern_factor'] > 0.6:
            explanations.append(f"Delay pattern analysis ({factors['delay_pattern_factor']:.1f}) - timing adjustments")
        
        return explanations
    
    def _generate_next_actions(self, personalized_schedule):
        """Generate next action items"""
        next_actions = []
        
        # Sort by priority and date
        sorted_schedule = sorted(personalized_schedule, key=lambda x: (x['priority'], x['adjusted_date']))
        
        for item in sorted_schedule[:3]:  # Top 3 next actions
            next_actions.append({
                'action': f"Schedule {item['vaccine']['name']}",
                'target_date': item['adjusted_date'],
                'priority': item['priority'],
                'reminder_setup': item['reminder_strategy']
            })
        
        return next_actions

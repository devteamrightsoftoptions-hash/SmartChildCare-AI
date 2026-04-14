import json
from datetime import datetime, date, timedelta
from django.utils import timezone
from .models import Child, DoctorVisit, MedicalReport


class HealthRecordService:
    """Comprehensive health record management service"""
    
    def __init__(self):
        self.emergency_keywords = [
            'emergency', 'urgent', 'critical', 'severe', 'acute',
            'fever', 'pain', 'injury', 'accident', 'breathing', 'unconscious'
        ]
        
        self.chronic_conditions = [
            'asthma', 'diabetes', 'epilepsy', 'heart', 'kidney', 'liver',
            'allergy', 'hypertension', 'arthritis', 'thyroid'
        ]
    
    def generate_health_summary(self, child):
        """Generate comprehensive health summary for a child"""
        # Get all health records
        doctor_visits = DoctorVisit.objects.filter(child=child).order_by('-visit_date')
        medical_reports = MedicalReport.objects.filter(child=child).order_by('-report_date')
        
        # Analyze visit patterns
        visit_analysis = self._analyze_visit_patterns(doctor_visits)
        
        # Identify emergency visits
        emergency_visits = self._identify_emergency_visits(doctor_visits)
        
        # Track chronic conditions
        chronic_conditions = self._track_chronic_conditions(doctor_visits, medical_reports)
        
        # Generate prescription summary
        prescription_summary = self._generate_prescription_summary(medical_reports)
        
        # Lab results analysis
        lab_analysis = self._analyze_lab_results(medical_reports)
        
        # Emergency medical summary
        emergency_summary = self._generate_emergency_summary(child, doctor_visits, medical_reports)
        
        return {
            'child_name': child.child_name,
            'age_months': child.get_age_in_months(),
            'total_visits': len(doctor_visits),
            'total_reports': len(medical_reports),
            'visit_analysis': visit_analysis,
            'emergency_visits': emergency_visits,
            'chronic_conditions': chronic_conditions,
            'prescription_summary': prescription_summary,
            'lab_analysis': lab_analysis,
            'emergency_summary': emergency_summary,
            'last_visit': doctor_visits.first().visit_date if doctor_visits.exists() else None,
            'generated_date': timezone.now().date().isoformat()
        }
    
    def _analyze_visit_patterns(self, visits):
        """Analyze doctor visit patterns"""
        if not visits.exists():
            return {'pattern': 'no_data', 'frequency': 0}
        
        # Calculate visit frequency
        date_range = (visits.last().visit_date - visits.first().visit_date).days
        if date_range > 0:
            frequency = len(visits) / (date_range / 30)  # visits per month
        else:
            frequency = len(visits)
        
        # Visit types analysis
        visit_types = {}
        for visit in visits:
            visit_type = visit.visit_type
            if visit_type not in visit_types:
                visit_types[visit_type] = 0
            visit_types[visit_type] += 1
        
        # Most common visit type
        most_common = max(visit_types.items(), key=lambda x: x[1]) if visit_types else ('none', 0)
        
        # Recent visits (last 3 months)
        three_months_ago = timezone.now().date() - timedelta(days=90)
        recent_visits = visits.filter(visit_date__gte=three_months_ago)
        
        return {
            'pattern': 'active' if frequency > 0.5 else 'regular',
            'frequency_per_month': round(frequency, 2),
            'visit_types': visit_types,
            'most_common_type': most_common[0],
            'recent_visits_count': len(recent_visits),
            'total_visits': len(visits)
        }
    
    def _identify_emergency_visits(self, visits):
        """Identify emergency or urgent visits"""
        emergency_visits = []
        
        for visit in visits:
            emergency_score = 0
            
            # Check visit type
            if visit.visit_type.lower() in ['emergency', 'urgent']:
                emergency_score += 3
            
            # Check symptoms for emergency keywords
            if visit.symptoms:
                symptoms_lower = visit.symptoms.lower()
                for keyword in self.emergency_keywords:
                    if keyword in symptoms_lower:
                        emergency_score += 2
            
            # Check diagnosis for emergency indicators
            if visit.diagnosis:
                diagnosis_lower = visit.diagnosis.lower()
                for keyword in self.emergency_keywords:
                    if keyword in diagnosis_lower:
                        emergency_score += 2
            
            if emergency_score >= 2:
                emergency_visits.append({
                    'visit_date': visit.visit_date.isoformat(),
                    'doctor_name': visit.doctor_name,
                    'hospital_clinic': visit.hospital_clinic,
                    'symptoms': visit.symptoms[:100] + '...' if len(visit.symptoms) > 100 else visit.symptoms,
                    'diagnosis': visit.diagnosis[:100] + '...' if len(visit.diagnosis) > 100 else visit.diagnosis,
                    'emergency_score': emergency_score,
                    'treatment': visit.treatment[:100] + '...' if len(visit.treatment) > 100 else visit.treatment
                })
        
        return sorted(emergency_visits, key=lambda x: x['visit_date'], reverse=True)
    
    def _track_chronic_conditions(self, visits, reports):
        """Track chronic conditions from visits and reports"""
        conditions = {}
        
        # Analyze visits for chronic conditions
        for visit in visits:
            text = f"{visit.symptoms} {visit.diagnosis} {visit.treatment}".lower()
            for condition in self.chronic_conditions:
                if condition in text:
                    if condition not in conditions:
                        conditions[condition] = {
                            'first_mentioned': visit.visit_date.isoformat(),
                            'last_mentioned': visit.visit_date.isoformat(),
                            'mention_count': 0,
                            'doctor_notes': []
                        }
                    conditions[condition]['mention_count'] += 1
                    conditions[condition]['last_mentioned'] = visit.visit_date.isoformat()
                    conditions[condition]['doctor_notes'].append({
                        'date': visit.visit_date.isoformat(),
                        'doctor': visit.doctor_name,
                        'note': f"{visit.diagnosis[:100]}..." if len(visit.diagnosis) > 100 else visit.diagnosis
                    })
        
        # Analyze medical reports for chronic conditions
        for report in reports:
            text = f"{report.title} {report.description}".lower()
            for condition in self.chronic_conditions:
                if condition in text:
                    if condition not in conditions:
                        conditions[condition] = {
                            'first_mentioned': report.report_date.isoformat(),
                            'last_mentioned': report.report_date.isoformat(),
                            'mention_count': 0,
                            'doctor_notes': []
                        }
                    conditions[condition]['mention_count'] += 1
                    conditions[condition]['last_mentioned'] = report.report_date.isoformat()
                    conditions[condition]['doctor_notes'].append({
                        'date': report.report_date.isoformat(),
                        'doctor': report.doctor_name,
                        'note': f"{report.title[:100]}..." if len(report.title) > 100 else report.title
                    })
        
        return conditions
    
    def _generate_prescription_summary(self, reports):
        """Generate prescription summary from medical reports"""
        prescriptions = []
        
        for report in reports:
            # Look for prescription information in description
            if report.description:
                desc_lower = report.description.lower()
                if any(keyword in desc_lower for keyword in ['prescribed', 'medicine', 'medication', 'dosage', 'tablet', 'syrup']):
                    prescriptions.append({
                        'report_date': report.report_date.isoformat(),
                        'doctor_name': report.doctor_name,
                        'report_title': report.title,
                        'prescription_text': report.description[:200] + '...' if len(report.description) > 200 else report.description,
                        'report_type': report.get_report_type_display()
                    })
        
        return sorted(prescriptions, key=lambda x: x['report_date'], reverse=True)
    
    def _analyze_lab_results(self, reports):
        """Analyze laboratory results from medical reports"""
        lab_reports = []
        
        for report in reports:
            # Look for lab test reports
            if report.report_type == 'lab_test' or 'lab' in report.title.lower() or 'test' in report.title.lower():
                lab_reports.append({
                    'report_date': report.report_date.isoformat(),
                    'title': report.title,
                    'doctor_name': report.doctor_name,
                    'description': report.description[:300] + '...' if len(report.description) > 300 else report.description,
                    'file_path': report.file_path
                })
        
        return sorted(lab_reports, key=lambda x: x['report_date'], reverse=True)
    
    def _generate_emergency_summary(self, child, visits, reports):
        """Generate emergency medical summary"""
        # Get critical information
        allergies = child.known_allergies if child.known_allergies else "None known"
        medical_conditions = child.medical_conditions if child.medical_conditions else "None known"
        medications = child.disabilities if child.disabilities else "None known"
        
        # Blood group
        blood_group = child.blood_group if child.blood_group else "Not specified"
        
        # Recent emergency visits
        recent_emergencies = self._identify_emergency_visits(visits)[:3]
        
        # Current medications (from recent prescriptions)
        current_medications = []
        for report in reports.filter(report_date__gte=timezone.now().date() - timedelta(days=30)):
            if 'prescribed' in report.description.lower():
                current_medications.append({
                    'medication': report.title,
                    'prescribed_date': report.report_date.isoformat(),
                    'doctor': report.doctor_name
                })
        
        return {
            'child_info': {
                'name': child.child_name,
                'age': f"{child.get_age_in_months()} months",
                'date_of_birth': child.dob.isoformat(),
                'blood_group': blood_group,
                'weight': f"{child.current_weight} kg" if child.current_weight else "Not recorded",
                'height': f"{child.current_height} cm" if child.current_height else "Not recorded"
            },
            'emergency_contacts': {
                'mother': child.mother_name,
                'father': child.father_name,
                'guardian': child.guardian_name,
                'guardian_contact': child.guardian_contact
            },
            'medical_alerts': {
                'allergies': allergies,
                'medical_conditions': medical_conditions,
                'current_medications': current_medications
            },
            'recent_emergencies': recent_emergencies,
            'last_updated': timezone.now().isoformat()
        }
    
    def create_digital_prescription(self, child, doctor_name, medications, instructions, valid_days=30):
        """Create a digital prescription record"""
        prescription_data = {
            'child_id': child.id,
            'child_name': child.child_name,
            'doctor_name': doctor_name,
            'prescription_date': timezone.now().date().isoformat(),
            'valid_until': (timezone.now().date() + timedelta(days=valid_days)).isoformat(),
            'medications': medications,
            'instructions': instructions,
            'allergies': child.known_allergies if child.known_allergies else "None known",
            'blood_group': child.blood_group if child.blood_group else "Not specified"
        }
        
        return prescription_data
    
    def track_medication_adherence(self, child, prescription_data):
        """Track medication adherence"""
        # This would integrate with a medication tracking system
        # For now, return a basic adherence analysis
        
        adherence_data = {
            'prescription_id': prescription_data.get('id'),
            'child_name': child.child_name,
            'total_medications': len(prescription_data.get('medications', [])),
            'adherence_rate': 0.85,  # Placeholder - would be calculated from actual data
            'missed_doses': 0,
            'next_dose_time': None,
            'last_taken': None
        }
        
        return adherence_data
    
    def generate_health_trends(self, child, months=6):
        """Generate health trends analysis"""
        six_months_ago = timezone.now().date() - timedelta(days=months * 30)
        
        # Get visits in the specified period
        visits = DoctorVisit.objects.filter(
            child=child,
            visit_date__gte=six_months_ago
        ).order_by('visit_date')
        
        # Get reports in the specified period
        reports = MedicalReport.objects.filter(
            child=child,
            report_date__gte=six_months_ago
        ).order_by('report_date')
        
        # Analyze health trends
        trends = {
            'period_months': months,
            'total_visits': len(visits),
            'total_reports': len(reports),
            'visit_frequency': len(visits) / months if months > 0 else 0,
            'common_symptoms': self._get_common_symptoms(visits),
            'common_diagnoses': self._get_common_diagnoses(visits),
            'prescription_trends': self._get_prescription_trends(reports),
            'health_score': self._calculate_health_score(visits, reports)
        }
        
        return trends
    
    def _get_common_symptoms(self, visits):
        """Get most common symptoms"""
        symptoms_count = {}
        
        for visit in visits:
            if visit.symptoms:
                # Simple keyword extraction (in real app, would use NLP)
                symptoms = visit.symptoms.lower().split(',')
                for symptom in symptoms:
                    symptom = symptom.strip()
                    if symptom and len(symptom) > 2:
                        symptoms_count[symptom] = symptoms_count.get(symptom, 0) + 1
        
        # Sort by frequency
        sorted_symptoms = sorted(symptoms_count.items(), key=lambda x: x[1], reverse=True)
        return sorted_symptoms[:5]  # Top 5 symptoms
    
    def _get_common_diagnoses(self, visits):
        """Get most common diagnoses"""
        diagnoses_count = {}
        
        for visit in visits:
            if visit.diagnosis:
                diagnosis = visit.diagnosis.strip().lower()
                if diagnosis and len(diagnosis) > 2:
                    diagnoses_count[diagnosis] = diagnoses_count.get(diagnosis, 0) + 1
        
        sorted_diagnoses = sorted(diagnoses_count.items(), key=lambda x: x[1], reverse=True)
        return sorted_diagnoses[:5]  # Top 5 diagnoses
    
    def _get_prescription_trends(self, reports):
        """Analyze prescription trends"""
        prescription_types = {}
        
        for report in reports:
            if report.report_type == 'prescription':
                # Analyze prescription patterns
                if 'antibiotic' in report.description.lower():
                    prescription_types['antibiotics'] = prescription_types.get('antibiotics', 0) + 1
                if 'vitamin' in report.description.lower():
                    prescription_types['vitamins'] = prescription_types.get('vitamins', 0) + 1
                if 'pain' in report.description.lower():
                    prescription_types['pain_relief'] = prescription_types.get('pain_relief', 0) + 1
        
        return prescription_types
    
    def _calculate_health_score(self, visits, reports):
        """Calculate overall health score (0-100)"""
        # Base score starts at 100
        score = 100
        
        # Deduct points for emergency visits
        emergency_visits = self._identify_emergency_visits(visits)
        score -= len(emergency_visits) * 10
        
        # Deduct points for chronic conditions
        chronic_count = len(self._track_chronic_conditions(visits, reports))
        score -= chronic_count * 5
        
        # Add points for regular checkups
        regular_visits = visits.filter(visit_type='checkup').count()
        score += regular_visits * 2
        
        # Ensure score is within 0-100 range
        score = max(0, min(100, score))
        
        return score
    
    def export_health_records(self, child, format_type='json'):
        """Export health records in specified format"""
        health_summary = self.generate_health_summary(child)
        
        if format_type == 'json':
            return json.dumps(health_summary, indent=2, default=str)
        elif format_type == 'pdf':
            # Would generate PDF (placeholder)
            return "PDF export not implemented yet"
        else:
            return health_summary
    
    def search_health_records(self, child, query, date_range=None):
        """Search health records for specific terms"""
        results = {
            'doctor_visits': [],
            'medical_reports': []
        }
        
        # Search doctor visits
        visits = DoctorVisit.objects.filter(child=child)
        if date_range:
            visits = visits.filter(visit_date__range=date_range)
        
        for visit in visits:
            if (query.lower() in visit.symptoms.lower() or 
                query.lower() in visit.diagnosis.lower() or 
                query.lower() in visit.treatment.lower()):
                results['doctor_visits'].append({
                    'id': visit.id,
                    'date': visit.visit_date.isoformat(),
                    'doctor': visit.doctor_name,
                    'type': visit.get_visit_type_display(),
                    'symptoms': visit.symptoms,
                    'diagnosis': visit.diagnosis,
                    'treatment': visit.treatment
                })
        
        # Search medical reports
        reports = MedicalReport.objects.filter(child=child)
        if date_range:
            reports = reports.filter(report_date__range=date_range)
        
        for report in reports:
            if (query.lower() in report.title.lower() or 
                query.lower() in report.description.lower()):
                results['medical_reports'].append({
                    'id': report.id,
                    'date': report.report_date.isoformat(),
                    'title': report.title,
                    'type': report.get_report_type_display(),
                    'description': report.description,
                    'doctor': report.doctor_name
                })
        
        return results

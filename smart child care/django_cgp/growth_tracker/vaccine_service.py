from django.utils import timezone
from datetime import timedelta, date
from .models import Child, AgeBasedVaccineSchedule, ChildVaccinationRecord, VaccinationAlert


class VaccineService:
    """Service for managing age-based vaccine tracking and alerts"""

    @staticmethod
    def ensure_child_vaccine_records(child, max_age_months=72):
        """
        Ensure vaccination records exist up to `max_age_months` (default: 6 years).
        Creates missing ChildVaccinationRecord rows and sets an initial status based on scheduled_date.
        """
        today = timezone.now().date()

        schedules = AgeBasedVaccineSchedule.objects.filter(
            age_months__lte=max_age_months,
            is_active=True,
        ).order_by('age_months', 'vaccine_name', 'dose_number')

        created_records = []
        for schedule in schedules:
            record = ChildVaccinationRecord.objects.filter(
                child=child,
                vaccine_schedule=schedule,
            ).first()

            if record:
                continue

            scheduled_date = child.dob + timedelta(days=schedule.age_months * 30)
            if scheduled_date > today:
                status = 'not_due'
            elif scheduled_date == today:
                status = 'due'
            else:
                status = 'overdue'

            created_records.append(
                ChildVaccinationRecord.objects.create(
                    child=child,
                    vaccine_schedule=schedule,
                    status=status,
                    scheduled_date=scheduled_date,
                )
            )

        return created_records
    
    @staticmethod
    def generate_child_vaccine_records(child):
        """Generate vaccination records for a child based on their age and standard schedule"""
        child_age_months = child.get_age_in_months()
        
        # Get all vaccine schedules that should apply to this child
        applicable_schedules = AgeBasedVaccineSchedule.objects.filter(
            age_months__lte=child_age_months,
            is_active=True
        ).order_by('age_months')
        
        created_records = []
        for schedule in applicable_schedules:
            # Check if record already exists
            existing_record = ChildVaccinationRecord.objects.filter(
                child=child,
                vaccine_schedule=schedule
            ).first()
            
            if not existing_record:
                # Calculate scheduled date based on child's birth date
                scheduled_date = child.dob + timedelta(days=schedule.age_months * 30)
                
                # Determine status based on current date and scheduled date
                today = timezone.now().date()
                if scheduled_date > today:
                    status = 'not_due'
                elif scheduled_date == today:
                    status = 'due'
                else:
                    status = 'overdue'
                
                # Create vaccination record
                record = ChildVaccinationRecord.objects.create(
                    child=child,
                    vaccine_schedule=schedule,
                    status=status,
                    scheduled_date=scheduled_date
                )
                created_records.append(record)
        
        return created_records
    
    @staticmethod
    def update_vaccine_status(child, upcoming_days=10):
        """Update vaccination status based on child's DOB and create alerts for upcoming/overdue."""
        child_age_months = child.get_age_in_months()
        today = timezone.now().date()
        
        # Get all vaccination records for this child
        records = ChildVaccinationRecord.objects.filter(child=child)
        
        for record in records:
            # Calculate scheduled date based on child's birth date
            scheduled_date = child.dob + timedelta(days=record.vaccine_schedule.age_months * 30)

            # Keep scheduled_date in sync if DOB changes
            scheduled_date_changed = record.scheduled_date != scheduled_date
            if scheduled_date_changed:
                record.scheduled_date = scheduled_date

            # Skip status changes for administered vaccines, but still persist date sync
            if record.status == 'administered':
                if scheduled_date_changed:
                    record.save(update_fields=['scheduled_date', 'updated_at'])
                continue
            
            # Update status based on current date
            if scheduled_date > today:
                record.status = 'not_due'
                # Create alert for upcoming vaccine in next N days
                if (scheduled_date - today).days <= upcoming_days:
                    VaccineService.create_vaccine_alert(record, 'upcoming')
            elif scheduled_date == today:
                record.status = 'due'
            elif scheduled_date < today:
                record.status = 'overdue'
                # Create/refresh alert for overdue vaccine (deduped in create_vaccine_alert)
                VaccineService.create_vaccine_alert(record, 'overdue')
            
            if scheduled_date_changed:
                record.save(update_fields=['status', 'scheduled_date', 'updated_at'])
            else:
                record.save(update_fields=['status', 'updated_at'])
    
    @staticmethod
    def create_vaccine_alert(vaccination_record, alert_type):
        """Create vaccination alert for missed or upcoming vaccines"""
        # Check if alert already exists and is not resolved
        existing_alert = VaccinationAlert.objects.filter(
            vaccination_record=vaccination_record,
            alert_type=alert_type,
            is_resolved=False
        ).first()
        
        if existing_alert:
            return existing_alert
        
        # Determine priority based on alert type and days overdue
        if alert_type == 'overdue':
            days_overdue = vaccination_record.days_overdue()
            if days_overdue > 30:
                priority = 'critical'
            elif days_overdue > 14:
                priority = 'high'
            elif days_overdue > 7:
                priority = 'medium'
            else:
                priority = 'low'
        else:
            priority = 'medium'
        
        # Create alert message
        vaccine_name = vaccination_record.vaccine_schedule.vaccine_name
        child_name = vaccination_record.child.child_name
        
        if alert_type == 'overdue':
            days_overdue = vaccination_record.days_overdue()
            title = f"Overdue Vaccine: {vaccine_name}"
            message = f"{child_name} missed their {vaccine_name} vaccine. It was due {days_overdue} days ago. Please schedule an appointment soon."
        elif alert_type == 'upcoming':
            title = f"Upcoming Vaccine: {vaccine_name}"
            message = f"{child_name} has an upcoming {vaccine_name} vaccine due soon. Please plan accordingly."
        elif alert_type == 'missed':
            title = f"Missed Vaccine: {vaccine_name}"
            message = f"{child_name} missed their scheduled {vaccine_name} vaccine. Please reschedule as soon as possible."
        else:
            title = f"Vaccine Reminder: {vaccine_name}"
            message = f"Reminder about {child_name}'s {vaccine_name} vaccine."
        
        # Create alert
        alert = VaccinationAlert.objects.create(
            child=vaccination_record.child,
            vaccination_record=vaccination_record,
            alert_type=alert_type,
            priority=priority,
            title=title,
            message=message,
            alert_date=timezone.now()
        )
        
        return alert
    
    @staticmethod
    def get_vaccine_summary(child):
        """Get vaccine summary for a child"""
        records = ChildVaccinationRecord.objects.filter(child=child)
        
        summary = {
            'total_vaccines': records.count(),
            'administered': records.filter(status='administered').count(),
            'overdue': records.filter(status='overdue').count(),
            'due': records.filter(status='due').count(),
            'not_due': records.filter(status='not_due').count(),
            'completion_percentage': 0
        }
        
        if summary['total_vaccines'] > 0:
            summary['completion_percentage'] = round(
                (summary['administered'] / summary['total_vaccines']) * 100, 1
            )
        
        return summary
    
    @staticmethod
    def get_upcoming_vaccines(child, days_ahead=30):
        """Get upcoming vaccines for a child"""
        today = timezone.now().date()
        future_date = today + timedelta(days=days_ahead)
        
        records = ChildVaccinationRecord.objects.filter(
            child=child,
            scheduled_date__lte=future_date,
            scheduled_date__gte=today,
            status__in=['due', 'overdue']
        ).order_by('scheduled_date')
        
        return records
    
    @staticmethod
    def get_overdue_vaccines(child):
        """Get overdue vaccines for a child"""
        today = timezone.now().date()
        
        records = ChildVaccinationRecord.objects.filter(
            child=child,
            scheduled_date__lt=today,
            status='overdue'
        ).order_by('scheduled_date')
        
        return records
    
    @staticmethod
    def mark_vaccine_administered(vaccination_record, administered_date=None, administered_by=None, batch_number=None, notes=None):
        """Mark a vaccine as administered and create next dose if applicable"""
        if administered_date is None:
            administered_date = timezone.now().date()
        
        # Update the record
        vaccination_record.status = 'administered'
        vaccination_record.administered_date = administered_date
        vaccination_record.administered_by = administered_by
        vaccination_record.batch_number = batch_number
        vaccination_record.notes = notes
        vaccination_record.save()
        
        # Resolve any existing alerts
        VaccinationAlert.objects.filter(
            vaccination_record=vaccination_record,
            is_resolved=False
        ).update(
            is_resolved=True,
            resolved_date=timezone.now()
        )
        
        # Create next dose record if applicable
        if vaccination_record.vaccine_schedule.next_dose_after_months:
            next_schedule = AgeBasedVaccineSchedule.objects.filter(
                vaccine_type=vaccination_record.vaccine_schedule.vaccine_type,
                dose_number=vaccination_record.vaccine_schedule.dose_number + 1
            ).first()
            
            if next_schedule:
                # Calculate next scheduled date
                next_scheduled_date = administered_date + timedelta(
                    days=vaccination_record.vaccine_schedule.next_dose_after_months * 30
                )
                
                # Check if next dose record already exists
                existing_next_record = ChildVaccinationRecord.objects.filter(
                    child=vaccination_record.child,
                    vaccine_schedule=next_schedule
                ).first()
                
                if existing_next_record:
                    # Update existing record
                    existing_next_record.status = 'not_due'
                    existing_next_record.scheduled_date = next_scheduled_date
                    existing_next_record.save()
                    next_record = existing_next_record
                else:
                    # Create next dose record
                    next_record = ChildVaccinationRecord.objects.create(
                        child=vaccination_record.child,
                        vaccine_schedule=next_schedule,
                        status='not_due',
                        scheduled_date=next_scheduled_date
                    )
                
                return next_record
        
        return None
    
    @staticmethod
    def generate_vaccine_chart_data(child):
        """Generate data for vaccine timeline chart"""
        records = ChildVaccinationRecord.objects.filter(child=child).order_by('scheduled_date')
        
        chart_data = {
            'age_groups': [],
            'administered': [],
            'overdue': [],
            'pending': []
        }
        
        # Group by age description
        age_groups = {}
        for record in records:
            age_desc = record.vaccine_schedule.age_description
            if age_desc not in age_groups:
                age_groups[age_desc] = {
                    'total': 0,
                    'administered': 0,
                    'overdue': 0,
                    'pending': 0
                }
            
            age_groups[age_desc]['total'] += 1
            if record.status == 'administered':
                age_groups[age_desc]['administered'] += 1
            elif record.status == 'overdue':
                age_groups[age_desc]['overdue'] += 1
            else:
                age_groups[age_desc]['pending'] += 1
        
        # Prepare chart data
        for age_desc in sorted(age_groups.keys()):
            chart_data['age_groups'].append(age_desc)
            chart_data['administered'].append(age_groups[age_desc]['administered'])
            chart_data['overdue'].append(age_groups[age_desc]['overdue'])
            chart_data['pending'].append(age_groups[age_desc]['pending'])
        
        return chart_data

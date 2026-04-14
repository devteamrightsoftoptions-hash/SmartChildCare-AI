import os
import sys
import django

# Setup Django
sys.path.append('.')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'django_cgp.settings')
django.setup()

from growth_tracker.models import AgeBasedVaccineSchedule, VaccinationAlert, Child, ChildVaccinationRecord

print('=== Vaccine System Status ===')
print(f'AgeBasedVaccineSchedule count: {AgeBasedVaccineSchedule.objects.count()}')
print(f'Children count: {Child.objects.count()}')
print(f'ChildVaccinationRecord count: {ChildVaccinationRecord.objects.count()}')
print(f'VaccinationAlert count: {VaccinationAlert.objects.count()}')

if AgeBasedVaccineSchedule.objects.exists():
    print('\n=== Sample Vaccine Schedules ===')
    for schedule in AgeBasedVaccineSchedule.objects.all()[:5]:
        print(f'- {schedule.vaccine_name} at {schedule.age_months} months ({schedule.age_description})')

if Child.objects.exists():
    print('\n=== Children Info ===')
    for child in Child.objects.all()[:3]:
        print(f'- {child.child_name}, DOB: {child.dob}, Age: {child.get_age_in_months()} months')
        records = ChildVaccinationRecord.objects.filter(child=child)
        alerts = VaccinationAlert.objects.filter(child=child)
        print(f'  Records: {records.count()}, Alerts: {alerts.count()}')
        
        if records.exists():
            print('  Recent records:')
            for record in records[:3]:
                print(f'    - {record.vaccine_schedule.vaccine_name}: {record.status} (Scheduled: {record.scheduled_date})')
        
        if alerts.exists():
            print('  Recent alerts:')
            for alert in alerts[:3]:
                print(f'    - {alert.alert_type}: {alert.priority} - {alert.message[:50]}...')
else:
    print('\nNo children found in database.')

# Check if we need to create vaccine schedules
if not AgeBasedVaccineSchedule.objects.exists():
    print('\n=== No vaccine schedules found. Need to create them! ===')
    print('Run: python manage.py create_vaccine_schedule')

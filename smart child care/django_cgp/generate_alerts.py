import os
import sys
import django

# Setup Django
sys.path.append('.')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'django_cgp.settings')
django.setup()

from growth_tracker.models import Child, ChildVaccinationRecord, VaccinationAlert
from growth_tracker.vaccine_service import VaccineService

print('=== Generating Vaccine Alerts ===')

# Get all children
children = Child.objects.all()
print(f'Found {children.count()} children')

total_alerts_created = 0

for child in children:
    print(f'\nProcessing child: {child.child_name} (Age: {child.get_age_in_months()} months)')
    
    # Generate vaccination records if needed
    new_records = VaccineService.generate_child_vaccine_records(child)
    if new_records:
        print(f'  Generated {len(new_records)} new vaccination records')
    
    # Update vaccine status (this should create alerts for overdue vaccines)
    VaccineService.update_vaccine_status(child)
    
    # Check for overdue vaccines and create alerts manually if needed
    overdue_vaccines = VaccineService.get_overdue_vaccines(child)
    print(f'  Found {len(overdue_vaccines)} overdue vaccines')
    
    alerts_created_for_child = 0
    for vaccine in overdue_vaccines:
        # Check if alert already exists
        existing_alert = VaccinationAlert.objects.filter(
            vaccination_record=vaccine,
            alert_type='overdue',
            is_resolved=False
        ).first()
        
        if not existing_alert:
            # Create alert
            alert = VaccineService.create_vaccine_alert(vaccine, 'overdue')
            alerts_created_for_child += 1
            print(f'    Created alert for {vaccine.vaccine_schedule.vaccine_name}')
    
    total_alerts_created += alerts_created_for_child
    print(f'  Created {alerts_created_for_child} new alerts')

print(f'\n=== Summary ===')
print(f'Total new alerts created: {total_alerts_created}')
print(f'Total alerts in system: {VaccinationAlert.objects.count()}')
print(f'Total vaccination records: {ChildVaccinationRecord.objects.count()}')

# Show alert breakdown
alerts = VaccinationAlert.objects.all()
print(f'\nAlert breakdown by priority:')
critical = alerts.filter(priority='critical').count()
high = alerts.filter(priority='high').count()
medium = alerts.filter(priority='medium').count()
low = alerts.filter(priority='low').count()
print(f'  Critical: {critical}')
print(f'  High: {high}')
print(f'  Medium: {medium}')
print(f'  Low: {low}')

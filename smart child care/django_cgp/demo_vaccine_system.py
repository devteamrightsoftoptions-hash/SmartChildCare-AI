#!/usr/bin/env python
"""
Demo script to create a sample child and test the vaccine system
"""
import os
import sys
import django

# Setup Django environment
sys.path.append(r'C:\Users\ADMIN\Desktop\Smart child care\smart child care\django_cgp')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'django_cgp.settings')
django.setup()

from django.contrib.auth.models import User
from growth_tracker.models import Child, AgeBasedVaccineSchedule, ChildVaccinationRecord, VaccinationAlert
from growth_tracker.vaccine_service import VaccineService
from datetime import date, timedelta

def create_sample_child_and_test():
    print("👶 Creating Sample Child and Testing Vaccine System...")
    
    # Get first user
    user = User.objects.first()
    if not user:
        print("❌ No users found. Please create a user first.")
        return
    
    print(f"✅ Using user: {user.username}")
    
    # Create a sample child (6 months old)
    birth_date = date.today() - timedelta(days=180)  # 6 months ago
    
    child = Child.objects.create(
        user=user,
        mother_name="Demo Mother",
        father_name="Demo Father",
        child_name="Baby Demo",
        gender="male",
        dob=birth_date,
        birth_weight=3.2,
        birth_height=50.0
    )
    
    print(f"✅ Created sample child: {child.child_name} (6 months old)")
    
    # Test vaccine record generation
    print("\n🔄 Generating vaccination records...")
    new_records = VaccineService.generate_child_vaccine_records(child)
    print(f"✅ Generated {len(new_records)} vaccination records")
    
    # Update vaccine status
    VaccineService.update_vaccine_status(child)
    
    # Get all records
    records = ChildVaccinationRecord.objects.filter(child=child).order_by('scheduled_date')
    print(f"\n📋 Vaccination Schedule for {child.child_name}:")
    
    for record in records:
        status_icon = "✅" if record.status == 'administered' else "⚠️" if record.status == 'overdue' else "📅" if record.status == 'due' else "⏳"
        days_overdue = record.days_overdue() if record.is_overdue() else 0
        
        print(f"   {status_icon} {record.vaccine_schedule.vaccine_name}")
        print(f"      Age: {record.vaccine_schedule.age_description}")
        print(f"      Scheduled: {record.scheduled_date}")
        print(f"      Status: {record.status.title()}")
        if days_overdue > 0:
            print(f"      Days Overdue: {days_overdue}")
        print()
    
    # Show summary
    summary = VaccineService.get_vaccine_summary(child)
    print(f"📊 Summary:")
    print(f"   Total Vaccines: {summary['total_vaccines']}")
    print(f"   Administered: {summary['administered']}")
    print(f"   Overdue: {summary['overdue']}")
    print(f"   Due: {summary['due']}")
    print(f"   Completion: {summary['completion_percentage']}%")
    
    # Generate alerts for overdue vaccines
    print("\n🚨 Generating alerts for overdue vaccines...")
    overdue_vaccines = VaccineService.get_overdue_vaccines(child)
    
    for vaccine in overdue_vaccines:
        alert = VaccineService.create_vaccine_alert(vaccine, 'overdue')
        print(f"   🔴 Alert Created: {alert.title}")
        print(f"      {alert.message}")
    
    print(f"\n✅ Demo completed! Check the dashboard at http://127.0.0.1:8000/dashboard/")
    print(f"   Then click 'Age-Based Vaccines' for {child.child_name}")

if __name__ == "__main__":
    create_sample_child_and_test()

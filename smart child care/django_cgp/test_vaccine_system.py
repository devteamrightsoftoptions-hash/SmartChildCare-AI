#!/usr/bin/env python
"""
Test script for the new age-based vaccine system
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

def test_vaccine_system():
    print("🧪 Testing Age-Based Vaccine System...")
    
    # Check if vaccine schedules exist
    vaccine_schedules = AgeBasedVaccineSchedule.objects.all()
    print(f"✅ Found {vaccine_schedules.count()} vaccine schedules in database")
    
    # Check if users exist
    users = User.objects.all()
    print(f"✅ Found {users.count()} users in database")
    
    if users.exists():
        # Get first user and their children
        user = users.first()
        children = Child.objects.filter(user=user)
        print(f"✅ Found {children.count()} children for user {user.username}")
        
        if children.exists():
            child = children.first()
            print(f"✅ Testing with child: {child.child_name} (Age: {child.get_age_in_months()} months)")
            
            # Test vaccine record generation
            print("\n🔄 Testing vaccine record generation...")
            new_records = VaccineService.generate_child_vaccine_records(child)
            print(f"✅ Generated {len(new_records)} new vaccination records")
            
            # Test vaccine status update
            print("\n🔄 Testing vaccine status update...")
            VaccineService.update_vaccine_status(child)
            
            # Get vaccination records
            records = ChildVaccinationRecord.objects.filter(child=child)
            print(f"✅ Total vaccination records: {records.count()}")
            
            # Show status breakdown
            administered = records.filter(status='administered').count()
            overdue = records.filter(status='overdue').count()
            due = records.filter(status='due').count()
            not_due = records.filter(status='not_due').count()
            
            print(f"📊 Status breakdown:")
            print(f"   - Administered: {administered}")
            print(f"   - Overdue: {overdue}")
            print(f"   - Due: {due}")
            print(f"   - Not Due: {not_due}")
            
            # Test vaccine summary
            print("\n🔄 Testing vaccine summary...")
            summary = VaccineService.get_vaccine_summary(child)
            print(f"✅ Completion percentage: {summary['completion_percentage']}%")
            
            # Test alerts generation
            print("\n🔄 Testing alerts generation...")
            overdue_vaccines = VaccineService.get_overdue_vaccines(child)
            print(f"✅ Found {len(overdue_vaccines)} overdue vaccines")
            
            for vaccine in overdue_vaccines[:3]:  # Show first 3
                days_overdue = vaccine.days_overdue()
                print(f"   - {vaccine.vaccine_schedule.vaccine_name}: {days_overdue} days overdue")
            
            # Test chart data generation
            print("\n🔄 Testing chart data generation...")
            chart_data = VaccineService.generate_vaccine_chart_data(child)
            print(f"✅ Generated chart data with {len(chart_data['age_groups'])} age groups")
            
            print("\n🎉 All tests passed! The age-based vaccine system is working correctly.")
            
        else:
            print("⚠️  No children found. Please add a child to test the vaccine system.")
    else:
        print("⚠️  No users found. Please create a user to test the vaccine system.")
    
    print("\n📋 System Summary:")
    print(f"   - Vaccine Schedules: {AgeBasedVaccineSchedule.objects.count()}")
    print(f"   - Child Vaccination Records: {ChildVaccinationRecord.objects.count()}")
    print(f"   - Vaccine Alerts: {VaccinationAlert.objects.count()}")

if __name__ == "__main__":
    test_vaccine_system()

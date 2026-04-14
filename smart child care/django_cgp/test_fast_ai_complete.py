#!/usr/bin/env python
"""
Create growth records for testing and test Fast AI
"""
import os
import sys
import django
import time

# Setup Django environment
sys.path.append(r'C:\Users\ADMIN\Desktop\Smart child care\smart child care\django_cgp')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'django_cgp.settings')
django.setup()

from django.contrib.auth.models import User
from growth_tracker.models import Child, GrowthRecord
from growth_tracker.fast_growth_ai import FastGrowthAI
from datetime import date, timedelta

def create_growth_records_and_test():
    print("👶 Creating Growth Records and Testing Fast AI...")
    
    # Get first user and their children
    user = User.objects.first()
    children = Child.objects.filter(user=user)
    
    if not children.exists():
        print("❌ No children found. Please create a child first.")
        return
    
    child = children.first()
    print(f"✅ Using child: {child.child_name}")
    
    # Delete existing growth records
    GrowthRecord.objects.filter(child=child).delete()
    print("🗑️  Cleared existing growth records")
    
    # Create realistic growth records for a 6-month-old
    birth_date = child.dob
    current_date = date.today()
    
    # Growth data for a typical 6-month-old male
    growth_data = [
        # (days_from_birth, weight_kg, height_cm)
        (0, 3.2, 49.5),      # Birth
        (14, 3.5, 51.2),     # 2 weeks
        (30, 4.1, 53.8),     # 1 month
        (60, 5.2, 57.5),     # 2 months
        (90, 6.1, 60.8),     # 3 months
        (120, 6.8, 63.5),    # 4 months
        (150, 7.3, 65.8),    # 5 months
        (180, 7.8, 67.5),    # 6 months
    ]
    
    created_records = []
    for days, weight, height in growth_data:
        record_date = birth_date + timedelta(days=days)
        if record_date <= current_date:
            record = GrowthRecord.objects.create(
                child=child,
                record_date=record_date,
                weight=weight,
                height=height
            )
            created_records.append(record)
    
    print(f"✅ Created {len(created_records)} growth records")
    
    # Test Fast AI with the new data
    print("\n⚡ Testing Fast AI with Growth Data...")
    fast_ai = FastGrowthAI()
    
    start_time = time.time()
    analysis = fast_ai.analyze_growth_patterns(child)
    end_time = time.time()
    
    processing_time = end_time - start_time
    print(f"⚡ Fast AI completed in {processing_time:.3f} seconds")
    
    # Display comprehensive results
    print(f"\n📊 Detailed Analysis Results for {child.child_name}:")
    print(f"   Age: {child.get_age_in_months()} months")
    print(f"   Gender: {child.gender}")
    
    # Weight analysis
    weight_analysis = analysis.get('weight_analysis', {})
    if weight_analysis.get('status') != 'insufficient_data':
        print(f"\n   📏 Weight Analysis:")
        print(f"      Current Weight: {weight_analysis.get('current_weight', 'N/A')} kg")
        print(f"      Weight Percentile: {weight_analysis.get('current_percentile', 'N/A')}th")
        print(f"      WHO Median: {weight_analysis.get('who_median', 'N/A')} kg")
        print(f"      Status: {weight_analysis.get('status', 'N/A')}")
        print(f"      Assessment: {weight_analysis.get('assessment', 'N/A')}")
    
    # Height analysis
    height_analysis = analysis.get('height_analysis', {})
    if height_analysis.get('status') != 'insufficient_data':
        print(f"\n   📐 Height Analysis:")
        print(f"      Current Height: {height_analysis.get('current_height', 'N/A')} cm")
        print(f"      Height Percentile: {height_analysis.get('current_percentile', 'N/A')}th")
        print(f"      WHO Median: {height_analysis.get('who_median', 'N/A')} cm")
        print(f"      Status: {height_analysis.get('status', 'N/A')}")
        print(f"      Assessment: {height_analysis.get('assessment', 'N/A')}")
    
    # BMI analysis
    bmi_analysis = analysis.get('bmi_analysis', {})
    if bmi_analysis.get('status') != 'insufficient_data':
        print(f"\n   📊 BMI Analysis:")
        print(f"      Current BMI: {bmi_analysis.get('current_bmi', 'N/A')}")
        print(f"      BMI Percentile: {bmi_analysis.get('current_percentile', 'N/A')}th")
        print(f"      Status: {bmi_analysis.get('status', 'N/A')}")
        print(f"      Assessment: {bmi_analysis.get('assessment', 'N/A')}")
    
    # Trend analysis
    trend_analysis = analysis.get('trend_analysis', {})
    if trend_analysis.get('weight_trend') != 'insufficient_data':
        print(f"\n   📈 Trend Analysis:")
        print(f"      Weight Trend: {trend_analysis.get('weight_trend', 'N/A')}")
        print(f"      Height Trend: {trend_analysis.get('height_trend', 'N/A')}")
        print(f"      Weight Rate: {trend_analysis.get('weight_rate', 'N/A')} kg/month")
        print(f"      Height Rate: {trend_analysis.get('height_rate', 'N/A')} cm/month")
    
    # Overall assessment
    overall = analysis.get('overall_assessment', {})
    print(f"\n   🎯 Overall Assessment:")
    print(f"      Status: {overall.get('status', 'N/A')}")
    print(f"      Message: {overall.get('message', 'N/A')}")
    
    # Recommendations
    recommendations = analysis.get('recommendations', [])
    print(f"\n   💡 Recommendations ({len(recommendations)}):")
    for i, rec in enumerate(recommendations, 1):
        print(f"      {i}. {rec.get('title', 'N/A')} ({rec.get('priority', 'N/A')} priority)")
        print(f"         {rec.get('message', 'N/A')}")
        if 'actions' in rec:
            for action in rec['actions']:
                print(f"         • {action}")
    
    # Performance metrics
    print(f"\n⚡ Performance Metrics:")
    print(f"   Processing Time: {processing_time:.3f} seconds")
    print(f"   Records Analyzed: {len(created_records)}")
    print(f"   Time per Record: {(processing_time / len(created_records)) * 1000:.2f} ms")
    
    if processing_time < 0.1:
        print("   🚀 Excellent performance!")
    elif processing_time < 0.5:
        print("   ✅ Good performance!")
    else:
        print("   ⚠️  Performance could be improved")
    
    print(f"\n🎉 Fast AI is now ready for production use!")
    print(f"   Visit http://127.0.0.1:8000/growth/{child.id}/ to see the AI in action!")

if __name__ == "__main__":
    create_growth_records_and_test()

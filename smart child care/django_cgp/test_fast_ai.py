#!/usr/bin/env python
"""
Test script for the fast AI growth analysis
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

def test_fast_ai():
    print("🚀 Testing Fast AI Growth Analysis...")
    
    # Get first user and their children
    user = User.objects.first()
    children = Child.objects.filter(user=user)
    
    if not children.exists():
        print("❌ No children found. Creating a test child...")
        
        # Create a test child with growth records
        birth_date = date.today() - timedelta(days=365)  # 1 year old
        child = Child.objects.create(
            user=user,
            mother_name="Test Mother",
            father_name="Test Father",
            child_name="Test Child",
            gender="male",
            dob=birth_date,
            birth_weight=3.5,
            birth_height=50.0
        )
        
        # Create some growth records
        records_data = [
            (date.today() - timedelta(days=300), 5.2, 60.1),
            (date.today() - timedelta(days=240), 6.8, 65.3),
            (date.today() - timedelta(days=180), 7.9, 70.2),
            (date.today() - timedelta(days=120), 8.5, 74.8),
            (date.today() - timedelta(days=60), 9.2, 78.5),
            (date.today() - timedelta(days=30), 9.6, 80.2),
            (date.today(), 9.8, 81.0),
        ]
        
        for record_date, weight, height in records_data:
            GrowthRecord.objects.create(
                child=child,
                record_date=record_date,
                weight=weight,
                height=height,
                head_circumference=45.0
            )
        
        print(f"✅ Created test child: {child.child_name} with {len(records_data)} growth records")
        test_child = child
    else:
        test_child = children.first()
        print(f"✅ Using existing child: {test_child.child_name}")
    
    # Test Fast AI
    print("\n⚡ Testing Fast AI Performance...")
    fast_ai = FastGrowthAI()
    
    start_time = time.time()
    analysis = fast_ai.analyze_growth_patterns(test_child)
    end_time = time.time()
    
    processing_time = end_time - start_time
    print(f"⚡ Fast AI completed in {processing_time:.3f} seconds")
    
    # Display results
    print(f"\n📊 Analysis Results for {test_child.child_name}:")
    
    # Weight analysis
    weight_analysis = analysis.get('weight_analysis', {})
    print(f"   Weight: {weight_analysis.get('current_weight', 'N/A')} kg")
    print(f"   Weight Percentile: {weight_analysis.get('current_percentile', 'N/A')}th")
    print(f"   Weight Status: {weight_analysis.get('status', 'N/A')}")
    print(f"   Weight Assessment: {weight_analysis.get('assessment', 'N/A')}")
    
    # Height analysis
    height_analysis = analysis.get('height_analysis', {})
    print(f"\n   Height: {height_analysis.get('current_height', 'N/A')} cm")
    print(f"   Height Percentile: {height_analysis.get('current_percentile', 'N/A')}th")
    print(f"   Height Status: {height_analysis.get('status', 'N/A')}")
    print(f"   Height Assessment: {height_analysis.get('assessment', 'N/A')}")
    
    # BMI analysis
    bmi_analysis = analysis.get('bmi_analysis', {})
    print(f"\n   BMI: {bmi_analysis.get('current_bmi', 'N/A')}")
    print(f"   BMI Percentile: {bmi_analysis.get('current_percentile', 'N/A')}th")
    print(f"   BMI Status: {bmi_analysis.get('status', 'N/A')}")
    
    # Trend analysis
    trend_analysis = analysis.get('trend_analysis', {})
    print(f"\n   Weight Trend: {trend_analysis.get('weight_trend', 'N/A')}")
    print(f"   Height Trend: {trend_analysis.get('height_trend', 'N/A')}")
    
    # Overall assessment
    overall = analysis.get('overall_assessment', {})
    print(f"\n   Overall Status: {overall.get('status', 'N/A')}")
    print(f"   Overall Message: {overall.get('message', 'N/A')}")
    
    # Recommendations
    recommendations = analysis.get('recommendations', [])
    print(f"\n   Recommendations ({len(recommendations)}):")
    for i, rec in enumerate(recommendations[:3], 1):  # Show first 3
        print(f"     {i}. {rec.get('title', 'N/A')} - {rec.get('priority', 'N/A')} priority")
        print(f"        {rec.get('message', 'N/A')}")
    
    # Performance comparison
    print(f"\n⚡ Performance Metrics:")
    print(f"   Processing Time: {processing_time:.3f} seconds")
    print(f"   Records Analyzed: {GrowthRecord.objects.filter(child=test_child).count()}")
    print(f"   Time per Record: {(processing_time / max(1, GrowthRecord.objects.filter(child=test_child).count())) * 1000:.2f} ms")
    
    if processing_time < 0.5:
        print("   🚀 Excellent performance!")
    elif processing_time < 1.0:
        print("   ✅ Good performance!")
    else:
        print("   ⚠️  Performance could be improved")
    
    print(f"\n✅ Fast AI test completed successfully!")

if __name__ == "__main__":
    test_fast_ai()

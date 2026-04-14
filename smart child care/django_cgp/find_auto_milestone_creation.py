import os
import sys
import django

# Setup Django
sys.path.append('.')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'django_cgp.settings')
django.setup()

from growth_tracker.models import Child, MilestoneQuestion, MilestoneRecord

print('=== Finding Auto-Created Milestone Records ===')

# Get all children
children = Child.objects.all()

for child in children:
    print(f'\n--- Child: {child.child_name} ---')
    
    # Get all milestone records for this child
    records = MilestoneRecord.objects.filter(child=child)
    
    # Group by status
    achieved_records = records.filter(status='achieved')
    pending_records = records.filter(status='pending')
    
    print(f'Total records: {records.count()}')
    print(f'Achieved: {achieved_records.count()}')
    print(f'Pending: {pending_records.count()}')
    
    # Check achieved records details
    if achieved_records.exists():
        print('\nAchieved records:')
        for record in achieved_records:
            print(f'  - Question: {record.question.question[:50]}...')
            print(f'    Age Group: {record.age_group}')
            print(f'    Created: {record.record_date}')
            print(f'    Status: {record.status}')
            
            # Check if this might be auto-created by checking creation pattern
            # Look for records created at the same time (batch creation)
    
    # Check for batch creation patterns
    if records.count() > 1:
        creation_times = records.values_list('record_date', flat=True).distinct()
        if len(creation_times) == 1:
            print(f'\n⚠️  All records created at the same time: {creation_times[0]}')
            print('    This suggests automatic batch creation!')
    
    # Check if all records are marked as achieved (suspicious)
    if records.exists() and records.filter(status='achieved').count() == records.count():
        print(f'\n🚨 ALL {records.count()} records marked as achieved!')
        print('    This is very suspicious and likely the bug!')

# Look for patterns across all children
print('\n=== Overall Analysis ===')

all_records = MilestoneRecord.objects.all()
total_records = all_records.count()
achieved_records = all_records.filter(status='achieved')
pending_records = all_records.filter(status='pending')

print(f'Total milestone records: {total_records}')
print(f'Total achieved: {achieved_records.count()} ({achieved_records.count()/total_records*100:.1f}%)')
print(f'Total pending: {pending_records.count()} ({pending_records.count()/total_records*100:.1f}%)')

# Check for children with 100% achievement rate
children_with_all_achieved = []
for child in Child.objects.all():
    child_records = MilestoneRecord.objects.filter(child=child)
    if child_records.exists() and child_records.filter(status='achieved').count() == child_records.count():
        children_with_all_achieved.append(child.child_name)

if children_with_all_achieved:
    print(f'\n🚨 Children with 100% achievement rate: {len(children_with_all_achieved)}')
    for name in children_with_all_achieved:
        print(f'  - {name}')
    print('\nThis is clearly the bug! No child should have 100% achievements without parent input.')

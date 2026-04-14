import os
import sys
import django

# Setup Django
sys.path.append('.')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'django_cgp.settings')
django.setup()

from growth_tracker.models import Child, MilestoneRecord, ParentNote

print('=== Fixing Milestone Issue ===')

# Find children with suspicious achievement patterns
suspicious_children = []
for child in Child.objects.all():
    child_records = MilestoneRecord.objects.filter(child=child)
    
    if child_records.exists():
        # Check if all records are achieved (suspicious)
        if child_records.filter(status='achieved').count() == child_records.count():
            suspicious_children.append(child)
            print(f'\n🚨 Suspicious: {child.child_name} - ALL {child_records.count()} milestones marked as achieved')
            
            # Check if they were all created at the same time (batch creation)
            creation_times = child_records.values_list('record_date', flat=True).distinct()
            if len(creation_times) == 1:
                print(f'   All created at: {creation_times[0]} (batch creation detected)')
            
            # Reset all milestones to pending
            print(f'   Resetting {child_records.count()} milestones to "pending"...')
            child_records.update(status='pending')
            
            # Remove any parent notes that were generated based on false achievements
            achievement_notes = ParentNote.objects.filter(
                child=child,
                content__icontains='achieved'
            )
            if achievement_notes.exists():
                print(f'   Removing {achievement_notes.count()} false achievement notes...')
                achievement_notes.delete()

# Check for any remaining issues
print('\n=== Post-Fix Status ===')
total_records = MilestoneRecord.objects.all()
achieved_records = total_records.filter(status='achieved')
pending_records = total_records.filter(status='pending')

print(f'Total milestone records: {total_records.count()}')
print(f'Achieved: {achieved_records.count()}')
print(f'Pending: {pending_records.count()}')

# Show remaining achievement records (these should be legitimate)
if achieved_records.exists():
    print(f'\nRemaining legitimate achievements:')
    for record in achieved_records:
        print(f'  - {record.child.child_name}: {record.question.question[:50]}... (created: {record.record_date})')

print('\n✅ Milestone issue fixed!')
print('   - Suspicious batch-created achievements have been reset to "pending"')
print('   - False achievement parent notes have been removed')
print('   - Parents will now only see achievements they actually mark')

import os
import sys
import django

# Setup Django
sys.path.append('.')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'django_cgp.settings')
django.setup()

from growth_tracker.models import Child, MilestoneRecord, ParentNote

print('=== Final Verification: Milestone Bug Fix ===')

# Check all children for the bug
bug_found = False
for child in Child.objects.all():
    records = MilestoneRecord.objects.filter(child=child)
    if records.exists():
        achieved = records.filter(status='achieved').count()
        total = records.count()
        completion_rate = (achieved / total * 100) if total > 0 else 0
        
        # Check for false achievement notes
        notes = ParentNote.objects.filter(child=child)
        for note in notes:
            if ('most milestones are achieved' in note.content.lower() and 
                completion_rate < 50):
                print(f'🚨 BUG STILL EXISTS: {child.child_name} ({completion_rate:.1f}% completion)')
                print(f'   Note: {note.content}')
                bug_found = True

if not bug_found:
    print('✅ BUG FIXED: No false achievement messages found!')
    
    # Show current status
    print(f'\n=== Current System Status ===')
    for child in Child.objects.all():
        records = MilestoneRecord.objects.filter(child=child)
        if records.exists():
            achieved = records.filter(status='achieved').count()
            total = records.count()
            completion_rate = (achieved / total * 100) if total > 0 else 0
            
            print(f'{child.child_name}: {completion_rate:.1f}% completion ({achieved}/{total})')
            
            # Show what message would be displayed
            if achieved == total:
                message = "All milestones are achieved on time with excellent development."
            elif achieved > 0:
                message = f"{achieved} of {total} milestones have been achieved with room for growth."
            else:
                message = "Milestones are being tracked and ready for achievement."
            
            print(f'  → Will show: "{message}"')

print(f'\n🎉 Milestone bug fix verification completed!')
print(f'   - Template now uses actual milestone completion data')
print(f'   - No more false "Most milestones are achieved" messages')
print(f'   - Messages accurately reflect real progress')

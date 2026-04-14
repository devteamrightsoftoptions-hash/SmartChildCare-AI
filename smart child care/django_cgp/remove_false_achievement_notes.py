import os
import sys
import django

# Setup Django
sys.path.append('.')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'django_cgp.settings')
django.setup()

from growth_tracker.models import Child, MilestoneRecord, ParentNote

print('=== Removing False Achievement Notes ===')

# Find all children with false achievement notes
false_notes_removed = 0
children_fixed = 0

for child in Child.objects.all():
    child_records = MilestoneRecord.objects.filter(child=child)
    
    if child_records.count() > 0:
        achieved_count = child_records.filter(status='achieved').count()
        completion_rate = (achieved_count / child_records.count() * 100) if child_records.count() > 0 else 0
        
        # Find false achievement notes
        false_notes = []
        child_notes = ParentNote.objects.filter(child=child)
        
        for note in child_notes:
            # Check if this is an achievement note but completion rate is low
            if (completion_rate < 30 and 
                ('achieved' in note.content.lower() or 
                 'healthy development' in note.content.lower() or
                 'congratulations' in note.content.lower())):
                false_notes.append(note)
        
        if false_notes:
            print(f'\n--- Child: {child.child_name} (Completion: {completion_rate:.1f}%) ---')
            print(f'Found {len(false_notes)} false achievement notes:')
            
            for note in false_notes:
                print(f'  - {note.title}: {note.content[:60]}...')
            
            # Remove the false notes
            deleted_count = ParentNote.objects.filter(
                id__in=[note.id for note in false_notes]
            ).delete()[0]
            
            false_notes_removed += deleted_count
            children_fixed += 1
            print(f'✅ Removed {deleted_count} false achievement notes')

print(f'\n=== Summary ===')
print(f'Children fixed: {children_fixed}')
print(f'Total false achievement notes removed: {false_notes_removed}')

# Verify the fix
print(f'\n=== Verification ===')
remaining_problematic = 0

for child in Child.objects.all():
    child_records = MilestoneRecord.objects.filter(child=child)
    
    if child_records.count() > 0:
        achieved_count = child_records.filter(status='achieved').count()
        completion_rate = (achieved_count / child_records.count() * 100) if child_records.count() > 0 else 0
        
        # Check for remaining problematic notes
        child_notes = ParentNote.objects.filter(child=child)
        for note in child_notes:
            if (completion_rate < 30 and 
                ('achieved' in note.content.lower() or 
                 'healthy development' in note.content.lower())):
                remaining_problematic += 1
                print(f'⚠️  Still problematic: {child.child_name} - {note.title}')

if remaining_problematic == 0:
    print('✅ All false achievement notes have been removed!')
else:
    print(f'⚠️  Still {remaining_problematic} problematic notes remaining')

print(f'\nRemaining parent notes: {ParentNote.objects.count()}')

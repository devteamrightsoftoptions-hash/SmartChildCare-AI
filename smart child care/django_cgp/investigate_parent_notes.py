import os
import sys
import django

# Setup Django
sys.path.append('.')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'django_cgp.settings')
django.setup()

from growth_tracker.models import Child, MilestoneRecord, ParentNote

print('=== Investigating Parent Notes Issue ===')

# Find child "anu" (from the screenshot) - there might be multiple
anu_children = Child.objects.filter(child_name__iexact='anu')
print(f'Found {anu_children.count()} children named "anu"')

for child_anu in anu_children:
    print(f'\n--- Checking {child_anu.child_name} (ID: {child_anu.id}) ---')
    
    # Get milestone records for Anu
    anu_records = MilestoneRecord.objects.filter(child=child_anu)
    print(f'Milestone records: {anu_records.count()}')
    
    if anu_records.exists():
        achieved = anu_records.filter(status='achieved').count()
        pending = anu_records.filter(status='pending').count()
        
        print(f'Achieved: {achieved}')
        print(f'Pending: {pending}')
        print(f'Completion rate: {(achieved/anu_records.count()*100) if anu_records.count() > 0 else 0:.1f}%')
        
        # Get parent notes for this Anu
        anu_notes = ParentNote.objects.filter(child=child_anu)
        print(f'Parent notes: {anu_notes.count()}')
        
        # Look for problematic notes
        problematic_notes = []
        for note in anu_notes:
            if ('achieved' in note.content.lower() or 
                'healthy development' in note.content.lower() or
                'most milestones are achieved' in note.content.lower()):
                problematic_notes.append(note)
                print(f'\n🚨 PROBLEMATIC NOTE:')
                print(f'  Title: {note.title}')
                print(f'  Content: {note.content}')
                print(f'  Created: {note.created_at}')
                print(f'  Type: {note.note_type}')
        
        print(f'Found {len(problematic_notes)} problematic notes for this Anu')
    else:
        print('No milestone records found')

# Check all children for similar issues
print('\n=== Checking All Children ===')
all_problematic_notes = []

for child in Child.objects.all():
    child_records = MilestoneRecord.objects.filter(child=child)
    child_notes = ParentNote.objects.filter(child=child)
    
    if child_records.count() > 0:
        achieved_count = child_records.filter(status='achieved').count()
        completion_rate = (achieved_count / child_records.count() * 100) if child_records.count() > 0 else 0
        
        # Look for achievement notes when completion rate is low
        for note in child_notes:
            if (completion_rate < 50 and 
                ('achieved' in note.content.lower() or 
                 'healthy development' in note.content.lower())):
                all_problematic_notes.append({
                    'child': child.child_name,
                    'completion_rate': completion_rate,
                    'note_title': note.title,
                    'note_content': note.content[:100] + '...',
                    'created_at': note.created_at
                })

print(f'\nTotal problematic notes across all children: {len(all_problematic_notes)}')
for item in all_problematic_notes:
    print(f'  - {item["child"]} ({item["completion_rate"]:.1f}%): {item["note_title"]}')

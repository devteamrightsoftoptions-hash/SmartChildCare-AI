import os
import sys
import django

# Setup Django
sys.path.append('.')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'django_cgp.settings')
django.setup()

from growth_tracker.models import Child, MilestoneRecord, ParentNote

print('=== Checking Current Bug Status ===')

# Check child "anu" specifically
anu_children = Child.objects.filter(child_name__iexact='anu')
print(f'Found {anu_children.count()} children named "anu"')

for child in anu_children:
    print(f'\n--- Child: {child.child_name} (ID: {child.id}) ---')
    
    # Get milestone records
    records = MilestoneRecord.objects.filter(child=child)
    if records.exists():
        achieved = records.filter(status='achieved').count()
        pending = records.filter(status='pending').count()
        completion_rate = (achieved / records.count() * 100) if records.count() > 0 else 0
        
        print(f'Milestone completion: {completion_rate:.1f}% ({achieved}/{records.count()})')
        
        # Get parent notes
        notes = ParentNote.objects.filter(child=child).order_by('-created_at')
        print(f'Total parent notes: {notes.count()}')
        
        # Look for problematic notes
        problematic_notes = []
        for note in notes:
            if ('most milestones are achieved' in note.content.lower() or
                'healthy development trends' in note.content.lower() or
                ('achieved' in note.content.lower() and completion_rate < 30)):
                problematic_notes.append(note)
                print(f'\n🚨 PROBLEMATIC NOTE:')
                print(f'  Title: {note.title}')
                print(f'  Content: {note.content}')
                print(f'  Created: {note.created_at}')
                print(f'  Type: {note.note_type}')
        
        if not problematic_notes:
            print('✅ No problematic notes found for this child')
        
        # Show all recent notes for debugging
        print(f'\n--- Recent Notes (Last 5) ---')
        for note in notes[:5]:
            print(f'  - {note.title}: {note.content[:80]}...')
    else:
        print('No milestone records found')

# Check all children for the specific bug pattern
print(f'\n=== Checking All Children for "Most milestones achieved" Bug ===')

for child in Child.objects.all():
    records = MilestoneRecord.objects.filter(child=child)
    if records.exists():
        achieved = records.filter(status='achieved').count()
        completion_rate = (achieved / records.count() * 100) if records.count() > 0 else 0
        
        notes = ParentNote.objects.filter(child=child)
        for note in notes:
            if ('most milestones are achieved' in note.content.lower() and completion_rate < 50):
                print(f'🚨 {child.child_name} ({completion_rate:.1f}%): {note.title}')
                print(f'   Content: {note.content[:100]}...')

print(f'\n=== Summary ===')
print(f'Total children: {Child.objects.count()}')
print(f'Total milestone records: {MilestoneRecord.objects.count()}')
print(f'Total parent notes: {ParentNote.objects.count()}')

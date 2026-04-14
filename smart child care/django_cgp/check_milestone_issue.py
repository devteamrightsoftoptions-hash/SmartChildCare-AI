import os
import sys
import django

# Setup Django
sys.path.append('.')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'django_cgp.settings')
django.setup()

from growth_tracker.models import Child, MilestoneQuestion, MilestoneRecord, ParentNote
from growth_tracker.ai_services import MilestoneAI

print('=== Investigating Milestone Issue ===')

# Get all children
children = Child.objects.all()
print(f'Found {children.count()} children')

for child in children:
    print(f'\n--- Child: {child.child_name} (Age: {child.get_age_in_months()} months) ---')
    
    # Get milestone records
    records = MilestoneRecord.objects.filter(child=child)
    print(f'Milestone records: {records.count()}')
    
    # Check status breakdown
    achieved = records.filter(status='achieved').count()
    pending = records.filter(status='pending').count()
    print(f'Achieved: {achieved}, Pending: {pending}')
    
    # Get parent notes
    notes = ParentNote.objects.filter(child=child)
    print(f'Parent notes: {notes.count()}')
    
    # Show recent notes
    recent_notes = notes.order_by('-created_at')[:5]
    for note in recent_notes:
        print(f'  - {note.title}: {note.content[:60]}...')
    
    # Test MilestoneAI generation
    print('\n--- Testing MilestoneAI ---')
    milestone_ai = MilestoneAI()
    
    # Test without any milestone record (this should not generate achievement messages)
    general_notes = milestone_ai.generate_parent_notes(child, milestone_record=None)
    print(f'General notes generated: {len(general_notes)}')
    
    for note in general_notes:
        print(f'  Type: {note["note_type"]}, Title: {note["title"]}')
        if 'healthy development' in note['content'].lower() or 'achieved' in note['content'].lower():
            print(f'    CONTENT: {note["content"]}')
    
    # If there are achieved records, test with one
    achieved_record = records.filter(status='achieved').first()
    if achieved_record:
        print(f'\n--- Testing with achieved record: {achieved_record.question.question[:50]}... ---')
        specific_notes = milestone_ai.generate_parent_notes(child, milestone_record=achieved_record)
        print(f'Specific notes generated: {len(specific_notes)}')
        
        for note in specific_notes:
            print(f'  Type: {note["note_type"]}, Title: {note["title"]}')
            if 'healthy development' in note['content'].lower() or 'achieved' in note['content'].lower():
                print(f'    CONTENT: {note["content"]}')

print('\n=== Summary ===')
print(f'Total milestone questions: {MilestoneQuestion.objects.count()}')
print(f'Total milestone records: {MilestoneRecord.objects.count()}')
print(f'Total parent notes: {ParentNote.objects.count()}')

# Check for any notes with "healthy development" or "achieved" that might be false positives
healthy_notes = ParentNote.objects.filter(content__icontains='healthy development')
achieved_notes = ParentNote.objects.filter(content__icontains='achieved')

print(f'Notes mentioning "healthy development": {healthy_notes.count()}')
print(f'Notes mentioning "achieved": {achieved_notes.count()}')

if healthy_notes.exists():
    print('\nPotentially problematic notes:')
    for note in healthy_notes:
        print(f'  Child: {note.child.child_name}, Title: {note.title}')
        print(f'  Content: {note.content[:100]}...')
        print()

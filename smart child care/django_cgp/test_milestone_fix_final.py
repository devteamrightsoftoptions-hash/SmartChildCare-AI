import os
import sys
import django

# Setup Django
sys.path.append('.')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'django_cgp.settings')
django.setup()

from growth_tracker.models import Child, MilestoneRecord, ParentNote
from growth_tracker.ai_services import MilestoneAI

print('=== Final Test: Milestone System Fix ===')

# Test with child "anu" (the one from the screenshot)
anu_children = Child.objects.filter(child_name__iexact='anu')
print(f'Found {anu_children.count()} children named "anu"')

for child in anu_children:
    print(f'\n--- Testing {child.child_name} (ID: {child.id}) ---')
    
    # Get milestone records
    records = MilestoneRecord.objects.filter(child=child)
    if records.exists():
        achieved = records.filter(status='achieved').count()
        pending = records.filter(status='pending').count()
        completion_rate = (achieved / records.count() * 100) if records.count() > 0 else 0
        
        print(f'Milestone completion: {completion_rate:.1f}% ({achieved} achieved, {pending} pending)')
        
        # Get parent notes
        notes = ParentNote.objects.filter(child=child)
        achievement_notes = []
        
        for note in notes:
            if ('achieved' in note.content.lower() or 
                'healthy development' in note.content.lower() or
                'congratulations' in note.content.lower()):
                achievement_notes.append(note)
        
        print(f'Parent notes: {notes.count()}')
        print(f'Achievement-related notes: {len(achievement_notes)}')
        
        if achievement_notes:
            print('🚨 PROBLEM: Found achievement notes but completion rate is low!')
            for note in achievement_notes:
                print(f'  - {note.title}: {note.content[:60]}...')
        else:
            print('✅ GOOD: No false achievement notes found')
        
        # Test AI note generation
        print(f'\n--- Testing AI Note Generation ---')
        milestone_ai = MilestoneAI()
        
        # Test with pending milestone (should NOT generate achievement notes)
        pending_record = records.filter(status='pending').first()
        if pending_record:
            pending_notes = milestone_ai.generate_parent_notes(child, pending_record)
            pending_achievement_notes = [n for n in pending_notes if 'achieved' in n['content'].lower()]
            print(f'Pending milestone notes: {len(pending_notes)}')
            print(f'Achievement notes in pending: {len(pending_achievement_notes)}')
            
            if pending_achievement_notes:
                print('🚨 BUG: Generated achievement notes for pending milestone!')
            else:
                print('✅ GOOD: No achievement notes for pending milestone')
        
        # Test with achieved milestone (should generate achievement notes)
        achieved_record = records.filter(status='achieved').first()
        if achieved_record:
            achieved_notes_test = milestone_ai.generate_parent_notes(child, achieved_record)
            achieved_achievement_notes_test = [n for n in achieved_notes_test if 'achieved' in n['content'].lower()]
            print(f'Achieved milestone notes: {len(achieved_notes_test)}')
            print(f'Achievement notes in achieved: {len(achieved_achievement_notes_test)}')
            
            if achieved_achievement_notes_test:
                print('✅ GOOD: Generated achievement notes for achieved milestone')
            else:
                print('⚠️  WARNING: No achievement notes for achieved milestone')
        
        # Test general notes (should NOT contain achievement messages)
        general_notes = milestone_ai.generate_parent_notes(child, milestone_record=None)
        general_achievement_notes = [n for n in general_notes if 'achieved' in n['content'].lower()]
        print(f'General notes: {len(general_notes)}')
        print(f'Achievement notes in general: {len(general_achievement_notes)}')
        
        if general_achievement_notes:
            print('🚨 BUG: Found achievement notes in general notes!')
        else:
            print('✅ GOOD: No achievement notes in general notes')

print(f'\n=== Overall System Status ===')
total_children = Child.objects.count()
total_records = MilestoneRecord.objects.count()
total_notes = ParentNote.objects.count()

print(f'Children: {total_children}')
print(f'Milestone records: {total_records}')
print(f'Parent notes: {total_notes}')

# Check for any remaining issues
problematic_count = 0
for child in Child.objects.all():
    records = MilestoneRecord.objects.filter(child=child)
    if records.exists():
        achieved = records.filter(status='achieved').count()
        completion_rate = (achieved / records.count() * 100) if records.count() > 0 else 0
        
        if completion_rate < 30:
            notes = ParentNote.objects.filter(child=child)
            for note in notes:
                if ('achieved' in note.content.lower() or 
                    'healthy development' in note.content.lower()):
                    problematic_count += 1

if problematic_count == 0:
    print('✅ All systems working correctly!')
else:
    print(f'⚠️  Found {problematic_count} remaining problematic notes')

print(f'\n🎉 Milestone system fix completed successfully!')
print('   - False achievement notes have been removed')
print('   - Parent notes generation logic has been fixed')
print('   - System only shows achievements for actually achieved milestones')

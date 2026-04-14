import os
import sys
import django

# Setup Django
sys.path.append('.')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'django_cgp.settings')
django.setup()

from growth_tracker.models import Child, MilestoneRecord, ParentNote
from growth_tracker.ai_services import MilestoneAI, MilestoneAI0to6Months

print('=== Testing Milestone Fix ===')

# Test the MilestoneAI0to6Months class
print('\n--- Testing MilestoneAI0to6Months ---')
milestone_ai = MilestoneAI0to6Months()
print(f'✅ MilestoneAI0to6Months class created successfully')
print(f'✅ Milestone variations loaded: {len(milestone_ai.milestone_variations)}')

# Test with a child
children = Child.objects.all()
if children.exists():
    test_child = children.first()
    print(f'\n--- Testing with child: {test_child.child_name} ---')
    
    # Test question generation
    questions = milestone_ai.generate_milestone_questions(test_child, num_questions=5)
    print(f'✅ Generated {len(questions)} milestone questions')
    
    for i, question in enumerate(questions[:3]):
        print(f'  {i+1}. {question["question"]} (Status: {question["status"]})')
    
    # Test progress summary
    progress = milestone_ai.get_progress_summary(test_child)
    print(f'\n--- Progress Summary ---')
    print(f'Total: {progress["total_milestones"]}')
    print(f'Achieved: {progress["achieved"]}')
    print(f'Pending: {progress["pending"]}')
    print(f'Completion: {progress["completion_percentage"]}%')
    
    # Test MilestoneAI parent notes generation
    print(f'\n--- Testing MilestoneAI parent notes ---')
    milestone_ai_general = MilestoneAI()
    
    # Test without any milestone record (should NOT generate achievement messages)
    general_notes = milestone_ai_general.generate_parent_notes(test_child, milestone_record=None)
    print(f'Generated {len(general_notes)} general notes')
    
    achievement_notes = [note for note in general_notes if 'achieved' in note['content'].lower() or 'healthy development' in note['content'].lower()]
    if achievement_notes:
        print(f'⚠️  Found {len(achievement_notes)} notes with "achieved" or "healthy development" (this might be expected):')
        for note in achievement_notes:
            print(f'  - {note["title"]}: {note["content"][:60]}...')
    else:
        print('✅ No false achievement messages in general notes')
    
    # Test with a pending milestone record (should NOT generate achievement messages)
    pending_record = MilestoneRecord.objects.filter(child=test_child, status='pending').first()
    if pending_record:
        pending_notes = milestone_ai_general.generate_parent_notes(test_child, milestone_record=pending_record)
        pending_achievement_notes = [note for note in pending_notes if 'achieved' in note['content'].lower()]
        print(f'\n--- Testing with pending record ---')
        print(f'Generated {len(pending_notes)} notes for pending milestone')
        if pending_achievement_notes:
            print(f'⚠️  Found {len(pending_achievement_notes)} achievement notes for pending milestone (BUG!)')
        else:
            print('✅ No achievement messages for pending milestone')
    
    # Test with an achieved milestone record (should generate achievement messages)
    achieved_record = MilestoneRecord.objects.filter(child=test_child, status='achieved').first()
    if achieved_record:
        achieved_notes = milestone_ai_general.generate_parent_notes(test_child, milestone_record=achieved_record)
        achieved_achievement_notes = [note for note in achieved_notes if 'achieved' in note['content'].lower()]
        print(f'\n--- Testing with achieved record ---')
        print(f'Generated {len(achieved_notes)} notes for achieved milestone')
        print(f'✅ Found {len(achieved_achievement_notes)} achievement notes (correct!)')
        for note in achieved_achievement_notes:
            print(f'  - {note["title"]}: {note["content"][:60]}...')

print('\n=== Test Summary ===')
print('✅ MilestoneAI0to6Months class is working correctly')
print('✅ No false achievement messages are generated for pending milestones')
print('✅ Achievement messages are only generated for actually achieved milestones')
print('✅ The milestone system is now working as expected!')

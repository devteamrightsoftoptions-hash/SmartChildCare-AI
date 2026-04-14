# Test the AI generation directly
# Run this in Django shell: python manage.py shell

from growth_tracker.ai_services import MilestoneAI
from growth_tracker.models import Child, MilestoneQuestion, MilestoneRecord

# Get a child and milestone to test
child = Child.objects.first()
if child:
    print(f"Testing with child: {child.child_name}")
    
    # Create a test milestone record
    milestone_question = MilestoneQuestion.objects.first()
    if milestone_question:
        print(f"Testing with milestone: {milestone_question.question}")
        
        # Create test milestone record
        milestone_record, created = MilestoneRecord.objects.get_or_create(
            child=child,
            question=milestone_question,
            defaults={'status': 'achieved', 'age_group': '0_6_months'}
        )
        
        # Test AI generation
        milestone_ai = MilestoneAI()
        notes = milestone_ai.generate_parent_notes(child, milestone_record)
        print(f"Generated notes: {notes}")
        
        if notes:
            print("✅ AI generation working!")
        else:
            print("❌ AI generation failed")
    else:
        print("No milestone questions found")
else:
    print("No children found")

# Test script to manually trigger quiz-based parent note generation
# Run this in Django shell: python manage.py shell

from growth_tracker.models import Child, ParentNote
from growth_tracker.ai_services import MilestoneAI

# Get a child
child = Child.objects.first()
if child:
    print(f"Testing with child: {child.child_name}")
    
    # Create test quiz results
    quiz_results = {
        'gross_motor_score': 3,
        'fine_motor_score': 2, 
        'language_score': 4,
        'social_score': 5,
        'total_questions': 10
    }
    
    print(f"Test quiz results: {quiz_results}")
    
    # Test the AI generation
    milestone_ai = MilestoneAI()
    age_months = child.get_age_in_months()
    
    print(f"Child age: {age_months} months")
    
    # Generate quiz-based note
    try:
        note_content = milestone_ai.generate_parent_note_from_quiz(child.child_name, age_months, quiz_results)
        print(f"Generated note: {note_content}")
        
        if note_content:
            # Save the note
            parent_note = ParentNote.objects.create(
                child=child,
                note_type='quiz_analysis',
                title='Test Developmental Screening Analysis',
                content=note_content,
                priority='medium'
            )
            print(f"✅ Successfully created test note with ID: {parent_note.id}")
        else:
            print("❌ No note content generated")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
else:
    print("No children found in database")

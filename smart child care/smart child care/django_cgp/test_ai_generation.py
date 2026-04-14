# Quick test to check if the system is working
# Run this in Django shell: python manage.py shell

from growth_tracker.models import Child, MilestoneQuestion, ParentNote
from growth_tracker.ai_services import MilestoneAI

# Get a child
child = Child.objects.first()
if child:
    print(f"Testing with child: {child.child_name}")
    
    # Check if there are any questions
    questions = MilestoneQuestion.objects.all()[:5]
    print(f"Found {len(questions)} questions")
    
    # Create a simple test quiz result
    test_quiz_results = {
        'gross_motor_score': 2,
        'fine_motor_score': 1,
        'language_score': 2,
        'social_score': 3,
        'cognitive_score': 1,
        'total_questions': 5
    }
    
    print(f"Test quiz results: {test_quiz_results}")
    
    # Test AI generation
    try:
        milestone_ai = MilestoneAI()
        age_months = child.get_age_in_months()
        
        print(f"Child age: {age_months} months")
        
        # Test the AI generation
        note_content = milestone_ai.generate_parent_note_from_quiz(child.child_name, age_months, test_quiz_results)
        
        if note_content:
            print(f"✅ AI generated note: {note_content[:100]}...")
            
            # Create a test parent note
            parent_note = ParentNote.objects.create(
                child=child,
                note_type='developmental_tracking',
                title='Test Developmental Analysis',
                content=note_content,
                priority='medium'
            )
            print(f"✅ Created test note with ID: {parent_note.id}")
            
            # Check if it shows up
            notes = ParentNote.objects.filter(child=child, note_type='developmental_tracking')
            print(f"Total developmental tracking notes: {notes.count()}")
            
        else:
            print("❌ AI generation returned empty content")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
else:
    print("No children found")

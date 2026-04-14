# Simple test to check if form submission is working
# Run this in Django shell: python manage.py shell

from growth_tracker.models import Child, MilestoneQuestion, MilestoneRecord

# Get a child and questions
child = Child.objects.first()
if child:
    print(f"Testing with child: {child.child_name}")
    
    # Check questions for 0-6 months
    questions = MilestoneQuestion.objects.filter(age_group='0-6 months')[:3]
    print(f"Found {len(questions)} questions:")
    
    for question in questions:
        print(f"- {question.question}")
        
        # Check if there are any existing records
        try:
            record = MilestoneRecord.objects.get(child=child, question=question)
            print(f"  Current status: {record.status}")
        except MilestoneRecord.DoesNotExist:
            print(f"  No record found")
    
    # Test manual creation
    if questions:
        question = questions[0]
        record, created = MilestoneRecord.objects.get_or_create(
            child=child,
            question=question,
            defaults={'status': 'yes', 'age_group': '0-6 months'}
        )
        print(f"\nTest record created: {created}")
        print(f"Status: {record.status}")
        
        # Check if it shows up in parent notes
        from growth_tracker.models import ParentNote
        notes = ParentNote.objects.filter(child=child)
        print(f"Current parent notes: {notes.count()}")
        for note in notes:
            print(f"- {note.title}: {note.note_type}")
else:
    print("No children found")

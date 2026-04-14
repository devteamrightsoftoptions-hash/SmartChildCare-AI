# Test script to check question categorization
# Run this in Django shell: python manage.py shell

from growth_tracker.models import MilestoneQuestion, Child

# Get a child and their questions
child = Child.objects.first()
if child:
    print(f"Checking questions for child: {child.child_name}")
    
    # Get questions for a specific age group
    questions = MilestoneQuestion.objects.filter(age_group__contains='0-6').order_by('id')[:5]
    
    print(f"Found {len(questions)} questions:")
    
    for i, question in enumerate(questions, 1):
        print(f"\n{i}. Question: {question.question}")
        print(f"   Age Group: {question.age_group}")
        
        # Test categorization
        question_lower = question.question.lower()
        category = 'other'
        
        if any(word in question_lower for word in ['sit', 'crawl', 'walk', 'stand', 'roll', 'kick']):
            category = 'gross_motor'
        elif any(word in question_lower for word in ['grasp', 'hold', 'pinch', 'reach', 'transfer']):
            category = 'fine_motor'
        elif any(word in question_lower for word in ['babble', 'speak', 'word', 'sound', 'respond', 'coo']):
            category = 'language'
        elif any(word in question_lower for word in ['smile', 'recognize', 'bond', 'interact', 'eye']):
            category = 'social'
        
        print(f"   Categorized as: {category}")
        
        # Check for milestone record
        try:
            record = MilestoneRecord.objects.get(child=child, question=question)
            print(f"   Status: {record.status}")
        except MilestoneRecord.DoesNotExist:
            print(f"   Status: No record found")
else:
    print("No children found")

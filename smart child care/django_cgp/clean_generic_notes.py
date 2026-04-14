# Quick script to clean up generic parent notes
# Run this in Django shell: python manage.py shell

from growth_tracker.models import ParentNote

# Delete generic/boilerplate notes
generic_titles = [
    'Milestone Achieved!',
    'Try This Activity', 
    'You\'re Doing Great!',
    'Celebrate Small Wins',
    'Great Progress'
]

deleted_count = ParentNote.objects.filter(
    title__in=generic_titles
).delete()[0]

print(f"Deleted {deleted_count} generic parent notes")
print("Only real AI-generated milestone notes will remain!")

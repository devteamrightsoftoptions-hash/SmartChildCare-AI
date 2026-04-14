# Complete cleanup of all parent notes to start fresh
# Run this in Django shell: python manage.py shell

from growth_tracker.models import ParentNote

# Delete ALL parent notes to start fresh
deleted_count = ParentNote.objects.all().delete()[0]

print(f"Deleted {deleted_count} all parent notes")
print("Database is now clean. Complete a milestone to see only real AI notes!")

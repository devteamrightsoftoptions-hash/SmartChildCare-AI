from django.core.management.base import BaseCommand
from growth_tracker.models import EducationalResource


class Command(BaseCommand):
    help = 'Update educational resource URLs with real links'

    def handle(self, *args, **options):
        # Update specific resources with real URLs
        resource_updates = [
            {
                'title': 'Developmental Milestones for Infants',
                'url': 'https://www.hopkinsmedicine.org/health/wellness-and-prevention/babies-and-toddlers-developmental-milestones'
            },
            {
                'title': 'Introduction to Baby Nutrition',
                'url': 'https://www.who.int/health-topics/infant-nutrition'
            },
            {
                'title': 'Positive Parenting Techniques',
                'url': 'https://www.cdc.gov/child-development/positive-parenting-tips/index.html'
            }
        ]
        
        updated_count = 0
        for update_data in resource_updates:
            try:
                resource = EducationalResource.objects.get(title=update_data['title'])
                resource.url = update_data['url']
                resource.save()
                updated_count += 1
                self.stdout.write(f"Updated: {resource.title} -> {resource.url}")
            except EducationalResource.DoesNotExist:
                self.stdout.write(f"Resource not found: {update_data['title']}")
        
        self.stdout.write(self.style.SUCCESS(f"Successfully updated {updated_count} resource URLs!"))

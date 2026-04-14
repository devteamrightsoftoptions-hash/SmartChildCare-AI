import os
import sys
import django

# Setup Django
sys.path.append('.')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'django_cgp.settings')
django.setup()

from growth_tracker.models import Child, MilestoneRecord
from growth_tracker.views import milestones_overview
from django.test import RequestFactory
from django.contrib.auth.models import User

print('=== Testing Template Fix ===')

# Get a test user and child
try:
    user = User.objects.first()
    if not user:
        print('No users found in database')
        exit()
    
    # Get child "anu" that belongs to the user
    anu_children = Child.objects.filter(child_name__iexact='anu', user=user)
    if not anu_children.exists():
        print(f'No child named "anu" found for user {user.username}')
        # Try any child that belongs to the user
        user_children = Child.objects.filter(user=user)
        if user_children.exists():
            child = user_children.first()
            print(f'Using child: {child.child_name} (ID: {child.id}) instead')
        else:
            print('No children found for this user')
            exit()
    else:
        child = anu_children.first()
        print(f'Testing with child: {child.child_name} (ID: {child.id})')
    
    # Create a mock request
    factory = RequestFactory()
    request = factory.get(f'/milestones_overview/{child.id}/')
    request.user = user
    
    # Call the view
    try:
        response = milestones_overview(request, child.id)
        print(f'View executed successfully, status: {response.status_code}')
        
        # Get the context data
        context = response.context_data
        if 'age_groups_data' in context:
            age_groups = context['age_groups_data']
            print(f'Age groups data: {len(age_groups)} groups')
            
            total_achieved = sum(group.get('achieved', 0) for group in age_groups)
            total_milestones = sum(group.get('total', 0) for group in age_groups)
            
            print(f'Total achieved: {total_achieved}')
            print(f'Total milestones: {total_milestones}')
            
            if total_milestones > 0:
                completion_rate = (total_achieved / total_milestones) * 100
                print(f'Completion rate: {completion_rate:.1f}%')
                
                # Determine what message should show
                if total_achieved == total_milestones:
                    expected_message = "All milestones are achieved on time with excellent development."
                elif total_achieved >= total_milestones // 2:
                    expected_message = "Many milestones are being achieved with positive development."
                elif total_achieved > 0:
                    expected_message = "Some milestones have been achieved with room for growth."
                else:
                    expected_message = "Milestones are being tracked and ready for achievement."
                
                print(f'Expected message: {expected_message}')
                
                if completion_rate == 0:
                    print('✅ GOOD: 0% completion will show appropriate message')
                else:
                    print(f'⚠️  Completion rate is {completion_rate:.1f}%, not 0%')
            else:
                print('No milestones found')
        else:
            print('age_groups_data not found in context')
            
    except Exception as e:
        print(f'Error executing view: {e}')
        import traceback
        traceback.print_exc()

except Exception as e:
    print(f'Error setting up test: {e}')

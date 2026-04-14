# Simple test to check if the milestone_questions view is working
# Run this in Django shell: python manage.py shell

from django.test import Client
from django.contrib.auth.models import User
from growth_tracker.models import Child

# Get a test user and child
user = User.objects.first()
child = Child.objects.first()

if user and child:
    print(f"Testing with user: {user.username}, child: {child.child_name}")
    
    # Create a test client
    client = Client()
    client.force_login(user)
    
    # Test GET request
    response = client.get(f'/milestone_questions/{child.id}/0-6_months/')
    print(f"GET request status: {response.status_code}")
    
    # Test POST request with form data
    post_data = {
        'csrfmiddlewaretoken': 'test-token',
        'question_1': 'yes',
        'question_2': 'no',
        'question_3': 'yes'
    }
    
    response = client.post(f'/milestone_questions/{child.id}/0-6_months/', data=post_data)
    print(f"POST request status: {response.status_code}")
    
    if response.status_code == 302:
        print("POST request redirected successfully")
        print(f"Redirect location: {response.get('Location', 'No location')}")
    
else:
    print("No user or child found for testing")

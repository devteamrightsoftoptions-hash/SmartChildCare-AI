#!/usr/bin/env python
import os
import sys
import django

# Add the project directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'django_cgp.settings')
django.setup()

from django.contrib.auth.models import User

# Reset admin password
try:
    admin_user = User.objects.get(email='admin@gmail.com')
    admin_user.set_password('admin123')
    admin_user.save()
    print("✅ Admin password reset successfully!")
    print("📧 Email: admin@gmail.com")
    print("🔑 New Password: admin123")
    print("🎯 You can now login and access your admin dashboard!")
except User.DoesNotExist:
    print("❌ Admin user not found. Creating new admin user...")
    User.objects.create_superuser('admin@gmail.com', 'admin@gmail.com', 'admin123')
    print("✅ New admin user created!")
    print("📧 Email: admin@gmail.com")
    print("🔑 Password: admin123")

print("\n🔧 Don't forget to fix the syntax error in views.py line 226!")
print("   Remove the extra quote from the print statement.")

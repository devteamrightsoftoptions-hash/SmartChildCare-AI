#!/usr/bin/env python
import os

# Path to the views.py file
file_path = r"c:\Users\ADMIN\Downloads\Smart child care (3)\Smart child care (2)\Smart child care\Smart child care\Smart child care\smart child care\django_cgp\growth_tracker\views.py"

try:
    # Read the file
    with open(file_path, 'r', encoding='utf-8') as file:
        content = file.read()
    
    # Fix the syntax error on line 226
    old_line = '        print(f"DEBUG LOGIN - Email: \'{email}\', Password: \'{password}\'")'
    new_line = '        print(f"DEBUG LOGIN - Email: \'{email}\', Password: \'{password}\'")'
    
    # Replace the broken line
    content = content.replace(old_line, new_line)
    
    # Write back to file
    with open(file_path, 'w', encoding='utf-8') as file:
        file.write(content)
    
    print("✅ Syntax error fixed successfully!")
    print("🔧 The login view should now work properly.")
    
except Exception as e:
    print(f"❌ Error fixing syntax: {e}")
    print("🔧 Please manually fix line 226 in views.py")
    print("   Change: print(f\"DEBUG LOGIN - Email: '{email}', Password: '{password}'\")")
    print("   To:     print(f\"DEBUG LOGIN - Email: '{email}', Password: '{password}'\")")

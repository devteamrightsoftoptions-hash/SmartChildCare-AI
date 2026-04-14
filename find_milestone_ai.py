import os
import re

# Find all Python files and search for MilestoneAI0to6Months
def find_class_definition():
    matches = []
    for root, dirs, files in os.walk('.'):
        for file in files:
            if file.endswith('.py'):
                file_path = os.path.join(root, file)
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                        if 'MilestoneAI0to6Months' in content:
                            matches.append(file_path)
                            print(f"Found in: {file_path}")
                            
                            # Show lines containing the class
                            lines = content.split('\n')
                            for i, line in enumerate(lines):
                                if 'MilestoneAI0to6Months' in line:
                                    print(f"  Line {i+1}: {line.strip()}")
                except Exception as e:
                    print(f"Error reading {file_path}: {e}")
    
    return matches

if __name__ == "__main__":
    print("Searching for MilestoneAI0to6Months class definition...")
    matches = find_class_definition()
    
    if not matches:
        print("Class not found in any Python files!")
        print("This might be a missing import or the class doesn't exist.")

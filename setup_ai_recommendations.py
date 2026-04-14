#!/usr/bin/env python3
"""
Setup script for AI Health Recommendations
This script helps configure the Hugging Face API token for AI-powered recommendations
"""

import os
import sys

def setup_ai_recommendations():
    """
    Setup AI recommendations configuration
    """
    print("🤖 Smart ChildCare AI Recommendations Setup")
    print("=" * 50)
    
    print("\n📋 AI Health Recommendations Features:")
    print("✓ Personalized health recommendations using Hugging Face AI")
    print("✓ WHO standards-based analysis with AI enhancement")
    print("✓ Age and gender-specific recommendations")
    print("✓ Automatic fallback to hardcoded recommendations if AI fails")
    print("✓ Visual indicators showing AI vs. hardcoded recommendations")
    
    print("\n🔧 Configuration Options:")
    print("1. Set Hugging Face API Token")
    print("2. Test AI recommendations")
    print("3. Disable AI (use hardcoded only)")
    print("4. View current configuration")
    
    choice = input("\nSelect an option (1-4): ").strip()
    
    if choice == "1":
        setup_api_token()
    elif choice == "2":
        test_ai_recommendations()
    elif choice == "3":
        disable_ai()
    elif choice == "4":
        show_configuration()
    else:
        print("❌ Invalid choice. Please try again.")

def setup_api_token():
    """
    Setup Hugging Face API token
    """
    print("\n🔑 Hugging Face API Token Setup")
    print("-" * 30)
    
    print("\n📖 How to get your Hugging Face API token:")
    print("1. Go to https://huggingface.co/settings/tokens")
    print("2. Click 'New token'")
    print("3. Give it a name (e.g., 'smart-childcare')")
    print("4. Select 'read' or 'write' permissions")
    print("5. Copy the generated token")
    
    token = input("\nEnter your Hugging Face API token (or press Enter to skip): ").strip()
    
    if token:
        # Save to environment variable for current session
        os.environ['HUGGINGFACE_API_TOKEN'] = token
        
        # Create .env file for persistent storage
        env_file = '.env'
        env_lines = []
        
        # Read existing .env file if it exists
        if os.path.exists(env_file):
            with open(env_file, 'r') as f:
                env_lines = f.readlines()
        
        # Update or add the token
        token_line = f'HUGGINGFACE_API_TOKEN={token}\n'
        token_found = False
        
        for i, line in enumerate(env_lines):
            if line.startswith('HUGGINGFACE_API_TOKEN='):
                env_lines[i] = token_line
                token_found = True
                break
        
        if not token_found:
            env_lines.append(token_line)
        
        # Write back to .env file
        with open(env_file, 'w') as f:
            f.writelines(env_lines)
        
        print("✅ API token saved successfully!")
        print(f"📁 Token saved to: {os.path.abspath(env_file)}")
        print("\n🔄 Please restart your Django server for changes to take effect.")
    else:
        print("⚠️ No token provided. AI recommendations will use fallback mode.")

def test_ai_recommendations():
    """
    Test AI recommendations with sample data
    """
    print("\n🧪 Testing AI Recommendations")
    print("-" * 30)
    
    try:
        # Import the AI engine
        sys.path.append(os.path.join(os.path.dirname(__file__), 'smart child care/django_cgp'))
        from growth_tracker.ai_health_recommendations import ai_recommendation_engine
        
        # Sample child data
        test_cases = [
            {
                'name': 'Sample 1: 2-year-old boy with normal growth',
                'data': {
                    'age_months': 24,
                    'gender': 'male',
                    'height_cm': 85,
                    'weight_kg': 12,
                    'height_z_score': 0.5,
                    'weight_z_score': 0.3,
                    'height_category': 'NORMAL',
                    'weight_category': 'NORMAL'
                }
            },
            {
                'name': 'Sample 2: 3-year-old girl with stunted growth',
                'data': {
                    'age_months': 36,
                    'gender': 'female',
                    'height_cm': 85,
                    'weight_kg': 11,
                    'height_z_score': -2.5,
                    'weight_z_score': -1.8,
                    'height_category': 'STUNTED',
                    'weight_category': 'UNDERWEIGHT'
                }
            }
        ]
        
        for test_case in test_cases:
            print(f"\n📊 {test_case['name']}")
            print("-" * 40)
            
            try:
                result = ai_recommendation_engine.generate_health_recommendations(test_case['data'])
                
                print(f"Height Category: {result['height_box']['category']}")
                print(f"Height AI Generated: {result['height_box']['ai_generated']}")
                print("Height Recommendations:")
                for i, point in enumerate(result['height_box']['points'], 1):
                    print(f"  {i}. {point}")
                
                print(f"\nWeight Category: {result['weight_box']['category']}")
                print(f"Weight AI Generated: {result['weight_box']['ai_generated']}")
                print("Weight Recommendations:")
                for i, point in enumerate(result['weight_box']['points'], 1):
                    print(f"  {i}. {point}")
                
            except Exception as e:
                print(f"❌ Error: {str(e)}")
        
        print("\n✅ Test completed!")
        
    except ImportError as e:
        print(f"❌ Could not import AI engine: {str(e)}")
        print("Make sure the Django server is running and the AI module is available.")

def disable_ai():
    """
    Disable AI recommendations
    """
    print("\n🚫 Disable AI Recommendations")
    print("-" * 30)
    
    confirm = input("Are you sure you want to disable AI recommendations? (y/N): ").strip().lower()
    
    if confirm == 'y':
        # Update settings to disable AI
        env_file = '.env'
        env_lines = []
        
        if os.path.exists(env_file):
            with open(env_file, 'r') as f:
                env_lines = f.readlines()
        
        # Add AI disabled flag
        ai_disabled_line = 'AI_RECOMMENDATIONS_ENABLED=False\n'
        ai_found = False
        
        for i, line in enumerate(env_lines):
            if line.startswith('AI_RECOMMENDATIONS_ENABLED='):
                env_lines[i] = ai_disabled_line
                ai_found = True
                break
        
        if not ai_found:
            env_lines.append(ai_disabled_line)
        
        with open(env_file, 'w') as f:
            f.writelines(env_lines)
        
        print("✅ AI recommendations disabled!")
        print("🔄 Please restart your Django server for changes to take effect.")
    else:
        print("❌ Operation cancelled.")

def show_configuration():
    """
    Show current AI configuration
    """
    print("\n⚙️ Current AI Configuration")
    print("-" * 30)
    
    # Check environment variables
    api_token = os.environ.get('HUGGINGFACE_API_TOKEN')
    ai_enabled = os.environ.get('AI_RECOMMENDATIONS_ENABLED', 'True').lower() == 'true'
    
    print(f"Hugging Face API Token: {'✅ Configured' if api_token else '❌ Not configured'}")
    print(f"AI Recommendations: {'✅ Enabled' if ai_enabled else '❌ Disabled'}")
    
    if api_token:
        masked_token = api_token[:8] + "..." + api_token[-4:] if len(api_token) > 12 else "***"
        print(f"Token: {masked_token}")
    
    print(f"\nModel: mistralai/Mistral-7B-Instruct-v0.1")
    print(f"Fallback Mode: ✅ Enabled (hardcoded recommendations if AI fails)")
    
    # Check .env file
    env_file = '.env'
    if os.path.exists(env_file):
        print(f"\n📁 Configuration file: {os.path.abspath(env_file)}")
        with open(env_file, 'r') as f:
            lines = f.readlines()
            ai_config_lines = [line.strip() for line in lines if 'AI' in line.upper() or 'HUGGINGFACE' in line.upper()]
            if ai_config_lines:
                print("AI-related settings in .env:")
                for line in ai_config_lines:
                    if 'TOKEN' in line:
                        # Mask token in display
                        if '=' in line:
                            key, value = line.split('=', 1)
                            if value.strip():
                                masked_value = value[:8] + "..." + value[-4:] if len(value) > 12 else "***"
                                print(f"  {key}={masked_value}")
                            else:
                                print(f"  {key}=")
                    else:
                        print(f"  {line}")

if __name__ == "__main__":
    setup_ai_recommendations()

#!/usr/bin/env python3
"""
Environment Setup Tool
Secure way to configure API keys and other sensitive settings
"""

import os
import sys
from pathlib import Path

def setup_api_key():
    """Securely set up the Google Gemini API key."""
    print("🔑 Setting up Google Gemini API Key")
    print("=" * 40)
    
    print("1. Get your API key from: https://aistudio.google.com/app/apikey")
    print("2. Sign in to Google AI Studio")
    print("3. Click 'Create API key' and copy it")
    print()
    
    # Check if .env already exists
    env_path = Path(".env")
    if env_path.exists():
        print("📄 Found existing .env file")
        
        # Read current content
        with open(env_path, 'r') as f:
            content = f.read()
        
        # Check if API key is already set
        if "OPENAI_API_KEY=" in content and "your_google_gemini_api_key_here" not in content:
            current_key = ""
            for line in content.split('\n'):
                if line.startswith("OPENAI_API_KEY="):
                    current_key = line.split('=', 1)[1]
                    break
            
            if current_key and current_key != "your_google_gemini_api_key_here":
                masked_key = current_key[:8] + "..." + current_key[-8:] if len(current_key) > 16 else "***"
                print(f"✅ API key already configured: {masked_key}")
                
                update = input("Do you want to update it? (y/N): ").strip().lower()
                if update != 'y':
                    return True
    
    # Get API key from user
    api_key = input("Enter your Google Gemini API key: ").strip()
    
    if not api_key:
        print("❌ No API key entered")
        return False
    
    if len(api_key) < 20:  # Basic validation
        print("❌ API key seems too short. Please check and try again.")
        return False
    
    # Update .env file
    try:
        # Read existing .env content
        env_content = ""
        if env_path.exists():
            with open(env_path, 'r') as f:
                env_content = f.read()
        
        # Update or add API key
        if "OPENAI_API_KEY=" in env_content:
            # Replace existing key
            lines = env_content.split('\n')
            for i, line in enumerate(lines):
                if line.startswith("OPENAI_API_KEY="):
                    lines[i] = f"OPENAI_API_KEY={api_key}"
                    break
            env_content = '\n'.join(lines)
        else:
            # Add new key
            env_content += f"\nOPENAI_API_KEY={api_key}\n"
        
        # Write back to file
        with open(env_path, 'w') as f:
            f.write(env_content)
        
        print("✅ API key saved to .env file")
        return True
        
    except Exception as e:
        print(f"❌ Error saving API key: {e}")
        return False

def setup_user_email():
    """Set up user email for self-organizer mode."""
    print("\n📧 Setting up User Email (for Self-Organizer mode)")
    print("=" * 50)
    
    env_path = Path(".env")
    
    email = input("Enter your Gmail address (e.g., john@gmail.com): ").strip()
    
    if not email or "@" not in email:
        print("⚠️  Skipping email setup (you can add it later)")
        return True
    
    try:
        # Read existing .env content
        env_content = ""
        if env_path.exists():
            with open(env_path, 'r') as f:
                env_content = f.read()
        
        # Update or add user email
        if "USER_EMAIL=" in env_content:
            # Replace existing email
            lines = env_content.split('\n')
            for i, line in enumerate(lines):
                if line.startswith("USER_EMAIL="):
                    lines[i] = f"USER_EMAIL={email}"
                    break
            env_content = '\n'.join(lines)
        else:
            # Add new email
            env_content += f"\nUSER_EMAIL={email}\n"
        
        # Write back to file
        with open(env_path, 'w') as f:
            f.write(env_content)
        
        print(f"✅ User email set to: {email}")
        return True
        
    except Exception as e:
        print(f"❌ Error saving user email: {e}")
        return False

def setup_organizer_mode():
    """Set up organizer mode."""
    print("\n🤖 Choose Organizer Mode")
    print("=" * 30)
    
    print("1. AI Mode: Uses AI to classify and organize emails")
    print("2. Self Mode: Uses email aliases for organization")
    print()
    
    choice = input("Choose mode (1 for AI, 2 for Self) [1]: ").strip()
    
    mode = "self" if choice == "2" else "ai"
    
    env_path = Path(".env")
    
    try:
        # Read existing .env content
        env_content = ""
        if env_path.exists():
            with open(env_path, 'r') as f:
                env_content = f.read()
        
        # Update or add organizer mode
        if "ORGANIZER_MODE=" in env_content:
            # Replace existing mode
            lines = env_content.split('\n')
            for i, line in enumerate(lines):
                if line.startswith("ORGANIZER_MODE="):
                    lines[i] = f"ORGANIZER_MODE={mode}"
                    break
            env_content = '\n'.join(lines)
        else:
            # Add new mode
            env_content += f"\nORGANIZER_MODE={mode}\n"
        
        # Write back to file
        with open(env_path, 'w') as f:
            f.write(env_content)
        
        print(f"✅ Organizer mode set to: {mode.upper()}")
        
        if mode == "self" and not any("USER_EMAIL=" in line and line.split('=')[1].strip() and "@" in line.split('=')[1] for line in env_content.split('\n')):
            print("⚠️  Self mode requires your email address")
            setup_user_email()
        
        return True
        
    except Exception as e:
        print(f"❌ Error saving organizer mode: {e}")
        return False

def show_current_config():
    """Show current environment configuration."""
    print("\n📋 Current Configuration")
    print("=" * 30)
    
    env_path = Path(".env")
    if not env_path.exists():
        print("❌ No .env file found")
        return
    
    try:
        from dotenv import load_dotenv
        load_dotenv()
        
        # API Key
        api_key = os.getenv("OPENAI_API_KEY", "")
        if api_key and api_key != "your_google_gemini_api_key_here":
            masked_key = api_key[:8] + "..." + api_key[-8:] if len(api_key) > 16 else "***"
            print(f"🤖 API Key: {masked_key}")
        else:
            print("🤖 API Key: ❌ Not configured")
        
        # User Email
        user_email = os.getenv("USER_EMAIL", "")
        if user_email and "@" in user_email:
            print(f"📧 User Email: {user_email}")
        else:
            print("📧 User Email: ❌ Not configured")
        
        # Organizer Mode
        mode = os.getenv("ORGANIZER_MODE", "ai")
        print(f"🔧 Organizer Mode: {mode.upper()}")
        
        # Other settings
        max_labels = os.getenv("MAX_LABELS_PER_EMAIL", "3")
        print(f"🏷️  Max Labels: {max_labels}")
        
        cleanup_enabled = os.getenv("EMAIL_CLEANUP_ENABLED", "false")
        print(f"🧹 Cleanup: {'Enabled' if cleanup_enabled.lower() == 'true' else 'Disabled'}")
        
    except ImportError:
        print("❌ python-dotenv not installed. Run: pip install python-dotenv")
    except Exception as e:
        print(f"❌ Error reading configuration: {e}")

def main():
    """Main setup menu."""
    print("🔐 Personal AI Email Organizer - Environment Setup")
    print("=" * 60)
    
    while True:
        print("\nChoose an option:")
        print("1. Set up Google Gemini API key")
        print("2. Set up user email (for Self mode)")
        print("3. Choose organizer mode (AI vs Self)")
        print("4. Show current configuration")
        print("5. Exit")
        
        choice = input("\nEnter your choice (1-5): ").strip()
        
        if choice == "1":
            setup_api_key()
        elif choice == "2":
            setup_user_email()
        elif choice == "3":
            setup_organizer_mode()
        elif choice == "4":
            show_current_config()
        elif choice == "5":
            print("✅ Environment setup complete!")
            print("\nNext steps:")
            print("  1. Run: python test_setup.py  # Test your configuration")
            print("  2. Run: python main.py --once  # Test the email organizer")
            break
        else:
            print("❌ Invalid choice. Please enter 1-5.")

if __name__ == "__main__":
    main()
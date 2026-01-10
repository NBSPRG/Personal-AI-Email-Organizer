#!/usr/bin/env python3
"""
Email Organizer Configuration Tool
Helper script to configure and test the email organizer modes.
"""

import json
import os
import sys
from pathlib import Path

def load_config():
    """Load current configuration."""
    config_path = Path("config/config.json")
    if not config_path.exists():
        print("❌ Config file not found. Please run from the project root directory.")
        return None
    
    try:
        with open(config_path, 'r') as f:
            return json.load(f)
    except Exception as e:
        print(f"❌ Error loading config: {e}")
        return None

def save_config(config):
    """Save configuration."""
    config_path = Path("config/config.json")
    try:
        with open(config_path, 'w') as f:
            json.dump(config, f, indent=2)
        print("✅ Configuration saved successfully!")
        return True
    except Exception as e:
        print(f"❌ Error saving config: {e}")
        return False

def setup_ai_mode():
    """Configure AI Email Organizer mode."""
    print("\n🤖 Setting up AI Email Organizer Mode")
    print("=" * 50)
    
    config = load_config()
    if not config:
        return False
    
    config["organizer_mode"] = "ai"
    config["max_labels_per_email"] = 3
    
    # Ask for OpenAI API key
    api_key = input("Enter your OpenAI API Key (or press Enter to skip): ").strip()
    if api_key:
        env_path = Path(".env")
        try:
            # Read existing .env or create new
            env_content = ""
            if env_path.exists():
                with open(env_path, 'r') as f:
                    env_content = f.read()
            
            # Update or add OPENAI_API_KEY
            if "OPENAI_API_KEY=" in env_content:
                lines = env_content.split('\n')
                lines = [line if not line.startswith("OPENAI_API_KEY=") 
                        else f"OPENAI_API_KEY={api_key}" for line in lines]
                env_content = '\n'.join(lines)
            else:
                env_content += f"\nOPENAI_API_KEY={api_key}\n"
            
            with open(env_path, 'w') as f:
                f.write(env_content)
            print("✅ API key saved to .env file")
        except Exception as e:
            print(f"❌ Error saving API key: {e}")
    
    # Configure label limits
    try:
        max_labels = input(f"Maximum labels per email [current: {config.get('max_labels_per_email', 3)}]: ").strip()
        if max_labels:
            config["max_labels_per_email"] = int(max_labels)
    except ValueError:
        print("⚠️  Invalid number, keeping current setting")
    
    return save_config(config)

def setup_self_mode():
    """Configure Self Email Organizer mode."""
    print("\n📧 Setting up Self Email Organizer Mode")
    print("=" * 50)
    
    config = load_config()
    if not config:
        return False
    
    config["organizer_mode"] = "self"
    config["max_labels_per_email"] = 3
    
    # Get user email
    user_email = input("Enter your Gmail address (e.g., john@gmail.com): ").strip()
    if not user_email or "@" not in user_email:
        print("❌ Invalid email address")
        return False
    
    config["user_email"] = user_email
    
    # Configure alias settings
    separator = input("Alias separator [current: '+']: ").strip()
    if separator:
        config["self_organizer_settings"]["alias_separator"] = separator
    
    # Configure label limits
    try:
        max_labels = input(f"Maximum labels per email [current: {config.get('max_labels_per_email', 3)}]: ").strip()
        if max_labels:
            config["max_labels_per_email"] = int(max_labels)
    except ValueError:
        print("⚠️  Invalid number, keeping current setting")
    
    print(f"\n📋 Self-organizer will extract labels from emails sent to:")
    print(f"   {user_email.split('@')[0]}+LABEL@{user_email.split('@')[1]}")
    print(f"   Example: {user_email.split('@')[0]}+work@{user_email.split('@')[1]} → 'Work' label")
    print(f"   Example: {user_email.split('@')[0]}+shopping@{user_email.split('@')[1]} → 'Shopping' label")
    
    return save_config(config)

def show_current_config():
    """Display current configuration."""
    config = load_config()
    if not config:
        return
    
    print("\n📋 Current Configuration")
    print("=" * 50)
    
    mode = config.get("organizer_mode", "ai")
    print(f"Mode: {mode.upper()}")
    print(f"Max labels per email: {config.get('max_labels_per_email', 3)}")
    
    if mode == "ai":
        print("AI Settings:")
        print(f"  - Model: {config.get('openai_model', 'gpt-4o-mini')}")
        print(f"  - Categories: {len(config.get('email_categories', []))} categories")
        print(f"  - Priorities: {config.get('priority_levels', [])}")
    elif mode == "self":
        print("Self-organizer Settings:")
        print(f"  - User email: {config.get('user_email', 'Not set')}")
        print(f"  - Alias separator: {config.get('self_organizer_settings', {}).get('alias_separator', '+')}")
    
    print(f"\nProcessing Settings:")
    print(f"  - Check interval: {config.get('check_interval_minutes', 30)} minutes")
    print(f"  - Batch size: {config.get('max_emails_per_batch', 10)} emails")

def test_alias_extraction():
    """Test alias label extraction."""
    config = load_config()
    if not config:
        return
    
    if config.get("organizer_mode") != "self":
        print("❌ Self-organizer mode not configured. Please set it up first.")
        return
    
    user_email = config.get("user_email", "")
    separator = config.get("self_organizer_settings", {}).get("alias_separator", "+")
    
    if not user_email:
        print("❌ User email not configured")
        return
    
    print(f"\n🧪 Testing Alias Extraction")
    print("=" * 50)
    print(f"User email: {user_email}")
    print(f"Separator: '{separator}'")
    print()
    
    base_email = user_email.split("@")[0]
    domain = user_email.split("@")[1]
    
    while True:
        test_address = input("Enter test email address (or 'quit' to exit): ").strip()
        if test_address.lower() in ['quit', 'exit', 'q']:
            break
        
        if separator in test_address and test_address.endswith(f"@{domain}"):
            local_part = test_address.split("@")[0]
            if separator in local_part:
                parts = local_part.split(separator)
                base_part = parts[0]
                if base_part == base_email and len(parts) > 1:
                    labels = [part.strip() for part in parts[1:] if part.strip()]
                    print(f"✅ Would extract labels: {labels}")
                else:
                    print("❌ Base email doesn't match")
            else:
                print("❌ No separator found in local part")
        else:
            print("❌ Not a valid alias for this user")
        print()

def main():
    """Main configuration menu."""
    print("🚀 Email Organizer Configuration Tool")
    print("=" * 50)
    
    while True:
        print("\nChoose an option:")
        print("1. Set up AI Email Organizer")
        print("2. Set up Self Email Organizer")  
        print("3. Show current configuration")
        print("4. Test alias extraction (Self mode)")
        print("5. Exit")
        
        choice = input("\nEnter your choice (1-5): ").strip()
        
        if choice == "1":
            setup_ai_mode()
        elif choice == "2":
            setup_self_mode()
        elif choice == "3":
            show_current_config()
        elif choice == "4":
            test_alias_extraction()
        elif choice == "5":
            print("👋 Goodbye!")
            break
        else:
            print("❌ Invalid choice. Please enter 1-5.")

if __name__ == "__main__":
    main()
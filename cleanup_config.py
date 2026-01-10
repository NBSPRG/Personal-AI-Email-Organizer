#!/usr/bin/env python3
"""
Email Cleanup Configuration Tool
Helper script to configure and manage email cleanup rules.
"""

import json
import os
import sys
from pathlib import Path
from datetime import datetime, timedelta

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

def show_cleanup_config():
    """Display current cleanup configuration."""
    config = load_config()
    if not config:
        return
    
    cleanup = config.get("email_cleanup", {})
    
    print("\n📋 Email Cleanup Configuration")
    print("=" * 50)
    
    enabled = cleanup.get("enabled", False)
    print(f"Status: {'🟢 Enabled' if enabled else '🔴 Disabled'}")
    
    if not enabled:
        print("ℹ️  Use option 1 to enable email cleanup")
        return
    
    print(f"Safe mode: {'🛡️  Enabled' if cleanup.get('safe_mode', True) else '⚠️  Disabled'}")
    print(f"Require confirmation: {'✅ Yes' if cleanup.get('require_confirmation', True) else '❌ No'}")
    print(f"Max deletions per run: {cleanup.get('max_deletions_per_run', 100)}")
    
    rules = cleanup.get("cleanup_rules", [])
    if rules:
        print(f"\nCleanup Rules ({len(rules)}):")
        for i, rule in enumerate(rules, 1):
            label = rule.get("label", "Unknown")
            days = rule.get("delete_older_than_days", 30)
            action = rule.get("action", "delete")
            action_icon = "🗑️" if action == "delete" else "📦"
            print(f"  {i}. {action_icon} {label}: {action} emails older than {days} days")
    else:
        print("\n📭 No cleanup rules configured")

def enable_disable_cleanup():
    """Enable or disable email cleanup."""
    config = load_config()
    if not config:
        return
    
    if "email_cleanup" not in config:
        config["email_cleanup"] = {
            "enabled": False,
            "cleanup_rules": [],
            "safe_mode": True,
            "max_deletions_per_run": 100,
            "require_confirmation": True
        }
    
    current_status = config["email_cleanup"].get("enabled", False)
    new_status = not current_status
    
    config["email_cleanup"]["enabled"] = new_status
    
    if save_config(config):
        status_text = "enabled" if new_status else "disabled"
        print(f"✅ Email cleanup {status_text}")

def add_cleanup_rule():
    """Add a new cleanup rule."""
    config = load_config()
    if not config:
        return
    
    if "email_cleanup" not in config:
        config["email_cleanup"] = {
            "enabled": False,
            "cleanup_rules": [],
            "safe_mode": True,
            "max_deletions_per_run": 100,
            "require_confirmation": True
        }
    
    print("\n➕ Adding New Cleanup Rule")
    print("=" * 30)
    
    # Get label name
    label = input("Enter label name (e.g., Newsletter, Promotion, Social): ").strip()
    if not label:
        print("❌ Label name is required")
        return
    
    # Get number of days
    try:
        days_input = input("Delete emails older than how many days? [30]: ").strip()
        days = int(days_input) if days_input else 30
        if days < 1:
            print("❌ Days must be positive")
            return
    except ValueError:
        print("❌ Invalid number of days")
        return
    
    # Get action
    print("\\nChoose action:")
    print("1. Delete permanently")
    print("2. Archive (remove from inbox)")
    
    action_choice = input("Enter choice (1-2) [1]: ").strip()
    action = "archive" if action_choice == "2" else "delete"
    
    # Create rule
    rule = {
        "label": label,
        "delete_older_than_days": days,
        "action": action
    }
    
    # Add to config
    config["email_cleanup"]["cleanup_rules"].append(rule)
    
    if save_config(config):
        action_icon = "🗑️" if action == "delete" else "📦"
        print(f"✅ Added rule: {action_icon} {label} - {action} emails older than {days} days")
        
        cutoff_date = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
        print(f"ℹ️  This will affect emails in '{label}' from before {cutoff_date}")

def remove_cleanup_rule():
    """Remove a cleanup rule."""
    config = load_config()
    if not config:
        return
    
    rules = config.get("email_cleanup", {}).get("cleanup_rules", [])
    if not rules:
        print("❌ No cleanup rules to remove")
        return
    
    print("\\n🗑️ Remove Cleanup Rule")
    print("=" * 30)
    
    for i, rule in enumerate(rules, 1):
        label = rule.get("label", "Unknown")
        days = rule.get("delete_older_than_days", 30)
        action = rule.get("action", "delete")
        action_icon = "🗑️" if action == "delete" else "📦"
        print(f"  {i}. {action_icon} {label}: {action} emails older than {days} days")
    
    try:
        choice = input(f"\\nEnter rule number to remove (1-{len(rules)}): ").strip()
        index = int(choice) - 1
        
        if 0 <= index < len(rules):
            removed_rule = rules.pop(index)
            if save_config(config):
                print(f"✅ Removed rule for '{removed_rule['label']}'")
        else:
            print("❌ Invalid rule number")
    except ValueError:
        print("❌ Invalid input")

def configure_safety_settings():
    """Configure safety settings for cleanup."""
    config = load_config()
    if not config:
        return
    
    if "email_cleanup" not in config:
        print("❌ Email cleanup not configured. Enable it first.")
        return
    
    cleanup = config["email_cleanup"]
    
    print("\\n🛡️ Safety Settings")
    print("=" * 30)
    
    # Safe mode
    current_safe = cleanup.get("safe_mode", True)
    print(f"Safe mode (limits deletions to 50 per rule): {'🟢 On' if current_safe else '🔴 Off'}")
    toggle_safe = input("Toggle safe mode? (y/N): ").strip().lower() == 'y'
    if toggle_safe:
        cleanup["safe_mode"] = not current_safe
    
    # Confirmation requirement
    current_confirm = cleanup.get("require_confirmation", True)
    print(f"Require confirmation: {'🟢 On' if current_confirm else '🔴 Off'}")
    toggle_confirm = input("Toggle confirmation requirement? (y/N): ").strip().lower() == 'y'
    if toggle_confirm:
        cleanup["require_confirmation"] = not current_confirm
    
    # Max deletions per run
    current_max = cleanup.get("max_deletions_per_run", 100)
    print(f"Max deletions per run: {current_max}")
    new_max_input = input(f"Enter new max deletions per run [{current_max}]: ").strip()
    if new_max_input:
        try:
            new_max = int(new_max_input)
            if new_max > 0:
                cleanup["max_deletions_per_run"] = new_max
            else:
                print("❌ Must be positive number")
        except ValueError:
            print("❌ Invalid number")
    
    if save_config(config):
        print("✅ Safety settings updated")

def test_cleanup():
    """Test cleanup rules without executing."""
    print("\\n🧪 Testing Cleanup Rules")
    print("=" * 30)
    print("This would run: python main.py --preview-cleanup")
    print("\\n🔧 To actually test with the email organizer:")
    print("  python main.py --preview-cleanup")
    print("  python main.py --cleanup --preview")
    print("  python main.py --cleanup --force  # ⚠️ Actually deletes emails")

def main():
    """Main cleanup configuration menu."""
    print("🧹 Email Cleanup Configuration Tool")
    print("=" * 50)
    
    while True:
        print("\\nChoose an option:")
        print("1. Enable/Disable email cleanup")
        print("2. Add cleanup rule") 
        print("3. Remove cleanup rule")
        print("4. Configure safety settings")
        print("5. Show current configuration")
        print("6. Test cleanup (preview)")
        print("7. Exit")
        
        choice = input("\\nEnter your choice (1-7): ").strip()
        
        if choice == "1":
            enable_disable_cleanup()
        elif choice == "2":
            add_cleanup_rule()
        elif choice == "3":
            remove_cleanup_rule()
        elif choice == "4":
            configure_safety_settings()
        elif choice == "5":
            show_cleanup_config()
        elif choice == "6":
            test_cleanup()
        elif choice == "7":
            print("👋 Goodbye!")
            break
        else:
            print("❌ Invalid choice. Please enter 1-7.")

if __name__ == "__main__":
    main()
#!/usr/bin/env python3
"""
Gmail Account Re-Authentication Setup
This script helps you set up Gmail credentials for the CORRECT account.
"""

import os
import json

def main():
    print("🔧 Gmail Account Re-Authentication Setup")
    print("=" * 50)
    print()
    
    # Check current configuration
    print("📧 Current Email Configuration:")
    print(f"   Configured Email: chandanues@gmail.com")
    print(f"   Previous Wrong Email: aarthavues@gmail.com")
    print()
    
    # Check credentials directory
    creds_dir = "credentials"
    if not os.path.exists(creds_dir):
        os.makedirs(creds_dir)
        print(f"✅ Created {creds_dir} directory")
    
    # Check if any credential files exist
    gmail_creds = os.path.join(creds_dir, "gmail_credentials.json")
    gmail_token = os.path.join(creds_dir, "gmail_token.json")
    
    print("🧹 Authentication File Status:")
    print(f"   Gmail Credentials: {'❌ Missing' if not os.path.exists(gmail_creds) else '✅ Exists'}")
    print(f"   Gmail Token: {'❌ Missing' if not os.path.exists(gmail_token) else '✅ Exists'}")
    print()
    
    if not os.path.exists(gmail_creds):
        print("⚠️  Gmail credentials file is missing!")
        print()
        print("📝 To set up Gmail API credentials:")
        print("1. Go to: https://console.cloud.google.com/")
        print("2. Create a new project or select existing")
        print("3. Enable Gmail API")
        print("4. Go to Credentials → Create Credentials → OAuth 2.0 Client IDs")
        print("5. Choose 'Desktop Application'")
        print("6. Download the JSON file")
        print("7. Save it as 'credentials/gmail_credentials.json'")
        print()
        
    print("🔑 Important Authentication Notes:")
    print("   ⚠️  When the browser opens for Gmail OAuth:")
    print(f"   ✅ Make sure to login with: chandanues@gmail.com")
    print(f"   ❌ DO NOT login with: aarthavues@gmail.com")
    print()
    print("   If the wrong account appears by default:")
    print("   1. Click 'Use another account' or 'Add account'")
    print("   2. Enter: chandanues@gmail.com")
    print("   3. Complete the authentication")
    print()
    
    print("🚀 Next Steps:")
    print("1. Ensure gmail_credentials.json exists")
    print("2. Run: python main.py")
    print("3. When browser opens, authenticate with chandanues@gmail.com")
    print("4. Grant permission to access Gmail")
    print("5. Application should now use the correct account!")
    print()

if __name__ == "__main__":
    main()
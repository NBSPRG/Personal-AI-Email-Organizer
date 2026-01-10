#!/usr/bin/env python3
"""
Quick setup test to verify installation
"""

import sys
import os

def test_imports():
    """Test if all required packages can be imported."""
    print("🧪 Testing package imports...")
    
    try:
        from google.auth.transport.requests import Request
        print("✅ Google Auth - OK")
    except ImportError as e:
        print(f"❌ Google Auth failed: {e}")
        return False
    
    try:
        from google_auth_oauthlib.flow import InstalledAppFlow
        print("✅ Google OAuth - OK")
    except ImportError as e:
        print(f"❌ Google OAuth failed: {e}")
        return False
    
    try:
        from googleapiclient.discovery import build
        print("✅ Google API Client - OK")
    except ImportError as e:
        print(f"❌ Google API Client failed: {e}")
        return False
    
    try:
        import openai
        print("✅ OpenAI - OK")
    except ImportError as e:
        print(f"❌ OpenAI failed: {e}")
        return False
    
    try:
        import requests
        print("✅ Requests - OK")
    except ImportError as e:
        print(f"❌ Requests failed: {e}")
        return False
    
    try:
        from dotenv import load_dotenv
        print("✅ Python dotenv - OK")
    except ImportError as e:
        print(f"❌ Python dotenv failed: {e}")
        return False
    
    return True

def test_config():
    """Test if configuration loads properly."""
    print("\n📋 Testing configuration...")
    
    try:
        from config.settings import Settings
        settings = Settings()
        print("✅ Configuration loads successfully")
        
        print(f"  - Organizer mode: {settings.organizer_mode}")
        print(f"  - Max labels per email: {settings.max_labels_per_email}")
        print(f"  - Gmail credentials file: {settings.gmail_credentials_file}")
        
        return True
    except Exception as e:
        print(f"❌ Configuration failed: {e}")
        return False

def test_gmail_credentials():
    """Check if Gmail credentials file exists."""
    print("\n🔑 Checking Gmail credentials...")
    
    creds_path = "credentials/gmail_credentials.json"
    if os.path.exists(creds_path):
        print("✅ Gmail credentials file found")
        return True
    else:
        print("⚠️  Gmail credentials file not found")
        print(f"   Expected location: {creds_path}")
        print("   Please download from Google Cloud Console")
        return False

def test_api_key():
    """Check if OpenAI API key is configured."""
    print("\n🤖 Checking AI API key...")
    
    from dotenv import load_dotenv
    load_dotenv()
    
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print("⚠️  OpenAI API key not found")
        print("   Add OPENAI_API_KEY to .env file")
        return False
    
    if api_key == "your_google_gemini_api_key_here":
        print("⚠️  API key still has placeholder value")
        print("   Replace with your actual API key")
        return False
    
    if len(api_key) < 10:
        print("⚠️  API key seems too short")
        return False
    
    print("✅ API key configured in .env file")
    return True

def test_env_file():
    """Check if .env file has all required settings."""
    print("\n📄 Checking .env file configuration...")
    
    if not os.path.exists(".env"):
        print("❌ .env file not found")
        return False
    
    from dotenv import load_dotenv
    load_dotenv()
    
    required_settings = {
        "OPENAI_API_KEY": "API key for AI functionality",
        "ORGANIZER_MODE": "ai or self mode",
        "MAX_LABELS_PER_EMAIL": "maximum labels per email"
    }
    
    missing_settings = []
    for setting, description in required_settings.items():
        value = os.getenv(setting)
        if not value:
            missing_settings.append(f"   {setting} - {description}")
        else:
            print(f"✅ {setting} = {value}")
    
    if missing_settings:
        print("⚠️  Missing settings in .env file:")
        for setting in missing_settings:
            print(setting)
        return False
    
    print("✅ All required settings found in .env file")
    return True

def main():
    """Run all tests."""
    print("🚀 Personal AI Email Organizer - Setup Test")
    print("=" * 50)
    
    tests = [
        ("Package Imports", test_imports),
        ("Configuration", test_config),
        ("Gmail Credentials", test_gmail_credentials),
        ("Environment File", test_env_file),
        ("API Key", test_api_key)
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} failed with error: {e}")
            results.append((test_name, False))
    
    print("\n📊 Test Results Summary:")
    print("=" * 30)
    
    all_passed = True
    for test_name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} {test_name}")
        if not passed:
            all_passed = False
    
    if all_passed:
        print("\n🎉 All tests passed! You can run the email organizer.")
        print("Next step: python main.py --once")
    else:
        print("\n⚠️  Some tests failed. Please fix the issues above.")
    
    return all_passed

if __name__ == "__main__":
    main()
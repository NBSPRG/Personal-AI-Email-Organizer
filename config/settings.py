"""
Configuration settings for the Email Organizer Agent
"""

import os
from pathlib import Path
from typing import List, Dict, Any
from dataclasses import dataclass, field
import json
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


@dataclass
class Settings:
    """Application settings loaded from environment variables and config files."""
    
    # Gmail API settings
    gmail_credentials_file: str = field(default="credentials/gmail_credentials.json")
    gmail_token_file: str = field(default="credentials/gmail_token.json")
    gmail_scopes: List[str] = field(default_factory=lambda: [
        'https://www.googleapis.com/auth/gmail.readonly',
        'https://www.googleapis.com/auth/gmail.modify',
        'https://www.googleapis.com/auth/gmail.labels'
    ])
    
    # OpenAI API settings
    openai_api_key: str = field(default_factory=lambda: os.getenv("OPENAI_API_KEY", ""))
    openai_model: str = field(default_factory=lambda: os.getenv("OPENAI_MODEL", "gpt-4o-mini"))
    openai_max_tokens: int = field(default=1000)
    openai_temperature: float = field(default=0.3)
    
    # Email processing settings
    max_emails_per_batch: int = field(default=50)
    check_interval_minutes: int = field(default=30)
    days_to_look_back: int = field(default=7)
    
    # Email categories
    email_categories: List[str] = field(default_factory=lambda: [
        "Work",
        "Personal", 
        "Promotion",
        "Urgent",
        "Meeting",
        "Newsletter",
        "Social",
        "Finance",
        "Travel",
        "Shopping",
        "Spam",
        "Other"
    ])
    
    # Priority levels
    priority_levels: List[str] = field(default_factory=lambda: [
        "Critical",
        "High", 
        "Medium",
        "Low"
    ])
    
    # Auto-response settings
    enable_auto_responses: bool = field(default=True)  # Enable auto-draft generation
    auto_response_categories: List[str] = field(default_factory=lambda: [
        "Meeting",
        "Work",
        "Urgent"
    ])
    
    # Label settings
    label_prefix: str = field(default="")  # No prefix, just clean label names
    create_labels_if_missing: bool = field(default=True)
    
    def __post_init__(self):
        """Load additional settings from config file."""
        self._load_from_config_file()
        self._validate_settings()
    
    def _load_from_config_file(self):
        """Load settings from config.json if it exists."""
        config_file = Path("config/config.json")
        if config_file.exists():
            try:
                with open(config_file, 'r') as f:
                    config_data = json.load(f)
                
                # Update settings with config file values
                for key, value in config_data.items():
                    if hasattr(self, key):
                        setattr(self, key, value)
                        
            except Exception as e:
                print(f"Warning: Could not load config file: {e}")
    
    def _validate_settings(self):
        """Validate that required settings are present."""
        if not self.openai_api_key:
            raise ValueError("OPENAI_API_KEY environment variable is required")
        
        # Check if credential files exist
        gmail_creds = Path(self.gmail_credentials_file)
        if not gmail_creds.exists():
            print(f"Warning: Gmail credentials file not found at {gmail_creds}")
            print("Please place your Gmail API credentials there.")
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert settings to dictionary."""
        return {
            field.name: getattr(self, field.name) 
            for field in self.__dataclass_fields__.values()
        }
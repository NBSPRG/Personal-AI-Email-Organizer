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
    gmail_credentials_file: str = field(default_factory=lambda: os.getenv("GMAIL_CREDENTIALS_FILE", "credentials/gmail_credentials.json"))
    gmail_token_file: str = field(default_factory=lambda: os.getenv("GMAIL_TOKEN_FILE", "credentials/gmail_token.json"))
    gmail_scopes: List[str] = field(default_factory=lambda: [
        'https://www.googleapis.com/auth/gmail.readonly',
        'https://www.googleapis.com/auth/gmail.modify',
        'https://www.googleapis.com/auth/gmail.labels'
    ])
    
    # OpenAI API settings
    openai_api_key: str = field(default_factory=lambda: os.getenv("OPENAI_API_KEY", ""))
    openai_model: str = field(default_factory=lambda: os.getenv("OPENAI_MODEL", "gemini-2.0-flash"))
    openai_max_tokens: int = field(default_factory=lambda: int(os.getenv("OPENAI_MAX_TOKENS", "1000")))
    openai_temperature: float = field(default_factory=lambda: float(os.getenv("OPENAI_TEMPERATURE", "0.3")))
    
    # Email processing settings
    max_emails_per_batch: int = field(default_factory=lambda: int(os.getenv("MAX_EMAILS_PER_BATCH", "10")))
    check_interval_minutes: int = field(default_factory=lambda: int(os.getenv("CHECK_INTERVAL_MINUTES", "30")))
    days_to_look_back: int = field(default_factory=lambda: int(os.getenv("DAYS_TO_LOOK_BACK", "1")))
    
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
    
    # Organizer mode settings
    organizer_mode: str = field(default_factory=lambda: os.getenv("ORGANIZER_MODE", "ai"))  # "ai" or "self"
    user_email: str = field(default_factory=lambda: os.getenv("USER_EMAIL", ""))
    max_labels_per_email: int = field(default_factory=lambda: int(os.getenv("MAX_LABELS_PER_EMAIL", "3")))
    
    # Self organizer settings
    self_organizer_settings: Dict[str, Any] = field(default_factory=lambda: {
        "extract_from_to_field": True,
        "alias_separator": "+"
    })
    
    # Email cleanup settings
    email_cleanup: Dict[str, Any] = field(default_factory=lambda: {
        "enabled": os.getenv("EMAIL_CLEANUP_ENABLED", "false").lower() == "true",
        "cleanup_rules": [],
        "safe_mode": os.getenv("SAFE_MODE", "true").lower() == "true",
        "max_deletions_per_run": int(os.getenv("MAX_DELETIONS_PER_RUN", "100")),
        "require_confirmation": os.getenv("REQUIRE_CONFIRMATION", "true").lower() == "true"
    })
    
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
        if not self.openai_api_key and self.organizer_mode == "ai":
            raise ValueError("OPENAI_API_KEY environment variable is required for AI mode")
        
        if self.organizer_mode not in ["ai", "self"]:
            raise ValueError("organizer_mode must be either 'ai' or 'self'")
        
        if self.organizer_mode == "self" and not self.user_email:
            raise ValueError("user_email is required for self organizer mode")
        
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
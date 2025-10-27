"""
Test configuration for pytest
"""

import os
import sys
import pytest
from unittest.mock import patch

# Add src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

# Mock environment variables for testing
@pytest.fixture(autouse=True)
def mock_env_vars():
    """Mock environment variables for all tests."""
    with patch.dict(os.environ, {
        'OPENAI_API_KEY': 'test_key',
        'GMAIL_CREDENTIALS_FILE': 'test_credentials.json',
        'GMAIL_TOKEN_FILE': 'test_token.json'
    }):
        yield

# Configure async test settings
@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    import asyncio
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

# Mock OpenAI API key for all tests
@pytest.fixture(autouse=True)
def mock_openai():
    """Mock OpenAI API for all tests."""
    with patch('openai.api_key', 'test_key'):
        yield
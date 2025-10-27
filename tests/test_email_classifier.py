"""
Unit tests for email classifier
"""

import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock
from datetime import datetime

from src.ai_processor.email_classifier import EmailClassifier
from src.gmail_client.gmail_service import EmailMessage
from config.settings import Settings


@pytest.fixture
def settings():
    """Create test settings."""
    return Settings()


@pytest.fixture
def classifier(settings):
    """Create email classifier instance."""
    with patch('openai.api_key'):
        return EmailClassifier(settings)


@pytest.fixture
def sample_email():
    """Create sample email for testing."""
    return EmailMessage(
        id="test_123",
        thread_id="thread_456",
        subject="Urgent: Project deadline tomorrow",
        sender="boss@company.com",
        recipient="user@company.com",
        body="We need to complete the project by tomorrow. This is very urgent.",
        html_body="<p>We need to complete the project by tomorrow. This is very urgent.</p>",
        date=datetime.now(),
        labels=["INBOX", "UNREAD"],
        is_unread=True,
        attachments=[],
        snippet="We need to complete the project by tomorrow..."
    )


class TestEmailClassifier:
    """Test cases for EmailClassifier."""
    
    @pytest.mark.asyncio
    async def test_classify_email_success(self, classifier, sample_email):
        """Test successful email classification."""
        mock_response = '''
        {
            "category": "Work",
            "priority": "Critical",
            "reasoning": "Contains urgent deadline",
            "confidence": 0.9
        }
        '''
        
        with patch.object(classifier, '_call_openai', return_value=mock_response):
            result = await classifier.classify_email(sample_email)
            
            assert result['category'] == 'Work'
            assert result['priority'] == 'Critical'
            assert result['confidence'] == 0.9
    
    @pytest.mark.asyncio
    async def test_classify_email_error_handling(self, classifier, sample_email):
        """Test error handling in classification."""
        with patch.object(classifier, '_call_openai', side_effect=Exception("API Error")):
            result = await classifier.classify_email(sample_email)
            
            # Should return default classification
            assert result['category'] == 'Other'
            assert result['priority'] == 'Medium'
            assert result['confidence'] == 0.1
    
    @pytest.mark.asyncio
    async def test_classify_emails_batch(self, classifier):
        """Test batch classification."""
        emails = [
            EmailMessage(
                id=f"test_{i}",
                thread_id=f"thread_{i}",
                subject=f"Test email {i}",
                sender="test@example.com",
                recipient="user@example.com",
                body=f"Test content {i}",
                html_body="",
                date=datetime.now(),
                labels=["INBOX"],
                is_unread=True,
                attachments=[],
                snippet=f"Test snippet {i}"
            )
            for i in range(3)
        ]
        
        mock_response = '''
        {
            "category": "Other",
            "priority": "Low",
            "reasoning": "Test email",
            "confidence": 0.5
        }
        '''
        
        with patch.object(classifier, '_call_openai', return_value=mock_response):
            results = await classifier.classify_emails_batch(emails)
            
            assert len(results) == 3
            for result in results:
                assert result['category'] == 'Other'
    
    def test_prepare_email_text(self, classifier, sample_email):
        """Test email text preparation."""
        text = classifier._prepare_email_text(sample_email)
        
        assert "Subject: Urgent: Project deadline tomorrow" in text
        assert "From: boss@company.com" in text
        assert "We need to complete the project" in text
    
    def test_validate_classification(self, classifier):
        """Test classification validation."""
        valid_result = {
            "category": "Work",
            "priority": "High",
            "reasoning": "Test"
        }
        
        invalid_result = {
            "category": "InvalidCategory",
            "priority": "High"
        }
        
        assert classifier._validate_classification(valid_result) is True
        assert classifier._validate_classification(invalid_result) is False
    
    @pytest.mark.asyncio
    async def test_get_smart_labels(self, classifier, sample_email):
        """Test smart label generation."""
        mock_response = '["PROJECT_DEADLINE", "URGENT_TASK", "WORK_ITEM"]'
        
        with patch.object(classifier, '_call_openai', return_value=mock_response):
            labels = await classifier.get_smart_labels(sample_email)
            
            assert len(labels) == 3
            assert "PROJECT_DEADLINE" in labels
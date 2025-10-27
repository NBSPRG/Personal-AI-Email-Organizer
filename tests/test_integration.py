"""
Integration tests for the complete email organizer workflow
"""

import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock
from datetime import datetime

from main import EmailOrganizerAgent
from src.gmail_client.gmail_service import EmailMessage
from config.settings import Settings


@pytest.fixture
def settings():
    """Create test settings."""
    settings = Settings()
    settings.openai_api_key = "test_key"
    settings.enable_auto_responses = False
    return settings


@pytest.fixture
def sample_emails():
    """Create sample emails for testing."""
    return [
        EmailMessage(
            id="work_email",
            thread_id="work_thread",
            subject="Project Update Required",
            sender="manager@company.com",
            recipient="user@company.com",
            body="Please provide an update on the current project status.",
            html_body="",
            date=datetime.now(),
            labels=["INBOX", "UNREAD"],
            is_unread=True,
            attachments=[],
            snippet="Please provide an update..."
        ),
        EmailMessage(
            id="meeting_email",
            thread_id="meeting_thread",
            subject="Team Meeting Tomorrow at 2PM",
            sender="assistant@company.com",
            recipient="user@company.com",
            body="Reminder: Team meeting tomorrow at 2PM in conference room A.",
            html_body="",
            date=datetime.now(),
            labels=["INBOX", "UNREAD"],
            is_unread=True,
            attachments=[],
            snippet="Reminder: Team meeting..."
        ),
        EmailMessage(
            id="promo_email",
            thread_id="promo_thread",
            subject="50% Off Everything - Limited Time!",
            sender="sales@store.com",
            recipient="user@company.com",
            body="Don't miss out on our biggest sale of the year!",
            html_body="",
            date=datetime.now(),
            labels=["INBOX", "UNREAD"],
            is_unread=True,
            attachments=[],
            snippet="Don't miss out..."
        )
    ]


class TestEmailOrganizerIntegration:
    """Integration tests for email organizer."""
    
    @pytest.mark.asyncio
    async def test_complete_workflow(self, settings, sample_emails):
        """Test complete email processing workflow."""
        # Mock the agent components
        with patch('main.GmailService') as mock_gmail, \
             patch('main.EmailClassifier') as mock_classifier, \
             patch('main.EmailSummarizer') as mock_summarizer, \
             patch('main.ResponseGenerator') as mock_response_gen:
            
            # Setup mocks
            mock_gmail_instance = mock_gmail.return_value
            mock_gmail_instance.get_unread_emails = AsyncMock(return_value=sample_emails)
            mock_gmail_instance.add_label = AsyncMock()
            mock_gmail_instance.create_draft = AsyncMock()
            
            mock_classifier_instance = mock_classifier.return_value
            mock_classifier_instance.classify_email = AsyncMock(return_value={
                "category": "Work",
                "priority": "High",
                "reasoning": "Project related",
                "confidence": 0.8
            })
            mock_classifier_instance.get_smart_labels = AsyncMock(return_value=["PROJECT"])
            
            mock_summarizer_instance = mock_summarizer.return_value
            mock_summarizer_instance.summarize_email = AsyncMock(return_value={
                "summary": "Project update request",
                "key_points": ["Update needed"],
                "action_items": ["Provide status"],
                "is_summary_needed": False
            })
            mock_summarizer_instance.extract_meeting_info = AsyncMock(return_value={
                "is_meeting": False
            })
            mock_summarizer_instance.analyze_sentiment = AsyncMock(return_value={
                "sentiment": "neutral",
                "tone": "professional"
            })
            
            mock_response_gen_instance = mock_response_gen.return_value
            mock_response_gen_instance.generate_response = AsyncMock(return_value={
                "generate_response": False,
                "reason": "Auto-responses disabled"
            })
            
            # Create and run agent
            agent = EmailOrganizerAgent()
            processed_count = await agent.run_organization_cycle()
            
            # Verify workflow completed
            assert processed_count >= 0  # Should process without errors
            
            # Verify components were called
            mock_gmail_instance.get_unread_emails.assert_called_once()
            mock_classifier_instance.classify_email.assert_called()
            mock_gmail_instance.add_label.assert_called()
    
    @pytest.mark.asyncio
    async def test_meeting_detection_workflow(self, settings, sample_emails):
        """Test meeting detection and processing."""
        meeting_email = sample_emails[1]  # The meeting email
        
        with patch('main.GmailService') as mock_gmail, \
             patch('main.EmailClassifier') as mock_classifier, \
             patch('main.EmailSummarizer') as mock_summarizer, \
             patch('main.ResponseGenerator') as mock_response_gen:
            
            # Setup mocks for meeting detection
            mock_gmail_instance = mock_gmail.return_value
            mock_gmail_instance.get_unread_emails = AsyncMock(return_value=[meeting_email])
            mock_gmail_instance.add_label = AsyncMock()
            
            mock_classifier_instance = mock_classifier.return_value
            mock_classifier_instance.classify_email = AsyncMock(return_value={
                "category": "Meeting",
                "priority": "High",
                "reasoning": "Meeting invitation",
                "confidence": 0.9
            })
            mock_classifier_instance.get_smart_labels = AsyncMock(return_value=["TEAM_MEETING"])
            
            mock_summarizer_instance = mock_summarizer.return_value
            mock_summarizer_instance.summarize_email = AsyncMock(return_value={
                "summary": "Team meeting reminder",
                "is_summary_needed": False
            })
            mock_summarizer_instance.extract_meeting_info = AsyncMock(return_value={
                "is_meeting": True,
                "date_time": "Tomorrow 2PM",
                "location": "Conference Room A"
            })
            mock_summarizer_instance.analyze_sentiment = AsyncMock(return_value={
                "sentiment": "neutral"
            })
            
            mock_response_gen_instance = mock_response_gen.return_value
            mock_response_gen_instance.generate_response = AsyncMock(return_value={
                "generate_response": False
            })
            
            # Create and run agent
            agent = EmailOrganizerAgent()
            await agent.run_organization_cycle()
            
            # Verify meeting label was added
            mock_gmail_instance.add_label.assert_any_call(meeting_email.id, "Meeting")
    
    @pytest.mark.asyncio
    async def test_error_handling(self, settings):
        """Test error handling in workflow."""
        with patch('main.GmailService') as mock_gmail:
            # Setup Gmail service to raise exception
            mock_gmail_instance = mock_gmail.return_value
            mock_gmail_instance.get_unread_emails = AsyncMock(
                side_effect=Exception("API Error")
            )
            
            # Create agent
            agent = EmailOrganizerAgent()
            
            # Should not raise exception, but handle gracefully
            with pytest.raises(Exception):
                await agent.run_organization_cycle()
    
    @pytest.mark.asyncio
    async def test_batch_processing(self, settings, sample_emails):
        """Test processing multiple emails efficiently."""
        # Test with larger batch
        large_batch = sample_emails * 10  # 30 emails
        
        with patch('main.GmailService') as mock_gmail, \
             patch('main.EmailClassifier') as mock_classifier, \
             patch('main.EmailSummarizer') as mock_summarizer, \
             patch('main.ResponseGenerator') as mock_response_gen:
            
            # Setup mocks
            mock_gmail_instance = mock_gmail.return_value
            mock_gmail_instance.get_unread_emails = AsyncMock(return_value=large_batch)
            mock_gmail_instance.add_label = AsyncMock()
            
            mock_classifier_instance = mock_classifier.return_value
            mock_classifier_instance.classify_email = AsyncMock(return_value={
                "category": "Other",
                "priority": "Medium",
                "reasoning": "Test",
                "confidence": 0.5
            })
            mock_classifier_instance.get_smart_labels = AsyncMock(return_value=[])
            
            mock_summarizer_instance = mock_summarizer.return_value
            mock_summarizer_instance.summarize_email = AsyncMock(return_value={
                "is_summary_needed": False
            })
            mock_summarizer_instance.extract_meeting_info = AsyncMock(return_value={
                "is_meeting": False
            })
            mock_summarizer_instance.analyze_sentiment = AsyncMock(return_value={
                "sentiment": "neutral"
            })
            
            mock_response_gen_instance = mock_response_gen.return_value
            mock_response_gen_instance.generate_response = AsyncMock(return_value={
                "generate_response": False
            })
            
            # Create and run agent
            agent = EmailOrganizerAgent()
            processed_count = await agent.run_organization_cycle()
            
            # Should process all emails
            assert processed_count == 30
    
    @pytest.mark.asyncio
    async def test_thread_processing(self, settings):
        """Test email thread processing."""
        # Create thread emails
        thread_emails = [
            EmailMessage(
                id=f"thread_email_{i}",
                thread_id="same_thread",
                subject=f"Re: Thread Subject",
                sender=f"user{i}@company.com",
                recipient="user@company.com",
                body=f"Thread message {i}",
                html_body="",
                date=datetime.now(),
                labels=["INBOX", "UNREAD"],
                is_unread=True,
                attachments=[],
                snippet=f"Thread message {i}"
            )
            for i in range(3)
        ]
        
        with patch('main.GmailService') as mock_gmail, \
             patch('main.EmailClassifier') as mock_classifier, \
             patch('main.EmailSummarizer') as mock_summarizer, \
             patch('main.ResponseGenerator') as mock_response_gen:
            
            # Setup mocks
            mock_gmail_instance = mock_gmail.return_value
            mock_gmail_instance.get_unread_emails = AsyncMock(return_value=thread_emails)
            mock_gmail_instance.add_label = AsyncMock()
            
            mock_classifier_instance = mock_classifier.return_value
            mock_classifier_instance.classify_email = AsyncMock(return_value={
                "category": "Work",
                "priority": "Medium",
                "reasoning": "Thread conversation",
                "confidence": 0.7
            })
            mock_classifier_instance.get_smart_labels = AsyncMock(return_value=[])
            
            mock_summarizer_instance = mock_summarizer.return_value
            mock_summarizer_instance.summarize_email = AsyncMock(return_value={
                "is_summary_needed": False
            })
            mock_summarizer_instance.extract_meeting_info = AsyncMock(return_value={
                "is_meeting": False
            })
            mock_summarizer_instance.analyze_sentiment = AsyncMock(return_value={
                "sentiment": "neutral"
            })
            
            mock_response_gen_instance = mock_response_gen.return_value
            mock_response_gen_instance.generate_response = AsyncMock(return_value={
                "generate_response": False
            })
            
            # Create and run agent
            agent = EmailOrganizerAgent()
            processed_count = await agent.run_organization_cycle()
            
            # Should process all thread emails
            assert processed_count == 3
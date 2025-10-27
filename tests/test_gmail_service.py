"""
Unit tests for Gmail service
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime

from src.gmail_client.gmail_service import GmailService, EmailMessage
from config.settings import Settings


@pytest.fixture
def settings():
    """Create test settings."""
    settings = Settings()
    settings.gmail_credentials_file = "test_credentials.json"
    settings.gmail_token_file = "test_token.json"
    return settings


@pytest.fixture
def gmail_service(settings):
    """Create Gmail service instance."""
    return GmailService(settings)


@pytest.fixture
def mock_gmail_api():
    """Mock Gmail API service."""
    mock_service = MagicMock()
    
    # Mock messages list response
    mock_service.users().messages().list().execute.return_value = {
        'messages': [
            {'id': 'msg1', 'threadId': 'thread1'},
            {'id': 'msg2', 'threadId': 'thread2'}
        ]
    }
    
    # Mock message get response
    mock_service.users().messages().get().execute.return_value = {
        'id': 'msg1',
        'threadId': 'thread1',
        'labelIds': ['INBOX', 'UNREAD'],
        'snippet': 'Test email snippet',
        'payload': {
            'headers': [
                {'name': 'Subject', 'value': 'Test Subject'},
                {'name': 'From', 'value': 'test@example.com'},
                {'name': 'To', 'value': 'user@example.com'},
                {'name': 'Date', 'value': 'Mon, 1 Jan 2024 10:00:00 +0000'}
            ],
            'body': {
                'data': 'VGVzdCBib2R5IGNvbnRlbnQ='  # Base64 encoded "Test body content"
            },
            'mimeType': 'text/plain'
        }
    }
    
    return mock_service


class TestGmailService:
    """Test cases for GmailService."""
    
    @pytest.mark.asyncio
    async def test_get_unread_emails(self, gmail_service, mock_gmail_api):
        """Test getting unread emails."""
        gmail_service.service = mock_gmail_api
        
        emails = await gmail_service.get_unread_emails()
        
        assert len(emails) == 2
        assert all(isinstance(email, EmailMessage) for email in emails)
    
    def test_parse_message(self, gmail_service):
        """Test message parsing."""
        mock_message = {
            'id': 'test_123',
            'threadId': 'thread_456',
            'labelIds': ['INBOX', 'UNREAD'],
            'snippet': 'Test snippet',
            'payload': {
                'headers': [
                    {'name': 'Subject', 'value': 'Test Subject'},
                    {'name': 'From', 'value': 'sender@example.com'},
                    {'name': 'To', 'value': 'recipient@example.com'},
                    {'name': 'Date', 'value': 'Mon, 1 Jan 2024 10:00:00 +0000'}
                ],
                'body': {
                    'data': 'VGVzdCBib2R5'  # Base64 encoded "Test body"
                },
                'mimeType': 'text/plain'
            }
        }
        
        email = gmail_service._parse_message(mock_message)
        
        assert email.id == 'test_123'
        assert email.subject == 'Test Subject'
        assert email.sender == 'sender@example.com'
        assert email.is_unread is True
        assert 'Test body' in email.body
    
    def test_get_header(self, gmail_service):
        """Test header extraction."""
        headers = [
            {'name': 'Subject', 'value': 'Test Subject'},
            {'name': 'From', 'value': 'test@example.com'}
        ]
        
        subject = gmail_service._get_header(headers, 'Subject')
        from_header = gmail_service._get_header(headers, 'From')
        missing = gmail_service._get_header(headers, 'Missing', 'default')
        
        assert subject == 'Test Subject'
        assert from_header == 'test@example.com'
        assert missing == 'default'
    
    def test_extract_body_simple(self, gmail_service):
        """Test simple body extraction."""
        payload = {
            'mimeType': 'text/plain',
            'body': {
                'data': 'VGVzdCBib2R5IGNvbnRlbnQ='  # Base64 encoded
            }
        }
        
        text_body, html_body = gmail_service._extract_body(payload)
        
        assert 'Test body content' in text_body
        assert html_body == ""
    
    def test_extract_body_multipart(self, gmail_service):
        """Test multipart body extraction."""
        payload = {
            'parts': [
                {
                    'mimeType': 'text/plain',
                    'body': {
                        'data': 'VGV4dCBwYXJ0'  # Base64 encoded "Text part"
                    }
                },
                {
                    'mimeType': 'text/html',
                    'body': {
                        'data': 'PHA+SFRNTCBwYXJ0PC9wPg=='  # Base64 encoded "<p>HTML part</p>"
                    }
                }
            ]
        }
        
        text_body, html_body = gmail_service._extract_body(payload)
        
        assert 'Text part' in text_body
        assert 'HTML part' in html_body
    
    @pytest.mark.asyncio
    async def test_add_label(self, gmail_service, mock_gmail_api):
        """Test adding label to message."""
        gmail_service.service = mock_gmail_api
        
        # Mock labels list response
        mock_gmail_api.users().labels().list().execute.return_value = {
            'labels': [
                {'id': 'label_123', 'name': 'AI_Work'}
            ]
        }
        
        await gmail_service.add_label('msg_123', 'Work')
        
        # Verify modify was called
        mock_gmail_api.users().messages().modify.assert_called()
    
    def test_get_or_create_label_existing(self, gmail_service, mock_gmail_api):
        """Test getting existing label."""
        gmail_service.service = mock_gmail_api
        
        # Mock existing label
        mock_gmail_api.users().labels().list().execute.return_value = {
            'labels': [
                {'id': 'label_123', 'name': 'AI_Work'}
            ]
        }
        
        label_id = gmail_service._get_or_create_label('Work')
        
        assert label_id == 'label_123'
    
    def test_get_or_create_label_new(self, gmail_service, mock_gmail_api):
        """Test creating new label."""
        gmail_service.service = mock_gmail_api
        
        # Mock no existing labels
        mock_gmail_api.users().labels().list().execute.return_value = {
            'labels': []
        }
        
        # Mock label creation
        mock_gmail_api.users().labels().create().execute.return_value = {
            'id': 'new_label_123'
        }
        
        label_id = gmail_service._get_or_create_label('NewCategory')
        
        assert label_id == 'new_label_123'
        mock_gmail_api.users().labels().create.assert_called()
    
    @pytest.mark.asyncio
    async def test_create_draft(self, gmail_service, mock_gmail_api):
        """Test creating draft email."""
        gmail_service.service = mock_gmail_api
        
        # Mock draft creation
        mock_gmail_api.users().drafts().create().execute.return_value = {
            'id': 'draft_123'
        }
        
        draft_id = await gmail_service.create_draft(
            to="recipient@example.com",
            subject="Test Draft",
            body="Test draft content"
        )
        
        assert draft_id == 'draft_123'
        mock_gmail_api.users().drafts().create.assert_called()
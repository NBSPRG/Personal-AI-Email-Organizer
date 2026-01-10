"""
Gmail API service for email operations
"""

import base64
import pickle
import os
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from dataclasses import dataclass
import asyncio
from concurrent.futures import ThreadPoolExecutor

from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import email
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from config.settings import Settings


@dataclass
class EmailMessage:
    """Represents an email message with extracted information."""
    
    id: str
    thread_id: str
    subject: str
    sender: str
    recipient: str
    body: str
    html_body: str
    date: datetime
    labels: List[str]
    is_unread: bool
    attachments: List[Dict[str, Any]]
    snippet: str


class GmailService:
    """Service for interacting with Gmail API."""
    
    def __init__(self, settings: Settings):
        self.settings = settings
        self.service = None
        self.executor = ThreadPoolExecutor(max_workers=4)
        
    async def authenticate(self):
        """Authenticate with Gmail API using OAuth."""
        def _authenticate():
            creds = None
            
            # Load existing token
            if os.path.exists(self.settings.gmail_token_file):
                with open(self.settings.gmail_token_file, 'rb') as token:
                    creds = pickle.load(token)
            
            # If there are no valid credentials, request authorization
            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    creds.refresh(Request())
                else:
                    if not os.path.exists(self.settings.gmail_credentials_file):
                        raise FileNotFoundError(
                            f"Gmail credentials file not found: {self.settings.gmail_credentials_file}"
                        )
                    
                    flow = InstalledAppFlow.from_client_secrets_file(
                        self.settings.gmail_credentials_file,
                        self.settings.gmail_scopes
                    )
                    creds = flow.run_local_server(port=0)
                
                # Save credentials for next run
                with open(self.settings.gmail_token_file, 'wb') as token:
                    pickle.dump(creds, token)
            
            return build('gmail', 'v1', credentials=creds)
        
        loop = asyncio.get_event_loop()
        self.service = await loop.run_in_executor(self.executor, _authenticate)
    
    async def get_unread_emails(self, max_results: Optional[int] = None) -> List[EmailMessage]:
        """Get unread emails from Gmail."""
        if not self.service:
            await self.authenticate()
        
        max_results = max_results or self.settings.max_emails_per_batch
        
        def _get_messages():
            try:
                # Calculate date range
                days_back = self.settings.days_to_look_back
                since_date = datetime.now() - timedelta(days=days_back)
                query = f'is:unread after:{since_date.strftime("%Y/%m/%d")}'
                
                # Get message list
                result = self.service.users().messages().list(
                    userId='me',
                    q=query,
                    maxResults=max_results
                ).execute()
                
                messages = result.get('messages', [])
                return [self._get_message_details(msg['id']) for msg in messages]
                
            except HttpError as error:
                print(f'An error occurred: {error}')
                return []
        
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(self.executor, _get_messages)
    
    def _get_message_details(self, message_id: str) -> EmailMessage:
        """Get detailed information about a specific message."""
        try:
            message = self.service.users().messages().get(
                userId='me', 
                id=message_id,
                format='full'
            ).execute()
            
            return self._parse_message(message)
            
        except HttpError as error:
            print(f'An error occurred getting message {message_id}: {error}')
            return None
    
    def _parse_message(self, message: Dict[str, Any]) -> EmailMessage:
        """Parse Gmail API message into EmailMessage object."""
        payload = message['payload']
        headers = payload.get('headers', [])
        
        # Extract headers
        subject = self._get_header(headers, 'Subject', 'No Subject')
        sender = self._get_header(headers, 'From', 'Unknown')
        recipient = self._get_header(headers, 'To', 'Unknown')
        date_str = self._get_header(headers, 'Date', '')
        
        # Parse date
        try:
            date = datetime.strptime(date_str, '%a, %d %b %Y %H:%M:%S %z')
        except:
            date = datetime.now()
        
        # Extract body
        body, html_body = self._extract_body(payload)
        
        # Get labels and check if unread
        labels = message.get('labelIds', [])
        is_unread = 'UNREAD' in labels
        
        # Get attachments info
        attachments = self._extract_attachments(payload)
        
        return EmailMessage(
            id=message['id'],
            thread_id=message['threadId'],
            subject=subject,
            sender=sender,
            recipient=recipient,
            body=body,
            html_body=html_body,
            date=date,
            labels=labels,
            is_unread=is_unread,
            attachments=attachments,
            snippet=message.get('snippet', '')
        )
    
    def _get_header(self, headers: List[Dict], name: str, default: str = '') -> str:
        """Extract header value by name."""
        for header in headers:
            if header['name'].lower() == name.lower():
                return header['value']
        return default
    
    def _extract_body(self, payload: Dict[str, Any]) -> tuple[str, str]:
        """Extract text and HTML body from message payload."""
        text_body = ""
        html_body = ""
        
        def extract_parts(parts):
            nonlocal text_body, html_body
            
            for part in parts:
                mime_type = part.get('mimeType', '')
                
                if mime_type == 'text/plain':
                    data = part['body'].get('data', '')
                    if data:
                        text_body = base64.urlsafe_b64decode(data).decode('utf-8')
                
                elif mime_type == 'text/html':
                    data = part['body'].get('data', '')
                    if data:
                        html_body = base64.urlsafe_b64decode(data).decode('utf-8')
                
                elif 'parts' in part:
                    extract_parts(part['parts'])
        
        if 'parts' in payload:
            extract_parts(payload['parts'])
        else:
            # Single part message
            mime_type = payload.get('mimeType', '')
            data = payload['body'].get('data', '')
            
            if data:
                decoded = base64.urlsafe_b64decode(data).decode('utf-8')
                if mime_type == 'text/plain':
                    text_body = decoded
                elif mime_type == 'text/html':
                    html_body = decoded
        
        return text_body, html_body
    
    def _extract_attachments(self, payload: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract attachment information."""
        attachments = []
        
        def extract_parts(parts):
            for part in parts:
                if part.get('filename'):
                    attachments.append({
                        'filename': part['filename'],
                        'mimeType': part.get('mimeType', ''),
                        'size': part['body'].get('size', 0),
                        'attachmentId': part['body'].get('attachmentId', '')
                    })
                
                if 'parts' in part:
                    extract_parts(part['parts'])
        
        if 'parts' in payload:
            extract_parts(payload['parts'])
        
        return attachments
    
    async def add_label(self, message_id: str, label_name: str):
        """Add a label to a message."""
        if not self.service:
            await self.authenticate()
        
        def _add_label():
            try:
                # Get or create label
                label_id = self._get_or_create_label(label_name)
                
                # Add label to message
                self.service.users().messages().modify(
                    userId='me',
                    id=message_id,
                    body={'addLabelIds': [label_id]}
                ).execute()
                
            except HttpError as error:
                print(f'Error adding label {label_name} to message {message_id}: {error}')
        
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(self.executor, _add_label)
    
    def _get_or_create_label(self, label_name: str) -> str:
        """Get label ID by name, create if it doesn't exist."""
        full_label_name = f"{self.settings.label_prefix}{label_name}"
        
        # Get existing labels
        labels_result = self.service.users().labels().list(userId='me').execute()
        labels = labels_result.get('labels', [])
        
        # Check if label exists
        for label in labels:
            if label['name'] == full_label_name:
                return label['id']
        
        # Create label if it doesn't exist and we're allowed to
        if self.settings.create_labels_if_missing:
            label_object = {
                'name': full_label_name,
                'labelListVisibility': 'labelShow',
                'messageListVisibility': 'show'
            }
            
            created_label = self.service.users().labels().create(
                userId='me',
                body=label_object
            ).execute()
            
            return created_label['id']
        else:
            raise ValueError(f"Label '{full_label_name}' does not exist and creation is disabled")
    
    async def create_draft(self, to: str, subject: str, body: str, reply_to_id: Optional[str] = None):
        """Create a draft email."""
        if not self.service:
            await self.authenticate()
        
        def _create_draft():
            try:
                message = MIMEText(body)
                message['to'] = to
                message['subject'] = subject
                
                if reply_to_id:
                    # Get original message for proper threading
                    original = self.service.users().messages().get(
                        userId='me', 
                        id=reply_to_id
                    ).execute()
                    
                    # Add threading headers
                    thread_id = original['threadId']
                    message['In-Reply-To'] = self._get_header(
                        original['payload']['headers'], 'Message-ID'
                    )
                
                # Create draft
                draft = {
                    'message': {
                        'raw': base64.urlsafe_b64encode(message.as_bytes()).decode(),
                        'threadId': thread_id if reply_to_id else None
                    }
                }
                
                result = self.service.users().drafts().create(
                    userId='me',
                    body=draft
                ).execute()
                
                return result['id']
                
            except HttpError as error:
                print(f'Error creating draft: {error}')
                return None
        
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(self.executor, _create_draft)
    
    async def get_emails_by_label_and_date(self, label: str, older_than_days: int, max_results: int = 100) -> List[EmailMessage]:
        """Get emails with specific label older than specified days."""
        if not self.service:
            await self.authenticate()
        
        def _get_emails():
            try:
                # Calculate cutoff date
                cutoff_date = datetime.now() - timedelta(days=older_than_days)
                
                # Build query to find emails with label before cutoff date
                query = f'label:{label} before:{cutoff_date.strftime("%Y/%m/%d")}'
                
                # Get message list
                result = self.service.users().messages().list(
                    userId='me',
                    q=query,
                    maxResults=max_results
                ).execute()
                
                messages = result.get('messages', [])
                
                if not messages:
                    return []
                
                # Fetch full message details
                email_messages = []
                for msg in messages:
                    try:
                        full_message = self.service.users().messages().get(
                            userId='me',
                            id=msg['id'],
                            format='full'
                        ).execute()
                        
                        email_msg = self._parse_message(full_message)
                        email_messages.append(email_msg)
                        
                    except HttpError as e:
                        print(f"Error fetching message {msg['id']}: {e}")
                        continue
                
                return email_messages
                
            except HttpError as error:
                print(f'Error getting emails by label and date: {error}')
                return []
        
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(self.executor, _get_emails)
    
    async def delete_emails(self, email_ids: List[str]) -> int:
        """Delete emails by their IDs. Returns count of successfully deleted emails."""
        if not self.service:
            await self.authenticate()
        
        def _delete_emails():
            deleted_count = 0
            
            for email_id in email_ids:
                try:
                    self.service.users().messages().delete(
                        userId='me',
                        id=email_id
                    ).execute()
                    deleted_count += 1
                    
                except HttpError as e:
                    print(f"Error deleting email {email_id}: {e}")
                    continue
            
            return deleted_count
        
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(self.executor, _delete_emails)
    
    async def archive_emails(self, email_ids: List[str]) -> int:
        """Archive emails by removing INBOX label. Returns count of successfully archived emails."""
        if not self.service:
            await self.authenticate()
        
        def _archive_emails():
            archived_count = 0
            
            for email_id in email_ids:
                try:
                    # Remove INBOX label to archive the email
                    self.service.users().messages().modify(
                        userId='me',
                        id=email_id,
                        body={
                            'removeLabelIds': ['INBOX']
                        }
                    ).execute()
                    archived_count += 1
                    
                except HttpError as e:
                    print(f"Error archiving email {email_id}: {e}")
                    continue
            
            return archived_count
        
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(self.executor, _archive_emails)
    
    async def get_label_id(self, label_name: str) -> Optional[str]:
        """Get the Gmail label ID for a label name."""
        if not self.service:
            await self.authenticate()
        
        def _get_label_id():
            try:
                result = self.service.users().labels().list(userId='me').execute()
                labels = result.get('labels', [])
                
                for label in labels:
                    if label['name'] == label_name:
                        return label['id']
                
                return None
                
            except HttpError as error:
                print(f'Error getting label ID: {error}')
                return None
        
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(self.executor, _get_label_id)
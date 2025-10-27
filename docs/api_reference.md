# API Reference

## Core Classes

### EmailOrganizerAgent

Main entry point for the email automation system.

```python
from main import EmailOrganizerAgent

agent = EmailOrganizerAgent()

# Process emails once
await agent.run_organization_cycle()

# Run continuously
await agent.run_continuous()
```

#### Methods

##### `run_organization_cycle()`
Processes emails once through the complete pipeline.

**Returns:** `int` - Number of emails processed successfully

**Example:**
```python
processed_count = await agent.run_organization_cycle()
print(f"Processed {processed_count} emails")
```

##### `run_continuous()`
Runs the agent continuously with periodic checks.

**Parameters:** None

**Behavior:** Runs indefinitely until interrupted

---

### GmailService

Handles Gmail API operations.

```python
from src.gmail_client import GmailService
from config.settings import Settings

service = GmailService(Settings())
await service.authenticate()
```

#### Methods

##### `authenticate()`
Authenticates with Gmail API using OAuth.

**Returns:** None

**Raises:** `FileNotFoundError` if credentials file missing

##### `get_unread_emails(max_results=None)`
Fetches unread emails from Gmail.

**Parameters:**
- `max_results` (int, optional): Maximum emails to fetch

**Returns:** `List[EmailMessage]`

**Example:**
```python
emails = await service.get_unread_emails(max_results=10)
for email in emails:
    print(f"Subject: {email.subject}")
```

##### `add_label(message_id, label_name)`
Adds a label to an email message.

**Parameters:**
- `message_id` (str): Gmail message ID
- `label_name` (str): Label name (without prefix)

**Returns:** None

**Example:**
```python
await service.add_label("msg_123", "Work")
# Creates label "AI_Work" and applies it
```

##### `create_draft(to, subject, body, reply_to_id=None)`
Creates a draft email.

**Parameters:**
- `to` (str): Recipient email address
- `subject` (str): Email subject
- `body` (str): Email body content
- `reply_to_id` (str, optional): ID of email being replied to

**Returns:** `str` - Draft ID

**Example:**
```python
draft_id = await service.create_draft(
    to="recipient@example.com",
    subject="Re: Your question",
    body="Thank you for your email...",
    reply_to_id="original_msg_id"
)
```

---

### EmailMessage

Data class representing an email message.

```python
from src.gmail_client import EmailMessage
```

#### Attributes

- `id` (str): Unique Gmail message ID
- `thread_id` (str): Gmail thread ID
- `subject` (str): Email subject line
- `sender` (str): Sender email address
- `recipient` (str): Recipient email address
- `body` (str): Plain text email body
- `html_body` (str): HTML email body
- `date` (datetime): Email timestamp
- `labels` (List[str]): Current Gmail labels
- `is_unread` (bool): Whether email is unread
- `attachments` (List[Dict]): Attachment information
- `snippet` (str): Gmail snippet preview

#### Example Usage

```python
print(f"From: {email.sender}")
print(f"Subject: {email.subject}")
print(f"Date: {email.date}")
print(f"Unread: {email.is_unread}")
print(f"Attachments: {len(email.attachments)}")
```

---

### EmailClassifier

AI-powered email classification service.

```python
from src.ai_processor import EmailClassifier
from config.settings import Settings

classifier = EmailClassifier(Settings())
```

#### Methods

##### `classify_email(email)`
Classifies a single email.

**Parameters:**
- `email` (EmailMessage): Email to classify

**Returns:** `Dict[str, any]` with keys:
- `category` (str): Email category
- `priority` (str): Priority level  
- `reasoning` (str): Classification explanation
- `confidence` (float): Confidence score (0-1)

**Example:**
```python
result = await classifier.classify_email(email)
print(f"Category: {result['category']}")
print(f"Priority: {result['priority']}")
print(f"Confidence: {result['confidence']}")
```

##### `classify_emails_batch(emails)`
Classifies multiple emails efficiently.

**Parameters:**
- `emails` (List[EmailMessage]): Emails to classify

**Returns:** `List[Dict[str, any]]` - Classification results

##### `get_smart_labels(email)`
Generates AI-suggested labels for an email.

**Parameters:**
- `email` (EmailMessage): Email to analyze

**Returns:** `List[str]` - Suggested label names

**Example:**
```python
labels = await classifier.get_smart_labels(email)
# Returns: ["PROJECT_ALPHA", "DEADLINE", "CLIENT_WORK"]
```

---

### EmailSummarizer

AI-powered email summarization service.

```python
from src.ai_processor import EmailSummarizer
from config.settings import Settings

summarizer = EmailSummarizer(Settings())
```

#### Methods

##### `summarize_email(email)`
Summarizes a single email.

**Parameters:**
- `email` (EmailMessage): Email to summarize

**Returns:** `Dict[str, any]` with keys:
- `summary` (str): Brief summary
- `key_points` (List[str]): Important points
- `action_items` (List[str]): Required actions
- `urgency_indicators` (List[str]): Urgency signals
- `is_summary_needed` (bool): Whether summarization was performed

**Example:**
```python
summary = await summarizer.summarize_email(email)
print("Summary:", summary['summary'])
print("Action items:", summary['action_items'])
```

##### `summarize_thread(emails)`
Summarizes an email thread.

**Parameters:**
- `emails` (List[EmailMessage]): Thread emails (sorted by date)

**Returns:** `Dict[str, any]` with keys:
- `thread_summary` (str): Overall thread summary
- `key_decisions` (List[str]): Decisions made
- `current_status` (str): Current state
- `action_items` (List[str]): Outstanding actions
- `next_steps` (List[str]): Recommended next steps
- `participants` (List[str]): Thread participants

##### `extract_meeting_info(email)`
Extracts meeting information from emails.

**Parameters:**
- `email` (EmailMessage): Email to analyze

**Returns:** `Dict[str, any]` with keys:
- `is_meeting` (bool): Whether email contains meeting info
- `date_time` (str): Meeting date/time
- `location` (str): Meeting location
- `attendees` (List[str]): Expected attendees
- `agenda` (List[str]): Agenda items
- `preparation` (List[str]): Preparation needed
- `meeting_type` (str): Meeting type (in-person/video/phone)

##### `analyze_sentiment(email)`
Analyzes email sentiment and tone.

**Parameters:**
- `email` (EmailMessage): Email to analyze

**Returns:** `Dict[str, any]` with keys:
- `sentiment` (str): positive/negative/neutral
- `tone` (str): Tone description
- `confidence` (float): Confidence score
- `emotional_indicators` (List[str]): Detected emotions

---

### ResponseGenerator

AI-powered response generation service.

```python
from src.ai_processor import ResponseGenerator
from config.settings import Settings

generator = ResponseGenerator(Settings())
```

#### Methods

##### `generate_response(email, context=None)`
Generates a contextual response to an email.

**Parameters:**
- `email` (EmailMessage): Email to respond to
- `context` (Dict, optional): Additional context (classification, summary)

**Returns:** `Dict[str, any]` with keys:
- `generate_response` (bool): Whether response was generated
- `response_type` (str): Type of response
- `subject` (str): Response subject line
- `body` (str): Response content
- `confidence` (float): Generation confidence
- `reasoning` (str): Why this response is appropriate
- `requires_review` (bool): Whether human review is needed

**Example:**
```python
context = {
    'classification': {'category': 'Meeting', 'priority': 'High'},
    'summary': {'summary': 'Meeting request for next week'}
}

response = await generator.generate_response(email, context)
if response['generate_response']:
    print("Generated response:")
    print(f"Subject: {response['subject']}")
    print(f"Body: {response['body']}")
```

##### `generate_meeting_response(email, action="accept")`
Generates response for meeting invitations.

**Parameters:**
- `email` (EmailMessage): Meeting invitation email
- `action` (str): accept/decline/tentative

**Returns:** `Dict[str, any]` - Meeting response details

##### `suggest_response_templates(category)`
Generates response templates for a category.

**Parameters:**
- `category` (str): Email category

**Returns:** `List[Dict[str, str]]` - Template suggestions

---

### EmailOrganizer

Main orchestrator for email organization.

```python
from src.email_organizer import EmailOrganizer

organizer = EmailOrganizer(
    gmail_service,
    classifier,
    summarizer,
    response_generator
)
```

#### Methods

##### `process_emails(emails)`
Processes a batch of emails through the complete pipeline.

**Parameters:**
- `emails` (List[EmailMessage]): Emails to process

**Returns:** `int` - Number successfully processed

**Pipeline steps:**
1. Classify email (category, priority)
2. Apply classification labels
3. Summarize if needed
4. Generate smart labels
5. Check for meeting information
6. Analyze sentiment (for high priority)
7. Generate response if appropriate
8. Save processing metadata

##### `organize_by_thread(emails)`
Groups and processes emails by thread.

**Parameters:**
- `emails` (List[EmailMessage]): Emails to organize

**Returns:** `Dict[str, List[EmailMessage]]` - Emails grouped by thread

---

### Settings

Configuration management class.

```python
from config.settings import Settings

settings = Settings()
```

#### Key Attributes

- `openai_api_key` (str): OpenAI API key
- `openai_model` (str): Model name (default: "gpt-4")
- `gmail_credentials_file` (str): Path to Gmail credentials
- `max_emails_per_batch` (int): Batch processing limit
- `check_interval_minutes` (int): Processing interval
- `email_categories` (List[str]): Available categories
- `priority_levels` (List[str]): Available priority levels
- `enable_auto_responses` (bool): Auto-response feature flag
- `label_prefix` (str): Gmail label prefix

#### Methods

##### `to_dict()`
Converts settings to dictionary format.

**Returns:** `Dict[str, Any]` - Settings as dictionary

---

## Error Handling

All async methods may raise:

- `Exception`: General processing errors
- `HttpError`: Gmail API errors  
- `openai.error.OpenAIError`: OpenAI API errors
- `FileNotFoundError`: Missing credential files
- `ValueError`: Invalid configuration

**Example error handling:**
```python
try:
    emails = await gmail_service.get_unread_emails()
except HttpError as e:
    print(f"Gmail API error: {e}")
except Exception as e:
    print(f"Unexpected error: {e}")
```

---

## Configuration Examples

### Custom Categories
```python
# In config/config.json
{
  "email_categories": [
    "Work",
    "Personal",
    "Client_ProjectA", 
    "Client_ProjectB",
    "Invoices",
    "Marketing"
  ]
}
```

### Model Configuration
```python
{
  "openai_model": "gpt-3.5-turbo",
  "openai_max_tokens": 500,
  "openai_temperature": 0.2
}
```

### Processing Limits
```python
{
  "max_emails_per_batch": 25,
  "check_interval_minutes": 60,
  "days_to_look_back": 3
}
```

---

## Usage Patterns

### Basic Processing
```python
from main import EmailOrganizerAgent

# Simple one-time processing
agent = EmailOrganizerAgent()
count = await agent.run_organization_cycle()
print(f"Processed {count} emails")
```

### Custom Pipeline
```python
from src.gmail_client import GmailService
from src.ai_processor import EmailClassifier
from config.settings import Settings

# Custom processing
settings = Settings()
gmail = GmailService(settings)
classifier = EmailClassifier(settings)

await gmail.authenticate()
emails = await gmail.get_unread_emails(max_results=5)

for email in emails:
    result = await classifier.classify_email(email)
    await gmail.add_label(email.id, result['category'])
```

### Batch Classification
```python
# Process many emails efficiently
emails = await gmail_service.get_unread_emails(max_results=100)
classifications = await classifier.classify_emails_batch(emails)

for email, classification in zip(emails, classifications):
    if classification['priority'] == 'Critical':
        # Handle critical emails immediately
        await handle_critical_email(email)
```
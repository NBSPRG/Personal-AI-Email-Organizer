# Usage Examples

This document provides practical examples of using the Personal AI Email Organizer Agent.

## Basic Usage Examples

### Example 1: Simple Email Processing

```python
import asyncio
from main import EmailOrganizerAgent

async def basic_processing():
    """Process emails once."""
    agent = EmailOrganizerAgent()
    
    # Process current unread emails
    processed_count = await agent.run_organization_cycle()
    print(f"Successfully processed {processed_count} emails")

# Run the example
if __name__ == "__main__":
    asyncio.run(basic_processing())
```

### Example 2: Continuous Monitoring

```python
import asyncio
from main import EmailOrganizerAgent

async def continuous_monitoring():
    """Run continuous email monitoring."""
    agent = EmailOrganizerAgent()
    
    print("Starting continuous email monitoring...")
    print("Press Ctrl+C to stop")
    
    try:
        await agent.run_continuous()
    except KeyboardInterrupt:
        print("Monitoring stopped")

# Run the example
if __name__ == "__main__":
    asyncio.run(continuous_monitoring())
```

## Advanced Usage Examples

### Example 3: Custom Email Classification

```python
import asyncio
from src.gmail_client import GmailService
from src.ai_processor import EmailClassifier
from config.settings import Settings

async def custom_classification():
    """Classify emails with custom logic."""
    settings = Settings()
    gmail_service = GmailService(settings)
    classifier = EmailClassifier(settings)
    
    # Authenticate and get emails
    await gmail_service.authenticate()
    emails = await gmail_service.get_unread_emails(max_results=10)
    
    for email in emails:
        print(f"\nProcessing: {email.subject[:50]}...")
        
        # Classify email
        result = await classifier.classify_email(email)
        
        print(f"Category: {result['category']}")
        print(f"Priority: {result['priority']}")
        print(f"Confidence: {result['confidence']:.2f}")
        print(f"Reasoning: {result['reasoning']}")
        
        # Apply custom logic based on classification
        if result['priority'] == 'Critical':
            print("🚨 CRITICAL EMAIL - Immediate attention required!")
            # Add urgent label
            await gmail_service.add_label(email.id, "URGENT_REVIEW")
        
        elif result['category'] == 'Meeting':
            print("📅 Meeting detected - Processing calendar info...")
            # Add meeting label
            await gmail_service.add_label(email.id, "Meeting")
        
        elif result['category'] == 'Promotion':
            print("🛍️ Promotional email - Moving to promotions...")
            await gmail_service.add_label(email.id, "Promotions")

if __name__ == "__main__":
    asyncio.run(custom_classification())
```

### Example 4: Email Summarization

```python
import asyncio
from src.gmail_client import GmailService
from src.ai_processor import EmailSummarizer
from config.settings import Settings

async def summarize_long_emails():
    """Summarize long emails and threads."""
    settings = Settings()
    gmail_service = GmailService(settings)
    summarizer = EmailSummarizer(settings)
    
    await gmail_service.authenticate()
    emails = await gmail_service.get_unread_emails(max_results=20)
    
    # Find long emails to summarize
    long_emails = [email for email in emails if len(email.body) > 1000]
    
    print(f"Found {len(long_emails)} long emails to summarize")
    
    for email in long_emails:
        print(f"\n{'='*60}")
        print(f"Email: {email.subject}")
        print(f"From: {email.sender}")
        print(f"Length: {len(email.body)} characters")
        
        # Generate summary
        summary = await summarizer.summarize_email(email)
        
        if summary['is_summary_needed']:
            print(f"\n📝 Summary:")
            print(summary['summary'])
            
            if summary['key_points']:
                print(f"\n🔑 Key Points:")
                for point in summary['key_points']:
                    print(f"  • {point}")
            
            if summary['action_items']:
                print(f"\n✅ Action Items:")
                for action in summary['action_items']:
                    print(f"  • {action}")
            
            if summary['urgency_indicators']:
                print(f"\n⚡ Urgency Indicators:")
                for indicator in summary['urgency_indicators']:
                    print(f"  • {indicator}")

if __name__ == "__main__":
    asyncio.run(summarize_long_emails())
```

### Example 5: Meeting Detection and Processing

```python
import asyncio
from src.gmail_client import GmailService
from src.ai_processor import EmailSummarizer
from config.settings import Settings

async def process_meeting_invitations():
    """Detect and process meeting invitations."""
    settings = Settings()
    gmail_service = GmailService(settings)
    summarizer = EmailSummarizer(settings)
    
    await gmail_service.authenticate()
    emails = await gmail_service.get_unread_emails()
    
    meeting_emails = []
    
    for email in emails:
        # Check for meeting information
        meeting_info = await summarizer.extract_meeting_info(email)
        
        if meeting_info['is_meeting']:
            meeting_emails.append((email, meeting_info))
    
    print(f"Found {len(meeting_emails)} meeting invitations")
    
    for email, meeting_info in meeting_emails:
        print(f"\n🗓️ Meeting Invitation:")
        print(f"Subject: {email.subject}")
        print(f"From: {email.sender}")
        print(f"Date/Time: {meeting_info.get('date_time', 'Not specified')}")
        print(f"Location: {meeting_info.get('location', 'Not specified')}")
        print(f"Type: {meeting_info.get('meeting_type', 'Unknown')}")
        
        if meeting_info.get('attendees'):
            print(f"Attendees: {', '.join(meeting_info['attendees'])}")
        
        if meeting_info.get('agenda'):
            print("Agenda:")
            for item in meeting_info['agenda']:
                print(f"  • {item}")
        
        # Add meeting label
        await gmail_service.add_label(email.id, "Meeting")
        await gmail_service.add_label(email.id, f"Meeting_{meeting_info.get('meeting_type', 'General')}")

if __name__ == "__main__":
    asyncio.run(process_meeting_invitations())
```

### Example 6: Smart Label Generation

```python
import asyncio
from src.gmail_client import GmailService
from src.ai_processor import EmailClassifier
from config.settings import Settings

async def generate_smart_labels():
    """Generate and apply smart labels to emails."""
    settings = Settings()
    gmail_service = GmailService(settings)
    classifier = EmailClassifier(settings)
    
    await gmail_service.authenticate()
    emails = await gmail_service.get_unread_emails(max_results=15)
    
    for email in emails:
        print(f"\nAnalyzing: {email.subject[:50]}...")
        
        # Generate smart labels
        smart_labels = await classifier.get_smart_labels(email)
        
        if smart_labels:
            print(f"Smart labels: {', '.join(smart_labels)}")
            
            # Apply smart labels
            for label in smart_labels:
                clean_label = label.replace(' ', '_').upper()
                await gmail_service.add_label(email.id, f"Smart_{clean_label}")
                print(f"  ✓ Applied label: AI_Smart_{clean_label}")
        else:
            print("No smart labels generated")

if __name__ == "__main__":
    asyncio.run(generate_smart_labels())
```

### Example 7: Response Generation

```python
import asyncio
from src.gmail_client import GmailService
from src.ai_processor import EmailClassifier, ResponseGenerator
from config.settings import Settings

async def generate_email_responses():
    """Generate automated responses for appropriate emails."""
    # Enable auto-responses for this example
    settings = Settings()
    settings.enable_auto_responses = True
    settings.auto_response_categories = ["Meeting", "Work"]
    
    gmail_service = GmailService(settings)
    classifier = EmailClassifier(settings)
    response_generator = ResponseGenerator(settings)
    
    await gmail_service.authenticate()
    emails = await gmail_service.get_unread_emails(max_results=10)
    
    for email in emails:
        print(f"\nProcessing: {email.subject[:50]}...")
        
        # Classify email first
        classification = await classifier.classify_email(email)
        
        # Generate response if appropriate
        context = {'classification': classification}
        response = await response_generator.generate_response(email, context)
        
        if response['generate_response']:
            print(f"✉️ Generated {response['response_type']} response")
            print(f"Subject: {response['subject']}")
            print(f"Preview: {response['body'][:100]}...")
            print(f"Confidence: {response.get('confidence', 0):.2f}")
            
            if response.get('requires_review', True):
                # Create draft for review
                draft_id = await gmail_service.create_draft(
                    to=email.sender,
                    subject=response['subject'],
                    body=response['body'],
                    reply_to_id=email.id
                )
                print(f"📝 Created draft for review: {draft_id}")
                await gmail_service.add_label(email.id, "Draft_Generated")
            else:
                print("⚠️ High confidence - could auto-send (not implemented)")
        else:
            print(f"No response generated: {response.get('reason', 'Unknown')}")

if __name__ == "__main__":
    asyncio.run(generate_email_responses())
```

### Example 8: Thread Analysis

```python
import asyncio
from src.gmail_client import GmailService
from src.ai_processor import EmailSummarizer
from config.settings import Settings

async def analyze_email_threads():
    """Analyze and summarize email threads."""
    settings = Settings()
    gmail_service = GmailService(settings)
    summarizer = EmailSummarizer(settings)
    
    await gmail_service.authenticate()
    emails = await gmail_service.get_unread_emails(max_results=50)
    
    # Group emails by thread
    threads = {}
    for email in emails:
        thread_id = email.thread_id
        if thread_id not in threads:
            threads[thread_id] = []
        threads[thread_id].append(email)
    
    # Find threads with multiple emails
    multi_email_threads = {tid: emails for tid, emails in threads.items() if len(emails) > 1}
    
    print(f"Found {len(multi_email_threads)} multi-email threads")
    
    for thread_id, thread_emails in multi_email_threads.items():
        # Sort by date
        thread_emails.sort(key=lambda x: x.date)
        
        print(f"\n{'='*60}")
        print(f"Thread: {thread_emails[0].subject}")
        print(f"Emails in thread: {len(thread_emails)}")
        print(f"Participants: {set(email.sender for email in thread_emails)}")
        
        # Summarize thread
        thread_summary = await summarizer.summarize_thread(thread_emails)
        
        print(f"\n📋 Thread Summary:")
        print(thread_summary['thread_summary'])
        
        if thread_summary.get('key_decisions'):
            print(f"\n🎯 Key Decisions:")
            for decision in thread_summary['key_decisions']:
                print(f"  • {decision}")
        
        if thread_summary.get('action_items'):
            print(f"\n✅ Action Items:")
            for action in thread_summary['action_items']:
                print(f"  • {action}")
        
        if thread_summary.get('next_steps'):
            print(f"\n⏭️ Next Steps:")
            for step in thread_summary['next_steps']:
                print(f"  • {step}")
        
        # Apply thread label
        for email in thread_emails:
            await gmail_service.add_label(email.id, "Thread_Analyzed")

if __name__ == "__main__":
    asyncio.run(analyze_email_threads())
```

### Example 9: Sentiment Analysis

```python
import asyncio
from src.gmail_client import GmailService
from src.ai_processor import EmailSummarizer
from config.settings import Settings

async def analyze_email_sentiment():
    """Analyze sentiment of emails to identify concerning communications."""
    settings = Settings()
    gmail_service = GmailService(settings)
    summarizer = EmailSummarizer(settings)
    
    await gmail_service.authenticate()
    emails = await gmail_service.get_unread_emails(max_results=20)
    
    sentiment_results = []
    
    for email in emails:
        print(f"Analyzing sentiment: {email.subject[:40]}...")
        
        sentiment = await summarizer.analyze_sentiment(email)
        sentiment_results.append((email, sentiment))
        
        # Handle negative sentiment
        if sentiment['sentiment'] == 'negative':
            print(f"⚠️ Negative sentiment detected!")
            print(f"  Tone: {sentiment['tone']}")
            print(f"  Confidence: {sentiment['confidence']:.2f}")
            
            if sentiment.get('emotional_indicators'):
                print(f"  Indicators: {', '.join(sentiment['emotional_indicators'])}")
            
            # Add attention label
            await gmail_service.add_label(email.id, "Needs_Attention")
        
        elif sentiment['sentiment'] == 'positive':
            print(f"😊 Positive sentiment - {sentiment['tone']}")
        
        else:
            print(f"😐 Neutral sentiment - {sentiment['tone']}")
    
    # Summary
    negative_count = sum(1 for _, s in sentiment_results if s['sentiment'] == 'negative')
    positive_count = sum(1 for _, s in sentiment_results if s['sentiment'] == 'positive')
    
    print(f"\n📊 Sentiment Summary:")
    print(f"Positive emails: {positive_count}")
    print(f"Negative emails: {negative_count}")
    print(f"Neutral emails: {len(sentiment_results) - positive_count - negative_count}")

if __name__ == "__main__":
    asyncio.run(analyze_email_sentiment())
```

### Example 10: Custom Workflow Integration

```python
import asyncio
import json
from datetime import datetime
from src.gmail_client import GmailService
from src.ai_processor import EmailClassifier, EmailSummarizer
from config.settings import Settings

async def custom_workflow():
    """Custom workflow with reporting and notifications."""
    settings = Settings()
    gmail_service = GmailService(settings)
    classifier = EmailClassifier(settings)
    summarizer = EmailSummarizer(settings)
    
    # Processing statistics
    stats = {
        'start_time': datetime.now(),
        'emails_processed': 0,
        'categories': {},
        'priorities': {},
        'meetings_found': 0,
        'responses_needed': 0
    }
    
    await gmail_service.authenticate()
    emails = await gmail_service.get_unread_emails()
    
    print(f"Processing {len(emails)} emails with custom workflow...")
    
    for email in emails:
        try:
            # Classify
            classification = await classifier.classify_email(email)
            category = classification['category']
            priority = classification['priority']
            
            # Update statistics
            stats['emails_processed'] += 1
            stats['categories'][category] = stats['categories'].get(category, 0) + 1
            stats['priorities'][priority] = stats['priorities'].get(priority, 0) + 1
            
            # Apply labels
            await gmail_service.add_label(email.id, f"Category_{category}")
            await gmail_service.add_label(email.id, f"Priority_{priority}")
            
            # Check for meetings
            meeting_info = await summarizer.extract_meeting_info(email)
            if meeting_info['is_meeting']:
                stats['meetings_found'] += 1
                await gmail_service.add_label(email.id, "Meeting")
                print(f"📅 Meeting found: {email.subject[:40]}")
            
            # Check if response needed
            if priority in ['Critical', 'High'] and category in ['Work', 'Meeting']:
                stats['responses_needed'] += 1
                await gmail_service.add_label(email.id, "Response_Needed")
                print(f"🔔 Response needed: {email.subject[:40]}")
            
            print(f"✓ Processed: {email.subject[:40]} [{category}/{priority}]")
            
        except Exception as e:
            print(f"❌ Error processing {email.subject[:40]}: {e}")
    
    # Generate report
    stats['end_time'] = datetime.now()
    stats['duration'] = (stats['end_time'] - stats['start_time']).total_seconds()
    
    # Save report
    report_file = f"reports/email_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    import os
    os.makedirs('reports', exist_ok=True)
    
    with open(report_file, 'w') as f:
        json.dump(stats, f, indent=2, default=str)
    
    # Print summary
    print(f"\n{'='*60}")
    print(f"📊 Processing Summary")
    print(f"{'='*60}")
    print(f"Emails processed: {stats['emails_processed']}")
    print(f"Duration: {stats['duration']:.1f} seconds")
    print(f"Meetings found: {stats['meetings_found']}")
    print(f"Responses needed: {stats['responses_needed']}")
    
    print(f"\n📂 Categories:")
    for cat, count in sorted(stats['categories'].items()):
        print(f"  {cat}: {count}")
    
    print(f"\n⚡ Priorities:")
    for pri, count in sorted(stats['priorities'].items()):
        print(f"  {pri}: {count}")
    
    print(f"\n💾 Report saved: {report_file}")

if __name__ == "__main__":
    asyncio.run(custom_workflow())
```

## Command Line Examples

### Basic Commands

```bash
# Process emails once
python main.py --once

# Run continuously (default)
python main.py

# Run with specific configuration
OPENAI_MODEL=gpt-3.5-turbo python main.py --once

# Enable debug logging
LOG_LEVEL=DEBUG python main.py --once
```

### Using with Docker

```dockerfile
# Dockerfile example
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["python", "main.py"]
```

```bash
# Build and run
docker build -t email-organizer .
docker run -e OPENAI_API_KEY=your-key -v ./credentials:/app/credentials email-organizer
```

### Scheduled Execution (Linux/macOS)

```bash
# Add to crontab for every 30 minutes
# crontab -e
*/30 * * * * cd /path/to/email-organizer && python main.py --once >> /var/log/email-organizer.log 2>&1
```

### Windows Task Scheduler

```powershell
# PowerShell script for Windows Task Scheduler
cd "C:\path\to\email-organizer"
.\venv\Scripts\activate
python main.py --once
```

## Integration Examples

### Webhook Integration

```python
# webhook_handler.py
from flask import Flask, request, jsonify
import asyncio
from main import EmailOrganizerAgent

app = Flask(__name__)

@app.route('/webhook/process-emails', methods=['POST'])
def process_emails_webhook():
    """Webhook endpoint to trigger email processing."""
    try:
        # Run email processing
        agent = EmailOrganizerAgent()
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        count = loop.run_until_complete(agent.run_organization_cycle())
        loop.close()
        
        return jsonify({
            'status': 'success',
            'emails_processed': count
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8080)
```

### Slack Integration

```python
# slack_notifier.py
import asyncio
import json
import requests
from main import EmailOrganizerAgent

async def notify_slack():
    """Process emails and send Slack notification."""
    webhook_url = "https://hooks.slack.com/services/YOUR/SLACK/WEBHOOK"
    
    try:
        agent = EmailOrganizerAgent()
        count = await agent.run_organization_cycle()
        
        message = {
            "text": f"✅ Email organizer processed {count} emails successfully",
            "username": "Email Bot",
            "icon_emoji": ":email:"
        }
        
        response = requests.post(webhook_url, json=message)
        print(f"Slack notification sent: {response.status_code}")
        
    except Exception as e:
        error_message = {
            "text": f"❌ Email organizer failed: {str(e)}",
            "username": "Email Bot",
            "icon_emoji": ":warning:"
        }
        requests.post(webhook_url, json=error_message)

if __name__ == "__main__":
    asyncio.run(notify_slack())
```

## Testing Examples

### Unit Test Example

```python
# test_custom.py
import pytest
import asyncio
from unittest.mock import Mock, patch
from src.ai_processor import EmailClassifier
from src.gmail_client import EmailMessage
from datetime import datetime

@pytest.mark.asyncio
async def test_urgent_email_classification():
    """Test classification of urgent emails."""
    # Create mock email
    urgent_email = EmailMessage(
        id="test_urgent",
        thread_id="thread_urgent",
        subject="URGENT: Server down - immediate action required",
        sender="ops@company.com",
        recipient="admin@company.com",
        body="Production server is down. Need immediate assistance.",
        html_body="",
        date=datetime.now(),
        labels=["INBOX", "UNREAD"],
        is_unread=True,
        attachments=[],
        snippet="Production server is down..."
    )
    
    # Mock classifier
    with patch('src.ai_processor.email_classifier.openai.ChatCompletion.create') as mock_openai:
        mock_openai.return_value.choices[0].message.content = '''
        {
            "category": "Work",
            "priority": "Critical",
            "reasoning": "Server outage requires immediate attention",
            "confidence": 0.95
        }
        '''
        
        from config.settings import Settings
        classifier = EmailClassifier(Settings())
        result = await classifier.classify_email(urgent_email)
        
        assert result['category'] == 'Work'
        assert result['priority'] == 'Critical'
        assert result['confidence'] > 0.9
```

These examples demonstrate the flexibility and power of the Personal AI Email Organizer Agent. You can mix and match these patterns to create workflows that fit your specific email management needs.
# Personal AI Email Organizer Agent

A Python-based email automation system that integrates with Gmail API and AI for intelligent email management. Choose between **AI-powered organization** or **self-organization** based on email aliases.

## 🚀 Features

### AI Email Organizer Mode (Default)
- **Gmail API Integration**: OAuth authentication, email fetching, labeling, and draft creation
- **AI-Powered Classification**: Automatically categorize emails (Work, Personal, Promotion, etc.)
- **Smart Prioritization**: Assign priority levels (Critical, High, Medium, Low)
- **Email Summarization**: Summarize long emails and email threads
- **Meeting Detection**: Identify and extract meeting information
- **Response Generation**: Generate contextual email responses
- **Label Limit Control**: Apply maximum 3 labels per email:
  - One category label (Work, Personal, etc.)
  - One priority label (High, Medium, etc.)
  - One work/personal classification

### Self Email Organizer Mode
- **Alias-Based Organization**: Automatically organize emails based on email aliases
- **No AI Required**: Uses email addressing patterns for organization
- **Smart Label Extraction**: Extract labels from addresses like `user+work@gmail.com` → "Work" label
- **Multiple Alias Support**: Handle multiple labels from complex aliases like `user+work+urgent@gmail.com`

### Email Cleanup System 🧹
- **Automated Cleanup**: Delete or archive old emails by label and date
- **Smart Rules**: Configure different retention periods for different labels
- **Safety Features**: Confirmation prompts, safe mode limits, and preview functionality
- **Flexible Actions**: Choose to delete permanently or archive (remove from inbox)
- **Bulk Operations**: Process hundreds of emails efficiently with rate limiting

### Common Features
- **Automated Workflows**: n8n integration for periodic processing
- **Modular Architecture**: Easy to extend for calendar scheduling or Slack notifications
- **Comprehensive Logging**: Track processing and performance
- **Flexible Configuration**: Choose your organization method

## 📁 Project Structure

```
d:/AI/
├── src/
│   ├── gmail_client/
│   │   ├── __init__.py
│   │   └── gmail_service.py        # Gmail API integration
│   ├── ai_processor/
│   │   ├── __init__.py
│   │   ├── email_classifier.py     # Email classification
│   │   ├── email_summarizer.py     # Email summarization
│   │   └── response_generator.py   # Response generation
│   └── email_organizer/
│       ├── __init__.py
│       └── organizer.py           # Main orchestrator
├── config/
│   ├── settings.py                # Configuration management
│   └── config.json               # Application settings
├── credentials/
│   ├── gmail_credentials.json    # Gmail API credentials (create this)
│   └── gmail_token.json          # OAuth token (auto-generated)
├── workflows/
│   └── email_organizer_workflow.json  # n8n workflow definition
├── tests/
│   ├── conftest.py               # Test configuration
│   ├── test_email_classifier.py  # Classifier tests
│   ├── test_gmail_service.py     # Gmail service tests
│   └── test_integration.py       # Integration tests
├── docs/
│   ├── setup.md                  # Setup instructions
│   ├── api_reference.md          # API documentation
│   └── examples.md               # Usage examples
├── main.py                       # Main entry point
├── requirements.txt              # Python dependencies
└── .env.example                  # Environment variables template
```

## 🛠️ Setup Instructions

### 1. Environment Setup

1. **Clone or create the project directory**:
   ```bash
   mkdir email-organizer
   cd email-organizer
   ```

2. **Create Python virtual environment**:
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # Linux/Mac
   source venv/bin/activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

### 2. Gmail API Setup

1. **Create Google Cloud Project**:
   - Go to [Google Cloud Console](https://console.cloud.google.com/)
   - Create a new project or select existing one
   - Enable Gmail API

2. **Create OAuth Credentials**:
   - Go to APIs & Services > Credentials
   - Create credentials > OAuth client ID
   - Choose "Desktop application"
   - Download the JSON file
   - Save as `credentials/gmail_credentials.json`

3. **Configure OAuth Scopes**:
   The application requires these scopes:
   - `https://www.googleapis.com/auth/gmail.readonly`
   - `https://www.googleapis.com/auth/gmail.modify`
   - `https://www.googleapis.com/auth/gmail.labels`

### 3. OpenAI API Setup

1. **Get OpenAI API Key**:
   - Sign up at [OpenAI](https://platform.openai.com/)
   - Generate API key
   - Add to environment variables

2. **Configure Environment Variables**:
   ```bash
   # Copy example file
   cp .env.example .env
   
   # Edit .env file and add your API key
   OPENAI_API_KEY=your_openai_api_key_here
   ```

### 4. Configuration

1. **Review and modify** `config/config.json`:
   ```json
   {
     "check_interval_minutes": 30,
     "max_emails_per_batch": 50,
     "enable_auto_responses": false,
     "email_categories": ["Work", "Personal", "Promotion", "Urgent", "Meeting"]
   }
   ```

2. **Test configuration**:
   ```bash
   python -c "from config.settings import Settings; print('Configuration loaded successfully')"
   ```

## 🚀 Quick Start

### Option 1: Using the Configuration Tool (Recommended)

Run the interactive configuration tool:
```bash
python configure.py
```

This will guide you through setting up either:
- **AI Mode**: Uses AI to classify and organize emails
- **Self Mode**: Uses email aliases for organization

### Option 2: Manual Configuration

1. **Choose your mode** by editing `config/config.json`:

**AI Mode** (default):
```json
{
  "organizer_mode": "ai",
  "max_labels_per_email": 3,
  "user_email": ""
}
```

**Self Mode**:
```json
{
  "organizer_mode": "self", 
  "max_labels_per_email": 3,
  "user_email": "your-email@gmail.com",
  "self_organizer_settings": {
    "extract_from_to_field": true,
    "alias_separator": "+"
  }
}
```

2. **Set environment variables** (AI mode only):
```bash
export OPENAI_API_KEY=your_openai_api_key_here
```

### Running the Email Organizer

1. **Single run** (process emails once):
   ```bash
   python main.py --once
   ```

2. **Continuous mode** (run periodically):
   ```bash
   python main.py
   ```

3. **First run authentication**:
   - On first run, browser will open for Gmail OAuth
   - Grant permissions to access Gmail
   - Token will be saved for future use

## 📧 How Each Mode Works

### AI Mode Example
- Email from boss about project deadline → Labels: "Work", "High", "Urgent"
- Newsletter subscription → Labels: "Newsletter", "Low", "Personal"  
- Meeting invitation → Labels: "Meeting", "Medium", "Work"

### Self Mode Example
- Email sent to `john+work@gmail.com` → Label: "Work"
- Email sent to `john+shopping+urgent@gmail.com` → Labels: "Shopping", "Urgent"
- Email sent to `john+chatgpt@gmail.com` → Label: "Chatgpt"

*Note: Self mode requires you to sign up for services using email aliases like `your-email+label@gmail.com`*

## 🧹 Email Cleanup

### Quick Setup
```bash
python cleanup_config.py  # Interactive cleanup configuration
```

### Example Cleanup Rules
```json
{
  "email_cleanup": {
    "enabled": true,
    "cleanup_rules": [
      {
        "label": "Newsletter",
        "delete_older_than_days": 30,
        "action": "delete"
      },
      {
        "label": "Promotion", 
        "delete_older_than_days": 7,
        "action": "delete"
      },
      {
        "label": "Social",
        "delete_older_than_days": 14,
        "action": "archive"
      }
    ],
    "safe_mode": true,
    "max_deletions_per_run": 100
  }
}
```

### Running Cleanup
```bash
# Preview what would be deleted/archived
python main.py --preview-cleanup

# Run cleanup with confirmation
python main.py --cleanup

# Force run without confirmation  
python main.py --cleanup --force
```

### Cleanup Safety Features
- **Safe Mode**: Limits deletions to 50 emails per rule
- **Confirmation Prompts**: Requires explicit confirmation before deletion
- **Preview Mode**: See what would be affected before executing
- **Rate Limiting**: Maximum deletions per run to prevent accidents
- **Detailed Logging**: Track all cleanup operations

### Example Output

```
2024-01-01 10:00:00 - INFO - Starting email organization cycle
2024-01-01 10:00:05 - INFO - Found 12 unread emails
2024-01-01 10:00:10 - INFO - Processing email: Important project update...
2024-01-01 10:00:12 - DEBUG - Classified as: Work - High
2024-01-01 10:00:15 - INFO - Successfully processed 12 emails

Processing Complete:
- Emails processed: 12
- Emails classified: 12
- Emails summarized: 3
- Responses generated: 2
- Errors: 0
- Duration: 15.43 seconds
```

## 🔄 n8n Workflow Integration

### 1. Install n8n

```bash
npm install -g n8n
```

### 2. Import Workflow

1. Start n8n:
   ```bash
   n8n start
   ```

2. Open n8n interface (usually `http://localhost:5678`)

3. Import the workflow:
   - Go to Workflows > Import from file
   - Select `workflows/email_organizer_workflow.json`

### 3. Configure Workflow

1. **Update file path** in "Run Email Organizer" node:
   ```bash
   cd /path/to/your/email-organizer && python main.py --once
   ```

2. **Configure notifications** (optional):
   - Add Slack webhook URL
   - Configure error notifications

3. **Set schedule**:
   - Default: every 30 minutes
   - Modify cron expression as needed

## 🧪 Testing

### Run All Tests

```bash
# Install test dependencies
pip install pytest pytest-asyncio pytest-mock

# Run tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=src --cov-report=html
```

### Run Specific Tests

```bash
# Test Gmail service
pytest tests/test_gmail_service.py -v

# Test email classifier
pytest tests/test_email_classifier.py -v

# Test integration
pytest tests/test_integration.py -v
```

## 📊 Monitoring and Analytics

### Processing Statistics

The system tracks:
- Emails processed per run
- Classification accuracy
- Processing time
- Error rates

### Logs

- **Application logs**: `email_organizer.log`
- **Processing metadata**: `data/processed/*.json`

### Gmail Labels Created

The system creates these label categories:
- `AI_Category_*`: Email categories (Work, Personal, etc.)
- `AI_Priority_*`: Priority levels (Critical, High, etc.)
- `AI_Smart_*`: AI-generated content labels
- `AI_Meeting`: Meeting invitations
- `AI_Draft_Generated`: Emails with generated draft responses

## 🔧 Customization

### Adding New Categories

1. Modify `config/config.json`:
   ```json
   {
     "email_categories": ["Work", "Personal", "Custom_Category"]
   }
   ```

2. Update classification prompts in `src/ai_processor/email_classifier.py`

### Extending Functionality

The modular architecture allows easy extension:

1. **Calendar Integration**:
   ```python
   # Add to src/integrations/calendar_service.py
   class CalendarService:
       async def create_event_from_email(self, email, meeting_info):
           # Implementation
   ```

2. **Slack Notifications**:
   ```python
   # Add to src/integrations/slack_service.py
   class SlackService:
       async def send_summary(self, daily_summary):
           # Implementation
   ```

## 🔒 Security Considerations

1. **Credentials Security**:
   - Store `gmail_credentials.json` securely
   - Don't commit tokens to version control
   - Use environment variables for API keys

2. **Data Privacy**:
   - Email content is sent to OpenAI API
   - Consider data retention policies
   - Review OpenAI's data usage terms

3. **Access Control**:
   - Use least-privilege OAuth scopes
   - Regular credential rotation
   - Monitor API usage

## 🚨 Troubleshooting

### Common Issues

1. **Gmail Authentication Failed**:
   ```
   Error: Gmail credentials file not found
   ```
   - Ensure `credentials/gmail_credentials.json` exists
   - Check file permissions

2. **OpenAI API Error**:
   ```
   Error: Incorrect API key provided
   ```
   - Verify `OPENAI_API_KEY` environment variable
   - Check API key validity

3. **Rate Limiting**:
   ```
   Error: Rate limit exceeded
   ```
   - Reduce `max_emails_per_batch` in config
   - Increase `check_interval_minutes`

### Debug Mode

Enable debug logging:
```bash
export LOG_LEVEL=DEBUG
python main.py --once
```

## 📈 Performance Optimization

1. **Batch Processing**: Adjust `max_emails_per_batch` based on system resources
2. **Caching**: Implement email content caching for repeated processing
3. **Parallel Processing**: Increase async concurrency for large batches
4. **Model Selection**: Use faster OpenAI models for simple classifications

## 🤝 Contributing

1. Fork the repository
2. Create feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit pull request

## 📄 License

MIT License - see LICENSE file for details

## 🔗 Links

- [Gmail API Documentation](https://developers.google.com/gmail/api)
- [OpenAI API Documentation](https://platform.openai.com/docs)
- [n8n Documentation](https://docs.n8n.io/)

---

**Need help?** Create an issue or check the documentation in the `docs/` directory.
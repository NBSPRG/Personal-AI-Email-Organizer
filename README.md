# Personal AI Email Organizer Agent

A Python-based email automation system that integrates with Gmail API and OpenAI GPT for intelligent email management.

## 🚀 Features

- **Gmail API Integration**: OAuth authentication, email fetching, labeling, and draft creation
- **AI-Powered Classification**: Automatically categorize emails (Work, Personal, Promotion, etc.)
- **Smart Prioritization**: Assign priority levels (Critical, High, Medium, Low)
- **Email Summarization**: Summarize long emails and email threads
- **Meeting Detection**: Identify and extract meeting information
- **Response Generation**: Generate contextual email responses
- **Smart Labels**: AI-generated labels based on email content
- **Automated Workflows**: n8n integration for periodic processing
- **Modular Architecture**: Easy to extend for calendar scheduling or Slack notifications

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

## 🚀 Usage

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
# Launch Instructions for Personal AI Email Organizer Agent

## Prerequisites

Before launching, ensure you have completed:

1. ✅ **Python Installation** (see `INSTALL.md`)
2. ✅ **Dependencies Installed** (`pip install -r requirements.txt`)
3. ✅ **Gmail API Credentials** configured (see `docs/setup.md`)
4. ✅ **OpenAI API Key** set in environment variables

## Quick Start

### Option 1: Using VS Code Tasks (Recommended)

VS Code tasks have been configured for easy launching:

1. **Open Command Palette**: `Ctrl+Shift+P` (Windows) or `Cmd+Shift+P` (Mac)

2. **Run Task**: Type "Tasks: Run Task" and select it

3. **Choose Task**:
   - **"Install Dependencies"** - Install required packages
   - **"Run Email Organizer (Once)"** - Process emails once and exit
   - **"Run Email Organizer (Continuous)"** - Run continuously with periodic checks
   - **"Run Tests"** - Execute the test suite

### Option 2: Terminal Commands

Open terminal in VS Code (`Ctrl+`` `) and run:

```bash
# Install dependencies (if not done already)
pip install -r requirements.txt

# Run once (for testing)
python main.py --once

# Run continuously (production mode)
python main.py
```

### Option 3: Python Scripts

You can also run individual components:

```bash
# Test Gmail connection
python -c "
import asyncio
from src.gmail_client.gmail_service import GmailService
from config.settings import Settings
async def test():
    service = GmailService(Settings())
    await service.authenticate()
    print('Gmail connection successful')
asyncio.run(test())
"

# Test email classification
python -c "
from src.ai_processor.email_classifier import EmailClassifier
from config.settings import Settings
classifier = EmailClassifier(Settings())
print('Email classifier initialized')
"
```

## Debugging

### VS Code Debugger Configuration

A debug configuration is available:

1. **Set Breakpoints**: Click left margin in code files
2. **Start Debugging**: Press `F5` or go to Run → Start Debugging
3. **Choose Configuration**: "Python: Email Organizer"

### Debug Configuration (already configured)

```json
{
    "name": "Python: Email Organizer",
    "type": "python",
    "request": "launch",
    "program": "main.py",
    "args": ["--once"],
    "console": "integratedTerminal",
    "env": {
        "PYTHONPATH": "${workspaceFolder}"
    }
}
```

### Manual Debug Commands

```bash
# Run with debug logging
set LOG_LEVEL=DEBUG
python main.py --once

# Run with Python debugger
python -m pdb main.py --once

# Run specific module
python -m src.gmail_client.gmail_service
```

## First Time Setup Workflow

### 1. Environment Check

```bash
# Verify Python
python --version
# Should show Python 3.8+

# Verify pip
pip --version

# Check virtual environment (recommended)
python -m venv email-organizer-env
email-organizer-env\Scripts\activate  # Windows
# OR
source email-organizer-env/bin/activate  # Linux/Mac
```

### 2. Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Configuration Setup

1. **Copy environment template**:
   ```bash
   copy .env.example .env  # Windows
   # OR
   cp .env.example .env    # Linux/Mac
   ```

2. **Edit `.env` file** with your API keys:
   ```
   OPENAI_API_KEY=your_openai_api_key_here
   ```

3. **Place Gmail credentials**:
   - Download from Google Cloud Console
   - Save as `credentials/gmail_credentials.json`

### 4. First Authentication

```bash
# This will open browser for Gmail OAuth
python main.py --once
```

Expected flow:
1. Browser opens automatically
2. Google login screen appears
3. Grant email permissions
4. See "Authentication complete" message
5. Token saved automatically

### 5. Verify Setup

```bash
# Should process emails successfully
python main.py --once
```

Expected output:
```
2024-01-01 10:00:00 - INFO - Starting email organization cycle
2024-01-01 10:00:05 - INFO - Found 5 unread emails
2024-01-01 10:00:15 - INFO - Successfully processed 5 emails
```

## Production Deployment

### Windows Service

1. **Create service script** (`run_service.bat`):
   ```batch
   @echo off
   cd /d "d:\AI"
   call email-organizer-env\Scripts\activate
   python main.py
   ```

2. **Use NSSM or Task Scheduler** to run as service

### Linux systemd Service

1. **Create service file** (`/etc/systemd/system/email-organizer.service`):
   ```ini
   [Unit]
   Description=Email Organizer Agent
   After=network.target

   [Service]
   Type=simple
   User=your-username
   WorkingDirectory=/path/to/email-organizer
   ExecStart=/path/to/email-organizer/email-organizer-env/bin/python main.py
   Restart=always
   RestartSec=10

   [Install]
   WantedBy=multi-user.target
   ```

2. **Enable and start**:
   ```bash
   sudo systemctl enable email-organizer
   sudo systemctl start email-organizer
   ```

### Docker Deployment

1. **Build image**:
   ```bash
   docker build -t email-organizer .
   ```

2. **Run container**:
   ```bash
   docker run -d \
     -e OPENAI_API_KEY=your-key \
     -v ./credentials:/app/credentials \
     -v ./config:/app/config \
     --name email-organizer \
     email-organizer
   ```

## Monitoring and Logs

### Log Files

- **Application logs**: `email_organizer.log`
- **Processing metadata**: `data/processed/*.json`
- **Error logs**: Check console output or system logs

### Monitoring Commands

```bash
# Watch logs in real-time
tail -f email_organizer.log

# Check for errors
grep -i error email_organizer.log

# Monitor processing stats
grep "Processing Complete" email_organizer.log | tail -5
```

### Health Checks

```bash
# Check if process is running
ps aux | grep python | grep main.py

# Check last successful run
grep "Successfully processed" email_organizer.log | tail -1

# Test configuration
python -c "from config.settings import Settings; s = Settings(); print('Config OK')"
```

## Troubleshooting Common Issues

### Gmail Authentication Failed

**Problem**: `FileNotFoundError: Gmail credentials file not found`

**Solution**:
1. Download credentials from Google Cloud Console
2. Save as `credentials/gmail_credentials.json`
3. Check file permissions

### OpenAI API Error

**Problem**: `Incorrect API key provided`

**Solution**:
1. Verify API key in `.env` file
2. Check for extra spaces or quotes
3. Ensure API key is active

### Import Errors

**Problem**: `ModuleNotFoundError: No module named 'src'`

**Solution**:
1. Ensure you're in the project directory: `cd d:\AI`
2. Check Python path: `export PYTHONPATH="${PYTHONPATH}:$(pwd)"`
3. Use relative imports if needed

### Permission Denied

**Problem**: `PermissionError: [Errno 13] Permission denied`

**Solution**:
1. Check file permissions
2. Run as administrator (Windows) or use sudo (Linux)
3. Ensure virtual environment is activated

### Rate Limiting

**Problem**: `Rate limit exceeded`

**Solution**:
1. Reduce batch size in `config/config.json`
2. Increase check interval
3. Use exponential backoff

## Performance Optimization

### Configuration Tuning

```json
{
  "max_emails_per_batch": 25,        // Reduce for slower systems
  "check_interval_minutes": 60,      // Increase for less frequent checks
  "openai_model": "gpt-3.5-turbo",   // Use faster model
  "days_to_look_back": 3             // Process fewer days
}
```

### System Resources

- **Memory**: Minimum 2GB RAM recommended
- **CPU**: Multi-core recommended for batch processing
- **Network**: Stable internet for API calls
- **Storage**: 1GB for logs and metadata

### Scaling for Large Email Volumes

1. **Increase batch processing**:
   ```json
   {"max_emails_per_batch": 100}
   ```

2. **Use faster OpenAI model**:
   ```json
   {"openai_model": "gpt-3.5-turbo"}
   ```

3. **Implement caching** (future enhancement)

4. **Parallel processing** (future enhancement)

## Security Considerations

### Credential Security

- Store credentials securely
- Use environment variables for API keys
- Regularly rotate credentials
- Limit OAuth scopes

### Data Privacy

- Review OpenAI data usage policies
- Consider local AI models for sensitive data
- Implement data retention policies
- Monitor API usage

### Network Security

- Use HTTPS for all API calls
- Consider VPN for additional security
- Monitor for unusual API activity
- Implement rate limiting

## Next Steps

After successful launch:

1. **Monitor first week** of operation
2. **Tune configuration** based on email patterns
3. **Add custom categories** if needed
4. **Set up automated backups**
5. **Configure monitoring alerts**
6. **Plan feature extensions**

For detailed configuration options, see `docs/setup.md`
For API reference, see `docs/api_reference.md`
For examples, see `docs/examples.md`
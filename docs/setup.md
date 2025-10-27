# Detailed Setup Instructions

## Prerequisites

- Python 3.8 or higher
- Google Cloud account
- OpenAI account
- Git (optional)
- Node.js and npm (for n8n)

## Step-by-Step Setup

### 1. Python Environment Setup

#### Windows
```powershell
# Check Python version
python --version

# Create virtual environment
python -m venv email-organizer-env

# Activate virtual environment
email-organizer-env\Scripts\activate

# Upgrade pip
python -m pip install --upgrade pip
```

#### Linux/macOS
```bash
# Check Python version
python3 --version

# Create virtual environment
python3 -m venv email-organizer-env

# Activate virtual environment
source email-organizer-env/bin/activate

# Upgrade pip
python -m pip install --upgrade pip
```

### 2. Project Setup

```bash
# Clone or download project
# If from git:
git clone <repository-url>
cd email-organizer

# If downloaded:
cd email-organizer

# Install dependencies
pip install -r requirements.txt
```

### 3. Google Cloud and Gmail API Setup

#### Step 3.1: Create Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Click "Select a project" → "New Project"
3. Enter project name: "Email Organizer"
4. Click "Create"

#### Step 3.2: Enable Gmail API

1. In Google Cloud Console, go to "APIs & Services" → "Library"
2. Search for "Gmail API"
3. Click on "Gmail API" and click "Enable"

#### Step 3.3: Create OAuth Credentials

1. Go to "APIs & Services" → "Credentials"
2. Click "Create Credentials" → "OAuth client ID"
3. If prompted, configure OAuth consent screen:
   - Choose "External" user type
   - Fill in application name: "Personal Email Organizer"
   - Add your email as test user
   - Add scopes: `../auth/gmail.readonly`, `../auth/gmail.modify`, `../auth/gmail.labels`
4. Choose "Desktop application"
5. Name: "Email Organizer Desktop"
6. Click "Create"
7. Download the JSON file
8. Rename it to `gmail_credentials.json`
9. Place it in the `credentials/` directory

#### Step 3.4: Verify Credentials File

```bash
# Check if file exists
ls credentials/gmail_credentials.json

# File should contain:
{
  "installed": {
    "client_id": "your-client-id",
    "client_secret": "your-client-secret",
    ...
  }
}
```

### 4. OpenAI API Setup

#### Step 4.1: Create OpenAI Account

1. Go to [OpenAI Platform](https://platform.openai.com/)
2. Sign up or log in
3. Go to API Keys section
4. Create new API key
5. Copy the key (starts with `sk-`)

#### Step 4.2: Configure Environment Variables

**Windows (PowerShell):**
```powershell
# Copy environment template
Copy-Item .env.example .env

# Edit .env file
notepad .env

# Or set environment variable directly
$env:OPENAI_API_KEY = "your-openai-api-key"
```

**Linux/macOS:**
```bash
# Copy environment template
cp .env.example .env

# Edit .env file
nano .env

# Or set environment variable directly
export OPENAI_API_KEY="your-openai-api-key"
```

#### Step 4.3: Update .env File

```bash
# Required
OPENAI_API_KEY=sk-your-actual-api-key-here

# Optional customizations
OPENAI_MODEL=gpt-4
CHECK_INTERVAL_MINUTES=30
ENABLE_AUTO_RESPONSES=false
```

### 5. Configuration Customization

#### Step 5.1: Review Application Settings

Edit `config/config.json`:

```json
{
  "check_interval_minutes": 30,
  "max_emails_per_batch": 50,
  "days_to_look_back": 7,
  "openai_model": "gpt-4",
  "enable_auto_responses": false,
  "email_categories": [
    "Work",
    "Personal", 
    "Promotion",
    "Urgent",
    "Meeting",
    "Newsletter",
    "Social",
    "Finance",
    "Travel",
    "Shopping",
    "Other"
  ],
  "priority_levels": [
    "Critical",
    "High", 
    "Medium",
    "Low"
  ]
}
```

#### Step 5.2: Customize Categories (Optional)

Add your own categories:
```json
{
  "email_categories": [
    "Work",
    "Personal",
    "Client_Communication",
    "Project_Alpha",
    "Invoices",
    "Marketing"
  ]
}
```

### 6. Initial Testing

#### Step 6.1: Test Configuration

```bash
# Test configuration loading
python -c "from config.settings import Settings; s = Settings(); print('✓ Configuration loaded')"

# Test OpenAI API
python -c "import openai; openai.api_key = 'your-key'; print('✓ OpenAI configured')"
```

#### Step 6.2: First Run (Authentication)

```bash
# Run once to authenticate with Gmail
python main.py --once
```

Expected flow:
1. Browser opens automatically
2. Google OAuth consent screen appears
3. Grant permissions
4. Browser shows "authentication complete"
5. Token saved to `credentials/gmail_token.json`

#### Step 6.3: Verify Email Access

After successful authentication:
```bash
# Should show recent emails
python -c "
import asyncio
from src.gmail_client.gmail_service import GmailService
from config.settings import Settings

async def test():
    service = GmailService(Settings())
    await service.authenticate()
    emails = await service.get_unread_emails()
    print(f'✓ Found {len(emails)} unread emails')

asyncio.run(test())
"
```

### 7. n8n Workflow Setup (Optional)

#### Step 7.1: Install n8n

```bash
# Install Node.js first (if not installed)
# Windows: Download from nodejs.org
# Linux: sudo apt install nodejs npm
# macOS: brew install node

# Install n8n globally
npm install -g n8n
```

#### Step 7.2: Start n8n

```bash
# Start n8n
n8n start

# Open browser to http://localhost:5678
```

#### Step 7.3: Import Workflow

1. In n8n interface, click "Import from file"
2. Select `workflows/email_organizer_workflow.json`
3. Update the "Run Email Organizer" node command:
   ```bash
   cd /full/path/to/your/email-organizer && python main.py --once
   ```

#### Step 7.4: Configure Notifications (Optional)

For Slack notifications:
1. Create Slack webhook URL
2. Update workflow Slack nodes
3. Test notification

### 8. Testing the Complete Setup

#### Step 8.1: Manual Test

```bash
# Activate virtual environment
source email-organizer-env/bin/activate  # Linux/Mac
# OR
email-organizer-env\Scripts\activate  # Windows

# Run single processing cycle
python main.py --once
```

Expected output:
```
2024-01-01 10:00:00 - INFO - Starting email organization cycle
2024-01-01 10:00:05 - INFO - Found 5 unread emails
2024-01-01 10:00:10 - INFO - Processing email: Meeting tomorrow...
2024-01-01 10:00:12 - DEBUG - Classified as: Meeting - High
2024-01-01 10:00:15 - INFO - Successfully processed 5 emails
```

#### Step 8.2: Check Gmail Labels

In Gmail, you should see new labels created:
- `AI_Category_Work`
- `AI_Category_Meeting`
- `AI_Priority_High`
- `AI_Smart_PROJECT_DEADLINE`

#### Step 8.3: Run Tests

```bash
# Install test dependencies
pip install pytest pytest-asyncio pytest-mock

# Run all tests
pytest tests/ -v

# Expected: All tests pass
```

### 9. Production Deployment

#### Step 9.1: Create Startup Script

**Windows (`run_email_organizer.bat`):**
```batch
@echo off
cd /d "C:\path\to\email-organizer"
call email-organizer-env\Scripts\activate
python main.py
```

**Linux/macOS (`run_email_organizer.sh`):**
```bash
#!/bin/bash
cd /path/to/email-organizer
source email-organizer-env/bin/activate
python main.py
```

#### Step 9.2: Set up as Service (Linux)

Create systemd service:
```bash
sudo nano /etc/systemd/system/email-organizer.service
```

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

Enable and start:
```bash
sudo systemctl enable email-organizer
sudo systemctl start email-organizer
sudo systemctl status email-organizer
```

### 10. Troubleshooting Common Issues

#### Issue: "Gmail credentials file not found"

**Solution:**
```bash
# Check file exists
ls -la credentials/gmail_credentials.json

# Check file format
cat credentials/gmail_credentials.json | head -5
```

#### Issue: "OpenAI API error"

**Solution:**
```bash
# Check environment variable
echo $OPENAI_API_KEY

# Test API key
curl https://api.openai.com/v1/models \
  -H "Authorization: Bearer $OPENAI_API_KEY"
```

#### Issue: "Permission denied" for Gmail

**Solution:**
1. Delete `credentials/gmail_token.json`
2. Run authentication again: `python main.py --once`
3. Ensure all required scopes are granted

#### Issue: Rate limiting

**Solution:**
1. Reduce batch size in `config/config.json`:
   ```json
   {"max_emails_per_batch": 20}
   ```
2. Increase interval:
   ```json
   {"check_interval_minutes": 60}
   ```

#### Issue: n8n workflow not triggering

**Solution:**
1. Check n8n is running: `ps aux | grep n8n`
2. Verify workflow is activated
3. Check file paths in workflow nodes
4. Test manual execution

### 11. Security Checklist

- [ ] OpenAI API key stored securely (environment variable)
- [ ] Gmail credentials file has restricted permissions
- [ ] `.env` file added to `.gitignore`
- [ ] OAuth scopes limited to necessary permissions
- [ ] Regular credential rotation scheduled
- [ ] Logs reviewed for sensitive data
- [ ] Rate limiting configured
- [ ] Error handling tested

### 12. Monitoring Setup

#### Log Monitoring
```bash
# Monitor logs in real-time
tail -f email_organizer.log

# Check for errors
grep -i error email_organizer.log

# Monitor processing stats
grep -i "Processing Complete" email_organizer.log
```

#### Performance Monitoring
```bash
# Create monitoring script
cat > monitor_performance.py << 'EOF'
import json
import glob
from datetime import datetime

def analyze_performance():
    log_files = glob.glob("data/processed/*.json")
    
    total_processed = len(log_files)
    print(f"Total emails processed: {total_processed}")
    
    # Add more analytics as needed

if __name__ == "__main__":
    analyze_performance()
EOF

python monitor_performance.py
```

### 13. Backup and Recovery

#### Configuration Backup
```bash
# Create backup script
mkdir -p backups
tar -czf backups/email-organizer-config-$(date +%Y%m%d).tar.gz \
    config/ credentials/ workflows/
```

#### Recovery Process
```bash
# Restore from backup
tar -xzf backups/email-organizer-config-20240101.tar.gz
```

---

## Next Steps

After successful setup:

1. **Monitor first week**: Check logs and Gmail labels
2. **Tune configuration**: Adjust categories and intervals
3. **Add custom features**: Extend for your specific needs
4. **Set up monitoring**: Regular health checks
5. **Schedule backups**: Protect your configuration

For advanced usage examples, see `docs/examples.md`.
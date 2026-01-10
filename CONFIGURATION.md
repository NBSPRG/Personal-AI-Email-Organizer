# Email Organizer Configuration Examples

## AI Email Organizer Mode (Default)

To use AI-powered email organization, set your `config/config.json` like this:

```json
{
  "organizer_mode": "ai",
  "max_labels_per_email": 3,
  "check_interval_minutes": 30,
  "max_emails_per_batch": 10,
  "email_categories": [
    "Work", "Personal", "Promotion", "Urgent", "Meeting", 
    "Newsletter", "Social", "Finance", "Travel", "Shopping"
  ],
  "priority_levels": ["Critical", "High", "Medium", "Low"]
}
```

In AI mode, the system will:
- Use AI to categorize emails
- Apply up to 3 labels maximum:
  - One category label (e.g., "Work", "Personal")
  - One priority label (e.g., "High", "Low") 
  - One work/personal classification
- Analyze content, sentiment, and meeting information

## Self Organizer Mode

To use self-organization based on email aliases, configure:

```json
{
  "organizer_mode": "self",
  "user_email": "your-email@gmail.com",
  "max_labels_per_email": 3,
  "self_organizer_settings": {
    "extract_from_to_field": true,
    "alias_separator": "+"
  }
}
```

In Self mode, the system will:
- Look for email aliases in the "to" field
- Extract labels from addresses like: `your-email+chatgpt@gmail.com` → "Chatgpt" label
- Apply up to 3 labels maximum from aliases
- No AI processing, purely based on email addressing

## Examples

### AI Mode Example
- Email about work meeting → Labels: "Work", "High", "Meeting"
- Newsletter email → Labels: "Newsletter", "Low", "Personal"

### Self Mode Example  
- Email sent to `john+work@gmail.com` → Label: "Work"
- Email sent to `john+shopping@gmail.com` → Label: "Shopping"
- Email sent to `john+chatgpt+ai@gmail.com` → Labels: "Chatgpt", "Ai"

## Environment Variables

Make sure to set:
```bash
OPENAI_API_KEY=your_api_key_here  # Required for AI mode only
```

## Getting Started

1. Copy and modify `config/config.json` with your preferences
2. Set your email address in `user_email` if using self mode
3. Run the organizer: `python main.py`
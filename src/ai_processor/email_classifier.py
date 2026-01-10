"""
AI-powered email classifier using OpenAI
"""

import asyncio
import json
from typing import Dict, List, Tuple
import openai
from dataclasses import asdict

from src.gmail_client.gmail_service import EmailMessage
from config.settings import Settings


class EmailClassifier:
    """Classifies emails into categories and priority levels using AI."""

    def __init__(self, settings: Settings):
        self.settings = settings
        
        # Configure OpenAI client
        openai.api_key = settings.openai_api_key
        
        self.classification_prompt = self._build_classification_prompt()
    
    def _build_classification_prompt(self) -> str:
        """Build the prompt for email classification."""
        categories = ", ".join(self.settings.email_categories)
        priorities = ", ".join(self.settings.priority_levels)
        
        return f"""
You are an expert email classifier. Analyze the given email and classify it into:

1. CATEGORY: Choose the most appropriate category from: {categories}
2. PRIORITY: Assign priority level from: {priorities}
3. REASONING: Provide a brief explanation for your classification

Consider these factors:
- Sender importance and relationship
- Subject line urgency indicators (URGENT, ASAP, time-sensitive)
- Content keywords and context
- Call-to-actions and deadlines
- Meeting requests and invitations

Respond in valid JSON format:
{{
    "category": "chosen_category",
    "priority": "chosen_priority", 
    "reasoning": "brief explanation",
    "confidence": 0.85
}}
"""
    
    async def classify_email(self, email: EmailMessage) -> Dict[str, any]:
        """Classify a single email."""
        email_text = self._prepare_email_text(email)
        
        try:
            response = await self._call_openai(
                self.classification_prompt,
                email_text
            )
            
            result = json.loads(response)
            
            # Validate the response
            if not self._validate_classification(result):
                return self._get_default_classification()
            
            return result
            
        except Exception as e:
            print(f"Error classifying email {email.id}: {e}")
            # Use rule-based fallback
            return self._classify_rule_based(email)
    
    def _classify_rule_based(self, email: EmailMessage) -> Dict[str, any]:
        """Simple rule-based classification fallback."""
        subject = email.subject.lower()
        sender = email.sender.lower()
        body = email.body.lower()
        
        # Determine category
        if any(word in subject + body for word in ['meeting', 'zoom', 'calendar', 'schedule']):
            category = "Meeting"
        elif any(word in subject + body for word in ['newsletter', 'subscribe', 'unsubscribe']):
            category = "Newsletter"
        elif any(word in subject + body for word in ['promotion', 'sale', 'discount', 'offer']):
            category = "Promotion"
        elif any(word in subject + body for word in ['urgent', 'asap', 'important']):
            category = "Urgent"
        elif 'github' in sender or 'noreply' in sender:
            category = "Github"
        elif any(word in subject + body for word in ['social', 'facebook', 'twitter', 'linkedin']):
            category = "Social"
        elif any(word in subject + body for word in ['work', 'project', 'business']):
            category = "Work"
        else:
            category = "Personal"
        
        # Determine priority
        if any(word in subject + body for word in ['urgent', 'asap', 'critical', 'important']):
            priority = "High"
        elif category in ["Meeting", "Work"]:
            priority = "Medium"
        else:
            priority = "Low"
        
        return {
            "category": category,
            "priority": priority,
            "reasoning": f"Rule-based classification: {category} email with {priority} priority",
            "confidence": 0.7
        }
    
    async def classify_emails_batch(self, emails: List[EmailMessage]) -> List[Dict[str, any]]:
        """Classify multiple emails efficiently."""
        tasks = [self.classify_email(email) for email in emails]
        return await asyncio.gather(*tasks, return_exceptions=True)
    
    def _prepare_email_text(self, email: EmailMessage) -> str:
        """Prepare email text for classification."""
        # Use text body if available, otherwise snippet
        content = email.body if email.body.strip() else email.snippet
        
        # Truncate if too long
        max_length = 2000
        if len(content) > max_length:
            content = content[:max_length] + "..."
        
        return f"""
Subject: {email.subject}
From: {email.sender}
Date: {email.date.strftime('%Y-%m-%d %H:%M')}
Content: {content}
"""
    
    async def _call_openai(self, prompt: str, email_text: str) -> str:
        """Make async call to OpenAI API."""
        full_prompt = f"{prompt}\n\n{email_text}\n\nIMPORTANT: Return ONLY valid JSON, no markdown formatting, no code blocks."
        
        try:
            response = await asyncio.to_thread(
                openai.chat.completions.create,
                model=self.settings.openai_model.replace("gemini", "gpt").replace("2.0-flash", "3.5-turbo"),
                messages=[
                    {"role": "system", "content": "You are an expert email classifier. Always respond with valid JSON."},
                    {"role": "user", "content": full_prompt}
                ],
                temperature=self.settings.openai_temperature,
                max_tokens=self.settings.openai_max_tokens
            )
            
            text = response.choices[0].message.content.strip()
            
            # Remove markdown code blocks if present
            if text.startswith('```'):
                text = text.split('```')[1]
                if text.startswith('json'):
                    text = text[4:]
                text = text.strip()
            
            return text
            
        except Exception as e:
            print(f"OpenAI API error: {e}")
            # Return a simple default classification
            return '{"category": "Personal", "priority": "Medium", "reasoning": "Default classification due to API error", "confidence": 0.5}'
    
    def _validate_classification(self, result: Dict[str, any]) -> bool:
        """Validate classification result."""
        required_keys = ['category', 'priority', 'reasoning']
        
        if not all(key in result for key in required_keys):
            return False
        
        if result['category'] not in self.settings.email_categories:
            return False
        
        if result['priority'] not in self.settings.priority_levels:
            return False
        
        return True
    
    def _get_default_classification(self) -> Dict[str, any]:
        """Get default classification for failed cases."""
        return {
            "category": "Other",
            "priority": "Medium",
            "reasoning": "Default classification due to processing error",
            "confidence": 0.1
        }
    
    async def get_smart_labels(self, email: EmailMessage) -> List[str]:
        """Generate smart labels based on email content."""
        smart_labels_prompt = f"""
Based on the email content, suggest up to 3 specific labels that would help organize this email.
Consider:
- Specific projects, clients, or topics mentioned
- Action items (TODO, FOLLOW_UP, WAITING, REVIEW)
- Time sensitivity (THIS_WEEK, NEXT_MONTH)
- Document types (CONTRACT, INVOICE, PROPOSAL)

Email content:
{self._prepare_email_text(email)}

Respond with a JSON array of suggested labels:
["label1", "label2", "label3"]
"""
        
        try:
            response = await self._call_openai(smart_labels_prompt, "")
            labels = json.loads(response)
            
            # Validate and filter labels
            if isinstance(labels, list):
                return [label for label in labels[:3] if isinstance(label, str) and len(label) > 0]
            
        except Exception as e:
            print(f"Error generating smart labels for email {email.id}: {e}")
        
        return []
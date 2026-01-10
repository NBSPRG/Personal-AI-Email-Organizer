"""
AI-powered email summarizer using OpenAI
"""

import asyncio
import json
from typing import List, Dict
import openai

from src.gmail_client.gmail_service import EmailMessage
from config.settings import Settings


class EmailSummarizer:
    """Summarizes long emails and email threads using AI."""

    def __init__(self, settings: Settings):
        self.settings = settings
        openai.api_key = settings.openai_api_key
    
    async def summarize_email(self, email: EmailMessage) -> Dict[str, str]:
        """Summarize a single email."""
        if len(email.body) < 500:  # Skip short emails
            return {
                "summary": email.snippet,
                "key_points": [],
                "action_items": [],
                "is_summary_needed": False
            }
        
        prompt = """
Analyze this email and provide:
1. A concise summary (2-3 sentences)
2. Key points (bullet points)
3. Action items or next steps
4. Urgency indicators

Respond in JSON format:
{
    "summary": "brief summary",
    "key_points": ["point 1", "point 2"],
    "action_items": ["action 1", "action 2"],
    "urgency_indicators": ["deadline mentioned", "urgent keywords"],
    "is_summary_needed": true
}
"""
        
        email_text = f"""
Subject: {email.subject}
From: {email.sender}
Content: {email.body[:3000]}
"""
        
        try:
            response = await self._call_openai(prompt, email_text)
            result = json.loads(response)
            result["is_summary_needed"] = True
            return result
            
        except Exception as e:
            print(f"Error summarizing email {email.id}: {e}")
            return {
                "summary": email.snippet,
                "key_points": [],
                "action_items": [],
                "urgency_indicators": [],
                "is_summary_needed": False
            }
    
    async def summarize_thread(self, emails: List[EmailMessage]) -> Dict[str, any]:
        """Summarize an email thread."""
        if len(emails) <= 1:
            return await self.summarize_email(emails[0]) if emails else {}
        
        # Sort emails by date
        sorted_emails = sorted(emails, key=lambda x: x.date)
        
        thread_prompt = """
Analyze this email thread and provide:
1. Overall thread summary
2. Key decisions made
3. Current status
4. Outstanding action items
5. Next steps

Respond in JSON format:
{
    "thread_summary": "overall summary",
    "key_decisions": ["decision 1", "decision 2"],
    "current_status": "current state",
    "action_items": ["action 1", "action 2"],
    "next_steps": ["step 1", "step 2"],
    "participants": ["person 1", "person 2"]
}
"""
        
        # Build thread context
        thread_text = "EMAIL THREAD:\n\n"
        for i, email in enumerate(sorted_emails[-5:], 1):  # Last 5 emails
            thread_text += f"--- Email {i} ---\n"
            thread_text += f"From: {email.sender}\n"
            thread_text += f"Subject: {email.subject}\n"
            thread_text += f"Content: {email.body[:1000]}\n\n"
        
        try:
            response = await self._call_openai(thread_prompt, thread_text)
            return json.loads(response)
            
        except Exception as e:
            print(f"Error summarizing thread: {e}")
            return {
                "thread_summary": "Error summarizing thread",
                "key_decisions": [],
                "current_status": "Unknown",
                "action_items": [],
                "next_steps": [],
                "participants": []
            }
    
    async def extract_meeting_info(self, email: EmailMessage) -> Dict[str, any]:
        """Extract meeting information from emails."""
        meeting_prompt = """
Analyze this email for meeting information. Extract:
1. Meeting date and time
2. Location (physical or virtual)
3. Attendees
4. Agenda items
5. Preparation required

Respond in JSON format:
{
    "is_meeting": true/false,
    "date_time": "extracted datetime",
    "location": "location info",
    "attendees": ["person 1", "person 2"],
    "agenda": ["topic 1", "topic 2"],
    "preparation": ["prep item 1"],
    "meeting_type": "in-person/video/phone"
}
"""
        
        email_text = f"""
Subject: {email.subject}
From: {email.sender}
Content: {email.body[:2000]}
"""
        
        try:
            response = await self._call_openai(meeting_prompt, email_text)
            return json.loads(response)
            
        except Exception as e:
            print(f"Error extracting meeting info from email {email.id}: {e}")
            return {"is_meeting": False}
    
    async def analyze_sentiment(self, email: EmailMessage) -> Dict[str, any]:
        """Analyze email sentiment and tone."""
        sentiment_prompt = """
Analyze the sentiment and tone of this email:
1. Overall sentiment (positive/negative/neutral)
2. Tone (formal/informal/urgent/friendly/angry)
3. Confidence level
4. Key emotional indicators

Respond in JSON format:
{
    "sentiment": "positive/negative/neutral",
    "tone": "description",
    "confidence": 0.85,
    "emotional_indicators": ["indicator 1", "indicator 2"]
}
"""
        
        email_text = f"""
Subject: {email.subject}
Content: {email.body[:1500]}
"""
        
        try:
            response = await self._call_openai(sentiment_prompt, email_text)
            return json.loads(response)
            
        except Exception as e:
            print(f"Error analyzing sentiment for email {email.id}: {e}")
            return {
                "sentiment": "neutral",
                "tone": "unknown",
                "confidence": 0.0,
                "emotional_indicators": []
            }
    
    async def _call_openai(self, prompt: str, content: str) -> str:
        """Make async call to OpenAI API."""
        full_prompt = f"{prompt}\n\n{content}\n\nIMPORTANT: Return ONLY valid JSON, no markdown formatting, no code blocks."
        
        try:
            response = await asyncio.to_thread(
                openai.chat.completions.create,
                model=self.settings.openai_model.replace("gemini", "gpt").replace("2.0-flash", "3.5-turbo"),
                messages=[
                    {"role": "system", "content": "You are an expert email summarizer. Always respond with valid JSON."},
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
            # Return a simple default response
            return '{"summary": "Unable to summarize due to API error", "key_points": [], "action_items": [], "confidence": 0.0}'
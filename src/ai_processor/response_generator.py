"""
AI-powered response generator using OpenAI
"""

import asyncio
import json
from typing import Dict, List, Optional
import openai

from src.gmail_client.gmail_service import EmailMessage
from config.settings import Settings


class ResponseGenerator:
    """Generates contextual email responses using AI."""

    def __init__(self, settings: Settings):
        self.settings = settings
        openai.api_key = settings.openai_api_key
    
    async def generate_response(self, email: EmailMessage, context: Dict = None) -> Dict[str, any]:
        """Generate a contextual response to an email."""
        if not self.settings.enable_auto_responses:
            return {"generate_response": False, "reason": "Auto-responses disabled"}
        
        # Check if email category supports auto-response
        email_classification = context.get('classification', {}) if context else {}
        email_category = email_classification.get('category', 'Other')
        
        if email_category not in self.settings.auto_response_categories:
            return {
                "generate_response": False, 
                "reason": f"Category '{email_category}' not in auto-response list"
            }
        
        response_prompt = self._build_response_prompt(email, context)
        
        try:
            response = await self._call_openai(response_prompt, "")
            result = json.loads(response)
            
            if self._validate_response(result):
                return result
            else:
                return {"generate_response": False, "reason": "Invalid response format"}
                
        except Exception as e:
            print(f"Error generating response for email {email.id}: {e}")
            return {"generate_response": False, "reason": f"Error: {str(e)}"}
    
    def _build_response_prompt(self, email: EmailMessage, context: Dict = None) -> str:
        """Build prompt for response generation."""
        classification = context.get('classification', {}) if context else {}
        summary = context.get('summary', {}) if context else {}
        
        return f"""
You are a professional email assistant. Generate an appropriate response to this email.

Email to respond to:
Subject: {email.subject}
From: {email.sender}
Content: {email.body[:2000]}

Context:
- Category: {classification.get('category', 'Unknown')}
- Priority: {classification.get('priority', 'Medium')}
- Summary: {summary.get('summary', 'No summary available')}

Guidelines:
1. Be professional and concise
2. Address key points from the original email
3. Suggest next steps if appropriate
4. Match the tone of the original email
5. Include necessary disclaimers if auto-generated

Response types:
- ACKNOWLEDGE: Simple acknowledgment
- SCHEDULE: Meeting/call scheduling
- INFO_REQUEST: Request for more information
- DECLINE: Polite decline
- DEFER: Redirect to someone else
- CUSTOM: Custom response

Respond in JSON format:
{{
    "generate_response": true/false,
    "response_type": "ACKNOWLEDGE/SCHEDULE/INFO_REQUEST/DECLINE/DEFER/CUSTOM",
    "subject": "Re: original subject",
    "body": "response content",
    "confidence": 0.85,
    "reasoning": "why this response is appropriate",
    "requires_review": true/false
}}
"""
    
    async def generate_meeting_response(self, email: EmailMessage, action: str = "accept") -> Dict[str, any]:
        """Generate response for meeting invitations."""
        meeting_prompt = f"""
Generate a professional response to this meeting invitation.
Action: {action} (accept/decline/tentative)

Email:
Subject: {email.subject}
From: {email.sender}
Content: {email.body[:1500]}

Respond in JSON format:
{{
    "response_type": "MEETING_{action.upper()}",
    "subject": "Re: {email.subject}",
    "body": "professional response",
    "calendar_action": "accept/decline/tentative"
}}
"""
        
        try:
            response = await self._call_openai(meeting_prompt, "")
            return json.loads(response)
        except Exception as e:
            print(f"Error generating meeting response: {e}")
            return {"generate_response": False, "reason": str(e)}
    
    async def generate_out_of_office_response(self, email: EmailMessage, return_date: str) -> Dict[str, any]:
        """Generate out-of-office auto-response."""
        ooo_prompt = f"""
Generate a professional out-of-office response.

Return date: {return_date}
Original email from: {email.sender}
Subject: {email.subject}

Include:
1. Acknowledgment of email receipt
2. Return date
3. Urgent contact information
4. Professional tone

Respond in JSON format:
{{
    "subject": "Out of Office: Re: {email.subject}",
    "body": "professional out-of-office message"
}}
"""
        
        try:
            response = await self._call_openai(ooo_prompt, "")
            return json.loads(response)
        except Exception as e:
            print(f"Error generating OOO response: {e}")
            return {"generate_response": False, "reason": str(e)}
    
    async def generate_follow_up(self, email: EmailMessage, days_since: int) -> Dict[str, any]:
        """Generate follow-up email for pending responses."""
        followup_prompt = f"""
Generate a professional follow-up email for this conversation.
Days since last email: {days_since}

Original email:
Subject: {email.subject}
From: {email.sender}
Content: {email.body[:1500]}

Guidelines:
1. Polite reminder tone
2. Reference original request
3. Offer assistance
4. Professional closing

Respond in JSON format:
{{
    "subject": "Follow-up: {email.subject}",
    "body": "follow-up message",
    "followup_type": "gentle/urgent/final"
}}
"""
        
        try:
            response = await self._call_openai(followup_prompt, "")
            return json.loads(response)
        except Exception as e:
            print(f"Error generating follow-up: {e}")
            return {"generate_response": False, "reason": str(e)}
    
    async def suggest_response_templates(self, category: str) -> List[Dict[str, str]]:
        """Generate response templates for common email categories."""
        template_prompt = f"""
Generate 3 response templates for emails in the "{category}" category.

Each template should be:
1. Professional and appropriate
2. Customizable with placeholders
3. Different in tone/purpose

Respond in JSON format:
[
    {{
        "name": "template_name",
        "subject": "template subject",
        "body": "template body with {{placeholders}}",
        "use_case": "when to use this template"
    }}
]
"""
        
        try:
            response = await self._call_openai(template_prompt, "")
            return json.loads(response)
        except Exception as e:
            print(f"Error generating templates for {category}: {e}")
            return []
    
    def _validate_response(self, result: Dict[str, any]) -> bool:
        """Validate generated response."""
        required_keys = ['generate_response', 'response_type', 'body']
        return all(key in result for key in required_keys)
    
    async def _call_openai(self, prompt: str, content: str) -> str:
        """Make async call to OpenAI API."""
        full_prompt = f"{prompt}\n\n{content}\n\nIMPORTANT: Return ONLY valid JSON, no markdown formatting, no code blocks."
        
        try:
            response = await asyncio.to_thread(
                openai.chat.completions.create,
                model=self.settings.openai_model.replace("gemini", "gpt").replace("2.0-flash", "3.5-turbo"),
                messages=[
                    {"role": "system", "content": "You are an expert email response generator. Always respond with valid JSON."},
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
            return '{"generate_response": false, "reason": "Unable to generate response due to API error"}'
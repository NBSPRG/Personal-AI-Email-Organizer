"""
Main email organizer that coordinates all components
"""

import asyncio
import logging
from typing import List, Dict, Any
from datetime import datetime
import json

from src.gmail_client.gmail_service import GmailService, EmailMessage
from src.ai_processor.email_classifier import EmailClassifier
from src.ai_processor.email_summarizer import EmailSummarizer  
from src.ai_processor.response_generator import ResponseGenerator

logger = logging.getLogger(__name__)


class EmailOrganizer:
    """Main orchestrator for email organization and automation."""
    
    def __init__(
        self,
        gmail_service: GmailService,
        classifier: EmailClassifier,
        summarizer: EmailSummarizer,
        response_generator: ResponseGenerator
    ):
        self.gmail_service = gmail_service
        self.classifier = classifier
        self.summarizer = summarizer
        self.response_generator = response_generator
        
        self.processing_stats = {
            "emails_processed": 0,
            "emails_classified": 0,
            "emails_summarized": 0,
            "responses_generated": 0,
            "errors": 0,
            "start_time": None
        }
    
    async def process_emails(self, emails: List[EmailMessage]) -> int:
        """Process a batch of emails with AI analysis and organization."""
        if not emails:
            return 0
        
        self.processing_stats["start_time"] = datetime.now()
        logger.info(f"Processing {len(emails)} emails")
        
        processed_count = 0
        
        for email in emails:
            try:
                await self._process_single_email(email)
                processed_count += 1
                self.processing_stats["emails_processed"] += 1
                
            except Exception as e:
                logger.error(f"Error processing email {email.id}: {e}")
                self.processing_stats["errors"] += 1
                continue
        
        self._log_processing_stats()
        return processed_count
    
    async def _process_single_email(self, email: EmailMessage):
        """Process a single email through the complete pipeline."""
        logger.info(f"Processing email: {email.subject[:50]}...")
        
        # Step 1: Classify email
        classification = await self.classifier.classify_email(email)
        self.processing_stats["emails_classified"] += 1
        
        logger.debug(f"Classified as: {classification['category']} - {classification['priority']}")
        
        # Step 2: Add category and priority labels
        await self._apply_classification_labels(email, classification)
        
        # Step 3: Summarize if needed
        summary = None
        if len(email.body) > 500:  # Only summarize longer emails
            summary = await self.summarizer.summarize_email(email)
            self.processing_stats["emails_summarized"] += 1
            logger.debug(f"Generated summary: {summary['summary'][:50]}...")
        
        # Step 4: Skip AI-generated smart labels (disabled)
        # Only use predefined category and priority labels
        smart_labels = []  # Disabled to avoid too many labels
        
        # Step 5: Check for meeting information
        meeting_info = await self.summarizer.extract_meeting_info(email)
        if meeting_info.get('is_meeting', False):
            await self.gmail_service.add_label(email.id, "Meeting")
            logger.debug("Detected meeting invitation")
        
        # Step 6: Analyze sentiment for important emails
        if classification['priority'] in ['Critical', 'High']:
            sentiment = await self.summarizer.analyze_sentiment(email)
            if sentiment['sentiment'] == 'negative':
                await self.gmail_service.add_label(email.id, "Needs_Attention")
        
        # Step 7: Generate response if appropriate
        context = {
            'classification': classification,
            'summary': summary,
            'meeting_info': meeting_info
        }
        
        response = await self.response_generator.generate_response(email, context)
        if response.get('generate_response', False):
            await self._handle_generated_response(email, response)
            self.processing_stats["responses_generated"] += 1
        
        # Step 8: Save processing metadata
        await self._save_processing_metadata(email, {
            'classification': classification,
            'summary': summary,
            'smart_labels': smart_labels,
            'meeting_info': meeting_info,
            'response': response,
            'processed_at': datetime.now().isoformat()
        })
    
    async def _apply_classification_labels(self, email: EmailMessage, classification: Dict[str, Any]):
        """Apply classification labels to email."""
        category = classification['category']
        priority = classification['priority']

        # Get existing labels to avoid duplicates
        existing_labels = set(email.labels)

        # Add category label (just the category name) if not already present
        if category not in existing_labels:
            await self.gmail_service.add_label(email.id, category)

        # Add priority label (just the priority level) if not already present
        if priority not in existing_labels:
            await self.gmail_service.add_label(email.id, priority)

        # Add confidence label if low and not already present
        confidence = classification.get('confidence', 1.0)
        if confidence < 0.7 and "Low_Confidence" not in existing_labels:
            await self.gmail_service.add_label(email.id, "Low_Confidence")
    
    async def _handle_generated_response(self, email: EmailMessage, response: Dict[str, Any]):
        """Handle generated response based on type and confidence."""
        if not response.get('generate_response', False):
            return
        
        response_type = response.get('response_type', 'CUSTOM')
        requires_review = response.get('requires_review', True)
        
        if requires_review:
            # Create draft for review
            await self.gmail_service.create_draft(
                to=email.sender,
                subject=response['subject'],
                body=response['body'],
                reply_to_id=email.id
            )
            
            # Add label to indicate draft created
            await self.gmail_service.add_label(email.id, "Draft_Generated")
            logger.info(f"Created draft response for email {email.id}")
        else:
            # For high-confidence simple responses, could auto-send
            # (not implemented for safety)
            logger.info(f"High-confidence response generated but not sent: {response_type}")
    
    async def _save_processing_metadata(self, email: EmailMessage, metadata: Dict[str, Any]):
        """Save processing metadata for analytics and debugging."""
        try:
            # Create metadata file path
            metadata_file = f"data/processed/{email.id}_metadata.json"
            
            # Ensure directory exists
            import os
            os.makedirs(os.path.dirname(metadata_file), exist_ok=True)
            
            # Save metadata
            with open(metadata_file, 'w') as f:
                json.dump(metadata, f, indent=2, default=str)
                
        except Exception as e:
            logger.warning(f"Could not save metadata for email {email.id}: {e}")
    
    def _log_processing_stats(self):
        """Log processing statistics."""
        stats = self.processing_stats
        duration = datetime.now() - stats["start_time"]
        
        logger.info(f"""
Processing Complete:
- Emails processed: {stats['emails_processed']}
- Emails classified: {stats['emails_classified']}
- Emails summarized: {stats['emails_summarized']}
- Responses generated: {stats['responses_generated']}
- Errors: {stats['errors']}
- Duration: {duration.total_seconds():.2f} seconds
""")
    
    async def organize_by_thread(self, emails: List[EmailMessage]) -> Dict[str, List[EmailMessage]]:
        """Group emails by thread for thread-level processing."""
        threads = {}
        
        for email in emails:
            thread_id = email.thread_id
            if thread_id not in threads:
                threads[thread_id] = []
            threads[thread_id].append(email)
        
        # Process each thread
        for thread_id, thread_emails in threads.items():
            if len(thread_emails) > 1:
                # Summarize thread
                thread_summary = await self.summarizer.summarize_thread(thread_emails)
                
                # Apply thread-level labels
                for email in thread_emails:
                    await self.gmail_service.add_label(email.id, "Thread_Processed")
                    
                logger.info(f"Processed thread {thread_id} with {len(thread_emails)} emails")
        
        return threads
    
    async def cleanup_old_labels(self, days_old: int = 30):
        """Clean up old AI-generated labels to prevent clutter."""
        # This would require implementing label management
        # For now, just log the intention
        logger.info(f"Would clean up labels older than {days_old} days")
    
    async def generate_daily_summary(self) -> Dict[str, Any]:
        """Generate a daily summary of email activity."""
        summary_prompt = f"""
        Generate a daily email summary based on processing statistics:
        
        Statistics: {json.dumps(self.processing_stats, default=str)}
        
        Include:
        1. Total emails processed
        2. Category breakdown
        3. Priority distribution
        4. Action items identified
        5. Efficiency metrics
        """
        
        # This would integrate with the summarizer to create daily reports
        return {
            "date": datetime.now().date().isoformat(),
            "stats": self.processing_stats,
            "summary": "Daily processing complete"
        }
"""
Main email organizer that coordinates all components
"""

import asyncio
import logging
from typing import List, Dict, Any
from datetime import datetime
import json
import re

from src.gmail_client.gmail_service import GmailService, EmailMessage
from src.ai_processor.email_classifier import EmailClassifier
from src.ai_processor.email_summarizer import EmailSummarizer  
from src.ai_processor.response_generator import ResponseGenerator
from config.settings import Settings

logger = logging.getLogger(__name__)


class EmailOrganizer:
    """Main orchestrator for email organization and automation."""
    
    def __init__(
        self,
        gmail_service: GmailService,
        classifier: EmailClassifier,
        summarizer: EmailSummarizer,
        response_generator: ResponseGenerator,
        settings: Settings
    ):
        self.gmail_service = gmail_service
        self.classifier = classifier
        self.summarizer = summarizer
        self.response_generator = response_generator
        self.settings = settings
        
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
        """Process a single email through the appropriate pipeline (AI or Self)."""
        logger.info(f"Processing email: {email.subject[:50]}...")
        
        if self.settings.organizer_mode == "ai":
            await self._process_ai_mode(email)
        elif self.settings.organizer_mode == "self":
            await self._process_self_mode(email)
    
    async def _process_ai_mode(self, email: EmailMessage):
        """Process email using AI classification with label limits."""
        # Initialize variables
        summary = None
        meeting_info = {}
        
        # Step 1: Classify email
        classification = await self.classifier.classify_email(email)
        self.processing_stats["emails_classified"] += 1
        
        logger.debug(f"Classified as: {classification['category']} - {classification['priority']}")
        
        # Step 2: Apply classification labels with limit
        await self._apply_ai_labels_with_limit(email, classification)
        
        # Step 3: Summarize if needed
        if len(email.body) > 500:  # Only summarize longer emails
            summary = await self.summarizer.summarize_email(email)
            self.processing_stats["emails_summarized"] += 1
            logger.debug(f"Generated summary: {summary['summary'][:50]}...")
        
        # Step 4: Check for meeting information
        meeting_info = await self.summarizer.extract_meeting_info(email)
        if meeting_info.get('is_meeting', False):
            # Only add if within label limit
            current_labels = len(email.labels)
            if current_labels < self.settings.max_labels_per_email:
                await self.gmail_service.add_label(email.id, "Meeting")
                logger.debug("Detected meeting invitation")
        
        # Step 5: Analyze sentiment for important emails
        if classification['priority'] in ['Critical', 'High']:
            sentiment = await self.summarizer.analyze_sentiment(email)
            current_labels = len(email.labels)
            if sentiment['sentiment'] == 'negative' and current_labels < self.settings.max_labels_per_email:
                await self.gmail_service.add_label(email.id, "Needs_Attention")
        
        # Step 6: Generate response if appropriate
        context = {
            'classification': classification,
            'summary': summary,
            'meeting_info': meeting_info
        }
        
        response = await self.response_generator.generate_response(email, context)
        if response.get('generate_response', False):
            await self._handle_generated_response(email, response)
            self.processing_stats["responses_generated"] += 1
        
        # Step 7: Save processing metadata
        await self._save_processing_metadata(email, {
            'classification': classification,
            'summary': summary,
            'meeting_info': meeting_info,
            'response': response,
            'processed_at': datetime.now().isoformat()
        })
    
    async def _process_self_mode(self, email: EmailMessage):
        """Process email using self-organization based on email aliases."""
        logger.debug("Processing email in self-organization mode")
        
        # Initialize variables for consistency with AI mode
        summary = None
        classification = {'category': 'Personal', 'priority': 'Medium'}
        meeting_info = {}
        
        # Extract labels from email aliases in 'to' field
        extracted_labels = self._extract_labels_from_aliases(email)
        
        if extracted_labels:
            logger.debug(f"Found alias labels: {extracted_labels}")
            
            # Apply labels up to the maximum limit
            labels_applied = 0
            for label in extracted_labels:
                if labels_applied >= self.settings.max_labels_per_email:
                    break
                    
                # Clean and format label
                clean_label = self._clean_label_name(label)
                if clean_label:
                    await self.gmail_service.add_label(email.id, clean_label)
                    labels_applied += 1
                    logger.debug(f"Applied self-organized label: {clean_label}")
        
        # Save processing metadata
        await self._save_processing_metadata(email, {
            'mode': 'self',
            'extracted_labels': extracted_labels,
            'processed_at': datetime.now().isoformat()
        })
    
    def _extract_labels_from_aliases(self, email: EmailMessage) -> List[str]:
        """Extract labels from email aliases in the recipient field."""
        labels = []
        separator = self.settings.self_organizer_settings.get("alias_separator", "+")
        user_email_base = self.settings.user_email.split("@")[0] if self.settings.user_email else ""
        
        if not user_email_base:
            logger.warning("User email not configured for self-organizer mode")
            return labels
        
        # Check recipient field for aliases
        recipient = email.recipient if hasattr(email, 'recipient') and email.recipient else ""
        
        if recipient:
            # Extract email from address string (handle "Name <email>" format)
            email_match = re.search(r'<(.+?)>|([^<>\s]+@[^<>\s]+)', recipient)
            if email_match:
                email_addr = email_match.group(1) or email_match.group(2)
                
                # Check if this is an alias of the user's email
                if separator in email_addr and email_addr.endswith(f"@{self.settings.user_email.split('@')[1]}"):
                    local_part = email_addr.split("@")[0]
                    if separator in local_part:
                        # Split on separator and get all parts after the base
                        parts = local_part.split(separator)
                        base_part = parts[0]
                        if base_part == user_email_base and len(parts) > 1:
                            # Add all alias parts as separate labels
                            for alias_part in parts[1:]:
                                if alias_part.strip():
                                    labels.append(alias_part.strip())
        
        return labels
    
    def _clean_label_name(self, label: str) -> str:
        """Clean and format label name for Gmail."""
        if not label:
            return ""
        
        # Remove special characters and normalize
        clean_label = re.sub(r'[^a-zA-Z0-9_-]', '_', label.strip())
        clean_label = clean_label.strip('_-')
        
        # Capitalize first letter
        if clean_label:
            clean_label = clean_label[0].upper() + clean_label[1:]
        
        return clean_label
    
    async def _apply_ai_labels_with_limit(self, email: EmailMessage, classification: Dict[str, Any]):
        """Apply AI classification labels with maximum limit."""
        category = classification['category']
        priority = classification['priority']
        
        # Get existing labels to avoid duplicates
        existing_labels = set(email.labels)
        labels_to_add = []
        
        # Prepare labels according to specification:
        # 1. One from category
        # 2. One from priority  
        # 3. One from work/personal classification
        
        # Category label
        if category not in existing_labels:
            labels_to_add.append(category)
        
        # Priority label
        if priority not in existing_labels and len(labels_to_add) < self.settings.max_labels_per_email:
            labels_to_add.append(priority)
        
        # Work/Personal classification
        work_personal_label = "Work" if category in ["Work", "Meeting", "Urgent"] else "Personal"
        if work_personal_label not in existing_labels and len(labels_to_add) < self.settings.max_labels_per_email:
            labels_to_add.append(work_personal_label)
        
        # Apply labels
        for label in labels_to_add:
            await self.gmail_service.add_label(email.id, label)
            logger.debug(f"Applied AI label: {label}")
        
        # Log if we hit the limit
        if len(labels_to_add) == self.settings.max_labels_per_email:
            logger.debug(f"Reached maximum label limit ({self.settings.max_labels_per_email}) for email")
        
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
    
    async def run_email_cleanup(self, force: bool = False) -> Dict[str, Any]:
        """Run email cleanup based on configured rules."""
        cleanup_settings = self.settings.email_cleanup
        
        if not cleanup_settings.get("enabled", False):
            logger.info("Email cleanup is disabled in configuration")
            return {"status": "disabled", "message": "Email cleanup is not enabled"}
        
        cleanup_rules = cleanup_settings.get("cleanup_rules", [])
        if not cleanup_rules:
            logger.info("No cleanup rules configured")
            return {"status": "no_rules", "message": "No cleanup rules found"}
        
        logger.info("Starting email cleanup process")
        
        cleanup_results = {
            "status": "completed",
            "total_processed": 0,
            "total_deleted": 0,
            "total_archived": 0,
            "rules_processed": [],
            "errors": []
        }
        
        for rule in cleanup_rules:
            try:
                result = await self._process_cleanup_rule(rule, force)
                cleanup_results["rules_processed"].append(result)
                cleanup_results["total_processed"] += result.get("emails_found", 0)
                cleanup_results["total_deleted"] += result.get("deleted", 0)
                cleanup_results["total_archived"] += result.get("archived", 0)
                
            except Exception as e:
                error_msg = f"Error processing rule for label '{rule.get('label', 'unknown')}': {str(e)}"
                logger.error(error_msg)
                cleanup_results["errors"].append(error_msg)
        
        logger.info(f"Cleanup completed: {cleanup_results['total_deleted']} deleted, {cleanup_results['total_archived']} archived")
        return cleanup_results
    
    async def _process_cleanup_rule(self, rule: Dict[str, Any], force: bool = False) -> Dict[str, Any]:
        """Process a single cleanup rule."""
        label = rule.get("label", "")
        days = rule.get("delete_older_than_days", 30)
        action = rule.get("action", "delete")
        
        logger.info(f"Processing cleanup rule: {action} emails in '{label}' older than {days} days")
        
        # Get emails matching the rule
        max_per_rule = self.settings.email_cleanup.get("max_deletions_per_run", 100)
        emails = await self.gmail_service.get_emails_by_label_and_date(label, days, max_per_rule)
        
        result = {
            "label": label,
            "action": action,
            "days": days,
            "emails_found": len(emails),
            "deleted": 0,
            "archived": 0,
            "skipped": 0
        }
        
        if not emails:
            logger.info(f"No emails found for cleanup rule: {label}")
            return result
        
        # Safety checks
        if self.settings.email_cleanup.get("safe_mode", True) and len(emails) > 50:
            logger.warning(f"Safe mode: Found {len(emails)} emails for cleanup, limiting to 50")
            emails = emails[:50]
        
        # Confirmation check
        if not force and self.settings.email_cleanup.get("require_confirmation", True):
            logger.info(f"Would {action} {len(emails)} emails from '{label}' (use force=True to execute)")
            result["skipped"] = len(emails)
            return result
        
        # Execute cleanup
        email_ids = [email.id for email in emails]
        
        if action == "delete":
            deleted_count = await self.gmail_service.delete_emails(email_ids)
            result["deleted"] = deleted_count
            logger.info(f"Deleted {deleted_count} emails from '{label}'")
            
        elif action == "archive":
            archived_count = await self.gmail_service.archive_emails(email_ids)
            result["archived"] = archived_count
            logger.info(f"Archived {archived_count} emails from '{label}'")
        
        return result
    
    async def preview_cleanup(self) -> Dict[str, Any]:
        """Preview what cleanup would do without actually performing it."""
        cleanup_settings = self.settings.email_cleanup
        
        if not cleanup_settings.get("enabled", False):
            return {"status": "disabled", "message": "Email cleanup is not enabled"}
        
        cleanup_rules = cleanup_settings.get("cleanup_rules", [])
        if not cleanup_rules:
            return {"status": "no_rules", "message": "No cleanup rules found"}
        
        preview_results = {
            "status": "preview",
            "total_emails_affected": 0,
            "rules": []
        }
        
        for rule in cleanup_rules:
            label = rule.get("label", "")
            days = rule.get("delete_older_than_days", 30)
            action = rule.get("action", "delete")
            
            # Get count of emails that would be affected
            emails = await self.gmail_service.get_emails_by_label_and_date(label, days, 1000)
            
            rule_preview = {
                "label": label,
                "action": action,
                "days": days,
                "emails_affected": len(emails),
                "oldest_email_date": None,
                "newest_email_date": None
            }
            
            if emails:
                dates = [email.date for email in emails]
                rule_preview["oldest_email_date"] = min(dates).isoformat()
                rule_preview["newest_email_date"] = max(dates).isoformat()
            
            preview_results["rules"].append(rule_preview)
            preview_results["total_emails_affected"] += len(emails)
        
        return preview_results
    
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
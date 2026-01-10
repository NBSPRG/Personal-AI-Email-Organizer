"""
Personal AI Email Organizer Agent
Main entry point for the email automation system.
"""

import asyncio
import logging
from datetime import datetime
from pathlib import Path

from src.gmail_client.gmail_service import GmailService
from src.ai_processor.email_classifier import EmailClassifier
from src.ai_processor.email_summarizer import EmailSummarizer
from src.ai_processor.response_generator import ResponseGenerator
from src.email_organizer.organizer import EmailOrganizer
from config.settings import Settings

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('email_organizer.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


class EmailOrganizerAgent:
    """Main email organizer agent that coordinates all components."""
    
    def __init__(self):
        self.settings = Settings()
        
        # Log the current organizer mode
        logger.info(f"Initializing Email Organizer in '{self.settings.organizer_mode}' mode")
        if self.settings.organizer_mode == "self":
            logger.info(f"Self-organizer configured for user: {self.settings.user_email}")
        
        self.gmail_service = GmailService(self.settings)
        self.classifier = EmailClassifier(self.settings)
        self.summarizer = EmailSummarizer(self.settings)
        self.response_generator = ResponseGenerator(self.settings)
        self.organizer = EmailOrganizer(
            self.gmail_service,
            self.classifier,
            self.summarizer,
            self.response_generator,
            self.settings
        )
    
    async def run_organization_cycle(self):
        """Run a complete email organization cycle."""
        try:
            logger.info("Starting email organization cycle")
            
            # Fetch unread emails
            emails = await self.gmail_service.get_unread_emails()
            logger.info(f"Found {len(emails)} unread emails")
            
            if not emails:
                logger.info("No unread emails to process")
                return
            
            # Process emails
            processed_count = await self.organizer.process_emails(emails)
            logger.info(f"Successfully processed {processed_count} emails")
            
            # Run cleanup if enabled
            if self.settings.email_cleanup.get("enabled", False):
                logger.info("Running email cleanup...")
                cleanup_results = await self.organizer.run_email_cleanup()
                if cleanup_results["total_deleted"] > 0 or cleanup_results["total_archived"] > 0:
                    logger.info(f"Cleanup completed: {cleanup_results['total_deleted']} deleted, {cleanup_results['total_archived']} archived")
            
        except Exception as e:
            logger.error(f"Error in organization cycle: {str(e)}")
            raise
    
    async def run_cleanup_only(self, preview: bool = False, force: bool = False):
        """Run only email cleanup without processing new emails."""
        try:
            if preview:
                logger.info("Previewing email cleanup...")
                results = await self.organizer.preview_cleanup()
                print("\n📋 Cleanup Preview:")
                print("=" * 50)
                
                if results["status"] == "disabled":
                    print("❌ Email cleanup is disabled")
                    return
                
                if results["status"] == "no_rules":
                    print("❌ No cleanup rules configured")
                    return
                
                print(f"Total emails that would be affected: {results['total_emails_affected']}")
                print("\nRules breakdown:")
                
                for rule in results["rules"]:
                    print(f"  📁 {rule['label']}: {rule['action']} {rule['emails_affected']} emails older than {rule['days']} days")
                    if rule["oldest_email_date"]:
                        print(f"     Oldest: {rule['oldest_email_date'][:10]}, Newest: {rule['newest_email_date'][:10]}")
                
                if results['total_emails_affected'] > 0:
                    print(f"\n🔧 To execute: python main.py --cleanup --force")
                
            else:
                logger.info("Running email cleanup...")
                results = await self.organizer.run_email_cleanup(force=force)
                
                if results["status"] == "disabled":
                    logger.info("Email cleanup is disabled")
                elif results["status"] == "no_rules":
                    logger.info("No cleanup rules configured")
                else:
                    logger.info(f"Cleanup completed: {results['total_deleted']} deleted, {results['total_archived']} archived")
                    
                    if results["errors"]:
                        logger.warning(f"Encountered {len(results['errors'])} errors during cleanup")
                        for error in results["errors"]:
                            logger.error(error)
            
        except Exception as e:
            logger.error(f"Error during cleanup: {str(e)}")
            raise
    
    async def run_continuous(self):
        """Run the agent continuously with periodic checks."""
        logger.info("Starting continuous email organization")
        
        while True:
            try:
                await self.run_organization_cycle()
                
                # Wait for next cycle
                wait_minutes = self.settings.check_interval_minutes
                logger.info(f"Waiting {wait_minutes} minutes until next check")
                await asyncio.sleep(wait_minutes * 60)
                
            except KeyboardInterrupt:
                logger.info("Received interrupt, stopping agent")
                break
            except Exception as e:
                logger.error(f"Unexpected error: {str(e)}")
                # Wait a bit before retrying
                await asyncio.sleep(300)  # 5 minutes


async def main():
    """Main function."""
    import sys
    
    agent = EmailOrganizerAgent()
    
    # Parse command line arguments
    args = sys.argv[1:]
    
    if "--cleanup" in args:
        # Run cleanup mode
        preview = "--preview" in args
        force = "--force" in args
        
        if not preview and not force and agent.settings.email_cleanup.get("require_confirmation", True):
            print("🔍 Running cleanup preview (add --force to execute):")
            await agent.run_cleanup_only(preview=True)
        else:
            await agent.run_cleanup_only(preview=preview, force=force)
            
    elif "--preview-cleanup" in args:
        # Preview cleanup only
        await agent.run_cleanup_only(preview=True)
        
    elif "--once" in args:
        # Single organization run
        await agent.run_organization_cycle()
        
    else:
        # Continuous mode
        await agent.run_continuous()


if __name__ == "__main__":
    asyncio.run(main())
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
        self.gmail_service = GmailService(self.settings)
        self.classifier = EmailClassifier(self.settings)
        self.summarizer = EmailSummarizer(self.settings)
        self.response_generator = ResponseGenerator(self.settings)
        self.organizer = EmailOrganizer(
            self.gmail_service,
            self.classifier,
            self.summarizer,
            self.response_generator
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
            
        except Exception as e:
            logger.error(f"Error in organization cycle: {str(e)}")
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
    agent = EmailOrganizerAgent()
    
    # Check if we should run once or continuously
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "--once":
        await agent.run_organization_cycle()
    else:
        await agent.run_continuous()


if __name__ == "__main__":
    asyncio.run(main())
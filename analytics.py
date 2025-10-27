"""
Email Analytics Dashboard
Analyzes processed email data and generates insights
"""

import json
import os
from pathlib import Path
from datetime import datetime, timedelta
from collections import Counter, defaultdict
from typing import Dict, List, Any
import statistics


class EmailAnalytics:
    """Analyze processed email metadata and generate insights."""
    
    def __init__(self, data_dir: str = "data/processed"):
        self.data_dir = Path(data_dir)
        self.emails_data = []
        self._load_data()
    
    def _load_data(self):
        """Load all processed email metadata."""
        if not self.data_dir.exists():
            print(f"⚠️  No data directory found at {self.data_dir}")
            return
        
        for file in self.data_dir.glob("*_metadata.json"):
            try:
                with open(file, 'r') as f:
                    data = json.load(f)
                    self.emails_data.append(data)
            except Exception as e:
                print(f"Error loading {file}: {e}")
        
        print(f"✅ Loaded {len(self.emails_data)} processed emails")
    
    def get_category_distribution(self) -> Dict[str, int]:
        """Get distribution of email categories."""
        categories = [
            email['classification']['category'] 
            for email in self.emails_data 
            if email.get('classification')
        ]
        return dict(Counter(categories))
    
    def get_priority_distribution(self) -> Dict[str, int]:
        """Get distribution of email priorities."""
        priorities = [
            email['classification']['priority'] 
            for email in self.emails_data 
            if email.get('classification')
        ]
        return dict(Counter(priorities))
    
    def get_hourly_distribution(self) -> Dict[int, int]:
        """Get distribution of emails by hour of day."""
        hours = defaultdict(int)
        for email in self.emails_data:
            try:
                processed_time = datetime.fromisoformat(email['processed_at'])
                hours[processed_time.hour] += 1
            except:
                continue
        return dict(sorted(hours.items()))
    
    def get_confidence_stats(self) -> Dict[str, float]:
        """Get statistics on classification confidence."""
        confidences = [
            email['classification'].get('confidence', 0) 
            for email in self.emails_data 
            if email.get('classification')
        ]
        
        if not confidences:
            return {}
        
        return {
            'mean': statistics.mean(confidences),
            'median': statistics.median(confidences),
            'min': min(confidences),
            'max': max(confidences),
            'low_confidence_count': sum(1 for c in confidences if c < 0.7)
        }
    
    def get_meeting_stats(self) -> Dict[str, Any]:
        """Get statistics on meeting emails."""
        meetings = [
            email for email in self.emails_data 
            if email.get('meeting_info', {}).get('is_meeting', False)
        ]
        
        return {
            'total_meetings': len(meetings),
            'percentage': (len(meetings) / len(self.emails_data) * 100) if self.emails_data else 0
        }
    
    def get_response_stats(self) -> Dict[str, Any]:
        """Get statistics on generated responses."""
        responses = [
            email for email in self.emails_data 
            if email.get('response', {}).get('generate_response', False)
        ]
        
        response_types = Counter([
            email['response'].get('response_type', 'UNKNOWN')
            for email in responses
        ])
        
        return {
            'total_responses': len(responses),
            'percentage': (len(responses) / len(self.emails_data) * 100) if self.emails_data else 0,
            'by_type': dict(response_types)
        }
    
    def get_summary_stats(self) -> Dict[str, Any]:
        """Get statistics on email summaries."""
        summaries = [
            email for email in self.emails_data 
            if email.get('summary')
        ]
        
        return {
            'total_summarized': len(summaries),
            'percentage': (len(summaries) / len(self.emails_data) * 100) if self.emails_data else 0
        }
    
    def get_top_senders(self, limit: int = 10) -> List[tuple]:
        """Get top email senders (requires sender info in metadata)."""
        # Note: This would need sender info to be saved in metadata
        return []
    
    def print_dashboard(self):
        """Print a comprehensive analytics dashboard."""
        print("\n" + "="*60)
        print("📊 EMAIL ANALYTICS DASHBOARD")
        print("="*60)
        
        print(f"\n📧 TOTAL EMAILS PROCESSED: {len(self.emails_data)}")
        
        # Category Distribution
        print("\n📁 CATEGORY DISTRIBUTION:")
        categories = self.get_category_distribution()
        for category, count in sorted(categories.items(), key=lambda x: x[1], reverse=True):
            percentage = (count / len(self.emails_data) * 100) if self.emails_data else 0
            bar = "█" * int(percentage / 2)
            print(f"  {category:15} {count:3} ({percentage:5.1f}%) {bar}")
        
        # Priority Distribution
        print("\n⚡ PRIORITY DISTRIBUTION:")
        priorities = self.get_priority_distribution()
        priority_order = ['Critical', 'High', 'Medium', 'Low']
        for priority in priority_order:
            count = priorities.get(priority, 0)
            percentage = (count / len(self.emails_data) * 100) if self.emails_data else 0
            bar = "█" * int(percentage / 2)
            print(f"  {priority:15} {count:3} ({percentage:5.1f}%) {bar}")
        
        # Confidence Stats
        print("\n🎯 CLASSIFICATION CONFIDENCE:")
        conf_stats = self.get_confidence_stats()
        if conf_stats:
            print(f"  Mean:       {conf_stats['mean']:.2f}")
            print(f"  Median:     {conf_stats['median']:.2f}")
            print(f"  Range:      {conf_stats['min']:.2f} - {conf_stats['max']:.2f}")
            print(f"  Low Conf:   {conf_stats['low_confidence_count']} emails (<0.7)")
        
        # Meeting Stats
        print("\n📅 MEETING EMAILS:")
        meeting_stats = self.get_meeting_stats()
        print(f"  Total:      {meeting_stats['total_meetings']}")
        print(f"  Percentage: {meeting_stats['percentage']:.1f}%")
        
        # Response Stats
        print("\n💬 AUTO-RESPONSES GENERATED:")
        response_stats = self.get_response_stats()
        print(f"  Total:      {response_stats['total_responses']}")
        print(f"  Percentage: {response_stats['percentage']:.1f}%")
        if response_stats['by_type']:
            print("  By Type:")
            for resp_type, count in response_stats['by_type'].items():
                print(f"    {resp_type}: {count}")
        
        # Summary Stats
        print("\n📝 EMAIL SUMMARIES:")
        summary_stats = self.get_summary_stats()
        print(f"  Total:      {summary_stats['total_summarized']}")
        print(f"  Percentage: {summary_stats['percentage']:.1f}%")
        
        # Hourly Distribution
        print("\n🕐 EMAILS BY HOUR OF DAY:")
        hourly = self.get_hourly_distribution()
        if hourly:
            max_count = max(hourly.values())
            for hour, count in hourly.items():
                bar = "█" * int((count / max_count) * 30)
                print(f"  {hour:02d}:00  {count:3} {bar}")
        
        print("\n" + "="*60)
    
    def export_to_json(self, output_file: str = "email_analytics.json"):
        """Export analytics to JSON file."""
        analytics = {
            'generated_at': datetime.now().isoformat(),
            'total_emails': len(self.emails_data),
            'category_distribution': self.get_category_distribution(),
            'priority_distribution': self.get_priority_distribution(),
            'confidence_stats': self.get_confidence_stats(),
            'meeting_stats': self.get_meeting_stats(),
            'response_stats': self.get_response_stats(),
            'summary_stats': self.get_summary_stats(),
            'hourly_distribution': self.get_hourly_distribution()
        }
        
        with open(output_file, 'w') as f:
            json.dump(analytics, f, indent=2)
        
        print(f"✅ Analytics exported to {output_file}")


def main():
    """Run analytics dashboard."""
    analytics = EmailAnalytics()
    
    if not analytics.emails_data:
        print("\n⚠️  No processed emails found!")
        print("Run the email organizer first: python3 main.py --once")
        return
    
    # Print dashboard
    analytics.print_dashboard()
    
    # Export to JSON
    analytics.export_to_json()


if __name__ == "__main__":
    main()


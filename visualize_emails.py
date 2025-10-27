"""
Email Visualization Dashboard
Creates interactive plots and charts from processed email data
"""

import json
import os
from pathlib import Path
from datetime import datetime
from collections import Counter, defaultdict
from typing import Dict, List, Any

import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots


class EmailVisualizer:
    """Create visualizations from processed email data."""
    
    def __init__(self, data_dir: str = "data/processed"):
        self.data_dir = Path(data_dir)
        self.emails_data = []
        self.df = None
        self._load_data()
        self._prepare_dataframe()
        
        # Set style
        sns.set_style("whitegrid")
        plt.rcParams['figure.figsize'] = (12, 6)
    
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
    
    def _prepare_dataframe(self):
        """Convert email data to pandas DataFrame for easier analysis."""
        if not self.emails_data:
            return
        
        records = []
        for email in self.emails_data:
            record = {
                'processed_at': email.get('processed_at'),
                'category': email.get('classification', {}).get('category', 'Unknown'),
                'priority': email.get('classification', {}).get('priority', 'Unknown'),
                'confidence': email.get('classification', {}).get('confidence', 0),
                'is_meeting': email.get('meeting_info', {}).get('is_meeting', False),
                'has_summary': email.get('summary') is not None,
                'has_response': email.get('response', {}).get('generate_response', False),
                'response_type': email.get('response', {}).get('response_type', 'None'),
                'sentiment': email.get('summary', {}).get('sentiment', 'neutral') if email.get('summary') else 'neutral'
            }
            records.append(record)
        
        self.df = pd.DataFrame(records)
        self.df['processed_at'] = pd.to_datetime(self.df['processed_at'])
        self.df['hour'] = self.df['processed_at'].dt.hour
        self.df['day_of_week'] = self.df['processed_at'].dt.day_name()
        self.df['date'] = self.df['processed_at'].dt.date
    
    def plot_category_distribution(self, save_path: str = "plots/category_distribution.png"):
        """Plot email category distribution."""
        os.makedirs("plots", exist_ok=True)
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
        
        # Bar chart
        category_counts = self.df['category'].value_counts()
        colors = sns.color_palette("husl", len(category_counts))
        category_counts.plot(kind='bar', ax=ax1, color=colors)
        ax1.set_title('Email Categories Distribution', fontsize=14, fontweight='bold')
        ax1.set_xlabel('Category', fontsize=12)
        ax1.set_ylabel('Count', fontsize=12)
        ax1.tick_params(axis='x', rotation=45)
        
        # Pie chart
        ax2.pie(category_counts.values, labels=category_counts.index, autopct='%1.1f%%',
                colors=colors, startangle=90)
        ax2.set_title('Email Categories Percentage', fontsize=14, fontweight='bold')
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"✅ Saved: {save_path}")
        plt.close()
    
    def plot_priority_distribution(self, save_path: str = "plots/priority_distribution.png"):
        """Plot email priority distribution."""
        os.makedirs("plots", exist_ok=True)
        
        priority_order = ['Critical', 'High', 'Medium', 'Low']
        priority_counts = self.df['priority'].value_counts().reindex(priority_order, fill_value=0)
        
        colors = ['#d32f2f', '#f57c00', '#fbc02d', '#388e3c']
        
        plt.figure(figsize=(10, 6))
        bars = plt.bar(priority_counts.index, priority_counts.values, color=colors, edgecolor='black')
        
        # Add value labels on bars
        for bar in bars:
            height = bar.get_height()
            plt.text(bar.get_x() + bar.get_width()/2., height,
                    f'{int(height)}',
                    ha='center', va='bottom', fontsize=12, fontweight='bold')
        
        plt.title('Email Priority Distribution', fontsize=16, fontweight='bold')
        plt.xlabel('Priority Level', fontsize=12)
        plt.ylabel('Number of Emails', fontsize=12)
        plt.grid(axis='y', alpha=0.3)
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"✅ Saved: {save_path}")
        plt.close()
    
    def plot_hourly_heatmap(self, save_path: str = "plots/hourly_heatmap.png"):
        """Plot heatmap of emails by day and hour."""
        os.makedirs("plots", exist_ok=True)
        
        # Create pivot table
        pivot = self.df.pivot_table(
            values='category', 
            index='day_of_week', 
            columns='hour', 
            aggfunc='count', 
            fill_value=0
        )
        
        # Reorder days
        day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        pivot = pivot.reindex([day for day in day_order if day in pivot.index])
        
        plt.figure(figsize=(16, 6))
        sns.heatmap(pivot, annot=True, fmt='g', cmap='YlOrRd', cbar_kws={'label': 'Email Count'})
        plt.title('Email Activity Heatmap (Day vs Hour)', fontsize=16, fontweight='bold')
        plt.xlabel('Hour of Day', fontsize=12)
        plt.ylabel('Day of Week', fontsize=12)
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"✅ Saved: {save_path}")
        plt.close()
    
    def plot_confidence_distribution(self, save_path: str = "plots/confidence_distribution.png"):
        """Plot classification confidence distribution."""
        os.makedirs("plots", exist_ok=True)
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
        
        # Histogram
        ax1.hist(self.df['confidence'], bins=20, color='skyblue', edgecolor='black', alpha=0.7)
        ax1.axvline(self.df['confidence'].mean(), color='red', linestyle='--', 
                   label=f'Mean: {self.df["confidence"].mean():.2f}')
        ax1.axvline(0.7, color='orange', linestyle='--', label='Threshold: 0.7')
        ax1.set_title('Classification Confidence Distribution', fontsize=14, fontweight='bold')
        ax1.set_xlabel('Confidence Score', fontsize=12)
        ax1.set_ylabel('Frequency', fontsize=12)
        ax1.legend()
        ax1.grid(alpha=0.3)
        
        # Box plot by category
        self.df.boxplot(column='confidence', by='category', ax=ax2)
        ax2.set_title('Confidence by Category', fontsize=14, fontweight='bold')
        ax2.set_xlabel('Category', fontsize=12)
        ax2.set_ylabel('Confidence Score', fontsize=12)
        plt.suptitle('')  # Remove default title
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"✅ Saved: {save_path}")
        plt.close()
    
    def plot_timeline(self, save_path: str = "plots/email_timeline.png"):
        """Plot email volume over time."""
        os.makedirs("plots", exist_ok=True)
        
        daily_counts = self.df.groupby('date').size()
        
        plt.figure(figsize=(14, 6))
        plt.plot(daily_counts.index, daily_counts.values, marker='o', linewidth=2, markersize=8)
        plt.fill_between(daily_counts.index, daily_counts.values, alpha=0.3)
        
        plt.title('Email Volume Over Time', fontsize=16, fontweight='bold')
        plt.xlabel('Date', fontsize=12)
        plt.ylabel('Number of Emails', fontsize=12)
        plt.grid(alpha=0.3)
        plt.xticks(rotation=45)
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"✅ Saved: {save_path}")
        plt.close()
    
    def plot_category_priority_matrix(self, save_path: str = "plots/category_priority_matrix.png"):
        """Plot matrix of categories vs priorities."""
        os.makedirs("plots", exist_ok=True)
        
        # Create pivot table
        pivot = pd.crosstab(self.df['category'], self.df['priority'])
        priority_order = ['Critical', 'High', 'Medium', 'Low']
        pivot = pivot.reindex(columns=[p for p in priority_order if p in pivot.columns], fill_value=0)
        
        plt.figure(figsize=(12, 8))
        sns.heatmap(pivot, annot=True, fmt='g', cmap='Blues', cbar_kws={'label': 'Count'})
        plt.title('Email Category vs Priority Matrix', fontsize=16, fontweight='bold')
        plt.xlabel('Priority', fontsize=12)
        plt.ylabel('Category', fontsize=12)
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"✅ Saved: {save_path}")
        plt.close()
    
    def create_interactive_dashboard(self, save_path: str = "plots/interactive_dashboard.html"):
        """Create interactive Plotly dashboard."""
        os.makedirs("plots", exist_ok=True)
        
        # Create subplots
        fig = make_subplots(
            rows=3, cols=2,
            subplot_titles=('Category Distribution', 'Priority Distribution',
                          'Hourly Activity', 'Confidence by Category',
                          'Draft Responses', 'Drafts by Category'),
            specs=[[{'type': 'bar'}, {'type': 'bar'}],
                   [{'type': 'scatter'}, {'type': 'box'}],
                   [{'type': 'pie'}, {'type': 'bar'}]]
        )
        
        # 1. Category distribution
        category_counts = self.df['category'].value_counts()
        fig.add_trace(
            go.Bar(x=category_counts.index, y=category_counts.values, 
                   name='Categories', marker_color='lightblue'),
            row=1, col=1
        )
        
        # 2. Priority distribution
        priority_order = ['Critical', 'High', 'Medium', 'Low']
        priority_counts = self.df['priority'].value_counts().reindex(priority_order, fill_value=0)
        colors_map = {'Critical': '#d32f2f', 'High': '#f57c00', 'Medium': '#fbc02d', 'Low': '#388e3c'}
        fig.add_trace(
            go.Bar(x=priority_counts.index, y=priority_counts.values,
                   name='Priorities', 
                   marker_color=[colors_map.get(p, 'gray') for p in priority_counts.index]),
            row=1, col=2
        )
        
        # 3. Hourly activity
        hourly_counts = self.df['hour'].value_counts().sort_index()
        fig.add_trace(
            go.Scatter(x=hourly_counts.index, y=hourly_counts.values,
                      mode='lines+markers', name='Hourly Activity',
                      line=dict(color='green', width=3)),
            row=2, col=1
        )
        
        # 4. Confidence by category
        for category in self.df['category'].unique():
            category_data = self.df[self.df['category'] == category]['confidence']
            fig.add_trace(
                go.Box(y=category_data, name=category),
                row=2, col=2
            )

        # 5. Draft responses pie chart
        draft_counts = self.df['has_response'].value_counts()
        fig.add_trace(
            go.Pie(labels=['Draft Generated', 'No Draft'],
                   values=draft_counts.values,
                   marker=dict(colors=['#4CAF50', '#9E9E9E'])),
            row=3, col=1
        )

        # 6. Drafts by category
        draft_by_category = self.df[self.df['has_response'] == True].groupby('category').size().sort_values(ascending=False)
        if len(draft_by_category) > 0:
            fig.add_trace(
                go.Bar(x=draft_by_category.values, y=draft_by_category.index,
                       orientation='h', marker_color='#4CAF50', name='Drafts'),
                row=3, col=2
            )

        # Update layout
        fig.update_layout(
            title_text="📊 Email Analytics Interactive Dashboard",
            title_font_size=20,
            showlegend=False,
            height=1200
        )
        
        fig.write_html(save_path)
        print(f"✅ Saved interactive dashboard: {save_path}")
        print(f"   Open in browser: file://{os.path.abspath(save_path)}")
    
    def plot_draft_responses(self, save_path: str = "plots/draft_responses.png"):
        """Plot emails with drafted responses."""
        os.makedirs("plots", exist_ok=True)

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))

        # Count of drafted vs not drafted
        draft_counts = self.df['has_response'].value_counts()

        # Map True/False to labels
        labels_map = {True: 'Draft Generated', False: 'No Draft'}
        labels = [labels_map.get(idx, str(idx)) for idx in draft_counts.index]
        colors = ['#4CAF50' if idx else '#9E9E9E' for idx in draft_counts.index]

        ax1.pie(draft_counts.values, labels=labels, autopct='%1.1f%%',
                colors=colors, startangle=90, textprops={'fontsize': 12, 'fontweight': 'bold'})
        ax1.set_title('Emails with Auto-Generated Drafts', fontsize=14, fontweight='bold')

        # Drafts by category
        draft_by_category = self.df[self.df['has_response'] == True].groupby('category').size().sort_values(ascending=False)

        if len(draft_by_category) > 0:
            ax2.barh(draft_by_category.index, draft_by_category.values, color='#4CAF50', edgecolor='black')
            ax2.set_title('Draft Responses by Category', fontsize=14, fontweight='bold')
            ax2.set_xlabel('Number of Drafts Generated', fontsize=12)
            ax2.set_ylabel('Category', fontsize=12)
            ax2.grid(axis='x', alpha=0.3)

            # Add value labels
            for i, v in enumerate(draft_by_category.values):
                ax2.text(v + 0.1, i, str(v), va='center', fontweight='bold')
        else:
            ax2.text(0.5, 0.5, 'No drafts generated yet',
                    ha='center', va='center', fontsize=14, transform=ax2.transAxes)
            ax2.set_title('Draft Responses by Category', fontsize=14, fontweight='bold')

        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"✅ Saved: {save_path}")
        plt.close()

    def generate_all_plots(self):
        """Generate all visualization plots."""
        if self.df is None or len(self.df) == 0:
            print("⚠️  No data to visualize!")
            return

        print("\n📊 Generating visualizations...")
        print("="*60)

        self.plot_category_distribution()
        self.plot_priority_distribution()
        self.plot_hourly_heatmap()
        self.plot_confidence_distribution()
        self.plot_timeline()
        self.plot_category_priority_matrix()
        self.plot_draft_responses()
        self.create_interactive_dashboard()

        print("="*60)
        print("✅ All visualizations generated!")
        print(f"📁 Check the 'plots/' directory")
        print(f"🌐 Open interactive dashboard: plots/interactive_dashboard.html")


def main():
    """Run visualization dashboard."""
    visualizer = EmailVisualizer()
    
    if not visualizer.emails_data:
        print("\n⚠️  No processed emails found!")
        print("Run the email organizer first: python3 main.py --once")
        return
    
    visualizer.generate_all_plots()


if __name__ == "__main__":
    main()


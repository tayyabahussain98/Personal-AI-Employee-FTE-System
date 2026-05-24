#!/usr/bin/env python3
"""
LinkedIn Watcher

Auto-posts business updates on LinkedIn using browser automation.
Part of Silver Tier skills for AI Employee.

Usage:
    python linkedin_watcher.py ./AI_Employee_Vault
    python linkedin_watcher.py --config config.json
"""

import os
import sys
import time
import json
import random
from pathlib import Path
from datetime import datetime, timedelta
from typing import List, Dict, Optional

# LinkedIn API import
try:
    from linkedin_api import LinkedInAPI
    LINKEDIN_API_AVAILABLE = True
except ImportError:
    LINKEDIN_API_AVAILABLE = False
    print("Warning: LinkedIn API module not found")

# Import base watcher from project watchers folder
# Calculate paths correctly
script_dir = Path(__file__).parent  # .qwen/skills/linkedin-watcher/scripts/
project_root = script_dir.parent.parent.parent.parent  # Go up 4 levels to project root
watchers_dir = project_root / 'watchers'

# Add to Python path
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(watchers_dir))

try:
    from base_watcher import BaseWatcher
except ImportError as e:
    print(f"Error: Could not import base_watcher.")
    print(f"Script directory: {script_dir}")
    print(f"Project root: {project_root}")
    print(f"Watchers directory: {watchers_dir}")
    print(f"Watchers directory exists: {watchers_dir.exists()}")
    if watchers_dir.exists():
        print(f"Files in watchers: {list(watchers_dir.iterdir())}")
    print(f"Import error: {e}")
    sys.exit(1)


class LinkedInWatcher(BaseWatcher):
    """
    LinkedIn Watcher - Auto-posts business updates on LinkedIn.
    """
    
    LINKEDIN_URL = 'https://www.linkedin.com/feed/'
    LINKEDIN_LOGIN = 'https://www.linkedin.com/login'
    
    # Business post templates
    POST_TEMPLATES = [
        "🚀 Excited to share our latest innovation in AI automation! Our AI Employee works 24/7 to manage your business tasks. #AI #Automation #Business",
        "💡 Business Tip: Automate repetitive tasks to focus on strategic growth. Our AI Employee handles emails, invoices, and customer queries automatically. #Productivity #BusinessTips",
        "📈 Client Success: See how our AI Employee helped businesses reduce operational costs by 85% while improving response times. #ClientSuccess #AI",
        "🎯 Monday Motivation: 'The future belongs to those who automate.' Start your week with efficient AI-powered workflows! #MondayMotivation #Automation",
        "🔥 New Feature Alert: Our AI Employee now supports multi-language communication and advanced payment processing! #Innovation #AI",
        "📊 Industry Insight: 90% of businesses plan to adopt AI automation by 2027. Is your business ready? #BusinessTrends #AI",
        "✨ Transform your workflow with intelligent automation. Our AI Employee handles routine tasks while you focus on growth. #WorkflowAutomation #Business",
        "🎉 Celebrating another successful week! Our AI Employee processed thousands of tasks for businesses worldwide. #Success #AI"
    ]
    
    DEFAULT_HASHTAGS = ['#AI', '#Automation', '#Business', '#Productivity', '#Innovation']
    
    def __init__(self, vault_path: str, session_path: str = None,
                 check_interval: int = 3600, post_schedule: str = "09:00",
                 keywords: List[str] = None, config: Dict = None):
        """
        Initialize LinkedIn Watcher.
        
        Args:
            vault_path: Path to Obsidian vault
            session_path: Path to store browser session (default: ~/.linkedin_session)
            check_interval: Seconds between checks (default: 3600)
            post_schedule: Daily post time in HH:MM format (default: 09:00)
            keywords: Keywords for post generation
            config: Additional configuration
        """
        super().__init__(vault_path, check_interval)
        
        self.session_path = Path(session_path) if session_path else Path.home() / '.linkedin_session'
        self.post_schedule = post_schedule
        self.keywords = keywords or ['linkedin', 'post', 'business', 'announce']
        self.config = config or {}
        
        # Ensure session path exists
        self.session_path.mkdir(parents=True, exist_ok=True)
        
        # Track posted content
        self.last_post_date: Optional[datetime] = None
        self.posts_today: int = 0
        
        # Create templates folder
        self.templates_path = Path(__file__).parent / 'templates'
        self.templates_path.mkdir(parents=True, exist_ok=True)
        
        # Initialize LinkedIn API
        self.linkedin_api = None
        if LINKEDIN_API_AVAILABLE:
            try:
                self.linkedin_api = LinkedInAPI()
                self.logger.info('LinkedIn API initialized')
            except Exception as e:
                self.logger.warning(f'Failed to initialize LinkedIn API: {e}')
        
    def should_post_now(self) -> bool:
        """Check if it's time to post based on schedule."""
        now = datetime.now()
        
        # Parse scheduled time
        try:
            hour, minute = map(int, self.post_schedule.split(':'))
            scheduled_time = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
            
            # If scheduled time has passed today and we haven't posted yet
            if now >= scheduled_time:
                if self.last_post_date is None or self.last_post_date.date() < now.date():
                    return True
        except ValueError:
            self.logger.error(f'Invalid post_schedule format: {self.post_schedule}')
        
        return False
    
    def generate_post_content(self) -> str:
        """Generate business post content from templates."""
        # Select random template
        template = random.choice(self.POST_TEMPLATES)
        
        # Add current date reference
        today = datetime.now().strftime('%B %d, %Y')
        
        # Combine with hashtags
        hashtags = ' '.join(self.DEFAULT_HASHTAGS)
        
        return f"{template}\n\n📅 {today}\n\n{hashtags}"
    
    def check_for_updates(self) -> List[Dict]:
        """
        Check for post requests in Inbox and scheduled posts.
        
        Returns:
            List of post dictionaries
        """
        posts = []
        now = datetime.now()
        
        # Check for manual post requests in Inbox
        for file_path in self.inbox.glob('*.txt'):
            if 'linkedin' in file_path.name.lower() or 'post' in file_path.name.lower():
                content = file_path.read_text().strip()
                if content:
                    posts.append({
                        'type': 'manual',
                        'content': content,
                        'source_file': file_path,
                        'timestamp': now.isoformat()
                    })
        
        # Check for scheduled post
        if self.should_post_now() and self.posts_today == 0:
            generated_content = self.generate_post_content()
            posts.append({
                'type': 'scheduled',
                'content': generated_content,
                'timestamp': now.isoformat()
            })
        
        # Check Needs_Action for pending LinkedIn posts
        for file_path in self.needs_action.glob('LINKEDIN_*.md'):
            content = file_path.read_text()
            if 'status: pending' in content:
                # Extract content from markdown
                posts.append({
                    'type': 'pending',
                    'source_file': file_path,
                    'content': self._extract_linkedin_content(content),
                    'timestamp': now.isoformat()
                })
        
        if posts:
            self.logger.info(f'Found {len(posts)} post(s) to process')
        
        return posts
    
    def _extract_linkedin_content(self, markdown_content: str) -> str:
        """Extract LinkedIn post content from markdown file."""
        # Simple extraction - look for content between ## markers
        lines = markdown_content.split('\n')
        content_lines = []
        in_content = False
        
        for line in lines:
            if line.startswith('**Content:**'):
                in_content = True
                continue
            elif line.startswith('---') and in_content:
                break
            elif in_content:
                content_lines.append(line)
        
        return '\n'.join(content_lines).strip() if content_lines else "No content found"
    
    def create_action_file(self, post: Dict) -> Path:
        """
        Create action file for LinkedIn post (for approval if required).
        If approval not required, post immediately.
        
        Args:
            post: Post dictionary
            
        Returns:
            Path to created action file
        """
        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            
            # If approval not required, post immediately
            if not self.config.get('require_approval', True):
                self.logger.info('Auto-posting enabled, posting to LinkedIn...')
                
                # Add delay between posts to avoid rate limiting
                post_delay = self.config.get('post_delay', 10)
                if self.posts_today > 0:
                    self.logger.info(f'Waiting {post_delay} seconds between posts...')
                    time.sleep(post_delay)
                
                success = self.post_to_linkedin(post.get('content', ''))
                
                if success:
                    self.logger.info('Successfully posted to LinkedIn!')
                    self.posts_today += 1
                    self.last_post_date = datetime.now()
                    
                    # Create completion record in Done folder
                    content = self.generate_frontmatter(
                        item_type='linkedin_post',
                        post_type=post.get('type', 'unknown'),
                        scheduled=datetime.now().isoformat(),
                        status='posted',
                        posted_at=datetime.now().isoformat(),
                        post_id=f'"{timestamp}"'
                    )
                    
                    content += f'''## LinkedIn Post - POSTED

**Type:** {post.get('type', 'manual')}  
**Posted:** {datetime.now().isoformat()}

---

### Content

{post.get('content', 'No content')}

---
*Posted automatically by LinkedIn Watcher*
'''
                    
                    filename = f'LINKEDIN_POST_{timestamp}.md'
                    filepath = self.done / filename
                    filepath.write_text(content)
                    
                    # Clean up source file if exists
                    if 'source_file' in post and post['source_file'].exists():
                        post['source_file'].unlink()
                    
                    return filepath
                else:
                    self.logger.error('Failed to post to LinkedIn, creating action file instead')
            
            # Create content for approval
            content = self.generate_frontmatter(
                item_type='linkedin_post',
                post_type=post.get('type', 'unknown'),
                scheduled=datetime.now().isoformat(),
                status='pending' if self.config.get('require_approval', True) else 'ready',
                post_id=f'"{timestamp}"'
            )
            
            content += f'''## LinkedIn Post Request

**Type:** {post.get('type', 'manual')}  
**Scheduled:** {post.get('timestamp', datetime.now().isoformat())}

---

### Content

{post.get('content', 'No content')}

---

### Actions

- [ ] Review content
- [ ] Approve for posting (move to Approved/)
- [ ] Reject (move to Rejected/)

---
*Created by LinkedIn Watcher*
'''
            
            # Create file
            filename = f'LINKEDIN_POST_{timestamp}.md'
            filepath = self.needs_action / filename
            filepath.write_text(content)
            
            return filepath
            
        except Exception as e:
            self.logger.error(f'Error creating action file: {e}')
            raise
    
    def post_to_linkedin(self, content: str) -> bool:
        """
        Post content to LinkedIn using API with retry logic.
        
        Args:
            content: Post content
            
        Returns:
            True if successful
        """
        if not self.linkedin_api:
            self.logger.error('LinkedIn API not available')
            return False
        
        try:
            self.logger.info('Posting to LinkedIn via API...')
            
            # Get retry settings from config
            max_retries = self.config.get('max_retries', 3)
            retry_delay = self.config.get('retry_delay', 5)
            
            success = self.linkedin_api.create_post(
                content, 
                max_retries=max_retries,
                retry_delay=retry_delay
            )
            
            if success:
                self.logger.info('Successfully posted to LinkedIn!')
                return True
            else:
                self.logger.error('Failed to post to LinkedIn')
                return False
                
        except Exception as e:
            self.logger.error(f'Error posting to LinkedIn: {e}')
            return False
    
    def run(self):
        """Main run loop."""
        if not LINKEDIN_API_AVAILABLE:
            self.logger.error('LinkedIn API not available')
            return
        
        if not self.linkedin_api:
            self.logger.error('LinkedIn API not initialized. Check credentials.')
            return
        
        self.logger.info(f'Starting LinkedIn Watcher')
        self.logger.info(f'Post schedule: {self.post_schedule}')
        self.logger.info(f'Check interval: {self.check_interval}s')
        self.logger.info(f'Auto-posting: {not self.config.get("require_approval", True)}')
        
        super().run()


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description='LinkedIn Watcher for AI Employee')
    parser.add_argument('vault_path', nargs='?', help='Path to Obsidian vault')
    parser.add_argument('--config', help='Path to config.json')
    parser.add_argument('--interval', type=int, default=3600, help='Check interval in seconds')
    parser.add_argument('--schedule', default='09:00', help='Post schedule (HH:MM)')
    
    args = parser.parse_args()
    
    # Load config - try default location first
    config = {}
    config_path = args.config or str(Path(__file__).parent / 'config.json')
    if Path(config_path).exists():
        with open(config_path) as f:
            config = json.load(f)
        print(f'Loaded config from: {config_path}')
    
    vault_path = args.vault_path or config.get('vault_path')
    if not vault_path:
        print('Usage: python linkedin_watcher.py <vault_path> [--config config.json]')
        sys.exit(1)
    
    # Create watcher
    watcher = LinkedInWatcher(
        vault_path=vault_path,
        session_path=config.get('session_path'),
        check_interval=config.get('check_interval', args.interval),
        post_schedule=config.get('post_schedule', args.schedule),
        config=config
    )
    
    # Run watcher
    print(f'Starting LinkedIn Watcher for {vault_path}')
    print('Press Ctrl+C to stop')
    watcher.run()


if __name__ == '__main__':
    main()

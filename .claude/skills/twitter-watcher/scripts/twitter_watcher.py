#!/usr/bin/env python3
"""
Twitter/X Watcher for AI Employee
Monitors Twitter, posts tweets, tracks mentions and engagement
"""

import os
import sys
import json
import time
import logging
import schedule
from pathlib import Path
from datetime import datetime, timezone
from typing import Dict, List, Optional
import tweepy
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class TwitterWatcher:
    """Monitors Twitter and posts business updates"""
    
    def __init__(self, vault_path: str, config_path: Optional[str] = None):
        self.vault_path = Path(vault_path)
        self.inbox = self.vault_path / 'Inbox'
        self.needs_action = self.vault_path / 'Needs_Action'
        self.pending_approval = self.vault_path / 'Pending_Approval'
        self.approved = self.vault_path / 'Approved'
        self.done = self.vault_path / 'Done'
        self.logs = self.vault_path / 'Logs'
        
        # Load configuration
        if config_path:
            with open(config_path, 'r') as f:
                self.config = json.load(f)
        else:
            config_file = Path(__file__).parent / 'config.json'
            with open(config_file, 'r') as f:
                self.config = json.load(f)
        
        # Setup logging
        self.logs.mkdir(exist_ok=True)
        log_file = self.logs / f'twitter_watcher_{datetime.now().strftime("%Y-%m-%d")}.log'
        logging.basicConfig(
            level=logging.DEBUG,  # Changed to DEBUG for more details
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file, encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger('TwitterWatcher')
        # Set console handler encoding to handle emojis
        for handler in logging.getLogger().handlers:
            if isinstance(handler, logging.StreamHandler) and handler.stream.name == '<stderr>':
                handler.stream.reconfigure(encoding='utf-8')
        
        # Initialize Twitter API
        self._init_twitter_api()
        
        # Track processed items
        self.processed_tweets = set()
        self.processed_mentions = set()
        self.tweets_today = 0
        self.last_reset = datetime.now().date()
        
    def _init_twitter_api(self):
        """Initialize Twitter API v2 client"""
        try:
            # Get credentials from environment variables
            api_key = os.getenv('TWITTER_API_KEY', self.config.get('twitter_api_key'))
            api_secret = os.getenv('TWITTER_API_SECRET', self.config.get('twitter_api_secret'))
            access_token = os.getenv('TWITTER_ACCESS_TOKEN', self.config.get('twitter_access_token'))
            access_secret = os.getenv('TWITTER_ACCESS_SECRET', self.config.get('twitter_access_secret'))
            bearer_token = os.getenv('TWITTER_BEARER_TOKEN', self.config.get('twitter_bearer_token'))
            
            if not all([api_key, api_secret, access_token, access_secret]):
                raise ValueError("Missing Twitter API credentials. Check .env file or config.json")
            
            # Initialize Tweepy client (API v2)
            self.client = tweepy.Client(
                bearer_token=bearer_token,
                consumer_key=api_key,
                consumer_secret=api_secret,
                access_token=access_token,
                access_token_secret=access_secret,
                wait_on_rate_limit=True
            )
            
            # Test connection
            me = self.client.get_me()
            if me.data:
                self.logger.info(f"Connected to Twitter as @{me.data.username}")
                self.username = me.data.username
                self.user_id = me.data.id
            else:
                raise Exception("Failed to authenticate with Twitter API")
                
        except Exception as e:
            self.logger.error(f"Failed to initialize Twitter API: {e}")
            raise
    
    def check_for_tweet_requests(self) -> List[Path]:
        """Check Inbox and Approved folders for tweet requests"""
        tweet_files = []
        
        # Check Inbox for new requests
        if self.inbox.exists():
            self.logger.debug(f"Checking Inbox: {self.inbox}")
            for file in self.inbox.glob('*twitter*.txt'):
                self.logger.debug(f"Found twitter file: {file.name}")
                if file.name not in self.processed_tweets:
                    tweet_files.append(file)
            for file in self.inbox.glob('*tweet*.txt'):
                self.logger.debug(f"Found tweet file: {file.name}")
                if file.name not in self.processed_tweets:
                    tweet_files.append(file)
        else:
            self.logger.warning(f"Inbox folder does not exist: {self.inbox}")
        
        # Check Approved folder for approved tweets
        if self.approved.exists():
            for file in self.approved.glob('TWITTER_*.md'):
                if file.name not in self.processed_tweets:
                    tweet_files.append(file)
        
        self.logger.info(f"Found {len(tweet_files)} tweet file(s) to process")
        return tweet_files
    
    def create_tweet_draft(self, content: str, source_file: Path) -> Path:
        """Create tweet draft for approval"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        draft_file = self.pending_approval / f'TWITTER_DRAFT_{timestamp}.md'
        
        # Truncate content to 280 characters if needed
        if len(content) > 280:
            content = content[:277] + '...'
            self.logger.warning(f"Tweet truncated to 280 characters")
        
        draft_content = f"""---
type: twitter_draft
source: {source_file.name}
created: {datetime.now(timezone.utc).isoformat()}
status: pending_approval
character_count: {len(content)}
---

## Twitter Draft

**Content:**
{content}

**Character Count:** {len(content)}/280

## Actions

- Move to `/Approved` folder to post
- Move to `/Rejected` folder to cancel
- Edit content and move to `/Approved`

---
*Created by Twitter Watcher*
"""
        
        draft_file.write_text(draft_content, encoding='utf-8')
        self.logger.info(f"Created tweet draft: {draft_file.name}")
        return draft_file
    
    def post_tweet(self, content: str, source_file: Path) -> Optional[str]:
        """Post tweet to Twitter"""
        try:
            # Check daily limit
            if self.tweets_today >= self.config.get('max_tweets_per_day', 10):
                self.logger.warning(f"Daily tweet limit reached ({self.tweets_today})")
                return None
            
            # Post tweet
            response = self.client.create_tweet(text=content)
            
            if response.data:
                tweet_id = response.data['id']
                self.tweets_today += 1
                self.logger.info(f"Tweet posted successfully! ID: {tweet_id}")
                
                # Create log file
                self._create_tweet_log(content, tweet_id, source_file)
                
                # Mark as processed
                self.processed_tweets.add(source_file.name)
                
                # Move source file to Done
                if source_file.exists():
                    done_file = self.done / source_file.name
                    source_file.rename(done_file)
                
                return tweet_id
            else:
                self.logger.error("Failed to post tweet: No response data")
                return None
                
        except tweepy.TweepyException as e:
            self.logger.error(f"Twitter API error: {e}")
            return None
        except Exception as e:
            self.logger.error(f"Error posting tweet: {e}")
            return None
    
    def _create_tweet_log(self, content: str, tweet_id: str, source_file: Path):
        """Create log file for posted tweet"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        log_file = self.done / f'TWITTER_POST_{timestamp}.md'
        
        tweet_url = f"https://twitter.com/{self.username}/status/{tweet_id}"
        
        log_content = f"""---
type: twitter_post
source: {source_file.name}
posted: {datetime.now(timezone.utc).isoformat()}
status: posted
tweet_id: {tweet_id}
---

## Twitter Post

**Posted:** {datetime.now().strftime('%Y-%m-%d %H:%M')}

**Content:**
{content}

**Engagement:**
- Likes: Tracking...
- Retweets: Tracking...
- Replies: Tracking...
- Impressions: Tracking...

**Link:** {tweet_url}

---
*Posted by Twitter Watcher*
"""
        
        log_file.write_text(log_content, encoding='utf-8')
        self.logger.info(f"Created tweet log: {log_file.name}")
    
    def check_mentions(self):
        """Check for new mentions and replies"""
        if not self.config.get('monitor_mentions', True):
            return
        
        try:
            # Get recent mentions
            mentions = self.client.get_users_mentions(
                id=self.user_id,
                max_results=10,
                tweet_fields=['created_at', 'author_id', 'conversation_id']
            )
            
            if not mentions.data:
                return
            
            for mention in mentions.data:
                mention_id = str(mention.id)
                
                if mention_id in self.processed_mentions:
                    continue
                
                # Get author info
                author = self.client.get_user(id=mention.author_id)
                author_username = author.data.username if author.data else 'unknown'
                
                # Create action file
                self._create_mention_action(mention, author_username)
                self.processed_mentions.add(mention_id)
                
        except tweepy.TweepyException as e:
            # Check if it's a payment/access error
            if '402' in str(e) or 'Payment Required' in str(e) or 'credits' in str(e):
                self.logger.warning("Mentions API requires paid tier - disabling mention monitoring")
                self.config['monitor_mentions'] = False  # Disable for future checks
            else:
                self.logger.error(f"Error checking mentions: {e}")
        except Exception as e:
            self.logger.error(f"Unexpected error checking mentions: {e}")
    
    def _create_mention_action(self, mention, author_username: str):
        """Create action file for mention"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        action_file = self.needs_action / f'TWITTER_MENTION_{timestamp}.md'
        
        mention_url = f"https://twitter.com/{author_username}/status/{mention.id}"
        
        # Determine priority based on keywords
        priority = 'normal'
        high_priority_keywords = ['pricing', 'buy', 'purchase', 'interested', 'demo', 'help']
        if any(keyword in mention.text.lower() for keyword in high_priority_keywords):
            priority = 'high'
        
        action_content = f"""---
type: twitter_mention
from: @{author_username}
mention_id: {mention.id}
received: {mention.created_at.isoformat() if mention.created_at else datetime.now(timezone.utc).isoformat()}
priority: {priority}
status: pending
---

## Twitter Mention

**From:** @{author_username}  
**Content:** {mention.text}

**Suggested Actions:**
- [ ] Reply to mention
- [ ] Send DM with more information
- [ ] Add to CRM as lead
- [ ] Ignore (spam/irrelevant)

**Link:** {mention_url}

---
*Detected by Twitter Watcher*
"""
        
        action_file.write_text(action_content, encoding='utf-8')
        self.logger.info(f"Created mention action: {action_file.name} (Priority: {priority})")
    
    def process_tweet_requests(self):
        """Process pending tweet requests"""
        tweet_files = self.check_for_tweet_requests()
        
        if not tweet_files:
            self.logger.info("No tweet requests found")
            return
        
        self.logger.info(f"Found {len(tweet_files)} tweet request(s)")
        
        for file in tweet_files:
            try:
                content = file.read_text(encoding='utf-8').strip()
                
                # Skip empty files
                if not content:
                    self.logger.warning(f"Empty file: {file.name}")
                    continue
                
                # If file is from Approved folder, post directly
                if file.parent.name == 'Approved':
                    # Extract content from markdown if needed
                    if '**Content:**' in content:
                        lines = content.split('\n')
                        content_started = False
                        tweet_content = []
                        for line in lines:
                            if '**Content:**' in line:
                                content_started = True
                                continue
                            if content_started:
                                if line.startswith('**') or line.startswith('---'):
                                    break
                                tweet_content.append(line)
                        content = '\n'.join(tweet_content).strip()
                    
                    self.post_tweet(content, file)
                else:
                    # Create draft for approval
                    if self.config.get('require_approval', True):
                        self.create_tweet_draft(content, file)
                        # Move original to Done
                        done_file = self.done / file.name
                        file.rename(done_file)
                    else:
                        # Post directly without approval
                        self.post_tweet(content, file)
                        
            except Exception as e:
                self.logger.error(f"Error processing {file.name}: {e}")
    
    def reset_daily_counter(self):
        """Reset daily tweet counter"""
        today = datetime.now().date()
        if today > self.last_reset:
            self.tweets_today = 0
            self.last_reset = today
            self.logger.info("Daily tweet counter reset")
    
    def run_once(self):
        """Run one check cycle"""
        self.logger.info("Running Twitter watcher check...")
        
        # Reset daily counter if needed
        self.reset_daily_counter()
        
        # Process tweet requests
        self.process_tweet_requests()
        
        # Check mentions
        self.check_mentions()
        
        self.logger.info("Check complete")
    
    def run(self):
        """Run watcher continuously"""
        self.logger.info("Starting Twitter Watcher")
        self.logger.info(f"Vault path: {self.vault_path}")
        self.logger.info(f"Check interval: {self.config.get('check_interval', 1800)} seconds")
        self.logger.info(f"Max tweets per day: {self.config.get('max_tweets_per_day', 10)}")
        
        # Schedule periodic checks
        check_interval = self.config.get('check_interval', 1800)
        
        try:
            while True:
                self.run_once()
                time.sleep(check_interval)
                
        except KeyboardInterrupt:
            self.logger.info("Twitter Watcher stopped by user")
        except Exception as e:
            self.logger.error(f"Fatal error: {e}")
            raise


def main():
    """Main entry point"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Twitter Watcher for AI Employee')
    parser.add_argument('vault_path', nargs='?', default='./AI_Employee_Vault',
                       help='Path to Obsidian vault')
    parser.add_argument('--config', help='Path to config file')
    parser.add_argument('--test', action='store_true', help='Test Twitter API connection')
    parser.add_argument('--once', action='store_true', help='Run once and exit')
    
    args = parser.parse_args()
    
    try:
        # For test mode, don't initialize full watcher (no need for vault folders)
        if args.test:
            # Just test API connection
            api_key = os.getenv('TWITTER_API_KEY')
            api_secret = os.getenv('TWITTER_API_SECRET')
            access_token = os.getenv('TWITTER_ACCESS_TOKEN')
            access_secret = os.getenv('TWITTER_ACCESS_SECRET')
            bearer_token = os.getenv('TWITTER_BEARER_TOKEN')
            
            if not all([api_key, api_secret, access_token, access_secret]):
                print("❌ Error: Missing Twitter API credentials in .env file")
                sys.exit(1)
            
            client = tweepy.Client(
                bearer_token=bearer_token,
                consumer_key=api_key,
                consumer_secret=api_secret,
                access_token=access_token,
                access_token_secret=access_secret
            )
            
            me = client.get_me()
            if me.data:
                print(f"✅ Connected to Twitter as @{me.data.username}")
                print(f"✅ User ID: {me.data.id}")
                print("✅ Twitter API connection successful!")
            else:
                print("❌ Failed to authenticate with Twitter API")
                sys.exit(1)
            return
        
        # Normal operation - initialize full watcher
        watcher = TwitterWatcher(args.vault_path, args.config)
        
        if args.once:
            watcher.run_once()
        else:
            watcher.run()
            
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()

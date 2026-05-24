#!/usr/bin/env python3
"""
Gmail Watcher

Monitors Gmail for new important emails and creates action files.
Part of Silver Tier skills for AI Employee.

Usage:
    python gmail_watcher.py ./AI_Employee_Vault
    python gmail_watcher.py --config config.json
"""

import os
import sys
import time
import logging
import pickle
import json
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional

# Google API imports
try:
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import Request
    from googleapiclient.discovery import build
    from googleapiclient.errors import HttpError
    GOOGLE_API_AVAILABLE = True
except ImportError:
    GOOGLE_API_AVAILABLE = False
    print("Warning: Google API libraries not installed. Run: pip install google-auth google-auth-oauthlib google-api-python-client")

# Import base watcher from project watchers folder
# Calculate paths correctly
script_dir = Path(__file__).parent  # .qwen/skills/gmail-watcher/scripts/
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


class GmailWatcher(BaseWatcher):
    """
    Gmail Watcher - Monitors Gmail for new important emails.
    """
    
    # If modifying scopes, delete token.json
    SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']
    
    def __init__(self, vault_path: str, credentials_path: str = None,
                 check_interval: int = 120, keywords: List[str] = None):
        """
        Initialize Gmail Watcher.
        
        Args:
            vault_path: Path to Obsidian vault
            credentials_path: Path to credentials.json (default: project root)
            check_interval: Seconds between checks (default: 120)
            keywords: Keywords to filter important emails
        """
        super().__init__(vault_path, check_interval)
        
        # Use credentials.json from project root by default
        if credentials_path:
            self.credentials_path = Path(credentials_path)
        else:
            # .qwen is directly under project root, so go up 3 levels
            # scripts/ -> gmail-watcher/ -> .qwen/ -> project_root/
            self.credentials_path = Path(__file__).resolve().parent.parent.parent.parent
            # But .qwen folder structure means we need to go to actual project root
            # Check if we're in .qwen folder
            if self.credentials_path.name == '.qwen':
                self.credentials_path = self.credentials_path.parent
            self.credentials_path = self.credentials_path / 'credentials.json'
        
        self.token_path = Path.home() / '.gmail_token.pickle'
        self.keywords = keywords or ['urgent', 'invoice', 'payment', 'asap', 'important']
        self.processed_ids: set = set()
        self.service = None
        
        # Load processed IDs from cache
        self._load_processed_ids()
        
    def _load_processed_ids(self):
        """Load previously processed email IDs from cache."""
        cache_file = self.logs / 'gmail_processed_ids.json'
        if cache_file.exists():
            try:
                data = json.loads(cache_file.read_text())
                self.processed_ids = set(data.get('processed_ids', []))
                self.logger.info(f'Loaded {len(self.processed_ids)} processed email IDs from cache')
            except Exception as e:
                self.logger.warning(f'Could not load processed IDs cache: {e}')
                self.processed_ids = set()
    
    def _save_processed_ids(self):
        """Save processed email IDs to cache."""
        cache_file = self.logs / 'gmail_processed_ids.json'
        try:
            # Keep only last 1000 IDs to prevent unbounded growth
            ids_list = list(self.processed_ids)[-1000:]
            cache_file.write_text(json.dumps({'processed_ids': ids_list, 'updated': datetime.now().isoformat()}))
        except Exception as e:
            self.logger.warning(f'Could not save processed IDs cache: {e}')
    
    def authorize(self):
        """
        Authorize Gmail API access.
        Opens browser for OAuth flow.
        """
        if not GOOGLE_API_AVAILABLE:
            print("Error: Google API libraries not installed.")
            return False
        
        creds = None
        
        # The file token.pickle stores the user's access and refresh tokens
        if self.token_path.exists():
            with open(self.token_path, 'rb') as token:
                creds = pickle.load(token)
        
        # If there are no (valid) credentials available, let the user log in
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                if not self.credentials_path.exists():
                    print(f"Error: Credentials file not found at {self.credentials_path}")
                    print("Please download credentials.json from Google Cloud Console")
                    return False
                    
                flow = InstalledAppFlow.from_client_secrets_file(
                    str(self.credentials_path), self.SCOPES)
                creds = flow.run_local_server(port=0)
            
            # Save the credentials for the next run
            with open(self.token_path, 'wb') as token:
                pickle.dump(creds, token)
            
            print("Authorization successful! Token saved.")
            return True
        
        return True
    
    def _connect(self):
        """Connect to Gmail API."""
        if not GOOGLE_API_AVAILABLE:
            return False
        
        creds = None
        
        if self.token_path.exists():
            with open(self.token_path, 'rb') as token:
                creds = pickle.load(token)
        
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                self.logger.error('Gmail API credentials not found. Run with --authorize first.')
                return False
        
        self.service = build('gmail', 'v1', credentials=creds)
        self.logger.info('Connected to Gmail API')
        return True
    
    def check_for_updates(self) -> List[Dict]:
        """
        Check for new important emails.
        
        Returns:
            List of email dictionaries
        """
        if not self.service:
            if not self._connect():
                return []
        
        try:
            # First get all unread emails
            results = self.service.users().messages().list(
                userId='me',
                q='is:unread',
                maxResults=10
            ).execute()
            
            messages = results.get('messages', [])
            
            # Filter by keywords in Python (more reliable)
            new_messages = []
            for msg in messages:
                if msg['id'] not in self.processed_ids:
                    # Get full message to check subject
                    full_msg = self.service.users().messages().get(
                        userId='me', id=msg['id'], format='metadata'
                    ).execute()
                    
                    headers = {h['name']: h['value'] for h in full_msg['payload']['headers']}
                    subject = headers.get('Subject', '').lower()
                    
                    # Check if subject contains any keyword
                    if any(kw in subject for kw in self.keywords):
                        new_messages.append(msg)
                        self.logger.info(f"Found matching email: {headers.get('Subject', 'No Subject')}")
            
            self.logger.info(f'Found {len(new_messages)} new matching emails')
            return new_messages
            
        except HttpError as error:
            self.logger.error(f'Gmail API error: {error}')
            return []
        except Exception as e:
            self.logger.error(f'Error checking for emails: {e}')
            return []
    
    def create_action_file(self, message: Dict) -> Path:
        """
        Create action file for email.
        
        Args:
            message: Gmail message dictionary
            
        Returns:
            Path to created action file
        """
        try:
            # Get full message details
            msg = self.service.users().messages().get(
                userId='me', 
                id=message['id'],
                format='full'
            ).execute()
            
            # Extract headers
            headers = {h['name']: h['value'] for h in msg['payload']['headers']}
            
            # Extract body
            body = self._extract_body(msg['payload'])
            
            # Determine priority
            priority = 'high' if any(kw in headers.get('Subject', '').lower() for kw in ['urgent', 'asap']) else 'normal'
            
            # Create content
            content = self.generate_frontmatter(
                item_type='email',
                message_id=f'"{message["id"]}"',
                frm=f'"{headers.get("From", "Unknown")}"',
                subject=f'"{headers.get("Subject", "No Subject")}"',
                received=datetime.now().isoformat(),
                priority=priority,
                status='pending'
            )
            
            content += f'''## Email

**From:** {headers.get('From', 'Unknown')}  
**Subject:** {headers.get('Subject', 'No Subject')}  
**Date:** {headers.get('Date', 'Unknown')}

---

### Content

{body}

---

### Suggested Actions

- [ ] Reply to sender
- [ ] Forward to relevant party
- [ ] Archive after processing
- [ ] Create follow-up task

---
*Created by Gmail Watcher*
'''
            
            # Create file
            filename = f'EMAIL_{message["id"]}.md'
            filepath = self.needs_action / filename
            filepath.write_text(content)
            
            # Mark as processed
            self.processed_ids.add(message['id'])
            self._save_processed_ids()
            
            # Mark email as read in Gmail
            try:
                self.service.users().messages().modify(
                    userId='me',
                    id=message['id'],
                    body={'removeLabelIds': ['UNREAD']}
                ).execute()
            except Exception as e:
                self.logger.warning(f'Could not mark email as read: {e}')
            
            return filepath
            
        except Exception as e:
            self.logger.error(f'Error creating action file: {e}')
            raise
    
    def _extract_body(self, payload: Dict) -> str:
        """Extract email body from payload."""
        if 'parts' in payload:
            for part in payload['parts']:
                if part['mimeType'] == 'text/plain' and 'body' in part:
                    import base64
                    body_data = part['body']['data']
                    return base64.urlsafe_b64decode(body_data).decode('utf-8')
                elif part['mimeType'] == 'text/html' and 'body' in part:
                    import base64
                    body_data = part['body']['data']
                    return base64.urlsafe_b64decode(body_data).decode('utf-8')
        elif 'body' in payload:
            if payload['mimeType'] == 'text/plain' and 'data' in payload['body']:
                import base64
                body_data = payload['body']['data']
                return base64.urlsafe_b64decode(body_data).decode('utf-8')
        
        return '[No text content]'
    
    def run(self):
        """Main run loop."""
        if not GOOGLE_API_AVAILABLE:
            self.logger.error('Google API libraries not installed. Install with: pip install google-auth google-auth-oauthlib google-api-python-client')
            return
        
        if not self._connect():
            self.logger.error('Failed to connect to Gmail API. Run with --authorize first.')
            return
        
        super().run()


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description='Gmail Watcher for AI Employee')
    parser.add_argument('vault_path', nargs='?', help='Path to Obsidian vault')
    parser.add_argument('--authorize', action='store_true', help='Authorize Gmail API access')
    parser.add_argument('--config', help='Path to config.json')
    parser.add_argument('--interval', type=int, default=120, help='Check interval in seconds')

    args = parser.parse_args()

    # Load config if provided
    config = {}
    if args.config and Path(args.config).exists():
        with open(args.config) as f:
            config = json.load(f)

    # vault_path is optional for --authorize
    vault_path = args.vault_path or config.get('vault_path')
    if not vault_path and not args.authorize:
        print('Usage: python gmail_watcher.py <vault_path> [--authorize] [--config config.json]')
        print('   or: python gmail_watcher.py --authorize [--config config.json]')
        sys.exit(1)

    # Create watcher (only needed if not just authorizing)
    if vault_path:
        watcher = GmailWatcher(
            vault_path=vault_path,
            credentials_path=config.get('credentials_path'),
            check_interval=config.get('check_interval', args.interval),
            keywords=config.get('keywords')
        )
    else:
        # Create minimal watcher just for authorization
        watcher = GmailWatcher(
            vault_path='.',
            credentials_path=config.get('credentials_path'),
            keywords=config.get('keywords')
        )

    # Authorize if requested
    if args.authorize:
        print('Authorizing Gmail API access...')
        print('A browser window will open for you to grant permission.')
        if watcher.authorize():
            print('Authorization successful! Token saved to ~/.gmail_token.pickle')
            print('')
            print('Next step: Start the watcher')
            print(f'  python {__file__} ./AI_Employee_Vault')
        else:
            print('Authorization failed.')
            sys.exit(1)
        return

    # Run watcher
    print(f'Starting Gmail Watcher for {vault_path}')
    print('Press Ctrl+C to stop')
    watcher.run()


if __name__ == '__main__':
    main()

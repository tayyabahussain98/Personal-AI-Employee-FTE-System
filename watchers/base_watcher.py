#!/usr/bin/env python3
"""
Base Watcher Class

Base class for all watchers (Gmail, LinkedIn, Twitter, etc.)
Provides common functionality for monitoring and creating action files.
"""

import logging
import time
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional
from abc import ABC, abstractmethod


class BaseWatcher(ABC):
    """
    Base class for all watchers.
    
    Provides common functionality:
    - Logging setup
    - Folder structure management
    - Action file creation
    - Monitoring loop
    """
    
    def __init__(self, vault_path: str, check_interval: int = 300):
        """
        Initialize base watcher.
        
        Args:
            vault_path: Path to Obsidian vault
            check_interval: Seconds between checks (default: 300 = 5 minutes)
        """
        self.vault_path = Path(vault_path)
        self.check_interval = check_interval
        
        # Setup folders
        self.inbox = self.vault_path / 'Inbox'
        self.needs_action = self.vault_path / 'Needs_Action'
        self.done = self.vault_path / 'Done'
        self.logs = self.vault_path / 'Logs'
        
        # Create folders if they don't exist
        for folder in [self.inbox, self.needs_action, self.done, self.logs]:
            folder.mkdir(parents=True, exist_ok=True)
        
        # Setup logging
        self.logger = self._setup_logging()
        
    def _setup_logging(self) -> logging.Logger:
        """Setup logging for watcher."""
        logger_name = self.__class__.__name__
        logger = logging.getLogger(logger_name)
        logger.setLevel(logging.INFO)
        
        # File handler
        log_file = self.logs / f'{logger_name.lower()}_{datetime.now().strftime("%Y-%m-%d")}.log'
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.INFO)
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        
        # Formatter
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        # Add handlers
        logger.addHandler(file_handler)
        logger.addHandler(console_handler)
        
        return logger
    
    def generate_frontmatter(self, **kwargs) -> str:
        """
        Generate YAML frontmatter for action files.
        
        Args:
            **kwargs: Key-value pairs for frontmatter
            
        Returns:
            Formatted frontmatter string
        """
        frontmatter = "---\n"
        for key, value in kwargs.items():
            frontmatter += f"{key}: {value}\n"
        frontmatter += "---\n\n"
        return frontmatter
    
    @abstractmethod
    def check_for_updates(self) -> List[Dict]:
        """
        Check for new updates (emails, posts, etc.).
        
        Must be implemented by subclasses.
        
        Returns:
            List of update dictionaries
        """
        pass
    
    @abstractmethod
    def create_action_file(self, item: Dict) -> Path:
        """
        Create action file for an item.
        
        Must be implemented by subclasses.
        
        Args:
            item: Item dictionary
            
        Returns:
            Path to created action file
        """
        pass
    
    def process_updates(self, updates: List[Dict]) -> int:
        """
        Process list of updates.
        
        Args:
            updates: List of update dictionaries
            
        Returns:
            Number of action files created
        """
        created_count = 0
        
        for update in updates:
            try:
                filepath = self.create_action_file(update)
                self.logger.info(f'Created action file: {filepath.name}')
                created_count += 1
            except Exception as e:
                self.logger.error(f'Error creating action file: {e}')
                continue
        
        return created_count
    
    def run_once(self) -> int:
        """
        Run one check cycle.
        
        Returns:
            Number of action files created
        """
        self.logger.info('Checking for updates...')
        
        try:
            updates = self.check_for_updates()
            
            if updates:
                self.logger.info(f'Found {len(updates)} new updates')
                created = self.process_updates(updates)
                self.logger.info(f'Created {created} action files')
                return created
            else:
                self.logger.info('No new updates')
                return 0
                
        except Exception as e:
            self.logger.error(f'Error during check: {e}')
            return 0
    
    def run(self):
        """
        Main run loop.
        
        Continuously checks for updates at specified interval.
        Press Ctrl+C to stop.
        """
        self.logger.info(f'Starting {self.__class__.__name__}')
        self.logger.info(f'Vault path: {self.vault_path}')
        self.logger.info(f'Check interval: {self.check_interval} seconds')
        
        try:
            while True:
                self.run_once()
                self.logger.info(f'Sleeping for {self.check_interval} seconds...')
                time.sleep(self.check_interval)
                
        except KeyboardInterrupt:
            self.logger.info('Stopping watcher (Ctrl+C pressed)')
        except Exception as e:
            self.logger.error(f'Fatal error: {e}')
            raise
    
    def test_connection(self) -> bool:
        """
        Test connection to service.
        
        Can be overridden by subclasses.
        
        Returns:
            True if connection successful
        """
        return True


if __name__ == '__main__':
    print('BaseWatcher is an abstract class and cannot be run directly.')
    print('Use a specific watcher like GmailWatcher, LinkedInWatcher, etc.')

#!/usr/bin/env python3
"""
LinkedIn API Client
Posts content to LinkedIn using official API
"""

import json
import requests
import time
from pathlib import Path
from typing import Dict, Optional


class LinkedInAPI:
    """LinkedIn API client for posting content."""
    
    API_BASE = 'https://api.linkedin.com/v2'
    
    def __init__(self, credentials_path: str = None):
        """
        Initialize LinkedIn API client.
        
        Args:
            credentials_path: Path to credentials JSON file
        """
        if credentials_path is None:
            # Look for credentials in project root
            credentials_path = Path(__file__).parent.parent.parent.parent.parent / '.linkedin_api_credentials.json'
        
        self.credentials_path = Path(credentials_path)
        self.credentials = self._load_credentials()
        self.access_token = self.credentials.get('access_token')
        self.person_urn = None  # Will be fetched on first use
    
    def _load_credentials(self) -> Dict:
        """Load LinkedIn API credentials."""
        if not self.credentials_path.exists():
            raise FileNotFoundError(f'LinkedIn credentials not found: {self.credentials_path}')
        
        with open(self.credentials_path) as f:
            return json.load(f)
    
    def _get_headers(self) -> Dict:
        """Get API request headers."""
        return {
            'Authorization': f'Bearer {self.access_token}',
            'Content-Type': 'application/json',
            'X-Restli-Protocol-Version': '2.0.0'
        }
    
    def get_user_info(self) -> Optional[Dict]:
        """
        Get authenticated user information.
        
        Returns:
            User info dict or None if failed
        """
        try:
            url = f'{self.API_BASE}/me'
            response = requests.get(url, headers=self._get_headers())
            
            if response.status_code == 200:
                user_info = response.json()
                self.person_urn = f"urn:li:person:{user_info['id']}"
                return user_info
            else:
                print(f'Error getting user info: {response.status_code}')
                print(f'Response: {response.text}')
                return None
                
        except Exception as e:
            print(f'Exception getting user info: {e}')
            return None
    
    def create_post(self, text: str, max_retries: int = 3, retry_delay: int = 5) -> bool:
        """
        Create a LinkedIn post with retry logic and rate limiting handling.
        
        Args:
            text: Post content
            max_retries: Maximum number of retry attempts (default: 3)
            retry_delay: Delay between retries in seconds (default: 5)
            
        Returns:
            True if successful
        """
        for attempt in range(max_retries):
            try:
                # Get user info if not already fetched
                if not self.person_urn:
                    user_info = self.get_user_info()
                    if not user_info:
                        print(f'Attempt {attempt + 1}/{max_retries}: Failed to get user info')
                        if attempt < max_retries - 1:
                            print(f'Retrying in {retry_delay} seconds...')
                            time.sleep(retry_delay)
                            continue
                        return False
                
                # Prepare post data
                post_data = {
                    "author": self.person_urn,
                    "lifecycleState": "PUBLISHED",
                    "specificContent": {
                        "com.linkedin.ugc.ShareContent": {
                            "shareCommentary": {
                                "text": text
                            },
                            "shareMediaCategory": "NONE"
                        }
                    },
                    "visibility": {
                        "com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"
                    }
                }
                
                # Post to LinkedIn
                url = f'{self.API_BASE}/ugcPosts'
                response = requests.post(
                    url,
                    headers=self._get_headers(),
                    json=post_data,
                    timeout=30
                )
                
                if response.status_code in [200, 201]:
                    print('✅ Successfully posted to LinkedIn!')
                    return True
                elif response.status_code == 429:
                    # Rate limit hit
                    retry_after = int(response.headers.get('Retry-After', retry_delay * 2))
                    print(f'⚠️  Rate limit hit. Attempt {attempt + 1}/{max_retries}')
                    if attempt < max_retries - 1:
                        print(f'Waiting {retry_after} seconds before retry...')
                        time.sleep(retry_after)
                        continue
                    else:
                        print('❌ Rate limit exceeded. Please try again later.')
                        return False
                elif response.status_code in [401, 403]:
                    # Authentication error - no point retrying
                    print(f'❌ Authentication error: {response.status_code}')
                    print(f'Response: {response.text}')
                    return False
                else:
                    # Other error - retry
                    print(f'⚠️  Error posting to LinkedIn: {response.status_code}')
                    print(f'Response: {response.text}')
                    if attempt < max_retries - 1:
                        print(f'Attempt {attempt + 1}/{max_retries}: Retrying in {retry_delay} seconds...')
                        time.sleep(retry_delay)
                        continue
                    return False
                    
            except requests.exceptions.Timeout:
                print(f'⚠️  Request timeout. Attempt {attempt + 1}/{max_retries}')
                if attempt < max_retries - 1:
                    print(f'Retrying in {retry_delay} seconds...')
                    time.sleep(retry_delay)
                    continue
                return False
            except requests.exceptions.RequestException as e:
                print(f'⚠️  Network error: {e}. Attempt {attempt + 1}/{max_retries}')
                if attempt < max_retries - 1:
                    print(f'Retrying in {retry_delay} seconds...')
                    time.sleep(retry_delay)
                    continue
                return False
            except Exception as e:
                print(f'❌ Exception posting to LinkedIn: {e}')
                if attempt < max_retries - 1:
                    print(f'Attempt {attempt + 1}/{max_retries}: Retrying in {retry_delay} seconds...')
                    time.sleep(retry_delay)
                    continue
                return False
        
        print(f'❌ Failed to post after {max_retries} attempts')
        return False
    
    def test_connection(self) -> bool:
        """
        Test LinkedIn API connection.
        
        Returns:
            True if connection successful
        """
        user_info = self.get_user_info()
        if user_info:
            print(f"✅ Connected to LinkedIn API")
            print(f"User: {user_info.get('localizedFirstName')} {user_info.get('localizedLastName')}")
            return True
        else:
            print('❌ Failed to connect to LinkedIn API')
            return False


def main():
    """Test LinkedIn API."""
    import sys
    
    api = LinkedInAPI()
    
    if len(sys.argv) > 1:
        # Post content
        content = sys.argv[1]
        success = api.create_post(content)
        sys.exit(0 if success else 1)
    else:
        # Test connection
        success = api.test_connection()
        sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()

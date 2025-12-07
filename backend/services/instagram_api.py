"""
Instagram Graph API Integration
Real-time data fetching from Instagram
"""

import requests
from typing import Optional, Dict, List
from datetime import datetime
import logging
from functools import wraps
import time

from backend.config import settings

logger = logging.getLogger(__name__)


# ============================================================================
# RETRY DECORATOR
# ============================================================================

def retry_with_backoff(max_retries: int = 3, base_delay: float = 1.0):
    """Decorator for retry with exponential backoff"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except requests.exceptions.RequestException as e:
                    if attempt == max_retries - 1:
                        raise
                    
                    delay = base_delay * (2 ** attempt)
                    logger.warning(
                        f"Attempt {attempt+1}/{max_retries} failed. "
                        f"Retrying in {delay}s: {str(e)}"
                    )
                    time.sleep(delay)
        return wrapper
    return decorator


# ============================================================================
# INSTAGRAM GRAPH API CLIENT
# ============================================================================

class InstagramGraphAPI:
    """
    Instagram Graph API client for fetching real influencer data
    
    Supports:
    - User profiles (public data)
    - Posts and media
    - Comments
    - Hashtags
    - Insights (for business accounts)
    """
    
    def __init__(self, access_token: Optional[str] = None):
        """
        Initialize Instagram API client
        
        Args:
            access_token: Facebook/Instagram access token
        """
        self.access_token = access_token or getattr(settings, 'INSTAGRAM_ACCESS_TOKEN', None)
        self.base_url = getattr(
            settings,
            'INSTAGRAM_API_URL',
            'https://graph.instagram.com/v21.0'
        )
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "SENTRIX/1.0"
        })
        
        if not self.access_token:
            logger.warning("No Instagram access token configured")
    
    # ========================================================================
    # HELPER METHODS
    # ========================================================================
    
    def _make_request(
        self,
        endpoint: str,
        method: str = "GET",
        params: Dict = None,
        json_data: Dict = None
    ) -> Optional[Dict]:
        """
        Make API request with error handling
        
        Args:
            endpoint: API endpoint
            method: HTTP method
            params: Query parameters
            json_data: JSON body data
            
        Returns:
            Response data or None
        """
        if not self.access_token:
            logger.error("Access token not configured")
            return None
        
        url = f"{self.base_url}/{endpoint}"
        
        if params is None:
            params = {}
        
        params["access_token"] = self.access_token
        
        try:
            if method == "GET":
                response = self.session.get(url, params=params, timeout=30)
            elif method == "POST":
                response = self.session.post(
                    url,
                    params=params,
                    json=json_data,
                    timeout=30
                )
            else:
                raise ValueError(f"Unsupported method: {method}")
            
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.HTTPError as e:
            if response.status_code == 401:
                logger.error("Unauthorized: Invalid access token")
            elif response.status_code == 429:
                logger.error("Rate limited by Instagram API")
            else:
                logger.error(f"HTTP error: {response.status_code} - {response.text}")
            return None
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Request error: {str(e)}")
            return None
    
    # ========================================================================
    # USER/INFLUENCER METHODS
    # ========================================================================
    
    @retry_with_backoff(max_retries=3, base_delay=1.0)
    def get_user_info(self, user_id: str) -> Optional[Dict]:
        """
        Get user profile information
        
        Args:
            user_id: Instagram user ID
            
        Returns:
            User data dict or None
        """
        fields = [
            "id",
            "username",
            "name",
            "biography",
            "followers_count",
            "follows_count",
            "ig_id",
            "profile_picture_url",
            "website",
            "is_verified"
        ]
        
        params = {"fields": ",".join(fields)}
        
        data = self._make_request(f"{user_id}", params=params)
        
        if data:
            logger.debug(f"✓ Fetched user info for {data.get('username')}")
        
        return data
    
    @retry_with_backoff(max_retries=3, base_delay=1.0)
    def search_user(self, username: str) -> Optional[str]:
        """
        Search for user and return their ID
        
        Args:
            username: Instagram username (without @)
            
        Returns:
            User ID or None
        """
        # For public data, we need to use a different approach
        # This typically requires a business account or public access
        
        logger.warning(
            f"User search for {username} requires additional permissions. "
            f"Consider using a direct user ID instead."
        )
        
        return None
    
    # ========================================================================
    # MEDIA/POSTS METHODS
    # ========================================================================
    
    @retry_with_backoff(max_retries=3, base_delay=1.0)
    def get_user_media(
        self,
        user_id: str,
        limit: int = 10,
        after: Optional[str] = None
    ) -> Dict:
        """
        Get user's media (posts, reels, etc)
        
        Args:
            user_id: Instagram user ID
            limit: Number of media to fetch (max 50)
            after: Pagination cursor
            
        Returns:
            Dict with media list and pagination cursor
        """
        fields = [
            "id",
            "caption",
            "media_type",
            "media_url",
            "permalink",
            "timestamp",
            "like_count",
            "comments_count",
            "ig_id"
        ]
        
        params = {
            "fields": ",".join(fields),
            "limit": min(limit, 50)
        }
        
        if after:
            params["after"] = after
        
        data = self._make_request(f"{user_id}/media", params=params)
        
        if data:
            logger.debug(f"✓ Fetched {len(data.get('data', []))} media items")
        
        return data or {"data": []}
    
    # ========================================================================
    # COMMENTS METHODS
    # ========================================================================
    
    @retry_with_backoff(max_retries=3, base_delay=1.0)
    def get_media_comments(
        self,
        media_id: str,
        limit: int = 50
    ) -> Dict:
        """
        Get comments on a media
        
        Args:
            media_id: Instagram media ID
            limit: Number of comments (max 50)
            
        Returns:
            Dict with comments list
        """
        fields = [
            "id",
            "text",
            "timestamp",
            "from",
            "hidden",
            "like_count",
            "replies_count"
        ]
        
        params = {
            "fields": ",".join(fields),
            "limit": min(limit, 50)
        }
        
        data = self._make_request(f"{media_id}/comments", params=params)
        
        if data:
            logger.debug(f"✓ Fetched {len(data.get('data', []))} comments")
        
        return data or {"data": []}
    
    # ========================================================================
    # HASHTAG METHODS
    # ========================================================================
    
    @retry_with_backoff(max_retries=3, base_delay=1.0)
    def search_hashtag(self, hashtag: str) -> Optional[Dict]:
        """
        Search for hashtag
        
        Args:
            hashtag: Hashtag name (without #)
            
        Returns:
            Hashtag data with ID
        """
        params = {"user_id": "self", "fields": "id,name"}
        
        data = self._make_request(
            "ig_hashtag_search",
            params={**params, "user_id": "self"}
        )
        
        return data
    
    @retry_with_backoff(max_retries=3, base_delay=1.0)
    def get_hashtag_media(
        self,
        hashtag_id: str,
        limit: int = 20
    ) -> Dict:
        """
        Get recent media for a hashtag
        
        Args:
            hashtag_id: Hashtag ID from search
            limit: Number of media
            
        Returns:
            Dict with media list
        """
        params = {
            "fields": "id,caption,media_type,media_url,timestamp,like_count",
            "limit": min(limit, 50)
        }
        
        data = self._make_request(f"{hashtag_id}/recent_media", params=params)
        
        return data or {"data": []}
    
    # ========================================================================
    # INSIGHTS METHODS (Business Accounts)
    # ========================================================================
    
    @retry_with_backoff(max_retries=3, base_delay=1.0)
    def get_user_insights(self, user_id: str) -> Optional[Dict]:
        """
        Get user insights (requires business account)
        
        Args:
            user_id: Instagram user ID
            
        Returns:
            Insights data or None
        """
        fields = [
            "impressions",
            "reach",
            "follower_growth",
            "profile_views",
            "website_clicks"
        ]
        
        params = {"fields": ",".join(fields)}
        
        data = self._make_request(f"{user_id}/insights", params=params)
        
        return data
    
    # ========================================================================
    # BATCH METHODS
    # ========================================================================
    
    def get_complete_user_data(self, user_id: str) -> Dict:
        """
        Get complete data for a user (profile + recent media + comments)
        
        Args:
            user_id: Instagram user ID
            
        Returns:
            Complete user data package
        """
        result = {
            "user": None,
            "media": [],
            "comments": [],
            "error": None
        }
        
        try:
            # Fetch user info
            user_info = self.get_user_info(user_id)
            if not user_info:
                result["error"] = "Could not fetch user info"
                return result
            
            result["user"] = user_info
            
            # Fetch media
            media_data = self.get_user_media(user_id, limit=10)
            media_list = media_data.get("data", [])
            result["media"] = media_list
            
            # Fetch comments for each media
            for media in media_list[:5]:  # Limit to first 5 media
                comments_data = self.get_media_comments(media["id"], limit=20)
                comments = comments_data.get("data", [])
                
                result["comments"].append({
                    "media_id": media["id"],
                    "comments": comments
                })
            
            logger.info(f"✓ Complete data fetched for user {user_id}")
            
        except Exception as e:
            logger.error(f"Error fetching complete user data: {e}")
            result["error"] = str(e)
        
        return result
    
    # ========================================================================
    # HEALTH CHECK
    # ========================================================================
    
    def check_connection(self) -> bool:
        """
        Check if API connection is working
        
        Returns:
            True if connected, False otherwise
        """
        try:
            # Try to get app token info
            data = self._make_request("app")
            return data is not None
            
        except Exception as e:
            logger.error(f"Connection check failed: {e}")
            return False

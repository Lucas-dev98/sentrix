"""
Instagram Data Synchronization Service
Syncs real Instagram data to database with analysis
"""

from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from typing import Optional, Dict, List
import logging

from backend.database.models import Influencer, Post, Comment
from backend.services.instagram_api import InstagramGraphAPI
from backend.config import settings

logger = logging.getLogger(__name__)


class InstagramDataSync:
    """Synchronize Instagram data with local database"""
    
    def __init__(self, db: Session):
        """
        Initialize sync service
        
        Args:
            db: SQLAlchemy session
        """
        self.db = db
        self.api = InstagramGraphAPI()
    
    # ========================================================================
    # INFLUENCER SYNC
    # ========================================================================
    
    def sync_influencer_profile(self, user_id: str) -> Optional[Influencer]:
        """
        Sync influencer profile from Instagram
        
        Args:
            user_id: Instagram user ID
            
        Returns:
            Updated Influencer object or None
        """
        try:
            # Fetch from Instagram
            ig_data = self.api.get_user_info(user_id)
            
            if not ig_data:
                logger.error(f"Could not fetch Instagram data for user {user_id}")
                return None
            
            username = ig_data.get("username")
            
            # Find or create influencer
            influencer = self.db.query(Influencer).filter(
                Influencer.username == username
            ).first()
            
            if not influencer:
                influencer = Influencer(username=username)
            
            # Update from Instagram data
            influencer.followers = ig_data.get("followers_count", influencer.followers or 0)
            influencer.following = ig_data.get("follows_count", influencer.following or 0)
            influencer.bio = ig_data.get("biography", influencer.bio or "")
            influencer.profile_pic_url = ig_data.get(
                "profile_picture_url",
                influencer.profile_pic_url
            )
            influencer.is_verified = ig_data.get("is_verified", False)
            
            # Instagram specific
            if not influencer.instagram_id:
                influencer.instagram_id = ig_data.get("id")
            
            influencer.last_synced = datetime.utcnow()
            influencer.sync_status = "success"
            influencer.updated_at = datetime.utcnow()
            
            self.db.add(influencer)
            self.db.commit()
            self.db.refresh(influencer)
            
            logger.info(
                f"✅ Synced influencer: {username} "
                f"({influencer.followers} followers)"
            )
            
            return influencer
            
        except Exception as e:
            logger.error(f"Error syncing influencer profile: {e}")
            return None
    
    # ========================================================================
    # MEDIA/POSTS SYNC
    # ========================================================================
    
    def sync_influencer_media(
        self,
        influencer_id: str,
        limit: int = 10,
        update_existing: bool = True
    ) -> int:
        """
        Sync media posts from Instagram
        
        Args:
            influencer_id: Influencer ID in database
            limit: Number of posts to sync
            update_existing: Whether to update existing posts
            
        Returns:
            Number of posts synced
        """
        try:
            # Get influencer
            influencer = self.db.query(Influencer).filter(
                Influencer.id == influencer_id
            ).first()
            
            if not influencer or not influencer.instagram_id:
                logger.error(f"Influencer {influencer_id} not found or missing Instagram ID")
                return 0
            
            # Fetch media from Instagram
            media_data = self.api.get_user_media(
                influencer.instagram_id,
                limit=limit
            )
            
            media_list = media_data.get("data", [])
            synced_count = 0
            
            for ig_media in media_list:
                try:
                    # Check if media already exists
                    post = self.db.query(Post).filter(
                        Post.instagram_id == ig_media.get("id")
                    ).first()
                    
                    if post and not update_existing:
                        continue
                    
                    if not post:
                        post = Post(
                            influencer_id=influencer_id,
                            instagram_id=ig_media.get("id")
                        )
                    
                    # Update post data
                    post.caption = ig_media.get("caption", "")
                    post.likes_count = ig_media.get("like_count", 0)
                    post.comments_count = ig_media.get("comments_count", 0)
                    post.media_url = ig_media.get("media_url", "")
                    post.media_type = ig_media.get("media_type", "IMAGE")
                    
                    # Parse timestamp
                    if ig_media.get("timestamp"):
                        post.timestamp = datetime.fromisoformat(
                            ig_media["timestamp"].replace("Z", "+00:00")
                        )
                    
                    post.updated_at = datetime.utcnow()
                    
                    self.db.add(post)
                    synced_count += 1
                    
                except Exception as e:
                    logger.error(f"Error syncing media {ig_media.get('id')}: {e}")
                    continue
            
            self.db.commit()
            
            logger.info(
                f"✅ Synced {synced_count} posts for {influencer.username}"
            )
            
            return synced_count
            
        except Exception as e:
            logger.error(f"Error syncing media: {e}")
            return 0
    
    # ========================================================================
    # COMMENTS SYNC
    # ========================================================================
    
    def sync_media_comments(
        self,
        post_id: str,
        limit: int = 50,
        update_existing: bool = True
    ) -> int:
        """
        Sync comments for a media post
        
        Args:
            post_id: Post ID in database
            limit: Number of comments
            update_existing: Update existing comments
            
        Returns:
            Number of comments synced
        """
        try:
            # Get post
            post = self.db.query(Post).filter(
                Post.id == post_id
            ).first()
            
            if not post or not post.instagram_id:
                logger.error(f"Post {post_id} not found or missing Instagram ID")
                return 0
            
            # Fetch comments from Instagram
            comments_data = self.api.get_media_comments(
                post.instagram_id,
                limit=limit
            )
            
            comments_list = comments_data.get("data", [])
            synced_count = 0
            
            for ig_comment in comments_list:
                try:
                    # Check if comment exists
                    comment = self.db.query(Comment).filter(
                        Comment.instagram_id == ig_comment.get("id")
                    ).first()
                    
                    if comment and not update_existing:
                        continue
                    
                    if not comment:
                        comment = Comment(
                            post_id=post_id,
                            instagram_id=ig_comment.get("id")
                        )
                    
                    # Update comment data
                    comment.text = ig_comment.get("text", "")
                    
                    # Extract author info
                    author_info = ig_comment.get("from", {})
                    if isinstance(author_info, dict):
                        comment.author = author_info.get("username", "unknown")
                        comment.author_id = author_info.get("id")
                    else:
                        comment.author = "unknown"
                    
                    comment.likes_count = ig_comment.get("like_count", 0)
                    
                    # Parse timestamp
                    if ig_comment.get("timestamp"):
                        comment.timestamp = datetime.fromisoformat(
                            ig_comment["timestamp"].replace("Z", "+00:00")
                        )
                    
                    comment.updated_at = datetime.utcnow()
                    
                    self.db.add(comment)
                    synced_count += 1
                    
                except Exception as e:
                    logger.error(f"Error syncing comment: {e}")
                    continue
            
            self.db.commit()
            
            logger.info(
                f"✅ Synced {synced_count} comments for post {post.instagram_id}"
            )
            
            return synced_count
            
        except Exception as e:
            logger.error(f"Error syncing comments: {e}")
            return 0
    
    # ========================================================================
    # COMPLETE SYNC
    # ========================================================================
    
    def sync_complete_influencer(
        self,
        user_id: str,
        posts_limit: int = 10,
        comments_per_post: int = 20
    ) -> Dict:
        """
        Complete sync: profile + media + comments
        
        Args:
            user_id: Instagram user ID
            posts_limit: Number of posts to sync
            comments_per_post: Comments per post
            
        Returns:
            Sync result dict
        """
        try:
            result = {
                "success": False,
                "influencer": None,
                "posts_synced": 0,
                "comments_synced": 0,
                "total_items": 0,
                "error": None
            }
            
            # Step 1: Sync profile
            logger.info(f"🔄 Syncing profile for user {user_id}...")
            influencer = self.sync_influencer_profile(user_id)
            
            if not influencer:
                result["error"] = "Could not sync profile"
                return result
            
            result["influencer"] = {
                "id": influencer.id,
                "username": influencer.username,
                "followers": influencer.followers,
                "following": influencer.following
            }
            
            # Step 2: Sync media
            logger.info(f"🔄 Syncing {posts_limit} posts...")
            posts_synced = self.sync_influencer_media(
                influencer.id,
                limit=posts_limit
            )
            result["posts_synced"] = posts_synced
            
            # Step 3: Sync comments
            if posts_synced > 0:
                logger.info(f"🔄 Syncing comments...")
                comments_synced = 0
                
                posts = self.db.query(Post).filter(
                    Post.influencer_id == influencer.id
                ).limit(5).all()
                
                for post in posts:
                    comments_synced += self.sync_media_comments(
                        post.id,
                        limit=comments_per_post
                    )
                
                result["comments_synced"] = comments_synced
            
            result["total_items"] = posts_synced + result["comments_synced"]
            result["success"] = True
            
            logger.info(f"✅ Complete sync finished for {influencer.username}")
            
            return result
            
        except Exception as e:
            logger.error(f"Error in complete sync: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    # ========================================================================
    # BULK SYNC
    # ========================================================================
    
    def sync_multiple_influencers(
        self,
        user_ids: List[str],
        posts_limit: int = 10
    ) -> Dict:
        """
        Sync multiple influencers
        
        Args:
            user_ids: List of Instagram user IDs
            posts_limit: Posts per influencer
            
        Returns:
            Summary of sync results
        """
        results = {
            "total": len(user_ids),
            "successful": 0,
            "failed": 0,
            "details": []
        }
        
        for user_id in user_ids:
            try:
                result = self.sync_complete_influencer(user_id, posts_limit)
                results["details"].append(result)
                
                if result["success"]:
                    results["successful"] += 1
                else:
                    results["failed"] += 1
                    
            except Exception as e:
                logger.error(f"Failed to sync {user_id}: {e}")
                results["failed"] += 1
                results["details"].append({"user_id": user_id, "error": str(e)})
        
        logger.info(
            f"✅ Bulk sync completed: {results['successful']}/{results['total']} successful"
        )
        
        return results
    
    # ========================================================================
    # UPDATE OUTDATED
    # ========================================================================
    
    def update_outdated_influencers(
        self,
        hours_threshold: int = 24
    ) -> int:
        """
        Update influencers not synced in the last N hours
        
        Args:
            hours_threshold: Hours since last sync
            
        Returns:
            Number of influencers updated
        """
        try:
            threshold = datetime.utcnow() - timedelta(hours=hours_threshold)
            
            outdated = self.db.query(Influencer).filter(
                (Influencer.last_synced < threshold) |
                (Influencer.last_synced.is_(None))
            ).all()
            
            logger.info(f"Found {len(outdated)} outdated influencers")
            
            updated_count = 0
            for influencer in outdated:
                if influencer.instagram_id:
                    result = self.sync_complete_influencer(
                        influencer.instagram_id,
                        posts_limit=5
                    )
                    
                    if result["success"]:
                        updated_count += 1
            
            logger.info(f"✅ Updated {updated_count} influencers")
            
            return updated_count
            
        except Exception as e:
            logger.error(f"Error updating outdated influencers: {e}")
            return 0

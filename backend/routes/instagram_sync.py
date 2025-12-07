"""
Instagram Real Data Sync Routes
Endpoints for synchronizing real Instagram data
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
import logging

from backend.database.database import get_db
from backend.database.models import Influencer, Post, Comment
from backend.services.instagram_data_sync import InstagramDataSync
from backend.routes.auth import get_current_active_user
from backend.monitoring import record_analysis

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/instagram", tags=["Instagram Real Data"])


# ============================================================================
# VALIDATION ENDPOINT
# ============================================================================

@router.post("/validate-token")
async def validate_instagram_token(
    current_user = Depends(get_current_active_user)
):
    """
    Validate Instagram API credentials
    
    Returns:
        Dictionary with validation status
    """
    try:
        from backend.services.instagram_api import InstagramGraphAPI
        from backend.config import settings
        
        api = InstagramGraphAPI(access_token=settings.INSTAGRAM_ACCESS_TOKEN)
        
        # Simple validation: test API access with /me endpoint
        url = f"{api.base_url}/me?access_token={api.access_token}"
        response = api.session.get(url, timeout=10)
        
        if response.status_code == 200:
            user_data = response.json()
            return {
                "status": "success",
                "token_valid": True,
                "message": "Token is valid",
                "user_id": user_data.get("id"),
                "name": user_data.get("name")
            }
        else:
            return {
                "status": "success",
                "token_valid": False,
                "message": f"Token validation failed: {response.status_code}",
                "error_detail": response.json() if response.text else "No details"
            }
    except Exception as e:
        logger.error(f"Token validation error: {e}")
        return {
            "status": "success",
            "token_valid": False,
            "message": f"Token is invalid or expired: {str(e)}",
            "error": type(e).__name__
        }


# ============================================================================
# SYNC ENDPOINTS
# ============================================================================

@router.post("/sync/{user_id}")
async def sync_influencer(
    user_id: str,
    posts_limit: int = 10,
    comments_per_post: int = 20,
    current_user = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Sync complete influencer data from Instagram
    
    Args:
        user_id: Instagram user ID
        posts_limit: Number of posts to sync
        comments_per_post: Comments per post
        current_user: Authenticated user
        db: Database session
        
    Returns:
        Sync result
    """
    try:
        logger.info(f"🔄 Starting Instagram sync for user {user_id}")
        
        sync_service = InstagramDataSync(db)
        result = sync_service.sync_complete_influencer(
            user_id,
            posts_limit=posts_limit,
            comments_per_post=comments_per_post
        )
        
        if result.get("success"):
            # Record metrics
            record_analysis(
                analysis_type="instagram_sync",
                success=True,
                duration=0
            )
            
            return {
                "status": "success",
                "message": f"Successfully synced influencer data",
                "data": result
            }
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to sync")
            )
    
    except Exception as e:
        logger.error(f"Error syncing influencer: {e}")
        record_analysis(
            analysis_type="instagram_sync",
            success=False,
            duration=0
        )
        raise HTTPException(
            status_code=500,
            detail=f"Sync error: {str(e)}"
        )


@router.post("/sync-batch")
async def sync_multiple_influencers(
    user_ids: List[str],
    posts_limit: int = 10,
    current_user = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Sync multiple influencers in batch
    
    Args:
        user_ids: List of Instagram user IDs
        posts_limit: Posts per influencer
        current_user: Authenticated user
        db: Database session
        
    Returns:
        Batch sync results
    """
    try:
        logger.info(f"🔄 Starting batch sync for {len(user_ids)} users")
        
        sync_service = InstagramDataSync(db)
        result = sync_service.sync_multiple_influencers(
            user_ids,
            posts_limit=posts_limit
        )
        
        return {
            "status": "success",
            "message": f"Batch sync completed",
            "summary": {
                "total": result["total"],
                "successful": result["successful"],
                "failed": result["failed"]
            },
            "details": result["details"]
        }
    
    except Exception as e:
        logger.error(f"Error in batch sync: {e}")
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


@router.post("/update-outdated")
async def update_outdated_influencers(
    hours_threshold: int = 24,
    current_user = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Update influencers that haven't been synced recently
    
    Args:
        hours_threshold: Hours since last sync
        current_user: Authenticated user
        db: Database session
        
    Returns:
        Update result
    """
    try:
        sync_service = InstagramDataSync(db)
        updated_count = sync_service.update_outdated_influencers(hours_threshold)
        
        return {
            "status": "success",
            "message": f"Updated {updated_count} influencers",
            "updated_count": updated_count
        }
    
    except Exception as e:
        logger.error(f"Error updating outdated influencers: {e}")
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# ============================================================================
# DATA RETRIEVAL ENDPOINTS
# ============================================================================

@router.get("/influencer/{username}/real-data")
async def get_influencer_real_data(
    username: str,
    include_comments: bool = True,
    current_user = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get synced real Instagram data for an influencer
    
    Args:
        username: Instagram username (without @)
        include_comments: Include comments in response
        current_user: Authenticated user
        db: Database session
        
    Returns:
        Influencer data with posts and comments
    """
    try:
        # Find influencer
        influencer = db.query(Influencer).filter(
            Influencer.username == username
        ).first()
        
        if not influencer:
            raise HTTPException(
                status_code=404,
                detail=f"Influencer {username} not found"
            )
        
        # Get posts
        posts = db.query(Post).filter(
            Post.influencer_id == influencer.id
        ).order_by(Post.timestamp.desc()).all()
        
        # Build response
        posts_data = []
        for post in posts:
            post_dict = {
                "id": post.id,
                "caption": post.caption[:100] + "..." if post.caption and len(post.caption) > 100 else post.caption,
                "likes": post.likes_count,
                "comments_count": post.comments_count,
                "views": post.views_count,
                "type": post.media_type,
                "timestamp": post.timestamp.isoformat() if post.timestamp else None,
                "media_url": post.media_url
            }
            
            # Include comments if requested
            if include_comments:
                comments = db.query(Comment).filter(
                    Comment.post_id == post.id
                ).limit(10).all()
                
                post_dict["comments"] = [
                    {
                        "author": c.author,
                        "text": c.text[:200] + "..." if len(c.text) > 200 else c.text,
                        "likes": c.likes_count,
                        "timestamp": c.timestamp.isoformat() if c.timestamp else None
                    }
                    for c in comments
                ]
            
            posts_data.append(post_dict)
        
        return {
            "status": "success",
            "influencer": {
                "id": influencer.id,
                "username": influencer.username,
                "followers": influencer.followers,
                "following": influencer.following,
                "bio": influencer.bio,
                "is_verified": influencer.is_verified,
                "last_synced": influencer.last_synced.isoformat() if influencer.last_synced else None
            },
            "stats": {
                "total_posts": len(posts),
                "total_comments": db.query(Comment).join(Post).filter(
                    Post.influencer_id == influencer.id
                ).count()
            },
            "posts": posts_data[:20]  # Limit to first 20
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching influencer data: {e}")
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


@router.get("/influencer/{username}/sync-status")
async def get_sync_status(
    username: str,
    current_user = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """
    Get synchronization status for an influencer
    
    Args:
        username: Instagram username
        current_user: Authenticated user
        db: Database session
        
    Returns:
        Sync status information
    """
    try:
        influencer = db.query(Influencer).filter(
            Influencer.username == username
        ).first()
        
        if not influencer:
            raise HTTPException(
                status_code=404,
                detail=f"Influencer not found"
            )
        
        posts_count = db.query(Post).filter(
            Post.influencer_id == influencer.id
        ).count()
        
        comments_count = db.query(Comment).join(Post).filter(
            Post.influencer_id == influencer.id
        ).count()
        
        return {
            "status": "success",
            "sync_status": {
                "username": influencer.username,
                "status": influencer.sync_status,
                "last_synced": influencer.last_synced.isoformat() if influencer.last_synced else None,
                "data_in_db": {
                    "posts": posts_count,
                    "comments": comments_count
                },
                "instagram_id": influencer.instagram_id
            }
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting sync status: {e}")
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

"""Blog posts router."""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional
from uuid import UUID
from math import ceil

from app.database import get_db
from app.models.user import User, UserRole
from app.models.post import PostStatus
from app.schemas.post import (
    PostCreate,
    PostUpdate,
    PostResponse,
    PostListResponse,
    PostListItem,
    PostPublish
)
from app.services.post_service import post_service
from app.utils.security import get_current_user, require_role, get_optional_user

router = APIRouter()


@router.get("/", response_model=PostListResponse)
async def list_posts(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    status: Optional[PostStatus] = Query(None, description="Filter by status"),
    author_id: Optional[UUID] = Query(None, description="Filter by author"),
    tag: Optional[str] = Query(None, description="Filter by tag slug"),
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user)
):
    """
    List blog posts with pagination and filtering.

    Public endpoint - returns only published posts for unauthenticated users.
    Authenticated authors/admins can see drafts.

    Args:
        page: Page number (1-indexed)
        page_size: Number of posts per page
        status: Filter by post status
        author_id: Filter by author UUID
        tag: Filter by tag slug
        db: Database session
        current_user: Optional authenticated user

    Returns:
        PostListResponse with paginated posts
    """
    # Determine if user can see non-published posts
    published_only = True
    if current_user and current_user.role in [UserRole.AUTHOR, UserRole.ADMIN]:
        published_only = False

    # Get posts
    posts, total = post_service.list_posts(
        db=db,
        page=page,
        page_size=page_size,
        status=status,
        author_id=author_id,
        tag_slug=tag,
        published_only=published_only
    )

    # Convert to response format
    post_items = [PostListItem.model_validate(post) for post in posts]

    return PostListResponse(
        posts=post_items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=ceil(total / page_size) if total > 0 else 0
    )


@router.get("/{slug}", response_model=PostResponse)
async def get_post(
    slug: str,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user)
):
    """
    Get a single post by slug.

    Args:
        slug: Post slug
        db: Database session
        current_user: Optional authenticated user

    Returns:
        PostResponse with full post details

    Raises:
        HTTPException: If post not found or unauthorized
    """
    post = post_service.get_post_by_slug(db, slug, increment_views=True)

    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )

    # Check if user can view non-published posts
    if post.status != PostStatus.PUBLISHED:
        if not current_user or (
            current_user.role == UserRole.READER and
            current_user.id != post.author_id
        ):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Post not found"
            )

    return PostResponse.model_validate(post)


@router.post("/", response_model=PostResponse, status_code=status.HTTP_201_CREATED)
async def create_post(
    post_data: PostCreate,
    current_user: User = Depends(require_role(UserRole.AUTHOR)),
    db: Session = Depends(get_db)
):
    """
    Create a new blog post.

    Requires AUTHOR or ADMIN role.

    Args:
        post_data: Post creation data
        current_user: Authenticated user with AUTHOR+ role
        db: Database session

    Returns:
        PostResponse with created post

    Raises:
        HTTPException: If slug already exists
    """
    post = post_service.create_post(db, post_data, current_user)
    return PostResponse.model_validate(post)


@router.put("/{post_id}", response_model=PostResponse)
async def update_post(
    post_id: UUID,
    post_data: PostUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update an existing post.

    Authors can only update their own posts. Admins can update any post.

    Args:
        post_id: Post UUID
        post_data: Update data
        current_user: Authenticated user
        db: Database session

    Returns:
        PostResponse with updated post

    Raises:
        HTTPException: If post not found or unauthorized
    """
    post = post_service.get_post_by_id(db, post_id)

    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )

    # Check permissions
    if current_user.role != UserRole.ADMIN and post.author_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this post"
        )

    updated_post = post_service.update_post(db, post, post_data)
    return PostResponse.model_validate(updated_post)


@router.delete("/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_post(
    post_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Delete a post.

    Authors can only delete their own posts. Admins can delete any post.

    Args:
        post_id: Post UUID
        current_user: Authenticated user
        db: Database session

    Raises:
        HTTPException: If post not found or unauthorized
    """
    post = post_service.get_post_by_id(db, post_id)

    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )

    # Check permissions
    if current_user.role != UserRole.ADMIN and post.author_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this post"
        )

    post_service.delete_post(db, post)


@router.patch("/{post_id}/publish", response_model=PostResponse)
async def publish_post(
    post_id: UUID,
    publish_data: PostPublish,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Publish or unpublish a post.

    Authors can only publish their own posts. Admins can publish any post.

    Args:
        post_id: Post UUID
        publish_data: Publish action data
        current_user: Authenticated user
        db: Database session

    Returns:
        PostResponse with updated post

    Raises:
        HTTPException: If post not found or unauthorized
    """
    post = post_service.get_post_by_id(db, post_id)

    if not post:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Post not found"
        )

    # Check permissions
    if current_user.role != UserRole.ADMIN and post.author_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to publish this post"
        )

    if publish_data.publish:
        updated_post = post_service.publish_post(db, post)
    else:
        updated_post = post_service.archive_post(db, post)

    return PostResponse.model_validate(updated_post)

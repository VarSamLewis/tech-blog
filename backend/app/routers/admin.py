"""Admin router for managing users, posts, and system monitoring."""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from uuid import UUID
from math import ceil

from app.database import get_db
from app.models.user import User, UserRole
from app.schemas.user import UserResponse, UserUpdate
from app.schemas.post import PostListResponse, PostListItem
from app.schemas.code import ExecutionLogResponse
from app.services.post_service import post_service
from app.services.execution_service import execution_service
from app.utils.security import require_role

router = APIRouter()


@router.get("/users", response_model=List[UserResponse])
async def list_all_users(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    current_user: User = Depends(require_role(UserRole.ADMIN)),
    db: Session = Depends(get_db)
):
    """
    List all users in the system.

    Admin only endpoint.

    Args:
        page: Page number
        page_size: Items per page
        current_user: Admin user
        db: Database session

    Returns:
        List of UserResponse objects
    """
    users = db.query(User).offset((page - 1) * page_size).limit(page_size).all()
    return [UserResponse.model_validate(user) for user in users]


@router.get("/users/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: UUID,
    current_user: User = Depends(require_role(UserRole.ADMIN)),
    db: Session = Depends(get_db)
):
    """
    Get a specific user by ID.

    Admin only endpoint.

    Args:
        user_id: User UUID
        current_user: Admin user
        db: Database session

    Returns:
        UserResponse

    Raises:
        HTTPException: If user not found
    """
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    return UserResponse.model_validate(user)


@router.patch("/users/{user_id}", response_model=UserResponse)
async def update_user_role(
    user_id: UUID,
    user_data: UserUpdate,
    current_user: User = Depends(require_role(UserRole.ADMIN)),
    db: Session = Depends(get_db)
):
    """
    Update user information (typically role changes).

    Admin only endpoint.

    Args:
        user_id: User UUID
        user_data: Update data
        current_user: Admin user
        db: Database session

    Returns:
        Updated UserResponse

    Raises:
        HTTPException: If user not found
    """
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Update fields
    update_data = user_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(user, field, value)

    db.commit()
    db.refresh(user)

    return UserResponse.model_validate(user)


@router.get("/posts", response_model=PostListResponse)
async def list_all_posts(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: Optional[str] = Query(None),
    current_user: User = Depends(require_role(UserRole.ADMIN)),
    db: Session = Depends(get_db)
):
    """
    List all posts including drafts and archived.

    Admin only endpoint.

    Args:
        page: Page number
        page_size: Items per page
        status: Optional status filter
        current_user: Admin user
        db: Database session

    Returns:
        PostListResponse with all posts
    """
    posts, total = post_service.list_posts(
        db=db,
        page=page,
        page_size=page_size,
        status=status,
        published_only=False  # Show all posts
    )

    post_items = [PostListItem.model_validate(post) for post in posts]

    return PostListResponse(
        posts=post_items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=ceil(total / page_size) if total > 0 else 0
    )


@router.get("/executions", response_model=List[ExecutionLogResponse])
async def list_all_executions(
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    user_id: Optional[UUID] = Query(None, description="Filter by user"),
    current_user: User = Depends(require_role(UserRole.ADMIN)),
    db: Session = Depends(get_db)
):
    """
    List all code execution logs.

    Admin only endpoint for monitoring and security.

    Args:
        page: Page number
        page_size: Items per page
        user_id: Optional user filter
        current_user: Admin user
        db: Database session

    Returns:
        List of ExecutionLogResponse objects
    """
    logs, total = await execution_service.get_execution_history(
        db=db,
        user_id=user_id,
        page=page,
        page_size=page_size
    )

    return [ExecutionLogResponse.model_validate(log) for log in logs]


@router.get("/stats")
async def get_system_stats(
    current_user: User = Depends(require_role(UserRole.ADMIN)),
    db: Session = Depends(get_db)
):
    """
    Get system statistics.

    Admin only endpoint.

    Args:
        current_user: Admin user
        db: Database session

    Returns:
        Dict with system statistics
    """
    from app.models.post import Post
    from app.models.execution_log import ExecutionLog
    from sqlalchemy import func

    # Count users by role
    user_counts = db.query(
        User.role,
        func.count(User.id)
    ).group_by(User.role).all()

    # Count posts by status
    post_counts = db.query(
        Post.status,
        func.count(Post.id)
    ).group_by(Post.status).all()

    # Count executions
    total_executions = db.query(func.count(ExecutionLog.id)).scalar()

    # Execution stats by status
    execution_counts = db.query(
        ExecutionLog.status,
        func.count(ExecutionLog.id)
    ).group_by(ExecutionLog.status).all()

    return {
        "users": {
            "by_role": {role.value: count for role, count in user_counts},
            "total": db.query(func.count(User.id)).scalar()
        },
        "posts": {
            "by_status": {status.value: count for status, count in post_counts},
            "total": db.query(func.count(Post.id)).scalar()
        },
        "executions": {
            "by_status": {status.value: count for status, count in execution_counts},
            "total": total_executions
        }
    }


@router.get("/status")
async def admin_status(
    current_user: User = Depends(require_role(UserRole.ADMIN))
):
    """
    Check admin service status.

    Args:
        current_user: Admin user

    Returns:
        Dict with status information
    """
    return {
        "status": "ok",
        "admin_panel": "active",
        "admin_user": current_user.email
    }

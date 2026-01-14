"""Post management service."""
from datetime import datetime
from typing import List, Optional, Tuple
from uuid import UUID
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import desc, func
from fastapi import HTTPException, status

from app.models.post import Post, Tag, PostStatus
from app.models.user import User
from app.schemas.post import PostCreate, PostUpdate


class PostService:
    """Service for managing blog posts."""

    @staticmethod
    def create_post(
        db: Session,
        post_data: PostCreate,
        author: User
    ) -> Post:
        """
        Create a new blog post.

        Args:
            db: Database session
            post_data: Post creation data
            author: User creating the post

        Returns:
            Created Post object

        Raises:
            HTTPException: If slug already exists
        """
        # Check if slug already exists
        existing = db.query(Post).filter(Post.slug == post_data.slug).first()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Post with slug '{post_data.slug}' already exists"
            )

        # Create post
        post = Post(
            author_id=author.id,
            title=post_data.title,
            slug=post_data.slug,
            content=post_data.content,
            excerpt=post_data.excerpt,
            status=post_data.status,
        )

        db.add(post)

        # Add tags if provided
        if post_data.tag_ids:
            tags = db.query(Tag).filter(Tag.id.in_(post_data.tag_ids)).all()
            post.tags = tags

        db.commit()
        db.refresh(post)

        return post

    @staticmethod
    def get_post_by_id(
        db: Session,
        post_id: UUID,
        increment_views: bool = False
    ) -> Optional[Post]:
        """
        Get a post by ID.

        Args:
            db: Database session
            post_id: Post UUID
            increment_views: Whether to increment view count

        Returns:
            Post object or None if not found
        """
        post = db.query(Post).options(
            joinedload(Post.author),
            joinedload(Post.tags),
            joinedload(Post.code_snippets)
        ).filter(Post.id == post_id).first()

        if post and increment_views:
            post.view_count += 1
            db.commit()

        return post

    @staticmethod
    def get_post_by_slug(
        db: Session,
        slug: str,
        increment_views: bool = False
    ) -> Optional[Post]:
        """
        Get a post by slug.

        Args:
            db: Database session
            slug: Post slug
            increment_views: Whether to increment view count

        Returns:
            Post object or None if not found
        """
        post = db.query(Post).options(
            joinedload(Post.author),
            joinedload(Post.tags),
            joinedload(Post.code_snippets)
        ).filter(Post.slug == slug).first()

        if post and increment_views:
            post.view_count += 1
            db.commit()

        return post

    @staticmethod
    def list_posts(
        db: Session,
        page: int = 1,
        page_size: int = 10,
        status: Optional[PostStatus] = None,
        author_id: Optional[UUID] = None,
        tag_slug: Optional[str] = None,
        published_only: bool = True
    ) -> Tuple[List[Post], int]:
        """
        List posts with pagination and filtering.

        Args:
            db: Database session
            page: Page number (1-indexed)
            page_size: Number of posts per page
            status: Filter by post status
            author_id: Filter by author
            tag_slug: Filter by tag slug
            published_only: Only return published posts (default True)

        Returns:
            Tuple of (list of posts, total count)
        """
        query = db.query(Post).options(
            joinedload(Post.author),
            joinedload(Post.tags)
        )

        # Apply filters
        if published_only and status is None:
            query = query.filter(Post.status == PostStatus.PUBLISHED)
        elif status is not None:
            query = query.filter(Post.status == status)

        if author_id:
            query = query.filter(Post.author_id == author_id)

        if tag_slug:
            query = query.join(Post.tags).filter(Tag.slug == tag_slug)

        # Get total count
        total = query.count()

        # Apply pagination and ordering
        posts = query.order_by(
            desc(Post.published_at),
            desc(Post.created_at)
        ).offset((page - 1) * page_size).limit(page_size).all()

        return posts, total

    @staticmethod
    def update_post(
        db: Session,
        post: Post,
        post_data: PostUpdate
    ) -> Post:
        """
        Update an existing post.

        Args:
            db: Database session
            post: Post to update
            post_data: Update data

        Returns:
            Updated Post object

        Raises:
            HTTPException: If slug already exists
        """
        # Check slug uniqueness if being changed
        if post_data.slug and post_data.slug != post.slug:
            existing = db.query(Post).filter(Post.slug == post_data.slug).first()
            if existing:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Post with slug '{post_data.slug}' already exists"
                )

        # Update fields
        update_data = post_data.model_dump(exclude_unset=True, exclude={"tag_ids"})
        for field, value in update_data.items():
            setattr(post, field, value)

        # Update tags if provided
        if post_data.tag_ids is not None:
            tags = db.query(Tag).filter(Tag.id.in_(post_data.tag_ids)).all()
            post.tags = tags

        post.updated_at = datetime.utcnow()

        db.commit()
        db.refresh(post)

        return post

    @staticmethod
    def delete_post(db: Session, post: Post) -> None:
        """
        Delete a post.

        Args:
            db: Database session
            post: Post to delete
        """
        db.delete(post)
        db.commit()

    @staticmethod
    def publish_post(db: Session, post: Post) -> Post:
        """
        Publish a draft post.

        Args:
            db: Database session
            post: Post to publish

        Returns:
            Updated Post object

        Raises:
            HTTPException: If post is already published
        """
        if post.status == PostStatus.PUBLISHED:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Post is already published"
            )

        post.status = PostStatus.PUBLISHED
        post.published_at = datetime.utcnow()
        post.updated_at = datetime.utcnow()

        db.commit()
        db.refresh(post)

        return post

    @staticmethod
    def archive_post(db: Session, post: Post) -> Post:
        """
        Archive a post.

        Args:
            db: Database session
            post: Post to archive

        Returns:
            Updated Post object
        """
        post.status = PostStatus.ARCHIVED
        post.updated_at = datetime.utcnow()

        db.commit()
        db.refresh(post)

        return post


class TagService:
    """Service for managing tags."""

    @staticmethod
    def create_tag(db: Session, name: str, slug: str) -> Tag:
        """
        Create a new tag.

        Args:
            db: Database session
            name: Tag name
            slug: Tag slug

        Returns:
            Created Tag object

        Raises:
            HTTPException: If tag with slug already exists
        """
        existing = db.query(Tag).filter(
            (Tag.slug == slug) | (Tag.name == name)
        ).first()

        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Tag with name or slug already exists"
            )

        tag = Tag(name=name, slug=slug)
        db.add(tag)
        db.commit()
        db.refresh(tag)

        return tag

    @staticmethod
    def get_or_create_tag(db: Session, name: str, slug: str) -> Tag:
        """
        Get existing tag or create new one.

        Args:
            db: Database session
            name: Tag name
            slug: Tag slug

        Returns:
            Tag object
        """
        tag = db.query(Tag).filter(Tag.slug == slug).first()
        if not tag:
            tag = Tag(name=name, slug=slug)
            db.add(tag)
            db.commit()
            db.refresh(tag)

        return tag

    @staticmethod
    def list_tags(db: Session) -> List[Tag]:
        """
        List all tags.

        Args:
            db: Database session

        Returns:
            List of Tag objects
        """
        return db.query(Tag).order_by(Tag.name).all()

    @staticmethod
    def get_tag_by_slug(db: Session, slug: str) -> Optional[Tag]:
        """
        Get tag by slug.

        Args:
            db: Database session
            slug: Tag slug

        Returns:
            Tag object or None if not found
        """
        return db.query(Tag).filter(Tag.slug == slug).first()


# Service instances
post_service = PostService()
tag_service = TagService()

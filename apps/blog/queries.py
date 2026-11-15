from datetime import timedelta
from typing import Any
from django.db.models import QuerySet, Count, Q, Min, Max
from django.utils import timezone
from django.contrib.auth import get_user_model
from apps.blog.models import Category, Tag, Post, Comment

User = get_user_model()


def categories_by_name() -> QuerySet[Category]:
    return Category.objects.order_by("name")


def published_posts() -> QuerySet[Post]:
    return Post.objects.filter(status=Post.Status.PUBLISHED).order_by("-created_at")


def post_by_slug(slug: str) -> Post | None:
    return Post.objects.filter(slug=slug).first()


def active_users_count() -> int:
    return User.objects.filter(is_active=True, is_staff=False).count()


def has_drafts() -> bool:
    return Post.objects.filter(status=Post.Status.DRAFT).exists()


def posts_without_category() -> QuerySet[Post]:
    return Post.objects.filter(category__isnull=True)


def author_published_posts(email: str) -> QuerySet[Post]:
    return Post.objects.filter(status=Post.Status.PUBLISHED, author__email__iexact=email)


def search_posts(text: str) -> QuerySet[Post]:
    return Post.objects.filter(Q(title__icontains=text) | Q(body__icontains=text))


def posts_stats() -> dict[str, Any]:
    return Post.objects.aggregate(
        total=Count("id"),
        published=Count("id", filter=Q(status=Post.Status.PUBLISHED)),
        drafts=Count("id", filter=Q(status=Post.Status.DRAFT)),
        first_post_at=Min("created_at"),
        last_post_at=Max("created_at"),
    )


def categories_with_post_count() -> QuerySet[Category]:
    return Category.objects.annotate(post_count=Count("post")).order_by("-post_count", "name")


QUERIES = {
    1: categories_by_name,
    2: published_posts,
    4: lambda: post_by_slug("post-1"),
    5: active_users_count,
    6: has_drafts,
    10: posts_without_category,
    15: lambda: author_published_posts("admin@example.com"),
    22: lambda: search_posts("Post"),
    29: posts_stats,
    31: categories_with_post_count,
}
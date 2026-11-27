from django.core.cache import cache
from django.db.models import Count, Q
from django.http import Http404
from django.shortcuts import get_object_or_404
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response

from apps.blog.models import Category, Comment, Post, Tag
from apps.blog.permissions import IsPostAuthorOrStaffDelete
from apps.blog.serializers import (
    CategorySerializer,
    CommentCreateSerializer,
    CommentSerializer,
    PostDetailSerializer,
    PostListSerializer,
    PostWriteSerializer,
    TagSerializer,
)
from apps.blog.tasks import send_new_comment_email
from settings.conf import (
    CACHE_TTL_SECONDS,
    CATEGORIES_CACHE_KEY,
    POSTS_PAGE_SIZE,
    TAGS_CACHE_KEY,
)


class PostPagination(PageNumberPagination):

    page_size = POSTS_PAGE_SIZE


class CategoryViewSet(viewsets.ViewSet):

    permission_classes = [AllowAny]

    def list(self, request: Request) -> Response:
        cached_data = cache.get(CATEGORIES_CACHE_KEY)
        if cached_data is not None:
            return Response(cached_data, status=status.HTTP_200_OK)

        categories = Category.objects.order_by("name")
        data = CategorySerializer(categories, many=True).data
        cache.set(CATEGORIES_CACHE_KEY, data, timeout=CACHE_TTL_SECONDS)
        return Response(data, status=status.HTTP_200_OK)


class TagViewSet(viewsets.ViewSet):

    permission_classes = [AllowAny]

    def list(self, request: Request) -> Response:
        cached_data = cache.get(TAGS_CACHE_KEY)
        if cached_data is not None:
            return Response(cached_data, status=status.HTTP_200_OK)

        tags = Tag.objects.order_by("name")
        data = TagSerializer(tags, many=True).data
        cache.set(TAGS_CACHE_KEY, data, timeout=CACHE_TTL_SECONDS)
        return Response(data, status=status.HTTP_200_OK)


class PostViewSet(viewsets.ViewSet):

    permission_classes = [IsPostAuthorOrStaffDelete]

    def get_permissions(self):
        if self.action in ("create",):
            return [IsAuthenticated()]
        if self.action == "comments" and self.request.method == "POST":
            return [IsAuthenticated()]
        if self.action in ("partial_update", "destroy"):
            return [IsAuthenticated(), IsPostAuthorOrStaffDelete()]
        return [AllowAny()]

    def _get_posts_queryset(self):
        return (
            Post.objects.select_related("author", "category")
            .prefetch_related("tags")
            .annotate(
                comments_count=Count("comments", filter=Q(comments__is_approved=True))
                if hasattr(Comment, "is_approved")
                else Count("comments")
            )
            .order_by("-created_at", "-id")
        )

    def _get_post_for_view(self, request: Request, pk: str) -> Post:
        post = get_object_or_404(
            Post.objects.select_related("author", "category").prefetch_related("tags"),
            pk=pk,
        )
        if post.status != "published":
            if not request.user.is_authenticated or request.user.id != post.author_id:
                raise Http404("Not found.")
        return post

    def list(self, request: Request) -> Response:
        queryset = self._get_posts_queryset().filter(status="published")

        category_slug = request.query_params.get("category")
        if category_slug:
            queryset = queryset.filter(category__slug=category_slug)

        paginator = PostPagination()
        page = paginator.paginate_queryset(queryset, request, view=self)
        serializer = PostListSerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)

    def retrieve(self, request: Request, pk: str = None) -> Response:
        post = self._get_post_for_view(request, pk)
        serializer = PostDetailSerializer(post)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def create(self, request: Request) -> Response:
        serializer = PostWriteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        post = serializer.save(author=request.user)
        return Response(PostDetailSerializer(post).data, status=status.HTTP_201_CREATED)

    def partial_update(self, request: Request, pk: str = None) -> Response:
        post = self._get_post_for_view(request, pk)
        self.check_object_permissions(request, post)

        serializer = PostWriteSerializer(post, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        updated_post = serializer.save()
        return Response(PostDetailSerializer(updated_post).data, status=status.HTTP_200_OK)

    def destroy(self, request: Request, pk: str = None) -> Response:
        post = get_object_or_404(Post, pk=pk)
        if post.status != "published":
            if not request.user.is_authenticated or (
                request.user.id != post.author_id and not request.user.is_staff
            ):
                raise Http404("Not found.")

        self.check_object_permissions(request, post)
        post.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=["get", "post"], url_path="comments")
    def comments(self, request: Request, pk: str = None) -> Response:
        post = get_object_or_404(Post, pk=pk)
        if post.status != "published":
            raise Http404("Not found.")

        if request.method == "GET":
            comments_qs = (
                Comment.objects.filter(post=post)
                .select_related("author")
                .order_by("created_at", "id")
            )
            serializer = CommentSerializer(comments_qs, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)

        serializer = CommentCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        comment = Comment.objects.create(
            post=post,
            author=request.user,
            body=serializer.validated_data["body"],
        )
        send_new_comment_email.delay(comment.id)
        return Response(CommentSerializer(comment).data, status=status.HTTP_201_CREATED)
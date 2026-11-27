from django.contrib.auth import get_user_model
from django.utils.text import slugify
from rest_framework import serializers

from apps.blog.models import Category, Comment, Post, Tag


User = get_user_model()


class AuthorShortSerializer(serializers.ModelSerializer):

    class Meta:
        model = User
        fields = ("id", "first_name", "last_name")


class CategorySerializer(serializers.ModelSerializer):

    class Meta:
        model = Category
        fields = ("id", "name", "slug")


class TagSerializer(serializers.ModelSerializer):

    class Meta:
        model = Tag
        fields = ("id", "name", "slug")


class PostListSerializer(serializers.ModelSerializer):

    author = AuthorShortSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    comments_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Post
        fields = (
            "id",
            "title",
            "slug",
            "author",
            "category",
            "tags",
            "comments_count",
            "created_at",
        )


class PostDetailSerializer(serializers.ModelSerializer):

    author = AuthorShortSerializer(read_only=True)
    category = CategorySerializer(read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    comments_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Post
        fields = (
            "id",
            "title",
            "slug",
            "author",
            "category",
            "tags",
            "body",
            "status",
            "comments_count",
            "created_at",
            "updated_at",
        )


class PostWriteSerializer(serializers.ModelSerializer):

    category = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(),
        required=False,
        allow_null=True,
    )
    tags = serializers.PrimaryKeyRelatedField(
        queryset=Tag.objects.all(),
        many=True,
        required=False,
    )

    class Meta:
        model = Post
        fields = ("title", "body", "category", "tags", "status")

    def _generate_unique_slug(self, title: str) -> str:
        base_slug = slugify(title) or "post"
        slug = base_slug
        counter = 2
        while Post.objects.filter(slug=slug).exists():
            slug = f"{base_slug}-{counter}"
            counter += 1
        return slug

    def create(self, validated_data: dict) -> Post:
        tags = validated_data.pop("tags", [])
        author = validated_data["author"]
        title = validated_data["title"]
        slug = self._generate_unique_slug(title)

        post = Post.objects.create(
            author=author,
            slug=slug,
            **validated_data,
        )
        if tags:
            post.tags.set(tags)
        return post


class CommentSerializer(serializers.ModelSerializer):

    author = AuthorShortSerializer(read_only=True)

    class Meta:
        model = Comment
        fields = ("id", "author", "body", "created_at")
        read_only_fields = ("id", "author", "created_at")


class CommentCreateSerializer(serializers.ModelSerializer):
    

    class Meta:
        model = Comment
        fields = ("body",)
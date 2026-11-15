import random
from datetime import timedelta
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone
from apps.blog.models import Category, Comment, Post, Tag

User = get_user_model()


class Command(BaseCommand):
    help = "Seeds database with real dates."

    def add_arguments(self, parser):
        parser.add_argument("--clear", action="store_true")

    def handle(self, *args, **options):
        if options["clear"]:
            Comment.objects.all().delete()
            Post.objects.all().delete()
            Tag.objects.all().delete()
            Category.objects.all().delete()
            User.objects.filter(is_superuser=False).delete()

        users_data = [
            ("admin@example.com", "Admin", "User", True, True),
            ("active1@example.com", "Alice", "Smith", True, False),
            ("active2@example.com", "Mereke", "Maral", True, False),
            ("inactive1@example.com", "Charlie", "Brown", False, False),
        ]

        users = []
        for email, first, last, is_active, is_staff in users_data:
            user, created = User.objects.get_or_create(
                email=email,
                defaults={"first_name": first, "last_name": last, "is_active": is_active, "is_staff": is_staff},
            )
            if created:
                user.set_password("password123")
                user.save()
            users.append(user)

        categories = [Category(name=n, slug=n.lower()) for n in ["Python", "Databases", "Django"]]
        Category.objects.bulk_create(categories, ignore_conflicts=True)
        categories = list(Category.objects.all())

        tags = [Tag(name=n, slug=n.lower()) for n in ["Orm", "Api", "Async"]]
        Tag.objects.bulk_create(tags, ignore_conflicts=True)
        tags = list(Tag.objects.all())

        now = timezone.now()
        posts_to_create = []
        for i in range(50):
            created_at = now - timedelta(days=random.randint(0, 365))
            status = Post.Status.PUBLISHED if random.random() > 0.2 else Post.Status.DRAFT
            posts_to_create.append(
                Post(
                    title=f"Post {i+1}",
                    slug=f"post-{i+1}",
                    body=f"Content {i+1}",
                    status=status,
                    author=random.choice(users),
                    category=random.choice(categories) if random.random() > 0.1 else None,
                    created_at=created_at,
                    updated_at=created_at,
                )
            )

        created_posts = Post.objects.bulk_create(posts_to_create)

        updated_posts = []
        for post in created_posts:
            if random.random() < 0.3:
                post.updated_at = post.created_at + timedelta(days=random.randint(1, 30))
                if post.updated_at > now:
                    post.updated_at = now
                updated_posts.append(post)

        if updated_posts:
            Post.objects.bulk_update(updated_posts, ["updated_at"])

        for post in created_posts:
            assigned = random.sample(tags, k=random.randint(0, 2))
            if assigned:
                post.tags.set(assigned)

        comments_to_create = []
        for post in [p for p in created_posts if p.status == Post.Status.PUBLISHED]:
            for _ in range(random.randint(0, 3)):
                sec_offset = random.randint(0, int((now - post.created_at).total_seconds()) or 1)
                comments_to_create.append(
                    Comment(post=post, author=random.choice(users), body="Comment", created_at=post.created_at + timedelta(seconds=sec_offset))
                )

        Comment.objects.bulk_create(comments_to_create)
        self.stdout.write(self.style.SUCCESS("Seeded!"))
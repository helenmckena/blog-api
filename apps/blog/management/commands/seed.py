from datetime import timedelta
from typing import Any
from django.contrib.auth.hashers import make_password

from django.core.management.base import BaseCommand, CommandError
from django.text import slugify
from django.utils import timezone
from faker import Faker 


from apps.auths.models import User
from apps.blog.models import Category, Comment, Post, Tag


DEFAULT_USERS = 20
DEFAULT_POSTS = 100
DEFAULT_COMMENTS = 500
SEED_PASSWORD = "SecurePassword123!"

CATEGORIES = [
    "Python",
    "Django",
    "DevOps",
    "Databases",
    "Frontend",
    "Career",
    "Algorithms",
    "Architecture",
]

TAGS = [
    "orm",
    "api",
    "rest",
    "jwt",
    "async",
    "testing",
    "docker",
    "postgres",
    "redis",
    "admin",
    "security",
    "performance",
    "deployment",
    "websockets",
    "migrations",
    "views",
    "signals",
    "forms",
    "serializers",
    "celery"

]

class Command(BaseCommand):
    help = "Fill the database with fake data."

    def add_arguments(self, parser: Any) -> None:
        parser.add_argument("--users", type=int, default=DEFAULT_USERS, help="Number of users to create")
        parser.add_argument("--posts", type=int, default=DEFAULT_POSTS, help="Number of posts to create")
        parser.add_argument("--comments", type=int, default=DEFAULT_COMMENTS, help="Number of comments to create")
        parser.add_argument("--clear", action="store_true", help="Delete existing data before seeding")

    def handle(self, *args: Any, **options: Any) -> None:
        start_time = timezone.now()
        users_count: int = options["users"]
        posts_count: int = options["posts"]
        comments_count: int = options["comments"]
        clear: bool = options["clear"]

        if users_count < 0 or posts_count < 0 or comments_count < 0:
            raise CommandError("Arguments cannot be negative.")

        if clear:
            self.stdout.write("Clearing existing data...")
            Comment.objects.all().delete()
            Post.objects.all().delete()
            Tag.objects.all().delete()
            Category.objects.all().delete()
            User.objects.filter(is_superuser=False).delete()

        fake = Faker()

        existing_emails = set(User.objects.values_list("email", flat=True))
        users_to_create = []
        hashed_pwd = make_password(SEED_PASSWORD)

        while len(users_to_create) < users_count:
            first = fake.first_name()
            last = fake.last_name()
            email = f"{first.lower()}.{last.lower()}@example.com".replace("'", "")
            if email in existing_emails:
                email = f"{first.lower()}.{last.lower()}{len(users_to_create)}@example.com"
            existing_emails.add(email)

            is_act = fake.boolean(chance_of_getting_true=90)
            is_stf = fake.boolean(chance_of_getting_true=10)

            users_to_create.append(
                User(
                    email=email,
                    first_name=first,
                    last_name=last,
                    password=hashed_pwd,
                    is_active=is_act,
                    is_staff=is_stf,
                )
            )

        User.objects.bulk_create(users_to_create)
        created_users = list(User.objects.all())

        if not created_users and (posts_count > 0 or comments_count > 0):
            raise CommandError("Cannot create posts or comments without users.")

        existing_categories = {c.slug: c for c in Category.objects.all()}
        categories_to_create = []
        for cat_name in CATEGORIES:
            slug = slugify(cat_name)
            if slug not in existing_categories:
                categories_to_create.append(Category(name=cat_name, slug=slug))
        if categories_to_create:
            Category.objects.bulk_create(categories_to_create)
        all_categories = list(Category.objects.all())
existing_tags = {t.slug: t for t in Tag.objects.all()}
        tags_to_create = []
        for tag_name in TAGS:
            slug = slugify(tag_name)
            if slug not in existing_tags:
                tags_to_create.append(Tag(name=tag_name, slug=slug))
        if tags_to_create:
            Tag.objects.bulk_create(tags_to_create)
        all_tags = list(Tag.objects.all())

        published_users = [u for u in created_users if u.is_active]
        if posts_count > 0 and not published_users:
            raise CommandError("No active users available to author posts.")

        posts_to_create = []
        existing_post_slugs = set(Post.objects.values_list("slug", flat=True))

        for _ in range(posts_count):
            author = fake.random_element(published_users)
            title = fake.sentence(nb_words=6).rstrip(".")
            base_slug = slugify(title)
            slug = base_slug
            counter = 1
            while slug in existing_post_slugs:
                slug = f"{base_slug}-{counter}"
                counter += 1
            existing_post_slugs.add(slug)

            body = "\n\n".join(fake.paragraphs(nb=3))
            status = Post.Status.PUBLISHED if fake.boolean(chance_of_getting_true=70) else Post.Status.DRAFT
            category = fake.random_element(all_categories) if not fake.boolean(chance_of_getting_true=10) else None

            posts_to_create.append(
                Post(
                    author=author,
                    title=title,
                    slug=slug,
                    body=body,
                    category=category,
                    status=status,
                )
            )

        Post.objects.bulk_create(posts_to_create)
        created_posts = list(Post.objects.all())

        now = timezone.now()
        for post in created_posts:
            created_at = now - timedelta(days=fake.random_int(min=0, max=365))
            post.created_at = created_at
            if fake.boolean(chance_of_getting_true=30):
                post.updated_at = created_at + timedelta(days=fake.random_int(1, 30))
                if post.updated_at > now:
                    post.updated_at = now
            else:
                post.updated_at = created_at
        
        Post.objects.bulk_update(created_posts, ["created_at", "updated_at"])

        for post in created_posts:
            if all_tags:
                selected_tags = fake.random_elements(all_tags, length=fake.random_int(0, 5), unique=True)
                post.tags.set(selected_tags)

        published_posts = [p for p in created_posts if p.status == Post.Status.PUBLISHED]
        if comments_count > 0 and not published_posts:
            raise CommandError("Cannot create comments because there are no published posts.")

        comments_to_create = []
        for _ in range(comments_count):
            if not published_posts:
                break
            post = fake.random_element(published_posts)
            author = fake.random_element(created_users)
            body = fake.sentence(nb_words=10)
            
            comment = Comment(
                post=post,
                author=author,
                body=body,
            )
            comments_to_create.append(comment)

        if comments_to_create:
            Comment.objects.bulk_create(comments_to_create)

        elapsed = (timezone.now() - start_time).total_seconds()

        self.stdout.write(self.style.SUCCESS(f"Users:       {len(created_users)} created"))
        self.stdout.write(self.style.SUCCESS(f"Categories:   {len(all_categories)} created"))
        self.stdout.write(self.style.SUCCESS(f"Tags:        {len(all_tags)} created"))
        self.stdout.write(self.style.SUCCESS(f"Posts:      {len(created_posts)} created"))
        self.stdout.write(self.style.SUCCESS(f"Comments:  {len(comments_to_create)} created"))
        self.stdout.write(self.style.SUCCESS(f"Done in {elapsed:.2f} seconds"))

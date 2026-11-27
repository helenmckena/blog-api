from datetime import timedelta
from decouple import config


ACCESS_TOKEN_LIFETIME = timedelta(minutes=15)
REFRESH_TOKEN_LIFETIME = timedelta(days=1)

ACCESS_TOKEN_HEADER = "X-Access-Token"
REFRESH_TOKEN_HEADER = "X-Refresh-Token"

POSTS_PAGE_SIZE = 10
CACHE_TTL_SECONDS = 600
CATEGORIES_CACHE_KEY = "categories"
TAGS_CACHE_KEY = "tags"

BLOG_REDIS_URL = config("BLOG_REDIS_URL", default="redis://localhost:6379/0")
CELERY_BROKER_URL = BLOG_REDIS_URL
CELERY_RESULT_BACKEND = BLOG_REDIS_URL
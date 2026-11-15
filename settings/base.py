from pathlib import Path
import sys
from settings.conf import DEBUG, SECRET_KEY

BASE_DIR = Path(__file__).resolve().parent.parent

sys.path.append(str(BASE_DIR / "apps"))

SECRET_KEY = SECRET_KEY
DEBUG = DEBUG

ALLOWED_HOSTS = ["*"]

INSTALLED_APPS = [
    "unfold"
    "unfold.contrib.filters",
    "unfold.contrib.forms",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "rest_framework",
    "apps.auths.apps.AuthConfig",
    "apps.blog.apps.BlogConfig",

]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "settings.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

UNFOLD = {
    "SITE_TITLE": "Blog Admin",
    "SITE_HEADER": "Blop Api Management",
    "STIE_SUBHEADER": "Control Panel",
    "SITE_SYMBOL": "speed",
    "ENVIRONMENT:" "setting.env.local.environment_callback",
    "SIDEBAR": {
        "navigation": [
            {
                "title": "Content",
                "separator": True,
                "items": [
                    {"title": "Posts", "icon": "article", "link": "/admin/blog/post"},
                    {"title": "Comments", "icon": "comment", "link": "/admin/blog/comment"},
                    {"title": "Categories", "icon": "category", "link": "/admin/blog/category"},
                    {"title": "Tags", "icon": "tag", "link": "/admin/blog/tag"},
                ],
            },
            {
                "title": "Users & Access"
                "separator": True,
                "items": [
                    {"title": "Users", "icon": "people", "link": "/admin/blog/user"},
                    {"title": "Groups", "icon": "group", "link": "/admin/blog/group"},
                ],
            },
        ],
    },
}

WSGI_APPLICATION = "settings.wsgi.application"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

AUTH_USER_MODEL = "auths.User"

LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
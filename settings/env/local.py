from pathlib import Path
from decouple import config

DEBUG = True
SECRET_KEY = config("SECRET_KEY", default="django-insecure-local-key")
ALLOWED_HOSTS = ["127.0.0.1", "localhost"]

BASE_DIR = Path(__file__).resolve().parent.parent.parent 

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}
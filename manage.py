#!/usr/bin/env python
import os
import sys
from decouple import config


def main():
    current_path = os.path.dirname(os.path.abspath(__file__))
    apps_path = os.path.join(current_path, "apps")
    if apps_path not in sys.path:
        sys.path.insert(0, apps_path)

    env_id = config("BLOG_ENV_ID", default="local")
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", f"settings.env.{env_id}")
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
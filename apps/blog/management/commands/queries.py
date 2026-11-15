from django.core.management.base import BaseCommand, CommandError
from django.db import connection
from django.test.utils import CaptureQueriesContext
from apps.blog.queries import QUERIES


class Command(BaseCommand):
    help = "Runs ORM queries."

    def add_arguments(self, parser):
        parser.add_argument("--number", type=int)
        parser.add_argument("--sql", action="store_true")

    def handle(self, *args, **options):
        num = options.get("number")
        show_sql = options.get("sql")

        to_run = [num] if num else list(QUERIES.keys())

        for n in to_run:
            if n not in QUERIES:
                raise CommandError(f"Query #{n} not found.")
            
            func = QUERIES[n]
            with CaptureQueriesContext(connection) as context:
                res = func()
                if hasattr(res, "exists"):
                    list(res[:5])

            self.stdout.write(f"#{n} {func.__name__} — {len(context.captured_queries)} SQL query")
            if show_sql and context.captured_queries:
                for q in context.captured_queries:
                    self.stdout.write(self.style.NOTICE(q["sql"]))
            self.stdout.write(f"Result: {res}")
            self.stdout.write("-" * 30)
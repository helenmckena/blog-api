from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail

from apps.blog.models import Comment


@shared_task
def send_new_comment_email(comment_id: int) -> None:
    comment = (
        Comment.objects.select_related("author", "post", "post__author")
        .filter(pk=comment_id)
        .first()
    )
    if comment is None:
        return

    if comment.author_id == comment.post.author_id:
        return

    author_name = f"{comment.author.first_name} {comment.author.last_name}".strip() or comment.author.email
    subject = f'New comment on "{comment.post.title}"'
    message = f"{author_name} commented:\n\n{comment.body}"

    send_mail(
        subject=subject,
        message=message,
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[comment.post.author.email],
        fail_silently=False,
    )
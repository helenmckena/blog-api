rom django.contrib import admin
from unfold.admin import ModelAdmin, TabularInline
from unfold.decorators import display
from unfold.contrib.filters.admin import RangeDateTimeFilter, ChoicesDropdownFilter, RelatedDropdownFilter

from apps.blog.models import Category, Tag, Post, Comment


@admin.register(Category)
class CategoryAdmin(ModelAdmin):
    list_display = (
        "name",
        "slug",
    )
    prepopulated_fields = {
        "slug": ("name",)
    }
    search_fields = (
        "name",
    )
    

@admin.register(Tag)
class TagAdmin(ModelAdmin):
    list_display = (
        "name",
        "slug",
    )
    prepopulated_fields = {
        "slug": ("name",)
    }
    search_fields = (
        "name",
    )


class CommentInline(TabularInline):
    model = Comment
    extra = 0
    autocomplete_fields = ("author",)


@admin.register(Post)
class PostAdmin(ModelAdmin):
    list_display = (
        "title",
        "status_label",
        "category",
        "created_at"
    )
    list_filter = (
        ("status", ChoicesDropdownFilter),
        ("category", RelatedDropdownFilter),
        ("created_at", RangeDateTimeFilter),
    )
    prepopulated_fields = {
        "slug": ("title",)
    }
    search_fields = (
        "title",
        "body",
        "author__email"
    )
    autocomplete_fields = (
        "author",
        "category",
        "tags"
    )
    inlines = [CommentInline]
    list_filter_submit = True

    @display(description="Status", label={"published": "success", "draft": "warning"})
    def status_label(self, obj: Post) -> tuple[str, str]:
        return obj.status, obj.get_status_display()


@admin.register(Comment)
class CommentAdmin(ModelAdmin):
    list_display = (
        "post",
        "author",
        "body_preview",
        "created_at"
    )
    list_filter = (
        ("created_at", RangeDateTimeFilter),
    )
    search_fields = (
        "body",
        "post__title",
        "author__email"
    )
    autocomplete_fields = (
        "author",
        "post",
    )
    list_filter_submit = True

    @display(description="Body")
    def body_preview(self, obj: Comment) -> str:
        return obj.body[:50] + "..." if len(obj.body) > 50 else obj.body




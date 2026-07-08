from django.contrib import admin
from .models import Application, Comment, StatusHistory, TripPurpose
# Register your models here.
class ApplicationAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "purpose",
        "field",
        "email",
        "status",
        "importance",
        "start_date",
        "end_date",
        "created_date",
    )

    list_filter = (
        "status",
        "importance",
        "purpose",
    )

    search_fields = (
        "field",
        "description",
        "email",
        "purpose__name",
    )

    ordering = ("-created_date",)
admin.site.register(Application, ApplicationAdmin)


class CommentAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "parent_id",
        "text",
        "created_date",
    )

    search_fields = (
        "text",
        "parent_id__field",
    )

    list_filter = ("created_date",)
admin.site.register(Comment, CommentAdmin)
class StatusHistoryAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "parent_id",
        "prev",
        "new",
        "changed_date",
    )

    list_filter = (
        "prev",
        "new",
    )

    search_fields = (
        "parent_id__field",
    )
class TripPurposeAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "name",
    )

    search_fields = ("name",)
admin.site.register(TripPurpose, TripPurposeAdmin)
admin.site.register(StatusHistory, StatusHistoryAdmin)

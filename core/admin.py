
from django.contrib import admin
from .models import Profile, Question, Submission, Badge, UserBadge


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "total_points", "created_at")
    search_fields = ("user__username", "user__email")
    ordering = ("-total_points",)


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "difficulty",
        "points",
        "is_active",
        "created_at",
    )
    list_filter = ("difficulty", "is_active")
    search_fields = ("title", "description")
    list_editable = ("is_active", "points")
    ordering = ("-created_at",)


@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    list_display = (
        "student",
        "question",
        "is_correct",
        "points_awarded",
        "submitted_at",
    )
    list_filter = ("is_correct", "question__difficulty")
    search_fields = ("student__username", "question__title")
    readonly_fields = ("submitted_at",)


@admin.register(Badge)
class BadgeAdmin(admin.ModelAdmin):
    list_display = ("name", "points_required", "icon")
    search_fields = ("name",)


@admin.register(UserBadge)
class UserBadgeAdmin(admin.ModelAdmin):
    list_display = ("user", "badge", "earned_at")
    list_filter = ("badge",)
    search_fields = ("user__username", "badge__name")
    readonly_fields = ("earned_at",)

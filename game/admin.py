from django.contrib import admin
from .models import Level, Puzzle, Submission, LevelProgress

class PuzzleInline(admin.TabularInline):
    model = Puzzle
    extra = 1

@admin.register(Level)
class LevelAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "order",
        "is_active",
    )
    list_editable = ("order", "is_active")

    inlines = [PuzzleInline]

@admin.register(Puzzle)
class PuzzleAdmin(admin.ModelAdmin):
    list_display = (
        "question",
        "level",
        "category",
        "is_final_question",
        "is_active",
    )
    list_filter = (
        "level",
        "category",
        "is_final_question",
    )

admin.site.register(Submission)
admin.site.register(LevelProgress)

class SubmissionAdmin(admin.ModelAdmin):
    list_display = ("user", "puzzle", "submitted_answer", "is_correct", "points_awarded", "submitted_at")
    list_filter = ("is_correct", "puzzle__level")
    search_fields = ("user__username", "submitted_answer")
    readonly_fields = ("user", "puzzle", "submitted_answer", "is_correct", "points_awarded", "submitted_at")

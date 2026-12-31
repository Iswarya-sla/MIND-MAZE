from django.conf import settings
from django.db import models

class Level(models.Model):
    order = models.PositiveIntegerField(unique=True)
    title = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    password_clue = models.TextField(blank=True, help_text="Clue displayed after all questions are solved.")
    unlock_password = models.CharField(max_length=100,blank=True,help_text="Correct password entered by the student.")

    class Meta:
        ordering = ["order"]

    def __str__(self):
        return f"Level {self.order}: {self.title}"

class Puzzle(models.Model):
    level = models.ForeignKey(Level, on_delete=models.CASCADE, related_name="puzzles")
    question = models.TextField()
    answer = models.CharField(max_length=255, help_text="Accepted answer. Case and outer spaces are ignored.")
    hint = models.CharField(max_length=255, blank=True)
    points = models.PositiveIntegerField(default=10)
    is_active = models.BooleanField(default=True)
    display_order = models.PositiveIntegerField(default=1)
    category = models.CharField(max_length=100, blank=True)
    is_final_question = models.BooleanField(default=False)

    class Meta:
        ordering = ["level__order", "display_order", "id"]

    def __str__(self):
        return f"{self.level} - Puzzle {self.display_order}"

class Submission(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="maze_submissions")
    puzzle = models.ForeignKey(Puzzle, on_delete=models.CASCADE, related_name="submissions")
    submitted_answer = models.CharField(max_length=255)
    is_correct = models.BooleanField(default=False)
    points_awarded = models.PositiveIntegerField(default=0)
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-submitted_at"]

    def __str__(self):
        return f"{self.user.username} - {self.puzzle} - {'Correct' if self.is_correct else 'Wrong'}"

class LevelProgress(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    level = models.ForeignKey(
        Level,
        on_delete=models.CASCADE
    )

    password_unlocked = models.BooleanField(default=False)

    unlocked_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        unique_together = ("user", "level")

    def __str__(self):
        return f"{self.user.username} - {self.level.title}"
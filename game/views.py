from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.db.models import Sum, Max
from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from .forms import RegisterForm
from django.urls import reverse
from .models import Level, Puzzle, Submission, LevelProgress

def home(request):
    return render(request, "game/home.html")

def register(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save(commit=False)
        user.email = form.cleaned_data["email"].strip().lower()
        user.set_password(form.cleaned_data["password"])
        user.save()
        login(request, user)
        messages.success(request, "Registration successful. Welcome to MIND MAZE!")
        return redirect("dashboard")
    return render(request, "game/register.html", {"form": form})


@login_required
def dashboard(request):

    levels = Level.objects.filter(
        is_active=True
    ).order_by("order")

    level_data = []
    previous_unlocked = True

    total_score = Submission.objects.filter(
        user=request.user,
        is_correct=True
    ).aggregate(
        total=Sum("points_awarded")
    )["total"] or 0

    for level in levels:

        progress = LevelProgress.objects.filter(
            user=request.user,
            level=level,
            password_unlocked=True
        ).exists()

        puzzles = Puzzle.objects.filter(
            level=level,
            is_active=True
        )

        total = puzzles.count()

        solved = Submission.objects.filter(
            user=request.user,
            puzzle__in=puzzles,
            is_correct=True
        ).values("puzzle").distinct().count()

        level_data.append({
            "level": level,
            "unlocked": previous_unlocked,
            "completed": progress,
            "solved": solved,
            "total": total,
        })

        previous_unlocked = progress

    return render(
        request,
        "game/dashboard.html",
        {
            "level_data": level_data,
            "score": total_score,
        }
    )


@login_required
def level_detail(request, level_id):

    # Get the selected active level
    level = get_object_or_404(
        Level,
        id=level_id,
        is_active=True
    )

    # Check whether the previous level is completed
    levels = list(
        Level.objects.filter(
            is_active=True
        ).order_by("order")
    )

    current_index = levels.index(level)

    if current_index > 0:

        previous_level = levels[current_index - 1]

        previous_completed = LevelProgress.objects.filter(
            user=request.user,
            level=previous_level,
            password_unlocked=True
        ).exists()

        if not previous_completed:
            return redirect("dashboard")

    # Get active puzzles for this level
    puzzles = Puzzle.objects.filter(
        level=level,
        is_active=True
    ).order_by("display_order", "id")

    puzzle_data = []

    for puzzle in puzzles:

        submissions = Submission.objects.filter(
            user=request.user,
            puzzle=puzzle
        )

        solved = submissions.filter(
            is_correct=True
        ).exists()

        incorrect_attempts = submissions.filter(is_correct=False).count()

        puzzle_data.append({
            "puzzle": puzzle,
            "solved": solved,
            "attempts": incorrect_attempts,
            "show_hint": incorrect_attempts >= 3 and not solved,
        })

    # Check whether all puzzles are solved
    all_solved = (
        len(puzzle_data) > 0
        and all(item["solved"] for item in puzzle_data)
    )

    # Check whether the student has unlocked this level
    progress = LevelProgress.objects.filter(
        user=request.user,
        level=level,
        password_unlocked=True
    ).first()

    return render(
        request,
        "game/level.html",
        {
            "level": level,
            "puzzle_data": puzzle_data,
            "all_solved": all_solved,
            "progress": progress,
        }
    )


@login_required
def submit_answer(request, puzzle_id):

    if request.method != "POST":
        return redirect("dashboard")

    puzzle = get_object_or_404(
        Puzzle,
        id=puzzle_id,
        is_active=True
    )

    # Prevent duplicate submissions after solving
    already_solved = Submission.objects.filter(
        user=request.user,
        puzzle=puzzle,
        is_correct=True
    ).exists()

    if already_solved:
        return redirect(
            f"{reverse('level_detail', args=[puzzle.level_id])}#puzzle-{puzzle.id}"
        )

    submitted_answer = request.POST.get("answer", "").strip()

    correct_answer = puzzle.answer.strip()

    # Ignore differences in letter case and spaces
    is_correct = (
        "".join(submitted_answer.split()).casefold()
        ==
        "".join(correct_answer.split()).casefold()
    )

    Submission.objects.create(
        user=request.user,
        puzzle=puzzle,
        submitted_answer=submitted_answer,
        is_correct=is_correct,
        points_awarded=puzzle.points if is_correct else 0
    )

    if is_correct:
        messages.success(request, "Correct answer! Well done.")
    else:
        messages.error(request, "Incorrect answer. Try again!")

    # Return to the same puzzle instead of the top
    return redirect(
        f"{reverse('level_detail', args=[puzzle.level_id])}#puzzle-{puzzle.id}"
    )


@login_required
def leaderboard(request):
    rows = User.objects.filter(is_staff=False, is_superuser=False).annotate(
        score=Sum("maze_submissions__points_awarded"),
        last_submission=Max("maze_submissions__submitted_at")
    ).order_by("-score", "last_submission", "username")
    return render(request, "game/leaderboard.html", {"rows": rows})

@login_required
@require_POST
def unlock_level(request, level_id):

    level = get_object_or_404(
        Level,
        id=level_id,
        is_active=True
    )

    # Check whether all active questions are solved

    puzzles = Puzzle.objects.filter(
        level=level,
        is_active=True
    )

    solved_questions = Submission.objects.filter(
        user=request.user,
        puzzle__in=puzzles,
        is_correct=True
    ).values("puzzle").distinct().count()

    if puzzles.count() == 0 or solved_questions != puzzles.count():
        messages.error(
            request,
            "Solve all questions before entering the password."
        )
        return redirect("level_detail", level_id=level.id)

    # Validate password

    entered_password = request.POST.get(
        "password", ""
    ).strip()

    if entered_password.casefold() == level.unlock_password.strip().casefold():

        LevelProgress.objects.update_or_create(
            user=request.user,
            level=level,
            defaults={
                "password_unlocked": True
            }
        )

        # Check whether this is the final active level

        last_level = Level.objects.filter(
            is_active=True
        ).order_by("-order").first()

        if last_level and last_level.id == level.id:
            return render(
                request,
                "game/congratulations.html",
                {"level": level}
            )

        messages.success(
            request,
            "Correct password! The next level is unlocked."
        )

        return redirect("dashboard")

    messages.error(
        request,
        "Incorrect password. Try again!"
    )

    return redirect("level_detail", level_id=level.id)
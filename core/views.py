
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction

from .models import Profile, Question, Submission, Badge, UserBadge


def get_profile(user):
    profile, created = Profile.objects.get_or_create(user=user)
    return profile


def normalize_answer(answer):
    return "\n".join(
        line.strip()
        for line in answer.replace("\r\n", "\n").strip().splitlines()
    )


def award_eligible_badges(user, profile):
    available_badges = Badge.objects.filter(
        points_required__lte=profile.total_points
    )

    for badge in available_badges:
        UserBadge.objects.get_or_create(
            user=user,
            badge=badge
        )


def home(request):
    questions_count = Question.objects.filter(is_active=True).count()
    students_count = Profile.objects.count()

    return render(request, "core/home.html", {
        "questions_count": questions_count,
        "students_count": students_count,
    })


def register_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        email = request.POST.get("email", "").strip()
        password = request.POST.get("password", "")

        if not username or not email or not password:
            messages.error(request, "Please fill in all fields.")

        elif len(password) < 8:
            messages.error(
                request,
                "Password must contain at least 8 characters."
            )

        elif User.objects.filter(username__iexact=username).exists():
            messages.error(request, "This username is already taken.")

        elif User.objects.filter(email__iexact=email).exists():
            messages.error(request, "This email is already registered.")

        else:
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password
            )

            Profile.objects.create(user=user)
            login(request, user)

            messages.success(request, "Account created successfully!")
            return redirect("dashboard")

    return render(request, "core/register.html")


def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)
            get_profile(user)

            messages.success(request, "Welcome back!")
            return redirect("dashboard")

        messages.error(request, "Invalid username or password.")

    return render(request, "core/login.html")


def logout_view(request):
    if request.method == "POST":
        logout(request)
        return redirect("home")

    return redirect("dashboard")


@login_required
def dashboard(request):
    profile = get_profile(request.user)

    # Automatically award all badges the student qualifies for.
    award_eligible_badges(request.user, profile)
    all_badges = Badge.objects.all().order_by("points_required")
    questions = Question.objects.filter(
        is_active=True
    ).order_by("id")

    submissions = Submission.objects.filter(
        student=request.user
    ).select_related("question").order_by("-submitted_at")

    solved_ids = submissions.filter(
        is_correct=True
    ).values_list("question_id", flat=True).distinct()

    earned_badges = UserBadge.objects.filter(
        user=request.user
    ).select_related("badge").order_by("earned_at")

    total_questions = questions.count()

    solved_count = Submission.objects.filter(
        student=request.user,
        is_correct=True
    ).values("question_id").distinct().count()

    return render(request, "core/dashboard.html", {
        "earned": earned_badges,
        "badges": all_badges,
        "profile": profile,
        "questions": questions,
        "submissions": submissions,
        "solved_ids": solved_ids,
        "earned_badges": earned_badges,
        "total_questions": total_questions,
        "solved_count": solved_count,
    })


@login_required
def question_detail(request, question_id):
    question = get_object_or_404(
        Question,
        id=question_id,
        is_active=True
    )

    already_solved = Submission.objects.filter(
        student=request.user,
        question=question,
        is_correct=True
    ).exists()

    if request.method == "POST":
        submitted_answer = request.POST.get("answer", "")

        if not submitted_answer.strip():
            messages.error(request, "Please enter your answer.")

        elif already_solved:
            messages.info(
                request,
                "You have already solved this question. "
                "You cannot earn points twice."
            )

        else:
            correct = (
                normalize_answer(submitted_answer)
                == normalize_answer(question.expected_output)
            )

            with transaction.atomic():
                Submission.objects.create(
                    student=request.user,
                    question=question,
                    submitted_answer=submitted_answer,
                    is_correct=correct,
                    points_awarded=question.points if correct else 0
                )

                if correct:
                    profile = get_profile(request.user)

                    profile.total_points += question.points

                    profile.save(
                        update_fields=["total_points"]
                    )

                    award_eligible_badges(request.user, profile)

                    messages.success(
                        request,
                        f"Correct answer! You earned {question.points} points."
                    )

                else:
                    messages.error(
                        request,
                        "Incorrect answer. Try again!"
                    )

        return redirect(
            "question_detail",
            question_id=question.id
        )

    previous_submission = Submission.objects.filter(
        student=request.user,
        question=question
    ).order_by("-submitted_at").first()

    return render(request, "core/question.html", {
        "question": question,
        "previous_submission": previous_submission,
        "already_solved": already_solved,
    })


def leaderboard(request):
    profiles = Profile.objects.select_related(
        "user"
    ).order_by("-total_points", "user__username")

    return render(request, "core/leaderboard.html", {
        "profiles": profiles,
    })


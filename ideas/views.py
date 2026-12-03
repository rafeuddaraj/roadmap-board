from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.db import IntegrityError, transaction
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import IdeaForm
from .models import Idea, Vote


def idea_list(request):
    ideas = (
        Idea.objects.select_related("author")
        .annotate(vote_count=Count("votes"))
        .order_by("-vote_count", "-created_at")
    )
    status = request.GET.get("status")
    if status:
        ideas = ideas.filter(status=status)
    voted_ids = set()
    if request.user.is_authenticated:
        voted_ids = set(
            Vote.objects.filter(user=request.user).values_list("idea_id", flat=True)
        )
    return render(request, "ideas/index.html", {"ideas": ideas, "voted_ids": voted_ids})


def idea_detail(request, pk):
    idea = get_object_or_404(
        Idea.objects.annotate(vote_count=Count("votes")), pk=pk
    )
    voted = (
        request.user.is_authenticated
        and Vote.objects.filter(user=request.user, idea=idea).exists()
    )
    current = Idea.Status.values.index(idea.status)
    steps = [
        {"label": label, "reached": index <= current, "current": index == current}
        for index, label in enumerate(Idea.Status.labels)
    ]
    return render(
        request, "ideas/detail.html", {"idea": idea, "voted": voted, "steps": steps}
    )


@login_required
def idea_create(request):
    if request.method == "POST":
        form = IdeaForm(request.POST)
        if form.is_valid():
            idea = form.save(commit=False)
            idea.author = request.user
            idea.save()
            messages.success(request, "Idea submitted!")
            return redirect("idea_detail", pk=idea.pk)
    else:
        form = IdeaForm()
    return render(request, "ideas/new.html", {"form": form})


@login_required
@require_POST
def vote(request, pk):
    idea = get_object_or_404(Idea, pk=pk)
    try:
        with transaction.atomic():
            Vote.objects.create(user=request.user, idea=idea)
        messages.success(request, "Thanks for voting!")
    except IntegrityError:
        messages.info(request, "You already voted for this one.")
    return redirect("idea_list")


def signup(request):
    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("idea_list")
    else:
        form = UserCreationForm()
    return render(request, "registration/signup.html", {"form": form})

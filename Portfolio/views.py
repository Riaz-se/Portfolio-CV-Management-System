from functools import wraps

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .forms import (
    EducationForm,
    ExperienceForm,
    LoginForm,
    ProfileForm,
    ProjectForm,
    RegistrationForm,
    SkillForm,
)
from .models import Education, Experience, Profile, Project, Skill

T = "Portfolio/"


# --- Public pages -----------------------------------------------------------------
def home(request):
    context = {
        "skills": Skill.objects.all()[:8],
        "projects": Project.objects.all()[:3],
    }
    return render(request, T + "home.html", context)


def about(request):
    return render(request, T + "about.html")


def skills(request):
    return render(request, T + "skills.html", {"skills": Skill.objects.all()})


def projects(request):
    return render(request, T + "projects.html", {"projects": Project.objects.all()})


def experience(request):
    return render(request, T + "experience.html", {"experiences": Experience.objects.all()})


def education(request):
    return render(request, T + "education.html", {"educations": Education.objects.all()})


def cv(request):
    """Printable Curriculum Vitae built from the stored data."""
    context = {
        "skills": Skill.objects.all(),
        "projects": Project.objects.all(),
        "experiences": Experience.objects.all(),
        "educations": Education.objects.all(),
    }
    return render(request, T + "cv.html", context)


# --- Authentication ---------------------------------------------------------------
def _redirect_after_login(request, user):
    next_url = request.POST.get("next") or request.GET.get("next") or ""
    if next_url and url_has_allowed_host_and_scheme(
        next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    ):
        return redirect(next_url)
    return redirect("dashboard" if user.is_staff else "home")


def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard" if request.user.is_staff else "home")

    if request.method == "POST":
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            return _redirect_after_login(request, user)
        messages.error(request, "Login failed. Please check the details below.")
    else:
        form = LoginForm(request)

    next_url = request.POST.get("next") or request.GET.get("next", "")
    return render(request, T + "login.html", {"form": form, "next": next_url})


def register_view(request):
    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":
        form = RegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Registration successful. You can now log in.")
            return redirect("login")
        messages.error(request, "Registration failed. Please fix the errors below.")
    else:
        form = RegistrationForm()

    return render(request, T + "register.html", {"form": form})


@require_POST
def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out.")
    return redirect("home")


# --- Dashboard (site admin only) ----------------------------------------------------
def staff_required(view_func):
    """Require a logged-in user who is staff (the site admin)."""

    @login_required
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_staff:
            messages.error(request, "Only the site admin can access the dashboard.")
            return redirect("home")
        return view_func(request, *args, **kwargs)

    return wrapper


# One entry per editable section of the portfolio.
SECTIONS = {
    "skills": {"model": Skill, "form": SkillForm, "label": "Skill", "plural": "Skills"},
    "projects": {"model": Project, "form": ProjectForm, "label": "Project", "plural": "Projects"},
    "experience": {
        "model": Experience,
        "form": ExperienceForm,
        "label": "Experience",
        "plural": "Experience",
    },
    "education": {
        "model": Education,
        "form": EducationForm,
        "label": "Education",
        "plural": "Education",
    },
}


def _get_section(section):
    config = SECTIONS.get(section)
    if config is None:
        raise Http404("Unknown dashboard section.")
    return config


@staff_required
def dashboard(request):
    context = {
        "profile": Profile.objects.first(),
        "counts": [
            (key, config["plural"], config["model"].objects.count())
            for key, config in SECTIONS.items()
        ],
    }
    return render(request, T + "dashboard/dashboard.html", context)


@staff_required
def dashboard_profile(request):
    profile = Profile.objects.first()
    if request.method == "POST":
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile saved successfully.")
            return redirect("dashboard")
        messages.error(request, "Could not save the profile. Please fix the errors below.")
    else:
        form = ProfileForm(instance=profile)

    context = {
        "form": form,
        "title": "Edit Profile" if profile else "Create Profile",
        "cancel_url": reverse("dashboard"),
    }
    return render(request, T + "dashboard/form.html", context)


@staff_required
def dashboard_list(request, section):
    config = _get_section(section)
    context = {
        "section": section,
        "config": config,
        "items": config["model"].objects.all(),
    }
    return render(request, T + "dashboard/list.html", context)


@staff_required
def dashboard_edit(request, section, pk=None):
    """Add a new record (pk is None) or update an existing one."""
    config = _get_section(section)
    instance = get_object_or_404(config["model"], pk=pk) if pk is not None else None

    if request.method == "POST":
        form = config["form"](request.POST, request.FILES, instance=instance)
        if form.is_valid():
            form.save()
            action = "updated" if instance else "added"
            messages.success(request, f"{config['label']} {action} successfully.")
            return redirect("dashboard_list", section=section)
        messages.error(request, "Could not save. Please fix the errors below.")
    else:
        form = config["form"](instance=instance)

    verb = "Edit" if instance else "Add"
    context = {
        "form": form,
        "title": f"{verb} {config['label']}",
        "cancel_url": reverse("dashboard_list", kwargs={"section": section}),
    }
    return render(request, T + "dashboard/form.html", context)


@staff_required
def dashboard_delete(request, section, pk):
    config = _get_section(section)
    obj = get_object_or_404(config["model"], pk=pk)

    if request.method == "POST":
        obj.delete()
        messages.success(request, f"{config['label']} deleted.")
        return redirect("dashboard_list", section=section)

    context = {"obj": obj, "section": section, "config": config}
    return render(request, T + "dashboard/confirm_delete.html", context)

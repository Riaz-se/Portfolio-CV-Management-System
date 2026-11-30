from django.urls import path

from . import views

urlpatterns = [
    # Public pages
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("skills/", views.skills, name="skills"),
    path("projects/", views.projects, name="projects"),
    path("experience/", views.experience, name="experience"),
    path("education/", views.education, name="education"),
    path("cv/", views.cv, name="cv"),
    # Authentication
    path("login/", views.login_view, name="login"),
    path("register/", views.register_view, name="register"),
    path("logout/", views.logout_view, name="logout"),
    # Admin dashboard
    path("dashboard/", views.dashboard, name="dashboard"),
    path("dashboard/profile/", views.dashboard_profile, name="dashboard_profile"),
    path("dashboard/<slug:section>/", views.dashboard_list, name="dashboard_list"),
    path("dashboard/<slug:section>/add/", views.dashboard_edit, name="dashboard_add"),
    path(
        "dashboard/<slug:section>/<int:pk>/edit/",
        views.dashboard_edit,
        name="dashboard_edit",
    ),
    path(
        "dashboard/<slug:section>/<int:pk>/delete/",
        views.dashboard_delete,
        name="dashboard_delete",
    ),
]

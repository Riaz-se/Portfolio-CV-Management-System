from django.contrib import admin

from .models import Education, Experience, Profile, Project, Skill


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("name", "designation", "email", "phone")

    def has_add_permission(self, request):
        # The site uses a single profile.
        return not Profile.objects.exists()


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ("skill_name", "proficiency_level")
    list_filter = ("proficiency_level",)
    search_fields = ("skill_name",)


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("title", "technology_used", "project_link")
    search_fields = ("title", "technology_used")


@admin.register(Experience)
class ExperienceAdmin(admin.ModelAdmin):
    list_display = ("position", "company_name", "start_date", "end_date")


@admin.register(Education)
class EducationAdmin(admin.ModelAdmin):
    list_display = ("degree", "institute_name", "passing_year", "result")

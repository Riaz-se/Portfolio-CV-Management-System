from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator, RegexValidator
from django.db import models

phone_validator = RegexValidator(
    regex=r"^\+?[0-9\s\-()]{7,20}$",
    message="Enter a valid phone number (digits, spaces, dashes and brackets, "
    "with an optional leading +).",
)


class Profile(models.Model):
    """The portfolio owner's personal details (one record is used site-wide)."""

    name = models.CharField(max_length=100)
    designation = models.CharField(max_length=150)
    bio = models.TextField()
    email = models.EmailField()
    phone = models.CharField(max_length=20, validators=[phone_validator])
    photo = models.ImageField(upload_to="profile/", blank=True)

    def __str__(self):
        return self.name


class Skill(models.Model):
    LEVEL_CHOICES = [
        ("beginner", "Beginner"),
        ("intermediate", "Intermediate"),
        ("advanced", "Advanced"),
        ("expert", "Expert"),
    ]
    # Used to draw the progress bars on the Skills page.
    LEVEL_PERCENT = {"beginner": 25, "intermediate": 50, "advanced": 75, "expert": 95}

    skill_name = models.CharField(max_length=100)
    proficiency_level = models.CharField(
        max_length=12, choices=LEVEL_CHOICES, default="intermediate"
    )

    class Meta:
        ordering = ["skill_name"]

    def __str__(self):
        return self.skill_name

    @property
    def percent(self):
        return self.LEVEL_PERCENT.get(self.proficiency_level, 0)

    @property
    def summary(self):
        return self.get_proficiency_level_display()


class Project(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    technology_used = models.CharField(
        max_length=255, help_text="Comma-separated, e.g. Python, Django, PostgreSQL"
    )
    image = models.ImageField(upload_to="projects/", blank=True)
    project_link = models.URLField(blank=True)

    class Meta:
        ordering = ["-id"]

    def __str__(self):
        return self.title

    @property
    def technologies(self):
        return [tech.strip() for tech in self.technology_used.split(",") if tech.strip()]

    @property
    def summary(self):
        return self.technology_used


class Experience(models.Model):
    company_name = models.CharField(max_length=200)
    position = models.CharField(max_length=200)
    start_date = models.DateField()
    end_date = models.DateField(
        null=True, blank=True, help_text="Leave blank if you currently work here."
    )
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["-start_date"]

    def __str__(self):
        return f"{self.position} at {self.company_name}"

    def clean(self):
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValidationError({"end_date": "End date cannot be before the start date."})

    @property
    def summary(self):
        end = self.end_date.strftime("%b %Y") if self.end_date else "Present"
        return f"{self.start_date.strftime('%b %Y')} - {end}"


class Education(models.Model):
    institute_name = models.CharField(max_length=200)
    degree = models.CharField(max_length=200)
    passing_year = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1950), MaxValueValidator(2100)]
    )
    result = models.CharField(
        max_length=50, help_text="e.g. CGPA 3.85/4.00 or First Class"
    )

    class Meta:
        ordering = ["-passing_year"]
        verbose_name_plural = "Education"

    def __str__(self):
        return f"{self.degree}, {self.institute_name}"

    @property
    def summary(self):
        return f"{self.passing_year} - {self.result}"

# Portfolio_Project

A Django portfolio website with a public site, a printable CV, login/registration and an admin dashboard.

## Setup

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

python manage.py makemigrations Portfolio
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000/ and log in with the superuser account.

## Pages

| URL | Purpose |
| --- | --- |
| `/` | Home |
| `/about/`, `/skills/`, `/projects/`, `/experience/`, `/education/` | Public portfolio pages |
| `/cv/` | Printable CV / resume built from the stored data |
| `/login/` | Login with username **or** email, plus password |
| `/register/` | Registration (username, email, password, confirm password) |
| `/dashboard/` | Admin dashboard: add, edit and delete profile, skills, projects, experience, education |
| `/admin/` | Standard Django admin |

## Notes

- The site shows one portfolio (the single `Profile` record plus all skills, projects, experience and education entries).
- The dashboard is limited to staff users. Accounts made through `/register/` are normal users; to let one manage the portfolio, tick "Staff status" for it in `/admin/`.
- Uploaded photos and project images are stored in `media/` (served automatically while `DEBUG=True`).
- For production, set the `DJANGO_SECRET_KEY`, `DJANGO_DEBUG=False` and `DJANGO_ALLOWED_HOSTS` environment variables.

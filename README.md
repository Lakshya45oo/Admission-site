# Greenfield College - Student Admission Website (Django)

## Run it
```
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_courses          # sample courses
python manage.py createsuperuser       # for /admin/
python manage.py runserver
```
Open http://127.0.0.1:8000/ . Run tests with `python manage.py test`.

## Syllabus topics covered
| Topic | Where |
|---|---|
| MVT, Django structure | models.py, views.py, templates/ |
| URL dispatcher | admission_project/urls.py, admissions/urls.py |
| Template system | base.html, {% extends %}, {% include %}, _field.html |
| Database | Course and Application models, migrations, ForeignKey, UniqueConstraint |
| Admin site | admissions/admin.py (filters, search, custom accept/reject actions) |
| GET and POST | track (GET), apply/register/withdraw (POST) |
| Validation | forms.py (phone, DOB, cutoff, file type/size, duplicates) |
| Auth | register, login, logout, @login_required, ownership checks |
| Web API (DRF) | /api/courses/, /api/my-applications/, /api/status/ |
| Automating tasks | management command seed_courses |
| Deployment | see below |

## Deploy (PythonAnywhere, free tier)
1. Upload the project, create a virtualenv, `pip install -r requirements.txt`.
2. In settings.py set `DEBUG = False`, `ALLOWED_HOSTS = ['yourname.pythonanywhere.com']`, and a new SECRET_KEY.
3. Run `python manage.py migrate` and `python manage.py collectstatic` (add `STATIC_ROOT = BASE_DIR / 'staticfiles'` first).
4. In the Web tab, point the WSGI file to admission_project.wsgi, and map /static/ and /media/ to their folders.

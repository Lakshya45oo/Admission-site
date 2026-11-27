from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import ApplicationForm, RegistrationForm
from .models import Application, Course


def home(request):
    courses = Course.objects.filter(is_open=True)[:3]
    stats = {
        'courses': Course.objects.filter(is_open=True).count(),
        'seats': sum(c.seats_left for c in Course.objects.filter(is_open=True)),
        'applications': Application.objects.count(),
    }
    return render(request, 'admissions/home.html', {'courses': courses, 'stats': stats})


def course_list(request):
    q = request.GET.get('q', '').strip()
    courses = Course.objects.all()
    if q:
        courses = courses.filter(Q(name__icontains=q) | Q(department__icontains=q) | Q(code__icontains=q))
    page = Paginator(courses, 6).get_page(request.GET.get('page'))
    return render(request, 'admissions/course_list.html', {'page': page, 'q': q})


def course_detail(request, pk):
    course = get_object_or_404(Course, pk=pk)
    applied = (request.user.is_authenticated and
               Application.objects.filter(user=request.user, course=course).exists())
    return render(request, 'admissions/course_detail.html', {'course': course, 'applied': applied})


def register(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    form = RegistrationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f"Welcome, {user.first_name}. Your account is ready.")
        return redirect('dashboard')
    return render(request, 'registration/register.html', {'form': form})


@login_required
def apply(request):
    initial = {}
    if request.GET.get('course'):
        initial['course'] = request.GET['course']
    if request.method == 'POST':
        form = ApplicationForm(request.POST, request.FILES, user=request.user)
        if form.is_valid():
            app = form.save(commit=False)
            app.user = request.user
            app.save()
            messages.success(request, f"Application {app.application_number} submitted.")
            return redirect(app)
    else:
        initial['full_name'] = request.user.get_full_name()
        form = ApplicationForm(user=request.user, initial=initial)
    return render(request, 'admissions/apply.html', {'form': form})


@login_required
def dashboard(request):
    apps = request.user.applications.select_related('course')
    return render(request, 'admissions/dashboard.html', {'applications': apps})


@login_required
def application_detail(request, number):
    app = get_object_or_404(Application, application_number=number)
    if app.user != request.user and not request.user.is_staff:
        messages.error(request, "You can only view your own applications.")
        return redirect('dashboard')
    return render(request, 'admissions/application_detail.html', {'app': app})


@login_required
def receipt(request, number):
    app = get_object_or_404(Application, application_number=number)
    if app.user != request.user and not request.user.is_staff:
        return redirect('dashboard')
    return render(request, 'admissions/receipt.html', {'app': app})


@login_required
@require_POST
def withdraw(request, number):
    app = get_object_or_404(Application, application_number=number, user=request.user)
    if app.can_withdraw:
        app.status = Application.WITHDRAWN
        app.save(update_fields=['status'])
        messages.success(request, "Application withdrawn.")
    else:
        messages.error(request, "Only applications under review can be withdrawn.")
    return redirect('dashboard')


def track(request):
    """Public lookup by application number + date of birth (GET)."""
    number = request.GET.get('number', '').strip().upper()
    dob = request.GET.get('dob', '')
    app = None
    if number and dob:
        app = Application.objects.filter(application_number=number, dob=dob).first()
        if not app:
            messages.error(request, "No application matches that number and date of birth.")
    return render(request, 'admissions/track.html', {'app': app, 'number': number, 'dob': dob})

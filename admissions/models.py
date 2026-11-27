import uuid
from django.contrib.auth.models import User
from django.core.validators import MaxValueValidator, MinValueValidator, RegexValidator
from django.db import models
from django.urls import reverse


class Course(models.Model):
    name = models.CharField(max_length=120)
    code = models.CharField(max_length=10, unique=True)
    department = models.CharField(max_length=100)
    duration_years = models.PositiveSmallIntegerField(default=3)
    seats = models.PositiveIntegerField()
    cutoff_percentage = models.DecimalField(
        max_digits=5, decimal_places=2,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Minimum Class 12 percentage required to apply.")
    fee_per_year = models.PositiveIntegerField(default=0, help_text="In rupees")
    description = models.TextField(blank=True)
    is_open = models.BooleanField(default=True, help_text="Untick to close applications.")

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} ({self.code})"

    def get_absolute_url(self):
        return reverse('course_detail', args=[self.pk])

    @property
    def accepted_count(self):
        return self.applications.filter(status=Application.ACCEPTED).count()

    @property
    def seats_left(self):
        return max(self.seats - self.accepted_count, 0)


phone_validator = RegexValidator(r'^[6-9]\d{9}$', "Enter a valid 10-digit Indian mobile number.")


def upload_path(instance, filename):
    return f"applications/{instance.user_id}/{uuid.uuid4().hex[:8]}_{filename}"


class Application(models.Model):
    PENDING, ACCEPTED, REJECTED, WITHDRAWN = 'P', 'A', 'R', 'W'
    STATUS_CHOICES = [
        (PENDING, 'Under review'), (ACCEPTED, 'Accepted'),
        (REJECTED, 'Rejected'), (WITHDRAWN, 'Withdrawn'),
    ]
    GENDER_CHOICES = [('M', 'Male'), ('F', 'Female'), ('O', 'Other')]
    CATEGORY_CHOICES = [('GEN', 'General'), ('OBC', 'OBC'), ('SC', 'SC'),
                        ('ST', 'ST'), ('EWS', 'EWS')]
    BOARD_CHOICES = [('CBSE', 'CBSE'), ('ICSE', 'ICSE/ISC'), ('STATE', 'State board'), ('OTHER', 'Other')]

    application_number = models.CharField(max_length=20, unique=True, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='applications')
    course = models.ForeignKey(Course, on_delete=models.PROTECT, related_name='applications')

    # personal
    full_name = models.CharField(max_length=100)
    father_name = models.CharField("Father's / guardian's name", max_length=100)
    dob = models.DateField("Date of birth")
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES)
    category = models.CharField(max_length=3, choices=CATEGORY_CHOICES, default='GEN')
    phone = models.CharField(max_length=10, validators=[phone_validator])
    address = models.TextField()
    city = models.CharField(max_length=60)
    pincode = models.CharField(max_length=6, validators=[RegexValidator(r'^\d{6}$', "Enter a 6-digit PIN code.")])

    # academic
    board = models.CharField("Class 12 board", max_length=5, choices=BOARD_CHOICES)
    passing_year = models.PositiveSmallIntegerField("Year of passing Class 12")
    class12_percentage = models.DecimalField(
        "Class 12 percentage", max_digits=5, decimal_places=2,
        validators=[MinValueValidator(0), MaxValueValidator(100)])
    marksheet = models.FileField(upload_to=upload_path)
    photo = models.FileField(upload_to=upload_path)
    statement = models.TextField("Why do you want to join this course?", blank=True, max_length=800)

    # workflow
    status = models.CharField(max_length=1, choices=STATUS_CHOICES, default=PENDING)
    remarks = models.TextField(blank=True, help_text="Shown to the applicant.")
    applied_on = models.DateTimeField(auto_now_add=True)
    reviewed_on = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-applied_on']
        constraints = [
            models.UniqueConstraint(fields=['user', 'course'], name='one_application_per_course'),
        ]

    def save(self, *args, **kwargs):
        if not self.application_number:
            self.application_number = "ADM" + uuid.uuid4().hex[:8].upper()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.application_number} - {self.full_name}"

    def get_absolute_url(self):
        return reverse('application_detail', args=[self.application_number])

    @property
    def can_withdraw(self):
        return self.status == self.PENDING

    @property
    def status_class(self):
        return {'P': 'pending', 'A': 'accepted', 'R': 'rejected', 'W': 'withdrawn'}[self.status]

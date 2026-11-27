import os
from datetime import date

from django import forms
from django.conf import settings
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Application, Course

ALLOWED_DOCS = {'.pdf', '.jpg', '.jpeg', '.png'}
ALLOWED_PHOTO = {'.jpg', '.jpeg', '.png'}


class RegistrationForm(UserCreationForm):
    first_name = forms.CharField(max_length=40, label="First name")
    last_name = forms.CharField(max_length=40, label="Last name", required=False)
    email = forms.EmailField()

    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email')

    def clean_email(self):
        email = self.cleaned_data['email'].lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email


def _check_file(f, allowed, label):
    ext = os.path.splitext(f.name)[1].lower()
    if ext not in allowed:
        raise forms.ValidationError(f"{label} must be one of: {', '.join(sorted(allowed))}.")
    if f.size > settings.MAX_UPLOAD_MB * 1024 * 1024:
        raise forms.ValidationError(f"{label} must be smaller than {settings.MAX_UPLOAD_MB} MB.")
    return f


class ApplicationForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = ['course', 'full_name', 'father_name', 'dob', 'gender', 'category',
                  'phone', 'address', 'city', 'pincode',
                  'board', 'passing_year', 'class12_percentage', 'marksheet', 'photo', 'statement']
        widgets = {
            'dob': forms.DateInput(attrs={'type': 'date'}),
            'address': forms.Textarea(attrs={'rows': 3}),
            'statement': forms.Textarea(attrs={'rows': 4}),
        }
        help_texts = {
            'marksheet': 'PDF, JPG or PNG, up to 2 MB.',
            'photo': 'Passport-size photo, JPG or PNG, up to 2 MB.',
            'statement': 'Optional, up to 800 characters.',
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user
        self.fields['course'].queryset = Course.objects.filter(is_open=True)
        self.fields['course'].empty_label = "Choose a course"

    def clean_dob(self):
        dob = self.cleaned_data['dob']
        today = date.today()
        age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
        if dob >= today:
            raise forms.ValidationError("Date of birth must be in the past.")
        if age < 16 or age > 40:
            raise forms.ValidationError("Applicants must be between 16 and 40 years old.")
        return dob

    def clean_passing_year(self):
        year = self.cleaned_data['passing_year']
        if not (date.today().year - 6 <= year <= date.today().year):
            raise forms.ValidationError("Enter a valid year of passing.")
        return year

    def clean_full_name(self):
        name = self.cleaned_data['full_name'].strip()
        if not all(part.isalpha() for part in name.replace('.', '').split()):
            raise forms.ValidationError("Name can contain only letters and spaces.")
        return name

    def clean_marksheet(self):
        return _check_file(self.cleaned_data['marksheet'], ALLOWED_DOCS, "Marksheet")

    def clean_photo(self):
        return _check_file(self.cleaned_data['photo'], ALLOWED_PHOTO, "Photo")

    def clean(self):
        data = super().clean()
        course, pct = data.get('course'), data.get('class12_percentage')
        if course and pct is not None and pct < course.cutoff_percentage:
            self.add_error('class12_percentage',
                           f"{course.name} needs at least {course.cutoff_percentage}% in Class 12.")
        if course and self.user and Application.objects.filter(user=self.user, course=course).exists():
            self.add_error('course', "You have already applied for this course.")
        if course and course.seats_left == 0:
            self.add_error('course', "All seats for this course are filled.")
        return data

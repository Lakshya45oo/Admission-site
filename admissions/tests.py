from datetime import date

from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse

from .models import Application, Course


def make_course(**kw):
    d = dict(name="B.Sc. CS", code="CS1", department="CS", seats=2, cutoff_percentage=80)
    d.update(kw)
    return Course.objects.create(**d)


def form_data(course, **kw):
    d = dict(course=course.pk, full_name="Asha Rao", father_name="Ravi Rao", dob="2007-05-01",
             gender="F", category="GEN", phone="9876543210", address="12 Park Road", city="Delhi",
             pincode="110001", board="CBSE", passing_year=date.today().year, class12_percentage="90",
             marksheet=SimpleUploadedFile("m.pdf", b"%PDF-1.4 x"),
             photo=SimpleUploadedFile("p.jpg", b"\xff\xd8\xff"))
    d.update(kw)
    return d


class AdmissionTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("asha", "a@x.com", "pass12345")
        self.course = make_course()

    def test_public_pages(self):
        for name in ('home', 'course_list', 'track', 'login', 'register'):
            self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_apply_requires_login(self):
        r = self.client.get(reverse('apply'))
        self.assertEqual(r.status_code, 302)
        self.assertIn('/login/', r.url)

    def test_successful_application(self):
        self.client.login(username="asha", password="pass12345")
        r = self.client.post(reverse('apply'), form_data(self.course))
        self.assertEqual(r.status_code, 302, getattr(r, 'context', None) and r.context['form'].errors)
        app = Application.objects.get()
        self.assertTrue(app.application_number.startswith("ADM"))
        self.assertEqual(app.status, Application.PENDING)

    def test_below_cutoff_rejected_by_form(self):
        self.client.login(username="asha", password="pass12345")
        r = self.client.post(reverse('apply'), form_data(self.course, class12_percentage="60"))
        self.assertEqual(r.status_code, 200)
        self.assertIn('class12_percentage', r.context['form'].errors)

    def test_bad_phone_and_file_type(self):
        self.client.login(username="asha", password="pass12345")
        r = self.client.post(reverse('apply'), form_data(
            self.course, phone="12345", marksheet=SimpleUploadedFile("m.exe", b"x")))
        errs = r.context['form'].errors
        self.assertIn('phone', errs); self.assertIn('marksheet', errs)

    def test_duplicate_application_blocked(self):
        self.client.login(username="asha", password="pass12345")
        self.client.post(reverse('apply'), form_data(self.course))
        r = self.client.post(reverse('apply'), form_data(self.course))
        self.assertIn('course', r.context['form'].errors)

    def test_cannot_view_other_users_application(self):
        self.client.login(username="asha", password="pass12345")
        self.client.post(reverse('apply'), form_data(self.course))
        app = Application.objects.get()
        User.objects.create_user("bob", password="pass12345")
        self.client.login(username="bob", password="pass12345")
        self.assertEqual(self.client.get(app.get_absolute_url()).status_code, 302)

    def test_seats_left_and_track(self):
        self.client.login(username="asha", password="pass12345")
        self.client.post(reverse('apply'), form_data(self.course))
        app = Application.objects.get()
        app.status = Application.ACCEPTED; app.save()
        self.assertEqual(self.course.seats_left, 1)
        self.client.logout()
        r = self.client.get(reverse('track'), {'number': app.application_number, 'dob': '2007-05-01'})
        self.assertContains(r, "Accepted")

    def test_withdraw_is_post_only(self):
        self.client.login(username="asha", password="pass12345")
        self.client.post(reverse('apply'), form_data(self.course))
        app = Application.objects.get()
        url = reverse('withdraw', args=[app.application_number])
        self.assertEqual(self.client.get(url).status_code, 405)
        self.client.post(url); app.refresh_from_db()
        self.assertEqual(app.status, Application.WITHDRAWN)

    def test_api(self):
        self.assertEqual(self.client.get('/api/courses/').status_code, 200)
        self.assertEqual(self.client.get('/api/my-applications/').status_code, 403)
        self.assertEqual(self.client.get('/api/status/?number=X&dob=2000-01-01').status_code, 404)

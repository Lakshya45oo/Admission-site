from django.core.management.base import BaseCommand

from admissions.models import Course

COURSES = [
    ("B.Sc. (Hons) Computer Science", "BSCCS", "Computer Science", 3, 60, 85, 24000,
     "Programming, data structures, operating systems, databases and web development with a strong lab component."),
    ("B.Sc. (Hons) Mathematics", "BSCMA", "Mathematics", 3, 50, 80, 18000,
     "Analysis, algebra and applied mathematics, with options in statistics and computing."),
    ("B.Com (Hons)", "BCOMH", "Commerce", 3, 120, 90, 21000,
     "Accounting, economics, business law and finance for careers in commerce and management."),
    ("B.A. (Hons) Economics", "BAECO", "Economics", 3, 80, 88, 20000,
     "Micro and macroeconomics, econometrics and development economics."),
    ("B.A. (Hons) English", "BAENG", "English", 3, 70, 82, 16000,
     "Literature from the classical to the contemporary, with writing and criticism."),
    ("B.Sc. (Hons) Physics", "BSCPH", "Physics", 3, 45, 78, 19000,
     "Classical and quantum physics, electronics and a full laboratory sequence."),
    ("B.Sc. (Hons) Statistics", "BSCST", "Statistics", 3, 40, 80, 18500,
     "Probability, inference, regression and data analysis with R and Python."),
]


class Command(BaseCommand):
    help = "Load sample courses"

    def handle(self, *args, **opts):
        for name, code, dept, yrs, seats, cutoff, fee, desc in COURSES:
            Course.objects.update_or_create(code=code, defaults=dict(
                name=name, department=dept, duration_years=yrs, seats=seats,
                cutoff_percentage=cutoff, fee_per_year=fee, description=desc))
        self.stdout.write(self.style.SUCCESS(f"{len(COURSES)} courses loaded."))

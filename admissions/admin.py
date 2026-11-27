from django.contrib import admin, messages
from django.utils import timezone

from .models import Application, Course


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'department', 'seats', 'seats_left', 'cutoff_percentage', 'is_open')
    list_filter = ('department', 'is_open')
    search_fields = ('name', 'code')
    list_editable = ('is_open',)


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ('application_number', 'full_name', 'course', 'class12_percentage', 'category', 'status', 'applied_on')
    list_filter = ('status', 'course', 'category', 'gender', 'board')
    search_fields = ('application_number', 'full_name', 'phone', 'user__username')
    date_hierarchy = 'applied_on'
    readonly_fields = ('application_number', 'user', 'applied_on', 'reviewed_on')
    actions = ['accept', 'reject']
    fieldsets = (
        ('Review', {'fields': ('application_number', 'status', 'remarks', 'applied_on', 'reviewed_on')}),
        ('Applicant', {'fields': ('user', 'full_name', 'father_name', 'dob', 'gender', 'category',
                                  'phone', 'address', 'city', 'pincode')}),
        ('Academics', {'fields': ('course', 'board', 'passing_year', 'class12_percentage',
                                  'marksheet', 'photo', 'statement')}),
    )

    def save_model(self, request, obj, form, change):
        if change and 'status' in form.changed_data and obj.status in (Application.ACCEPTED, Application.REJECTED):
            obj.reviewed_on = timezone.now()
        super().save_model(request, obj, form, change)

    @admin.action(description="Accept selected applications")
    def accept(self, request, queryset):
        done = 0
        for app in queryset.filter(status=Application.PENDING).select_related('course'):
            if app.course.seats_left == 0:
                self.message_user(request, f"No seats left in {app.course.name}; {app.application_number} skipped.",
                                  messages.WARNING)
                continue
            app.status, app.reviewed_on = Application.ACCEPTED, timezone.now()
            app.save()
            done += 1
        self.message_user(request, f"{done} application(s) accepted.")

    @admin.action(description="Reject selected applications")
    def reject(self, request, queryset):
        n = queryset.filter(status=Application.PENDING).update(status=Application.REJECTED, reviewed_on=timezone.now())
        self.message_user(request, f"{n} application(s) rejected.")

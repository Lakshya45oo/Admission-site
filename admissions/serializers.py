from rest_framework import serializers

from .models import Application, Course


class CourseSerializer(serializers.ModelSerializer):
    seats_left = serializers.IntegerField(read_only=True)

    class Meta:
        model = Course
        fields = ['id', 'name', 'code', 'department', 'duration_years', 'seats',
                  'seats_left', 'cutoff_percentage', 'fee_per_year', 'is_open']


class ApplicationSerializer(serializers.ModelSerializer):
    course = serializers.StringRelatedField()
    status = serializers.CharField(source='get_status_display')

    class Meta:
        model = Application
        fields = ['application_number', 'full_name', 'course', 'status', 'remarks', 'applied_on', 'reviewed_on']

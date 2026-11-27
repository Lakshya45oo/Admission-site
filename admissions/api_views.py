from rest_framework import permissions, viewsets
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import Application, Course
from .serializers import ApplicationSerializer, CourseSerializer


class CourseViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Course.objects.all()
    serializer_class = CourseSerializer
    permission_classes = [permissions.AllowAny]


class MyApplicationViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = ApplicationSerializer
    permission_classes = [permissions.IsAuthenticated]
    lookup_field = 'application_number'

    def get_queryset(self):
        return Application.objects.filter(user=self.request.user)


@api_view(['GET'])
def status_lookup(request):
    """GET /api/status/?number=ADM1234ABCD&dob=2007-05-01"""
    app = Application.objects.filter(
        application_number=request.query_params.get('number', '').upper(),
        dob=request.query_params.get('dob', '1900-01-01') or '1900-01-01',
    ).first()
    if not app:
        return Response({'detail': 'No matching application.'}, status=404)
    return Response(ApplicationSerializer(app).data)

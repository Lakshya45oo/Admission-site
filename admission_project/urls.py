from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

admin.site.site_header = "Admissions Office"
admin.site.site_title = "Admissions Admin"
admin.site.index_title = "Manage courses and applications"

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('admissions.api_urls')),
    path('', include('admissions.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

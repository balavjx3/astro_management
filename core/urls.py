from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    # path('admin/', admin.site.urls),
    path('', include('dashboard.urls', namespace='dashboard')),
    path('accounts/', include('accounts.urls', namespace='accounts')),
    path('students/', include('students.urls', namespace='students')),
    path('exams/', include('exams.urls', namespace='exams')),
    path('certificates/', include('certificates.urls', namespace='certificates')),
    path('centers/', include('centers.urls', namespace='centers')),
    path('courses/', include('courses.urls', namespace='courses')),
    path('camps/', include('camps.urls', namespace='camps')),
    path('convocations/', include('convocations.urls', namespace='convocations')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)


from django.urls import path
from . import views

app_name = 'certificates'

urlpatterns = [
    path('generate/<int:certificate_id>/', views.generate_pdf, name='generate_pdf'),
]

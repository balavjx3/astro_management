from django.urls import path
from . import views

app_name = 'centers'

urlpatterns = [
    path('', views.center_list, name='list'),
    path('add/', views.center_add, name='add'),
    path('<int:pk>/edit/', views.center_edit, name='edit'),
    path('<int:pk>/delete/', views.center_delete, name='delete'),
    
    path('registrars/', views.registrar_list, name='registrar_list'),
    path('registrars/add/', views.registrar_add, name='registrar_add'),
    path('registrars/<int:pk>/edit/', views.registrar_edit, name='registrar_edit'),
    path('registrars/<int:pk>/delete/', views.registrar_delete, name='registrar_delete'),
]

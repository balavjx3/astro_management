from django.urls import path
from . import views

app_name = 'camps'

urlpatterns = [
    path('', views.camp_list, name='list'),
    path('add/', views.camp_add, name='add'),
    path('<int:pk>/edit/', views.camp_edit, name='edit'),
    path('<int:pk>/delete/', views.camp_delete, name='delete'),
    
    path('<int:camp_id>/registrations/', views.camp_registrations, name='registrations'),
    path('<int:camp_id>/register/', views.camp_register_attendee, name='register_attendee'),
    path('registration/<int:pk>/toggle-attendance/', views.toggle_attendance, name='toggle_attendance'),
    path('registration/<int:pk>/delete/', views.delete_registration, name='delete_registration'),
    path('registration/<int:pk>/print/', views.print_acknowledgement, name='print_acknowledgement'),
]

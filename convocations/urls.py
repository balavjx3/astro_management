from django.urls import path
from . import views

app_name = 'convocations'

urlpatterns = [
    path('', views.convocation_list, name='list'),
    path('add/', views.convocation_add, name='add'),
    path('<int:pk>/edit/', views.convocation_edit, name='edit'),
    path('<int:pk>/delete/', views.convocation_delete, name='delete'),
    
    path('<int:convocation_id>/gallery/', views.convocation_gallery, name='gallery'),
    path('<int:convocation_id>/gallery/add/', views.gallery_add, name='gallery_add'),
    path('gallery/image/<int:pk>/delete/', views.gallery_delete, name='gallery_delete'),
]

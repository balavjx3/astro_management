from django.urls import path
from . import views

app_name = 'exams'

urlpatterns = [
    path('', views.exam_list, name='list'),
    path('enter_marks/<int:student_id>/', views.enter_marks, name='enter_marks'),
]

from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from students.models import Student
from centers.models import Center
from courses.models import Course
from django.db.models import Count

@login_required
def home(request):
    user = request.user
    context = {}
    
    if user.is_super_admin:
        context['total_students'] = Student.objects.count()
        context['total_centers'] = Center.objects.count()
        context['total_courses'] = Course.objects.count()
        context['role'] = 'Super Admin'
        
        # Data for Centers chart
        centers_data = Center.objects.annotate(student_count=Count('students')).values('name', 'student_count')
        context['centers_labels'] = [c['name'] for c in centers_data]
        context['centers_values'] = [c['student_count'] for c in centers_data]
        
        # Data for Courses chart
        courses_data = Course.objects.annotate(student_count=Count('enrolled_students')).values('name', 'student_count')
        # Display course choice labels instead of DB codes
        course_choices = dict(Course._meta.get_field('name').choices)
        context['courses_labels'] = [course_choices.get(c['name'], c['name']) for c in courses_data]
        context['courses_values'] = [c['student_count'] for c in courses_data]
        
    elif user.is_registrar:
        # Registrar only sees their center's students
        if hasattr(user, 'registrar_profile') and user.registrar_profile.center:
            center = user.registrar_profile.center
            context['total_students'] = Student.objects.filter(center=center).count()
            
            # Registrar charts: students per course in this center
            courses_data = Course.objects.filter(enrolled_students__center=center).annotate(student_count=Count('enrolled_students')).values('name', 'student_count')
            course_choices = dict(Course._meta.get_field('name').choices)
            context['courses_labels'] = [course_choices.get(c['name'], c['name']) for c in courses_data]
            context['courses_values'] = [c['student_count'] for c in courses_data]
        else:
            context['total_students'] = 0
            context['courses_labels'] = []
            context['courses_values'] = []
        context['role'] = 'Registrar'
    else:
        # Student
        context['role'] = 'Student'
        if hasattr(user, 'student_profile'):
            context['course'] = user.student_profile.current_course
        
    return render(request, 'dashboard/home.html', context)

from django.http import JsonResponse
from .models import Notification

@login_required
def get_notifications(request):
    notifications = Notification.objects.filter(user=request.user, is_read=False).order_by('-created_at')[:10]
    data = []
    for n in notifications:
        data.append({
            'id': n.id,
            'title': n.title,
            'message': n.message,
            'created_at': n.created_at.strftime('%Y-%m-%d %H:%M')
        })
    return JsonResponse({'notifications': data, 'unread_count': Notification.objects.filter(user=request.user, is_read=False).count()})

@login_required
def mark_all_notifications_read(request):
    if request.method == 'POST':
        Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
        return JsonResponse({'status': 'success'})
    return JsonResponse({'status': 'error', 'message': 'Invalid method'}, status=400)

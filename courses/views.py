from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from .models import Course
from exams.models import ExamSubject

def is_super_admin(user):
    if user.is_authenticated and user.is_super_admin:
        return True
    raise PermissionDenied

@login_required
@user_passes_test(is_super_admin)
def course_list(request):
    courses = Course.objects.all()
    return render(request, 'courses/list.html', {'courses': courses})

@login_required
@user_passes_test(is_super_admin)
def course_add(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        duration_months = request.POST.get('duration_months')
        award_name = request.POST.get('award_name')
        description = request.POST.get('description')
        is_active = request.POST.get('is_active') == 'on' or request.POST.get('is_active') == 'true' or request.POST.get('is_active') == '1'
        
        try:
            course = Course.objects.create(
                name=name,
                duration_months=duration_months,
                award_name=award_name,
                description=description,
                is_active=is_active
            )
            messages.success(request, f'Course {course.get_name_display()} created successfully.')
            return redirect('courses:list')
        except Exception as e:
            messages.error(request, f'Error creating course: {str(e)}')
            
    return render(request, 'courses/form.html', {'title': 'Add Course', 'LEVEL_CHOICES': Course.LEVEL_CHOICES})

@login_required
@user_passes_test(is_super_admin)
def course_edit(request, pk):
    course = get_object_or_404(Course, id=pk)
    subjects = course.subjects.all()
    if request.method == 'POST':
        course.name = request.POST.get('name')
        course.duration_months = request.POST.get('duration_months')
        course.award_name = request.POST.get('award_name')
        course.description = request.POST.get('description')
        course.is_active = request.POST.get('is_active') == 'on' or request.POST.get('is_active') == 'true' or request.POST.get('is_active') == '1' or False
        
        try:
            course.save()
            messages.success(request, f'Course {course.get_name_display()} updated successfully.')
            return redirect('courses:list')
        except Exception as e:
            messages.error(request, f'Error updating course: {str(e)}')
            
    return render(request, 'courses/form.html', {
        'title': 'Edit Course', 
        'course': course, 
        'subjects': subjects,
        'LEVEL_CHOICES': Course.LEVEL_CHOICES
    })

@login_required
@user_passes_test(is_super_admin)
def course_delete(request, pk):
    course = get_object_or_404(Course, id=pk)
    if request.method == 'POST':
        try:
            course.delete()
            messages.success(request, 'Course deleted successfully.')
        except Exception as e:
            messages.error(request, f'Error deleting course: {str(e)}')
    return redirect('courses:list')


@login_required
@user_passes_test(is_super_admin)
def subject_add(request, course_id):
    course = get_object_or_404(Course, id=course_id)
    if request.method == 'POST':
        name = request.POST.get('name')
        max_marks = request.POST.get('max_marks')
        passing_marks = request.POST.get('passing_marks')
        
        try:
            subject = ExamSubject.objects.create(
                course=course,
                name=name,
                max_marks=max_marks,
                passing_marks=passing_marks
            )
            messages.success(request, f'Subject {subject.name} added to {course.get_name_display()}.')
            return redirect('courses:edit', pk=course.id)
        except Exception as e:
            messages.error(request, f'Error adding subject: {str(e)}')
            
    return render(request, 'subjects/form.html', {'title': 'Add Subject', 'course': course})

@login_required
@user_passes_test(is_super_admin)
def subject_edit(request, pk):
    subject = get_object_or_404(ExamSubject, id=pk)
    course = subject.course
    if request.method == 'POST':
        subject.name = request.POST.get('name')
        subject.max_marks = request.POST.get('max_marks')
        subject.passing_marks = request.POST.get('passing_marks')
        
        try:
            subject.save()
            messages.success(request, f'Subject {subject.name} updated.')
            return redirect('courses:edit', pk=course.id)
        except Exception as e:
            messages.error(request, f'Error updating subject: {str(e)}')
            
    return render(request, 'subjects/form.html', {'title': 'Edit Subject', 'subject': subject, 'course': course})

@login_required
@user_passes_test(is_super_admin)
def subject_delete(request, pk):
    subject = get_object_or_404(ExamSubject, id=pk)
    course = subject.course
    if request.method == 'POST':
        try:
            subject.delete()
            messages.success(request, 'Subject deleted successfully.')
        except Exception as e:
            messages.error(request, f'Error deleting subject: {str(e)}')
    return redirect('courses:edit', pk=course.id)

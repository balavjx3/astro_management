from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from .models import ExamResult, SubjectMark, ExamSubject
from students.models import Student
from datetime import date

def is_admin_or_registrar(user):
    return user.is_authenticated and (user.is_super_admin or user.is_registrar)

@login_required
@user_passes_test(is_admin_or_registrar)
def exam_list(request):
    user = request.user
    if user.is_registrar and hasattr(user, 'registrar_profile'):
        students = Student.objects.filter(center=user.registrar_profile.center).order_by('-created_at')
    else:
        students = Student.objects.all().order_by('-created_at')
        
    return render(request, 'exams/list.html', {'students': students})

@login_required
@user_passes_test(is_admin_or_registrar)
def enter_marks(request, student_id):
    student = get_object_or_404(Student, id=student_id)
    course = student.current_course
    
    if not course:
        messages.warning(request, f'{student.name} is not enrolled in any course.')
        return redirect('exams:list')
        
    subjects = course.subjects.all()
    if not subjects:
        messages.warning(request, f'No subjects defined for {course.get_name_display()}.')
        return redirect('exams:list')
        
    # See if there's already a result
    result = ExamResult.objects.filter(student=student, course=course).first()
    
    if request.method == 'POST':
        exam_date = request.POST.get('exam_date', date.today())
        
        if not result:
            result = ExamResult.objects.create(
                student=student, 
                course=course,
                exam_date=exam_date
            )
        else:
            result.exam_date = exam_date
            result.save()
            
        for subject in subjects:
            marks = request.POST.get(f'subject_{subject.id}', 0)
            mark_obj, created = SubjectMark.objects.get_or_create(
                exam_result=result,
                subject=subject,
                defaults={'marks_obtained': marks}
            )
            if not created:
                mark_obj.marks_obtained = marks
                mark_obj.save()
                
        result.calculate_result()
        
        # Trigger Notifications
        from dashboard.models import notify_super_admins, create_notification
        notify_super_admins("Marks Entered / Updated", f"Vidyathipathi {request.user.username} entered marks for student {student.name} in course {course.get_name_display()}. Result: {result.grade}")
        # If student has user
        if hasattr(student, 'user') and student.user:
            create_notification(student.user, "Marks Published", f"Your exam marks for course {course.get_name_display()} have been published. Result: {result.grade}")
            
        messages.success(request, f'Marks saved and calculated for {student.name}. Grade: {result.grade}')
        return redirect('exams:list')
        
    existing_marks = {}
    if result:
        for sm in result.subject_marks.all():
            existing_marks[sm.subject.id] = sm.marks_obtained
            
    return render(request, 'exams/enter_marks.html', {
        'student': student, 
        'course': course, 
        'subjects': subjects,
        'existing_marks': existing_marks,
        'result': result
    })

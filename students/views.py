from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from .models import Student
from centers.models import Center
from courses.models import Course

def is_admin_or_registrar(user):
    return user.is_authenticated and (user.is_super_admin or user.is_registrar)

@login_required
@user_passes_test(is_admin_or_registrar)
def student_list(request):
    user = request.user
    if user.is_registrar and hasattr(user, 'registrar_profile'):
        students = Student.objects.filter(center=user.registrar_profile.center).order_by('-created_at')
    else:
        students = Student.objects.all().order_by('-created_at')
        
    return render(request, 'students/list.html', {'students': students})

@login_required
@user_passes_test(is_admin_or_registrar)
def student_add(request):
    user = request.user
    if request.method == 'POST':
        name = request.POST.get('name')
        father_name = request.POST.get('father_name')
        address = request.POST.get('address')
        center_id = request.POST.get('center')
        course_id = request.POST.get('course')
        dob = request.POST.get('dob')
        phone = request.POST.get('phone')
        email = request.POST.get('email')
        education = request.POST.get('education')
        
        center = Center.objects.get(id=center_id) if center_id else None
        course = Course.objects.get(id=course_id) if course_id else None
        
        try:
            student = Student.objects.create(
                name=name,
                father_name=father_name,
                address=address,
                center=center,
                current_course=course,
                dob=dob,
                phone=phone,
                email=email,
                education=education
            )
            # Trigger Notifications
            from dashboard.models import notify_super_admins, notify_center_registrars
            if request.user.is_registrar:
                notify_super_admins("New Student Registered", f"Vidyathipathi {request.user.username} registered a new student: {student.name} ({student.center.name}).")
            else:
                notify_center_registrars(student.center, "New Student Registered", f"Super Admin registered a new student: {student.name} in your center.")
                
            messages.success(request, f'Student {student.name} registered successfully with Reg No: {student.registration_number}')
            return redirect('students:list')
        except Exception as e:
            messages.error(request, f'Error registering student: {str(e)}')
            
    # GET method
    if user.is_registrar and hasattr(user, 'registrar_profile') and user.registrar_profile.center:
        centers = [user.registrar_profile.center]
    else:
        centers = Center.objects.filter(is_active=True)
        
    courses = Course.objects.filter(is_active=True)
    return render(request, 'students/add.html', {'centers': centers, 'courses': courses})

@login_required
@user_passes_test(is_admin_or_registrar)
def student_edit(request, pk):
    student = get_object_or_404(Student, id=pk)
    user = request.user
    if user.is_registrar and hasattr(user, 'registrar_profile'):
        if student.center != user.registrar_profile.center:
            from django.core.exceptions import PermissionDenied
            raise PermissionDenied
            
    if request.method == 'POST':
        student.name = request.POST.get('name')
        student.father_name = request.POST.get('father_name')
        student.address = request.POST.get('address')
        student.dob = request.POST.get('dob')
        student.phone = request.POST.get('phone')
        student.email = request.POST.get('email')
        student.education = request.POST.get('education')
        
        center_id = request.POST.get('center')
        course_id = request.POST.get('course')
        
        # Only superadmin can move centers; registrars stay locked to their center
        if not user.is_registrar:
            student.center = Center.objects.get(id=center_id) if center_id else None
        student.current_course = Course.objects.get(id=course_id) if course_id else None
        
        try:
            student.save()
            
            # Trigger Notifications
            from dashboard.models import notify_super_admins, notify_center_registrars, create_notification
            if request.user.is_registrar:
                notify_super_admins("Student Profile Updated", f"Vidyathipathi {request.user.username} updated student profile: {student.name}.")
            else:
                notify_center_registrars(student.center, "Student Profile Updated", f"Super Admin updated student profile: {student.name} in your center.")
            
            if hasattr(student, 'user') and student.user:
                create_notification(student.user, "Profile Updated", "Your student registration details have been updated.")
                
            messages.success(request, f'Student {student.name} updated successfully.')
            return redirect('students:list')
        except Exception as e:
            messages.error(request, f'Error updating student: {str(e)}')
            
    # GET method
    if user.is_registrar and hasattr(user, 'registrar_profile') and user.registrar_profile.center:
        centers = [user.registrar_profile.center]
    else:
        centers = Center.objects.filter(is_active=True)
        
    courses = Course.objects.filter(is_active=True)
    return render(request, 'students/edit.html', {
        'student': student,
        'centers': centers,
        'courses': courses
    })

@login_required
@user_passes_test(is_admin_or_registrar)
def student_delete(request, pk):
    student = get_object_or_404(Student, id=pk)
    user = request.user
    if user.is_registrar and hasattr(user, 'registrar_profile'):
        if student.center != user.registrar_profile.center:
            from django.core.exceptions import PermissionDenied
            raise PermissionDenied
            
    if request.method == 'POST':
        try:
            student.delete()
            messages.success(request, 'Student record deleted successfully.')
        except Exception as e:
            messages.error(request, f'Error deleting student: {str(e)}')
    return redirect('students:list')

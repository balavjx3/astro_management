from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from .models import Camp, CampRegistration
from centers.models import Center

def is_admin_or_registrar(user):
    return user.is_authenticated and (user.is_super_admin or user.is_registrar)

def is_super_admin(user):
    if user.is_authenticated and user.is_super_admin:
        return True
    raise PermissionDenied

@login_required
@user_passes_test(is_admin_or_registrar)
def camp_list(request):
    user = request.user
    if user.is_registrar and hasattr(user, 'registrar_profile'):
        camps = Camp.objects.filter(center=user.registrar_profile.center).order_by('-date')
    else:
        camps = Camp.objects.all().order_by('-date')
    return render(request, 'camps/list.html', {'camps': camps})

@login_required
@user_passes_test(is_super_admin)
def camp_add(request):
    centers = Center.objects.filter(is_active=True)
    if request.method == 'POST':
        name = request.POST.get('name')
        description = request.POST.get('description')
        center_id = request.POST.get('center')
        date = request.POST.get('date')
        
        center = get_object_or_404(Center, id=center_id)
        
        try:
            camp = Camp.objects.create(
                name=name,
                description=description,
                center=center,
                date=date
            )
            # Trigger Notification
            from dashboard.models import notify_center_registrars
            notify_center_registrars(center, "New Astrology Camp Scheduled", f"A new camp '{camp.name}' is scheduled at your center for {camp.date}.")
            
            messages.success(request, f'Camp "{camp.name}" created successfully.')
            return redirect('camps:list')
        except Exception as e:
            messages.error(request, f'Error creating camp: {str(e)}')
            
    return render(request, 'camps/form.html', {'title': 'Add Camp', 'centers': centers})

@login_required
@user_passes_test(is_super_admin)
def camp_edit(request, pk):
    camp = get_object_or_404(Camp, id=pk)
    centers = Center.objects.filter(is_active=True)
    if request.method == 'POST':
        camp.name = request.POST.get('name')
        camp.description = request.POST.get('description')
        center_id = request.POST.get('center')
        camp.date = request.POST.get('date')
        
        camp.center = get_object_or_404(Center, id=center_id)
        
        try:
            camp.save()
            messages.success(request, f'Camp "{camp.name}" updated successfully.')
            return redirect('camps:list')
        except Exception as e:
            messages.error(request, f'Error updating camp: {str(e)}')
            
    return render(request, 'camps/form.html', {'title': 'Edit Camp', 'camp': camp, 'centers': centers})

@login_required
@user_passes_test(is_super_admin)
def camp_delete(request, pk):
    camp = get_object_or_404(Camp, id=pk)
    if request.method == 'POST':
        try:
            camp.delete()
            messages.success(request, 'Camp deleted successfully.')
        except Exception as e:
            messages.error(request, f'Error deleting camp: {str(e)}')
    return redirect('camps:list')


@login_required
@user_passes_test(is_admin_or_registrar)
def camp_registrations(request, camp_id):
    camp = get_object_or_404(Camp, id=camp_id)
    user = request.user
    
    # Restriction: Registrar can only view registrations for camps at their center
    if user.is_registrar and hasattr(user, 'registrar_profile'):
        if camp.center != user.registrar_profile.center:
            raise PermissionDenied
            
    registrations = camp.registrations.all().order_by('-created_at')
    return render(request, 'camps/registrations.html', {'camp': camp, 'registrations': registrations})

@login_required
@user_passes_test(is_admin_or_registrar)
def camp_register_attendee(request, camp_id):
    camp = get_object_or_404(Camp, id=camp_id)
    user = request.user
    
    # Restriction: Registrar can only register for camps at their center
    if user.is_registrar and hasattr(user, 'registrar_profile'):
        if camp.center != user.registrar_profile.center:
            raise PermissionDenied
            
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        grade = request.POST.get('grade')
        is_attended = request.POST.get('is_attended') == 'on' or request.POST.get('is_attended') == 'true' or request.POST.get('is_attended') == '1'
        
        try:
            reg = CampRegistration.objects.create(
                camp=camp,
                name=name,
                email=email,
                phone=phone,
                grade=grade,
                is_attended=is_attended
            )
            # Trigger Notification
            from dashboard.models import notify_super_admins
            if request.user.is_registrar:
                notify_super_admins("Camp Registration", f"Vidyathipathi {request.user.username} registered '{reg.name}' for camp '{camp.name}'.")
                
            messages.success(request, f'Successfully registered {reg.name} for the camp.')
            return redirect('camps:registrations', camp_id=camp.id)
        except Exception as e:
            messages.error(request, f'Error registering attendee: {str(e)}')
            
    return render(request, 'camps/register_attendee.html', {
        'camp': camp,
        'GRADE_CHOICES': CampRegistration.GRADE_CHOICES
    })

@login_required
@user_passes_test(is_admin_or_registrar)
def toggle_attendance(request, pk):
    reg = get_object_or_404(CampRegistration, id=pk)
    camp = reg.camp
    user = request.user
    
    # Restriction: Registrar check
    if user.is_registrar and hasattr(user, 'registrar_profile'):
        if camp.center != user.registrar_profile.center:
            raise PermissionDenied
            
    reg.is_attended = not reg.is_attended
    reg.save()
    messages.success(request, f'Attendance updated for {reg.name}.')
    return redirect('camps:registrations', camp_id=camp.id)

@login_required
@user_passes_test(is_admin_or_registrar)
def delete_registration(request, pk):
    reg = get_object_or_404(CampRegistration, id=pk)
    camp = reg.camp
    user = request.user
    
    # Restriction: Registrar check
    if user.is_registrar and hasattr(user, 'registrar_profile'):
        if camp.center != user.registrar_profile.center:
            raise PermissionDenied
            
    if request.method == 'POST':
        reg.delete()
        messages.success(request, 'Registration deleted successfully.')
    return redirect('camps:registrations', camp_id=camp.id)

@login_required
@user_passes_test(is_admin_or_registrar)
def print_acknowledgement(request, pk):
    reg = get_object_or_404(CampRegistration, id=pk)
    camp = reg.camp
    user = request.user
    
    # Restriction: Registrar check
    if user.is_registrar and hasattr(user, 'registrar_profile'):
        if camp.center != user.registrar_profile.center:
            raise PermissionDenied
            
    return render(request, 'camps/acknowledgement.html', {'reg': reg, 'camp': camp})

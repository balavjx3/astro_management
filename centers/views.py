from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db import transaction
from django.core.exceptions import PermissionDenied
from .models import Center, RegistrarProfile
from accounts.models import User

def is_super_admin(user):
    if user.is_authenticated and user.is_super_admin:
        return True
    raise PermissionDenied

@login_required
@user_passes_test(is_super_admin)
def center_list(request):
    centers = Center.objects.all().order_by('-created_at')
    return render(request, 'centers/list.html', {'centers': centers})

@login_required
@user_passes_test(is_super_admin)
def center_add(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        code = request.POST.get('code')
        district = request.POST.get('district')
        address = request.POST.get('address')
        contact_number = request.POST.get('contact_number')
        is_active = request.POST.get('is_active') == 'on' or request.POST.get('is_active') == 'true' or request.POST.get('is_active') == '1'
        
        try:
            center = Center.objects.create(
                name=name,
                code=code.upper(),
                district=district,
                address=address,
                contact_number=contact_number,
                is_active=is_active
            )
            messages.success(request, f'Center {center.name} created successfully.')
            return redirect('centers:list')
        except Exception as e:
            messages.error(request, f'Error creating center: {str(e)}')
            
    return render(request, 'centers/form.html', {'title': 'Add Center'})

@login_required
@user_passes_test(is_super_admin)
def center_edit(request, pk):
    center = get_object_or_404(Center, id=pk)
    if request.method == 'POST':
        center.name = request.POST.get('name')
        center.code = request.POST.get('code').upper()
        center.district = request.POST.get('district')
        center.address = request.POST.get('address')
        center.contact_number = request.POST.get('contact_number')
        center.is_active = request.POST.get('is_active') == 'on' or request.POST.get('is_active') == 'true' or request.POST.get('is_active') == '1' or False
        
        try:
            center.save()
            messages.success(request, f'Center {center.name} updated successfully.')
            return redirect('centers:list')
        except Exception as e:
            messages.error(request, f'Error updating center: {str(e)}')
            
    return render(request, 'centers/form.html', {'title': 'Edit Center', 'center': center})

@login_required
@user_passes_test(is_super_admin)
def center_delete(request, pk):
    center = get_object_or_404(Center, id=pk)
    if request.method == 'POST':
        try:
            center.delete()
            messages.success(request, 'Center deleted successfully.')
        except Exception as e:
            messages.error(request, f'Error deleting center: {str(e)}')
    return redirect('centers:list')


@login_required
@user_passes_test(is_super_admin)
def registrar_list(request):
    registrars = RegistrarProfile.objects.all().order_by('-created_at')
    return render(request, 'registrars/list.html', {'registrars': registrars})

@login_required
@user_passes_test(is_super_admin)
def registrar_add(request):
    centers = Center.objects.filter(is_active=True)
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        teacher_name = request.POST.get('teacher_name')
        center_id = request.POST.get('center')
        place = request.POST.get('place')
        contact_number = request.POST.get('contact_number')
        email = request.POST.get('email')
        degree = request.POST.get('degree')
        experience = request.POST.get('experience')
        current_workplace = request.POST.get('current_workplace')
        position = request.POST.get('position')
        
        center = get_object_or_404(Center, id=center_id) if center_id else None
        
        try:
            with transaction.atomic():
                # Create user first
                user = User.objects.create_user(
                    username=username,
                    password=password,
                    role='REGISTRAR',
                    email=email,
                    phone=contact_number
                )
                
                # Create registrar profile
                profile = RegistrarProfile.objects.create(
                    user=user,
                    center=center,
                    teacher_name=teacher_name,
                    place=place,
                    contact_number=contact_number,
                    email=email,
                    degree=degree,
                    experience=experience,
                    current_workplace=current_workplace,
                    position=position
                )
                
            messages.success(request, f'Registrar account created for {profile.teacher_name}.')
            return redirect('centers:registrar_list')
        except Exception as e:
            messages.error(request, f'Error creating registrar: {str(e)}')
            
    return render(request, 'registrars/form.html', {'title': 'Add Registrar (Vidyathipathi)', 'centers': centers})

@login_required
@user_passes_test(is_super_admin)
def registrar_edit(request, pk):
    profile = get_object_or_404(RegistrarProfile, id=pk)
    centers = Center.objects.filter(is_active=True)
    
    if request.method == 'POST':
        profile.teacher_name = request.POST.get('teacher_name')
        center_id = request.POST.get('center')
        profile.place = request.POST.get('place')
        profile.contact_number = request.POST.get('contact_number')
        profile.email = request.POST.get('email')
        profile.degree = request.POST.get('degree')
        profile.experience = request.POST.get('experience')
        profile.current_workplace = request.POST.get('current_workplace')
        profile.position = request.POST.get('position')
        
        profile.center = get_object_or_404(Center, id=center_id) if center_id else None
        
        # update password if provided
        new_password = request.POST.get('password')
        
        try:
            with transaction.atomic():
                profile.save()
                
                # Also update corresponding User object
                user = profile.user
                user.email = profile.email
                user.phone = profile.contact_number
                if new_password:
                    user.set_password(new_password)
                user.save()
                
            messages.success(request, f'Registrar profile for {profile.teacher_name} updated.')
            return redirect('centers:registrar_list')
        except Exception as e:
            messages.error(request, f'Error updating registrar: {str(e)}')
            
    return render(request, 'registrars/form.html', {'title': 'Edit Registrar', 'profile': profile, 'centers': centers})

@login_required
@user_passes_test(is_super_admin)
def registrar_delete(request, pk):
    profile = get_object_or_404(RegistrarProfile, id=pk)
    if request.method == 'POST':
        try:
            with transaction.atomic():
                user = profile.user
                profile.delete()
                user.delete() # Remove the user login account as well
            messages.success(request, 'Registrar deleted successfully.')
        except Exception as e:
            messages.error(request, f'Error deleting registrar: {str(e)}')
    return redirect('centers:registrar_list')

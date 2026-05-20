from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.core.exceptions import PermissionDenied
from .models import Convocation, ConvocationImage

def is_super_admin(user):
    if user.is_authenticated and user.is_super_admin:
        return True
    raise PermissionDenied

@login_required
def convocation_list(request):
    convocations = Convocation.objects.all().order_by('-date')
    return render(request, 'convocations/list.html', {'convocations': convocations})

@login_required
@user_passes_test(is_super_admin)
def convocation_add(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        place = request.POST.get('place')
        date = request.POST.get('date')
        number_of_students = request.POST.get('number_of_students', 0)
        description = request.POST.get('description')
        
        try:
            convocation = Convocation.objects.create(
                title=title,
                place=place,
                date=date,
                number_of_students=number_of_students,
                description=description
            )
            messages.success(request, f'Convocation "{convocation.title}" created successfully.')
            return redirect('convocations:list')
        except Exception as e:
            messages.error(request, f'Error creating convocation: {str(e)}')
            
    return render(request, 'convocations/form.html', {'title': 'Add Convocation'})

@login_required
@user_passes_test(is_super_admin)
def convocation_edit(request, pk):
    convocation = get_object_or_404(Convocation, id=pk)
    if request.method == 'POST':
        convocation.title = request.POST.get('title')
        convocation.place = request.POST.get('place')
        convocation.date = request.POST.get('date')
        convocation.number_of_students = request.POST.get('number_of_students', 0)
        convocation.description = request.POST.get('description')
        
        try:
            convocation.save()
            messages.success(request, f'Convocation "{convocation.title}" updated successfully.')
            return redirect('convocations:list')
        except Exception as e:
            messages.error(request, f'Error updating convocation: {str(e)}')
            
    return render(request, 'convocations/form.html', {'title': 'Edit Convocation', 'convocation': convocation})

@login_required
@user_passes_test(is_super_admin)
def convocation_delete(request, pk):
    convocation = get_object_or_404(Convocation, id=pk)
    if request.method == 'POST':
        try:
            convocation.delete()
            messages.success(request, 'Convocation deleted successfully.')
        except Exception as e:
            messages.error(request, f'Error deleting convocation: {str(e)}')
    return redirect('convocations:list')


@login_required
def convocation_gallery(request, convocation_id):
    convocation = get_object_or_404(Convocation, id=convocation_id)
    images = convocation.images.all()
    return render(request, 'convocations/gallery.html', {'convocation': convocation, 'images': images})

@login_required
@user_passes_test(is_super_admin)
def gallery_add(request, convocation_id):
    convocation = get_object_or_404(Convocation, id=convocation_id)
    if request.method == 'POST' and request.FILES.getlist('images'):
        images = request.FILES.getlist('images')
        caption = request.POST.get('caption')
        
        success_count = 0
        error_messages = []
        for image in images:
            try:
                ConvocationImage.objects.create(
                    convocation=convocation,
                    image=image,
                    caption=caption
                )
                success_count += 1
            except Exception as e:
                error_messages.append(f'Error uploading {image.name}: {str(e)}')
        
        if success_count > 0:
            messages.success(request, f'Successfully uploaded {success_count} images to convocation gallery.')
        if error_messages:
            messages.error(request, ' | '.join(error_messages))
            
        return redirect('convocations:gallery', convocation_id=convocation.id)
            
    return render(request, 'convocations/gallery_add.html', {'convocation': convocation})

@login_required
@user_passes_test(is_super_admin)
def gallery_delete(request, pk):
    image = get_object_or_404(ConvocationImage, id=pk)
    convocation_id = image.convocation.id
    if request.method == 'POST':
        try:
            image.delete()
            messages.success(request, 'Gallery image deleted.')
        except Exception as e:
            messages.error(request, f'Error deleting image: {str(e)}')
    return redirect('convocations:gallery', convocation_id=convocation_id)

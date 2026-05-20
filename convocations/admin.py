from django.contrib import admin
from .models import Convocation, ConvocationImage

class ConvocationImageInline(admin.TabularInline):
    model = ConvocationImage
    extra = 1

@admin.register(Convocation)
class ConvocationAdmin(admin.ModelAdmin):
    list_display = ('title', 'place', 'date', 'number_of_students')
    list_filter = ('date', 'place')
    search_fields = ('title', 'place')
    inlines = [ConvocationImageInline]

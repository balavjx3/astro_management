from django.db import models

class Convocation(models.Model):
    title = models.CharField(max_length=255)
    place = models.CharField(max_length=255)
    date = models.DateField()
    number_of_students = models.IntegerField(default=0)
    description = models.TextField(blank=True, null=True)
    
    def __str__(self):
        return f"{self.title} - {self.place} ({self.date})"

class ConvocationImage(models.Model):
    convocation = models.ForeignKey(Convocation, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='convocations/gallery/')
    caption = models.CharField(max_length=255, blank=True, null=True)
    
    def __str__(self):
        return f"Image for {self.convocation.title}"

import io
from django.http import FileResponse
from django.shortcuts import get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import landscape, A4
from reportlab.lib.units import inch
from .models import Certificate

def is_admin_or_registrar(user):
    return user.is_authenticated and (user.is_super_admin or user.is_registrar)

@login_required
@user_passes_test(is_admin_or_registrar)
def generate_pdf(request, certificate_id):
    certificate = get_object_or_404(Certificate, id=certificate_id)
    
    # Create a file-like buffer to receive PDF data.
    buffer = io.BytesIO()

    # Create the PDF object, using the buffer as its "file."
    p = canvas.Canvas(buffer, pagesize=landscape(A4))
    width, height = landscape(A4)
    
    # Draw a simple border
    p.setLineWidth(5)
    p.setStrokeColorRGB(0.85, 0.73, 0.35) # Gold
    p.rect(0.5*inch, 0.5*inch, width - 1*inch, height - 1*inch)
    
    p.setLineWidth(1)
    p.rect(0.6*inch, 0.6*inch, width - 1.2*inch, height - 1.2*inch)

    # Trust Name
    p.setFont("Helvetica-Bold", 30)
    p.setFillColorRGB(0.06, 0.13, 0.15) # Dark Blue
    p.drawCentredString(width/2, height - 2*inch, "Muruga Jothida Vidyalaya Trust")
    
    # Certificate Title
    p.setFont("Helvetica", 20)
    p.setFillColorRGB(0, 0, 0)
    p.drawCentredString(width/2, height - 2.8*inch, "Certificate of Completion")
    
    # Content
    p.setFont("Helvetica", 14)
    p.drawCentredString(width/2, height - 3.8*inch, "This is to certify that")
    
    # Student Name
    p.setFont("Helvetica-Bold", 24)
    p.setFillColorRGB(0.06, 0.13, 0.15)
    p.drawCentredString(width/2, height - 4.5*inch, certificate.student.name.upper())
    
    p.setFont("Helvetica", 14)
    p.setFillColorRGB(0, 0, 0)
    p.drawCentredString(width/2, height - 5.2*inch, f"has successfully completed the {certificate.course.get_name_display()}")
    
    p.drawCentredString(width/2, height - 5.8*inch, f"and is awarded the title of")
    
    # Award Name
    p.setFont("Helvetica-Bold", 20)
    p.setFillColorRGB(0.85, 0.73, 0.35)
    p.drawCentredString(width/2, height - 6.5*inch, certificate.course.award_name.upper())
    
    # Footer Details
    p.setFont("Helvetica", 10)
    p.setFillColorRGB(0, 0, 0)
    p.drawString(1*inch, 1.2*inch, f"Reg No: {certificate.student.registration_number}")
    p.drawString(1*inch, 1*inch, f"Cert No: {certificate.certificate_number}")
    p.drawString(1*inch, 0.8*inch, f"Date: {certificate.issue_date.strftime('%B %d, %Y')}")
    
    # Signature placeholder
    p.drawCentredString(width - 2*inch, 1.2*inch, "________________________")
    p.drawCentredString(width - 2*inch, 1*inch, "Authorized Signatory")
    
    # Verification
    p.setFont("Helvetica-Oblique", 8)
    p.drawCentredString(width/2, 0.8*inch, f"Verify at: mjvtrust.org/verify?code={certificate.verification_code}")

    # Close the PDF object cleanly, and we're done.
    p.showPage()
    p.save()

    # FileResponse sets the Content-Disposition header so that browsers
    # present the option to save the file.
    buffer.seek(0)
    return FileResponse(buffer, as_attachment=False, filename=f'{certificate.student.registration_number}_certificate.pdf')

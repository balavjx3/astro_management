import datetime
from django.core.management.base import BaseCommand
from django.db import transaction
from django.contrib.auth import get_user_model
from centers.models import Center, RegistrarProfile
from courses.models import Course
from students.models import Student
from exams.models import ExamSubject, ExamResult, SubjectMark
from camps.models import Camp, CampRegistration
from convocations.models import Convocation

User = get_user_model()

class Command(BaseCommand):
    help = 'Seeds the database with realistic demo data for the MJV Trust Web Application'

    def handle(self, *args, **options):
        self.stdout.write('Starting database seed...')
        
        try:
            with transaction.atomic():
                self.clear_existing_data()
                
                super_admin = self.create_users()
                centers = self.create_centers()
                self.create_registrar_profiles(centers)
                courses = self.create_courses_and_subjects()
                students = self.create_students(centers, courses)
                self.create_exam_results(students)
                camps = self.create_camps(centers)
                self.create_camp_registrations(camps)
                self.create_convocations()
                
            self.stdout.write(self.style.SUCCESS('Successfully seeded database with demo data!'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Seeding failed: {str(e)}'))

    def clear_existing_data(self):
        self.stdout.write('Clearing existing data...')
        Convocation.objects.all().delete()
        CampRegistration.objects.all().delete()
        Camp.objects.all().delete()
        SubjectMark.objects.all().delete()
        ExamResult.objects.all().delete()
        ExamSubject.objects.all().delete()
        Student.objects.all().delete()
        RegistrarProfile.objects.all().delete()
        Center.objects.all().delete()
        Course.objects.all().delete()
        
        # Keep superusers if they exist, but remove other users
        User.objects.filter(is_superuser=False).delete()
        User.objects.filter(username='admin').delete()

    def create_users(self):
        self.stdout.write('Creating users...')
        # Super Admin
        admin_user = User.objects.create_superuser(
            username='admin',
            email='admin@mjvtrust.org',
            password='admin',
            role='SUPER_ADMIN',
            phone='9999999999'
        )
        return admin_user

    def create_centers(self):
        self.stdout.write('Creating centers...')
        c1 = Center.objects.create(
            name="MJV Chennai Center",
            code="CHE",
            district="Chennai",
            address="12, Cathedral Road, Gopalapuram, Chennai - 600086",
            contact_number="04428114321",
            is_active=True
        )
        c2 = Center.objects.create(
            name="MJV Coimbatore Center",
            code="CJB",
            district="Coimbatore",
            address="45, Avinashi Road, Peelamedu, Coimbatore - 641004",
            contact_number="04222567890",
            is_active=True
        )
        c3 = Center.objects.create(
            name="MJV Madurai Center",
            code="MDU",
            district="Madurai",
            address="8, Bypass Road, Kalavasal, Madurai - 625016",
            contact_number="04522345678",
            is_active=True
        )
        c4 = Center.objects.create(
            name="MJV Trichy Center",
            code="TRY",
            district="Trichy",
            address="102, West Boulevard Road, Trichy - 620002",
            contact_number="04312700100",
            is_active=True
        )
        return [c1, c2, c3, c4]

    def create_registrar_profiles(self, centers):
        self.stdout.write('Creating registrar profiles...')
        
        # Coimbatore Registrar
        u_cjb = User.objects.create_user(
            username='cjb_registrar',
            email='cjb@mjvtrust.org',
            password='password',
            role='REGISTRAR',
            phone='9843012345'
        )
        RegistrarProfile.objects.create(
            user=u_cjb,
            center=centers[1],
            teacher_name="Dr. S. Kalyanasundaram",
            place="Coimbatore",
            contact_number="9843012345",
            email="cjb@mjvtrust.org",
            degree="M.A. Astrology, Ph.D.",
            experience="15 Years",
            current_workplace="MJV Trust Coimbatore",
            position="Senior Lecturer"
        )

        # Chennai Registrar
        u_che = User.objects.create_user(
            username='che_registrar',
            email='che@mjvtrust.org',
            password='password',
            role='REGISTRAR',
            phone='9840012345'
        )
        RegistrarProfile.objects.create(
            user=u_che,
            center=centers[0],
            teacher_name="Shri R. Annamalai",
            place="Chennai",
            contact_number="9840012345",
            email="che@mjvtrust.org",
            degree="Jyotish Visharada",
            experience="10 Years",
            current_workplace="Independent Astrological Consultant",
            position="Regional Head & Instructor"
        )

        # Madurai Registrar
        u_mdu = User.objects.create_user(
            username='mdu_registrar',
            email='mdu@mjvtrust.org',
            password='password',
            role='REGISTRAR',
            phone='9842012345'
        )
        RegistrarProfile.objects.create(
            user=u_mdu,
            center=centers[2],
            teacher_name="Smt. Meenakshi Sundaram",
            place="Madurai",
            contact_number="9842012345",
            email="mdu@mjvtrust.org",
            degree="B.Sc, D.Astro",
            experience="8 Years",
            current_workplace="Madurai Astro Academy",
            position="Resident Instructor"
        )

    def create_courses_and_subjects(self):
        self.stdout.write('Creating courses and subjects...')
        
        # 1. Basic Level
        c_basic = Course.objects.create(
            name='BASIC',
            duration_months=6,
            award_name='Jyotish Ratna',
            description='Foundation course covering basic astronomical concepts, horoscope drawing, and panchangam usage.',
            is_active=True
        )
        ExamSubject.objects.create(course=c_basic, name="Introduction to Astronomy", max_marks=100, passing_marks=50)
        ExamSubject.objects.create(course=c_basic, name="Horoscope Chart Calculations", max_marks=100, passing_marks=50)
        ExamSubject.objects.create(course=c_basic, name="Panchanga Reading & Principles", max_marks=100, passing_marks=50)

        # 2. Advanced Level
        c_adv = Course.objects.create(
            name='ADVANCED',
            duration_months=12,
            award_name='Jyotish Visharad',
            description='Deep dive into predictive astrology including Vimshottari dasha, planetary transits, and Vastu principles.',
            is_active=True
        )
        ExamSubject.objects.create(course=c_adv, name="Predictive Astrological Techniques", max_marks=100, passing_marks=50)
        ExamSubject.objects.create(course=c_adv, name="Dasha & Transit Analysis", max_marks=100, passing_marks=50)
        ExamSubject.objects.create(course=c_adv, name="Vastu Shastra Foundations", max_marks=100, passing_marks=50)

        # 3. Master Level
        c_master = Course.objects.create(
            name='MASTER',
            duration_months=18,
            award_name='Jyotish Bhaskar',
            description='Advanced training in Prasna (horary) astrology, Muhurtha selection, and medical horoscope reading.',
            is_active=True
        )
        ExamSubject.objects.create(course=c_master, name="Prasna Astrology (Horary)", max_marks=100, passing_marks=50)
        ExamSubject.objects.create(course=c_master, name="Muhurtha Selection & Auspicious Dates", max_marks=100, passing_marks=50)
        ExamSubject.objects.create(course=c_master, name="Medical Astrology & Remedial Measures", max_marks=100, passing_marks=50)

        # 4. Research Level
        c_research = Course.objects.create(
            name='RESEARCH',
            duration_months=24,
            award_name='Jyotish Shiromani',
            description='Research program focusing on case studies, historical texts analysis, and a final thesis submission.',
            is_active=True
        )
        ExamSubject.objects.create(course=c_research, name="Astrological Research Methodology", max_marks=100, passing_marks=50)
        ExamSubject.objects.create(course=c_research, name="Thesis Defense & Case Studies", max_marks=100, passing_marks=50)
        
        return [c_basic, c_adv, c_master, c_research]

    def create_students(self, centers, courses):
        self.stdout.write('Creating students...')
        
        student_data = [
            # Chennai Students
            {"name": "Aravind Swamy", "father": "K. Swamy", "dob": "1995-04-12", "phone": "9840112233", "email": "aravind@gmail.com", "edu": "B.E. Computer Science", "center": centers[0], "course": courses[0]},
            {"name": "Bala Murugan", "father": "M. Murugan", "dob": "1992-08-23", "phone": "9840223344", "email": "bala@gmail.com", "edu": "MBA Finance", "center": centers[0], "course": courses[0]},
            {"name": "Divya Karthik", "father": "G. Karthik", "dob": "1997-11-05", "phone": "9840334455", "email": "divya@gmail.com", "edu": "M.Sc. Physics", "center": centers[0], "course": courses[1]},
            
            # Coimbatore Students
            {"name": "Elango K", "father": "P. Kumar", "dob": "1990-01-15", "phone": "9843112233", "email": "elango@gmail.com", "edu": "B.Com", "center": centers[1], "course": courses[1]},
            {"name": "Ganesh Kumar", "father": "L. Kumar", "dob": "1993-06-30", "phone": "9843223344", "email": "ganesh@gmail.com", "edu": "B.A. Tamil", "center": centers[1], "course": courses[1]},
            {"name": "Harish Raghavan", "father": "V. Raghavan", "dob": "1996-09-18", "phone": "9843334455", "email": "harish@gmail.com", "edu": "M.Tech Mechanical", "center": centers[1], "course": courses[2]},
            
            # Madurai Students
            {"name": "Indira Priyadarshini", "father": "S. Priyadarshini", "dob": "1994-03-27", "phone": "9842112233", "email": "indira@gmail.com", "edu": "B.Sc. Chemistry", "center": centers[2], "course": courses[2]},
            {"name": "Jayakumar R", "father": "M. Ramasamy", "dob": "1991-07-14", "phone": "9842233445", "email": "jay@gmail.com", "edu": "M.A. History", "center": centers[2], "course": courses[2]},
            {"name": "Karthik Raja", "father": "T. Raja", "dob": "1998-12-01", "phone": "9842344556", "email": "karthik@gmail.com", "edu": "B.E. EEE", "center": centers[2], "course": courses[3]},
            
            # Trichy Students
            {"name": "Latha Mahesh", "father": "J. Mahesh", "dob": "1989-05-19", "phone": "9841122334", "email": "latha@gmail.com", "edu": "M.Com", "center": centers[3], "course": courses[3]},
            {"name": "Manoj Prabhakar", "father": "A. Prabhakar", "dob": "1995-10-10", "phone": "9841233445", "email": "manoj@gmail.com", "edu": "B.Sc. Mathematics", "center": centers[3], "course": courses[0]},
            {"name": "Nandhini Devi", "father": "R. Devi", "dob": "1997-02-28", "phone": "9841344556", "email": "nandhini@gmail.com", "edu": "M.A. English", "center": centers[3], "course": courses[1]}
        ]
        
        students = []
        for s in student_data:
            student = Student.objects.create(
                name=s["name"],
                father_name=s["father"],
                address=f"D/O or S/O {s['father']}, Street Name, {s['center'].district} District",
                center=s["center"],
                current_course=s["course"],
                dob=datetime.datetime.strptime(s["dob"], "%y-%m-%d" if "%y" in s["dob"] else "%Y-%m-%d").date(),
                phone=s["phone"],
                email=s["email"],
                education=s["edu"]
            )
            students.append(student)
            
        return students

    def create_exam_results(self, students):
        self.stdout.write('Creating exam results...')
        
        # Let's seed exam marks for some students.
        # Chennai basic students (Passing)
        s1 = students[0] # Aravind Swamy (Basic)
        r1 = ExamResult.objects.create(
            student=s1,
            course=s1.current_course,
            exam_date=datetime.date(2025, 12, 10),
        )
        for subject in s1.current_course.subjects.all():
            SubjectMark.objects.create(exam_result=r1, subject=subject, marks_obtained=85)
        r1.calculate_result()

        # Chennai basic students (Failing one subject)
        s2 = students[1] # Bala Murugan (Basic)
        r2 = ExamResult.objects.create(
            student=s2,
            course=s2.current_course,
            exam_date=datetime.date(2025, 12, 10),
        )
        subjects = list(s2.current_course.subjects.all())
        SubjectMark.objects.create(exam_result=r2, subject=subjects[0], marks_obtained=75)
        SubjectMark.objects.create(exam_result=r2, subject=subjects[1], marks_obtained=42) # Failed (passing is 50)
        SubjectMark.objects.create(exam_result=r2, subject=subjects[2], marks_obtained=68)
        r2.calculate_result()

        # Coimbatore students (High performance)
        s3 = students[3] # Elango K (Advanced)
        r3 = ExamResult.objects.create(
            student=s3,
            course=s3.current_course,
            exam_date=datetime.date(2025, 12, 11),
        )
        for subject in s3.current_course.subjects.all():
            SubjectMark.objects.create(exam_result=r3, subject=subject, marks_obtained=92)
        r3.calculate_result()

        s4 = students[4] # Ganesh Kumar (Advanced)
        r4 = ExamResult.objects.create(
            student=s4,
            course=s4.current_course,
            exam_date=datetime.date(2025, 12, 11),
        )
        for subject in s4.current_course.subjects.all():
            SubjectMark.objects.create(exam_result=r4, subject=subject, marks_obtained=55)
        r4.calculate_result()

    def create_camps(self, centers):
        self.stdout.write('Creating camps...')
        
        camp1 = Camp.objects.create(
            name="Practical Horoscope Prediction & Analysis Camp",
            description="A hands-on workshop focused on analyzing real charts brought by participants, identifying planetary dasha effects, and prescribing astro remedies.",
            center=centers[1], # Coimbatore
            date=datetime.date(2026, 6, 15)
        )
        
        camp2 = Camp.objects.create(
            name="Vastu Shastra & Residential Planning Masterclass",
            description="Special session on mapping residential layout directions, identifying structural defects, and learning corrective Vastu methods without demolition.",
            center=centers[2], # Madurai
            date=datetime.date(2026, 7, 20)
        )
        
        camp3 = Camp.objects.create(
            name="Muhurtha selection & Prasna Astrology Workshop",
            description="Focusing on rapid horoscope creation for horary prasna queries, selecting auspicious subha muhurthas for marriages and housewarmings.",
            center=centers[0], # Chennai
            date=datetime.date(2026, 8, 10)
        )
        return [camp1, camp2, camp3]

    def create_camp_registrations(self, camps):
        self.stdout.write('Creating camp registrations...')
        
        # Coimbatore Camp
        registrants_cjb = [
            {"name": "Siddharth Verma", "email": "sid@yahoo.com", "phone": "9003112233", "grade": "BASIC", "attended": True},
            {"name": "Radhika Nair", "email": "radhika@gmail.com", "phone": "9003223344", "grade": "ADVANCE", "attended": True},
            {"name": "Vijay Shankar", "email": "vijay@outlook.com", "phone": "9003334455", "grade": "BASIC", "attended": False},
            {"name": "Meera Krishnan", "email": "", "phone": "9003445566", "grade": "ADVANCE", "attended": True}
        ]
        for reg in registrants_cjb:
            CampRegistration.objects.create(
                camp=camps[0],
                name=reg["name"],
                email=reg["email"],
                phone=reg["phone"],
                grade=reg["grade"],
                is_attended=reg["attended"]
            )

        # Madurai Camp
        registrants_mdu = [
            {"name": "Subramanian P", "email": "subbu@gmail.com", "phone": "9123456789", "grade": "BASIC", "attended": True},
            {"name": "Kalpana Chawla", "email": "kalpana@gmail.com", "phone": "9123456780", "grade": "ADVANCE", "attended": False},
            {"name": "Ramesh Bala", "email": "ramesh@gmail.com", "phone": "9123456781", "grade": "BASIC", "attended": False}
        ]
        for reg in registrants_mdu:
            CampRegistration.objects.create(
                camp=camps[1],
                name=reg["name"],
                email=reg["email"],
                phone=reg["phone"],
                grade=reg["grade"],
                is_attended=reg["attended"]
            )

    def create_convocations(self):
        self.stdout.write('Creating convocations...')
        
        Convocation.objects.create(
            title="12th Annual Convocation Ceremony 2024",
            place="Kalaignar Arangam, Teynampet, Chennai",
            date=datetime.date(2024, 4, 15),
            number_of_students=112,
            description="Presided over by senior Vedic scholars and trustees. Certificates of Jyotish Ratna and Jyotish Visharad were awarded to 112 successful students."
        )

        Convocation.objects.create(
            title="13th Annual Convocation Ceremony 2025",
            place="SNR College Auditorium, Coimbatore",
            date=datetime.date(2025, 5, 20),
            number_of_students=138,
            description="Chief Guest Address by prominent academicians. Dr. S. Kalyanasundaram presented the outstanding student awards."
        )
        
        Convocation.objects.create(
            title="14th Annual Convocation Ceremony 2026",
            place="Raja Muthiah Mandram, Madurai",
            date=datetime.date(2026, 5, 10),
            number_of_students=155,
            description="Recent grand convocation event awarding degrees up to Research level (Jyotish Shiromani). Attended by students across all 4 training centers."
        )

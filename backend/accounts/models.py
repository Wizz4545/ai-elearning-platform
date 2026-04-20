from django.db import models
from django.contrib.auth.models import User
from django.dispatch import receiver
from django.db.models.signals import post_save


class StudentProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)

    full_name = models.CharField(max_length=200, blank=True)
    registration_number = models.CharField(max_length=50, blank=True)
    course = models.CharField(max_length=150, blank=True)
    year_of_study = models.IntegerField(null=True, blank=True)

    def __str__(self):
        return self.user.username

def get_student_profile(user):
    try:
        return user.studentprofile
    except:
        return None
    



class Course(models.Model):
    name = models.CharField(max_length=200)
    code = models.CharField(max_length=20, unique=True)
    description = models.TextField()
    credits = models.IntegerField(default=3)
    semester = models.IntegerField(choices=[
        (1, "Semester 1"),
        (2, "Semester 2")
    ])
    
    year = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.code} - {self.name}"
    

class Enrollment(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE)
    course = models.ForeignKey("Course", on_delete=models.CASCADE)
    enrolled_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student.user.username} enrolled in {self.course.code}"    
    
    
class Module(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="modules")
    title = models.CharField(max_length=200)
    order = models.PositiveIntegerField()

    def __str__(self):
        return f"{self.course.name} - {self.title}"
    
class Lesson(models.Model):
    module = models.ForeignKey(Module, on_delete=models.CASCADE, related_name="lessons")
    title = models.CharField(max_length=200)
    content = models.TextField()
    video_url = models.URLField(blank=True, null=True)
    notes_file = models.FileField(upload_to="lesson_notes/", blank=True, null=True)
    order = models.PositiveIntegerField()

    def __str__(self):
        return self.title    
    
    
class Quiz(models.Model):
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name="quizzes")
    title = models.CharField(max_length=200)

    def __str__(self):
        return self.title
    
class Question(models.Model):
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name="questions")
    question_text = models.TextField()

    def __str__(self):
        return self.question_text

class Answer(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name="answers")
    answer_text = models.CharField(max_length=255)
    is_correct = models.BooleanField(default=False)

    def __str__(self):
        return self.answer_text
    
class LessonProgress(models.Model):
    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE)
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE)
    completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)
    
class QuizAttempt(models.Model):

    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE)
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE)

    score = models.IntegerField()
    total_questions = models.IntegerField()

    attempted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.student.user.username} - {self.quiz.title}"
    
class Assessment(models.Model):

    ASSESSMENT_TYPES = [
        ('CAT1', 'CAT 1'),
        ('CAT2', 'CAT 2'),
        ('CAT3', 'CAT 3'),
        ('EXAM', 'Final Exam'),
    ]
    weight = models.FloatField(default=0)
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="assessments")

    title = models.CharField(max_length=200)

    assessment_type = models.CharField(
        max_length=10,
        choices=ASSESSMENT_TYPES
    )

    def __str__(self):
        return f"{self.course.name} - {self.title}"
    
class AssessmentQuestion(models.Model):

    assessment = models.ForeignKey(
        Assessment,
        on_delete=models.CASCADE,
        related_name="questions"
    )

    question_text = models.TextField()

    def __str__(self):
        return self.question_text
    
class AssessmentAnswer(models.Model):

    question = models.ForeignKey(
        AssessmentQuestion,
        on_delete=models.CASCADE,
        related_name="answers"
    )

    answer_text = models.CharField(max_length=255)

    is_correct = models.BooleanField(default=False)

    def __str__(self):
        return self.answer_text    
    
class AssessmentAttempt(models.Model):

    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE)

    assessment = models.ForeignKey(Assessment, on_delete=models.CASCADE)

    score = models.IntegerField()

    total_questions = models.IntegerField()

    attempted_at = models.DateTimeField(auto_now_add=True)
    
class Attendance(models.Model):

    STATUS_CHOICES = [
        ('-', 'Not Marked'),
        ('P', 'Present'),
        ('A', 'Absent'),
    ]

    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE)
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE)

    status = models.CharField(
        max_length=1,
        choices=STATUS_CHOICES,
        default='-'
    )

    marked_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.student.user.username} - {self.lesson.title} - {self.status}"

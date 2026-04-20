from django.contrib import admin
from .models import StudentProfile,Course,Enrollment,Lesson,Module,Quiz, QuizAttempt ,Question, Answer
from .models import Assessment, AssessmentQuestion,AssessmentAnswer,AssessmentAttempt

admin.site.register(StudentProfile)
admin.site.register(Course)
admin.site.register(Enrollment)
admin.site.register(Module)
admin.site.register(Lesson)
admin.site.register(Quiz)
admin.site.register(Question)
admin.site.register(QuizAttempt)
admin.site.register(Answer)
admin.site.register(Assessment)
admin.site.register(AssessmentQuestion)
admin.site.register(AssessmentAnswer)
admin.site.register(AssessmentAttempt)

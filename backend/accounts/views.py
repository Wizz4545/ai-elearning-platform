from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .forms import StudentProfileForm
from django.http import HttpResponseForbidden
from .models import Enrollment, Course , Lesson , LessonProgress, Quiz , Answer, QuizAttempt, Assessment, AssessmentAttempt
from .models import AssessmentAnswer , AssessmentQuestion, Attendance
from django.utils import timezone


def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect("dashboard")
        else:
            messages.error(request, "Invalid username or password")

    return render(request, "login.html")

@login_required
def dashboard_view(request):
    if request.user.is_staff:
        return HttpResponseForbidden("Admins cannot access student dashboard.")

    profile = getattr(request.user, "studentprofile", None)

    enrollments = []
    if profile:
        enrollments = profile.enrollment_set.select_related("course")

    context = {
        "profile": profile,
        "enrollments": enrollments,
    }

    return render(request, "dashboard.html", context)

@login_required
def profile_view(request):
    return render(request, "profile.html")

@login_required
def settings_view(request):
    return render(request, "settings.html")

@login_required
def ai_preferences_view(request):

    student = request.user.studentprofile

    course = Course.objects.first()  # or selected course

    recommendations = get_recommendations(student, course)

    return render(request, "ai-preferences.html", {
        "recommendations": recommendations
    })


@login_required
def edit_profile(request):
    profile = getattr(request.user, 'studentprofile', None)
    
    if request.method == 'POST':
        form = StudentProfileForm(request.POST, instance=profile)
        if form.is_valid():
            form.save()
            return redirect('dashboard')  # or wherever you want
    else:
        form = StudentProfileForm(instance=profile)

    return render(request, 'profile.html', {'form': form})


def is_cat_unlocked(student, course, upto_modules):

    lessons = Lesson.objects.filter(
        module__course=course,
        module__order__lte=upto_modules
    )

    total = lessons.count()

    completed = Attendance.objects.filter(
        student=student,
        lesson__in=lessons,
        status='P'
    ).count()

    return completed == total

def course_detail(request, course_id):

    course = Course.objects.get(id=course_id)

    modules = course.modules.all().order_by("order")

    assessments = course.assessments.all()
    

    cat1 = assessments.filter(assessment_type="CAT1").first()
    cat2 = assessments.filter(assessment_type="CAT2").first()
    cat3 = assessments.filter(assessment_type="CAT3").first()
    exam = assessments.filter(assessment_type="EXAM").first()

    items = []

    for i, module in enumerate(modules, start=1):

        items.append({
            "type": "module",
            "data": module
        })
        student = request.user.studentprofile
        if i == 3 and cat1:
            unlocked = is_cat_unlocked(student, course, 3)
            
            items.append({
                "type": "assessment",
                "data": cat1,
                "unlocked": unlocked
            })

        if i == 6 and cat2:
            items.append({
                "type": "assessment",
                "data": cat2,
                "unlocked": unlocked
            })

        if i == 9 and cat3:
            items.append({
                "type": "assessment",
                "data": cat3,
                "unlocked": unlocked
            })

    if exam:
        items.append({
            "type": "assessment",
            "data": exam
        })

    return render(request, "course_detail.html", {
        "course": course,
        "items": items
    })

@login_required
def lesson_detail(request, lesson_id):

    lesson = Lesson.objects.get(id=lesson_id)
    student = request.user.studentprofile

    progress = LessonProgress.objects.filter(
        student=student,
        lesson=lesson,
        completed=True
    ).first()

    return render(request, "lesson_detail.html", {
        "lesson": lesson,
        "progress": progress
    })
    
@login_required
def complete_lesson(request, lesson_id):

    lesson = Lesson.objects.get(id=lesson_id)
    student = request.user.studentprofile

    progress, created = LessonProgress.objects.get_or_create(
        student=student,
        lesson=lesson
    )

    progress.completed = True
    progress.completed_at = timezone.now()
    progress.save()

    return redirect("lesson_detail", lesson_id=lesson.id)


@login_required
def quiz_detail(request, quiz_id):

    quiz = Quiz.objects.get(id=quiz_id)
    questions = quiz.questions.all()

    return render(request, "quiz_detail.html", {
        "quiz": quiz,
        "questions": questions
    })
    
@login_required
def submit_quiz(request, quiz_id):

    quiz = Quiz.objects.get(id=quiz_id)
    questions = quiz.questions.all()

    student = request.user.studentprofile

    score = 0
    total = questions.count()

    for question in questions:

        answer_id = request.POST.get(f"question_{question.id}")

        if answer_id:

            answer = Answer.objects.get(id=answer_id)

            if answer.is_correct:
                score += 1

    # SAVE RESULT
    QuizAttempt.objects.create(
        student=student,
        quiz=quiz,
        score=score,
        total_questions=total
    )
    
    lesson = quiz.lesson
    student = request.user.studentprofile

    Attendance.objects.update_or_create(
    student=student,
    lesson=lesson,
    defaults={'status': 'P'}
)

    return render(request, "quiz_result.html", {
        "quiz": quiz,
        "score": score,
        "total": total
    })
    
@login_required
def assessment_detail(request, assessment_id):

    assessment = Assessment.objects.get(id=assessment_id)

    questions = assessment.questions.all()

    return render(request, "assessment_detail.html", {
        "assessment": assessment,
        "questions": questions
    })
    
@login_required
def submit_assessment(request, assessment_id):

    assessment = Assessment.objects.get(id=assessment_id)

    questions = assessment.questions.all()

    student = request.user.studentprofile

    score = 0
    total = questions.count()

    for question in questions:

        answer_id = request.POST.get(f"question_{question.id}")

        if answer_id:

            answer = AssessmentAnswer.objects.get(id=answer_id)

            if answer.is_correct:
                score += 1

    AssessmentAttempt.objects.create(
        student=student,
        assessment=assessment,
        score=score,
        total_questions=total
    )

    return render(request, "assessment_result.html", {
        "assessment": assessment,
        "score": score,
        "total": total
    })
    
@login_required
def attendance_view(request, course_id):

    course = Course.objects.get(id=course_id)
    student = request.user.studentprofile

    lessons = Lesson.objects.filter(module__course=course)

    attendance_list = []

    for lesson in lessons:

        record = Attendance.objects.filter(
            student=student,
            lesson=lesson
        ).first()

        status = record.status if record else '-'

        attendance_list.append({
            "lesson": lesson,
            "status": status
        })

    return render(request, "attendance.html", {
        "course": course,
        "attendance_list": attendance_list
    })
    
def calculate_final_grade(student, course):

    attempts = AssessmentAttempt.objects.filter(
        student=student,
        assessment__course=course
    )

    total_score = 0

    for attempt in attempts:

        percentage = (attempt.score / attempt.total_questions) * 100
        weight = attempt.assessment.weight

        total_score += (percentage * weight) / 100

    return round(total_score, 2)    

def get_recommendations(student, course):

    recommendations = []

    # 1. Weak quiz performance
    quiz_attempts = QuizAttempt.objects.filter(student=student)

    for attempt in quiz_attempts:
        percentage = (attempt.score / attempt.total_questions) * 100

        if percentage < 50:
            lesson = attempt.quiz.lesson
            recommendations.append(f"Revise lesson: {lesson.title}")

    # 2. Missed attendance
    missed = Attendance.objects.filter(
        student=student,
        status='A'
    )

    for record in missed:
        recommendations.append(f"You missed: {record.lesson.title}")

    # 3. Low CAT performance
    assessments = AssessmentAttempt.objects.filter(student=student)

    for attempt in assessments:
        percentage = (attempt.score / attempt.total_questions) * 100

        if percentage < 50:
            recommendations.append(
                f"Improve in: {attempt.assessment.title}"
            )

    return recommendations

@login_required
def units_view(request):

    courses = Course.objects.all()

    return render(request, "units.html", {
        "courses": courses
    })
    
@login_required
def learning_path_view(request):

    student = request.user.studentprofile
    course = Course.objects.first()

    recommendations = get_recommendations(student, course)

    return render(request, "learning_path.html", {
        "recommendations": recommendations
    })
    
@login_required
def progress_view(request):

    student = request.user.studentprofile

    completed = LessonProgress.objects.filter(
        student=student,
        completed=True
    ).count()

    total = Lesson.objects.count()

    percentage = (completed / total * 100) if total > 0 else 0

    return render(request, "progress.html", {
        "completed": completed,
        "total": total,
        "percentage": round(percentage, 1)
    })
    
@login_required
def assessments_view(request):

    student = request.user.studentprofile

    attempts = AssessmentAttempt.objects.filter(student=student)

    return render(request, "assessments.html", {
        "attempts": attempts
    })
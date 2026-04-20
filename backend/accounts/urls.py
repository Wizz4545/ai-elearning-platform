from django.urls import path
from .views import login_view,dashboard_view,profile_view,settings_view,ai_preferences_view,edit_profile,course_detail, lesson_detail, complete_lesson, quiz_detail
from .views import submit_quiz, assessment_detail,submit_assessment
from .views import learning_path_view,units_view,progress_view,assessments_view
urlpatterns = [
    path("login/", login_view, name="login"),
    path("dashboard/", dashboard_view, name="dashboard"),
    path("profile/", profile_view, name="profile"),
    path("settings/", settings_view, name="settings"),
    path("ai-preferences/", ai_preferences_view, name="ai-preferences"),
    path('profile/', edit_profile, name='profile'),
    path("lesson/<int:lesson_id>/", lesson_detail, name="lesson_detail"),
    path("course/<int:course_id>/", course_detail, name="course_detail"),
    path("quiz/<int:quiz_id>/", quiz_detail, name="quiz_detail"),
    path("lesson/<int:lesson_id>/complete/", complete_lesson, name="complete_lesson"),
    path("quiz/<int:quiz_id>/submit/", submit_quiz, name="submit_quiz"),
    path("assessment/<int:assessment_id>/", assessment_detail, name="assessment_detail"),
    path("assessment/<int:assessment_id>/submit/", submit_assessment, name="submit_assessment"),
    path("units/", units_view, name="units"),
    path("learning-path/", learning_path_view, name="learning_path"),
    path("progress/", progress_view, name="progress"),
    path("assessments/", assessments_view, name="assessments"),
]

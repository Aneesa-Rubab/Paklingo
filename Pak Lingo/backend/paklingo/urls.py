from django.urls import path
from .views import (
    login_view,
    signup,
    logout_view,
    language_detail,
    content_selector,
    mark_complete,
    show_content,
    submit_quiz_answer
)
from .views import user_profile
from . import views

urlpatterns = [
    path('', login_view, name='login'),  # Login/Home
    path('api/signup/', signup, name='signup'),  # Sign up route
    path('logout/', logout_view, name='logout'),  # Logout 
    path('profile/', user_profile, name='profile'),


    # Language content routes
    path('language/<int:lang_id>/<str:content_type>/<str:level>/', views.show_content, name='show_content'),
    path('language/<int:lang_id>/', language_detail, name='language_detail'),
    path('language/<int:lang_id>/<str:content_type>/', content_selector, name='content_selector'),
    path('language/<int:lang_id>/<str:content_type>/<str:level>/', show_content, name='show_content'),
    path('language/<int:lang_id>/complete/<str:level>/', mark_complete, name='mark_complete'),

    # Quiz API route
    path('submit_quiz_answer/', submit_quiz_answer, name='submit_quiz_answer'),
]

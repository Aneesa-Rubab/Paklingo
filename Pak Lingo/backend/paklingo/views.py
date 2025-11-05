from django.shortcuts import render, get_object_or_404, redirect
from django.core.paginator import Paginator
from django.conf import settings
from django.contrib.auth import authenticate, login, logout
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.http import require_http_methods
from django.contrib.auth.decorators import login_required
from django.urls import reverse
from gtts import gTTS
import os
import logging
import json

from .models import (
    Language,
    BeginnerLesson, IntermediateLesson, AdvancedLesson,
    BeginnerExercise, IntermediateExercise, AdvancedExercise,
    BeginnerQuiz, IntermediateQuiz, AdvancedQuiz,
    UserLessonProgress, CustomUser, UserQuizProgress
)
from .forms import CustomUserCreationForm, CustomUserLoginForm

logger = logging.getLogger(__name__)

@csrf_protect
@require_http_methods(['GET', 'POST'])
def login_view(request):
    if request.user.is_authenticated:
        languages = Language.objects.all().values('id', 'name')
        languages_json = json.dumps(list(languages))
        return render(request, 'home.html', {'languages_json': languages_json})

    form = CustomUserLoginForm(request.POST or None)
    next_url = request.POST.get('next', request.GET.get('next', '/'))

    if request.method == 'POST' and form.is_valid():
        email = form.cleaned_data['email']
        password = form.cleaned_data['password']
        user = authenticate(request, email=email, password=password)
        if user is not None:
            login(request, user)
            return redirect(next_url)
        else:
            form.add_error(None, 'Invalid email or password')

    return render(request, 'login.html', {
        'form': form,
        'signup_url': reverse('signup'),
        'next': next_url
    })

from django.shortcuts import render, redirect
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.http import require_http_methods
from django.contrib.auth import login
from .forms import CustomUserCreationForm
from django.contrib import messages
from django.contrib.auth import get_user_model

User = get_user_model()

@csrf_protect
@require_http_methods(['GET', 'POST'])
def signup(request):
    if request.user.is_authenticated:
        return redirect('/')

    form = CustomUserCreationForm(request.POST or None)

    if request.method == 'POST':
        if form.is_valid():
            username = form.cleaned_data.get('username')
            email = form.cleaned_data.get('email')

            # Check for existing username
            if User.objects.filter(username=username).exists():
                form.add_error('username', 'This username is already taken.')
            # Optional: check for existing email
            elif User.objects.filter(email=email).exists():
                form.add_error('email', 'This email is already registered.')
            else:
                user = form.save()
                login(request, user)
                return redirect('/')

    return render(request, 'signup.html', {'form': form})


@login_required
@require_http_methods(['GET'])
def logout_view(request):
    logout(request)
    return redirect('login')

@login_required
def language_detail(request, lang_id):
    language = get_object_or_404(Language, id=lang_id)
    return render(request, 'language_detail.html', {'language': language})

@login_required
def content_selector(request, lang_id, content_type):
    language = get_object_or_404(Language, id=lang_id)
    progress, _ = UserLessonProgress.objects.get_or_create(user=request.user, language=language)
    return render(request, 'content_selector.html', {
        'language': language,
        'content_type': content_type,
        'progress': progress
    })

@login_required
def mark_complete(request, lang_id, level):
    language = get_object_or_404(Language, id=lang_id)
    progress, _ = UserLessonProgress.objects.get_or_create(user=request.user, language=language)

    if level == 'beginner':
        progress.beginner_completed = True
    elif level == 'intermediate' and progress.beginner_completed:
        progress.intermediate_completed = True
    elif level == 'advanced' and progress.intermediate_completed:
        progress.advanced_completed = True

    progress.save()
    return redirect('content_selector', lang_id=language.id, content_type='lessons')


def generate_tts_audio(text, lang_code):
    if not text or len(text) > 500:
        return None
    safe_name = "".join([c for c in text if c.isalnum() or c.isspace()])[:30].replace(" ", "_")
    if not safe_name:
        return None
    filename = f"{safe_name}_{lang_code}.mp3"
    filepath = os.path.join(settings.MEDIA_ROOT, 'tts', filename)
    webpath = f"/media/tts/{filename}"

    if not os.path.exists(filepath):
        try:
            tts = gTTS(text=text, lang=lang_code)
            os.makedirs(os.path.dirname(filepath), exist_ok=True)
            tts.save(filepath)
        except Exception as e:
            logger.error(f"TTS generation failed: {str(e)}")
            return None

    return webpath

from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator
from django.contrib.auth.decorators import login_required
from .models import (
    Language,
    BeginnerLesson, IntermediateLesson, AdvancedLesson,
    BeginnerExercise, IntermediateExercise, AdvancedExercise,
    BeginnerQuiz, IntermediateQuiz, AdvancedQuiz
)
from .views import generate_tts_audio  # if it's in same file, ignore this

@login_required
def show_content(request, lang_id, content_type, level):
    user = request.user  # ✅ Ensure request is used properly
    language = get_object_or_404(Language, id=lang_id)

    # Map language to text-to-speech code
    lang_code_map = {
        'Urdu': 'ur',
        'English': 'en',
        'Punjabi': 'pa',
        'Pushto': 'ps',
        'Pashto': 'ps',
        'Sindhi': 'sd'
    }
    lang_code = lang_code_map.get(language.name, 'en')

    # Fetch the relevant content
    content = []

    if content_type == 'lessons':
        if level == 'beginner':
            content = BeginnerLesson.objects.filter(language=language).order_by('id')
            for item in content:
                item.tts_url = generate_tts_audio(item.word, lang_code)
        elif level == 'intermediate':
            content = IntermediateLesson.objects.filter(language=language).order_by('id')
            for item in content:
                item.tts_url = generate_tts_audio(item.sentence, lang_code)
        elif level == 'advanced':
            content = AdvancedLesson.objects.filter(language=language).order_by('id')
            for item in content:
                item.tts_url = generate_tts_audio(item.paragraph, lang_code)

    elif content_type == 'exercises':
        if level == 'beginner':
            content = BeginnerExercise.objects.filter(language=language).order_by('id')
        elif level == 'intermediate':
            content = IntermediateExercise.objects.filter(language=language).order_by('id')
        elif level == 'advanced':
            content = AdvancedExercise.objects.filter(language=language).order_by('id')

    elif content_type == 'quizzes':
        if level == 'beginner':
            content = BeginnerQuiz.objects.filter(language=language).order_by('id')
        elif level == 'intermediate':
            content = IntermediateQuiz.objects.filter(language=language).order_by('id')
        elif level == 'advanced':
            content = AdvancedQuiz.objects.filter(language=language).order_by('id')

    # Paginate
    paginator = Paginator(content, 1)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'content_list.html', {
        'language': language,
        'content_type': content_type,
        'level': level,
        'page_obj': page_obj,
        'csrf_token': request.COOKIES.get('csrftoken'),
        'user': user  # Optional if needed in template
    })

from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.http import require_http_methods
from django.http import JsonResponse
from .models import BeginnerQuiz, IntermediateQuiz, AdvancedQuiz, UserQuizProgress
import json

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.http import require_http_methods
from django.contrib.auth.decorators import login_required
import json

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.http import require_http_methods
from django.contrib.auth.decorators import login_required
import json
import re
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.http import require_http_methods
from django.contrib.auth.decorators import login_required
import json
import re

@login_required
@csrf_protect
@require_http_methods(['GET', 'POST'])
def submit_quiz_answer(request):
    try:
        item_id = request.GET.get('item_id') if request.method == 'GET' else request.POST.get('item_id')
        level = request.GET.get('level') if request.method == 'GET' else request.POST.get('level')
        content_type = request.GET.get('content_type', 'quizzes') if request.method == 'GET' else request.POST.get('content_type', 'quizzes')

        if not item_id or not level:
            return JsonResponse({'error': 'Missing item_id or level'}, status=400)

        quiz_key = f"{content_type.lower()}_{level.lower()}_{item_id}"

        # Prevent duplicate submission
        if UserQuizProgress.objects.filter(user=request.user, quiz_id=quiz_key).exists():
            return JsonResponse({
                'is_correct': None,
                'feedback': f'You have already submitted this {content_type[:-1]}.',
                'score': 0,
                'wrong_answer': None
            })

        # Handle GET for advanced quiz/exercise hints/blanks
        if request.method == 'GET':
            if level.lower() != 'advanced':
                return JsonResponse({'error': 'Blanks or hints only available for advanced quizzes or exercises'}, status=400)

            try:
                if content_type.lower() == 'quizzes':
                    quiz = AdvancedQuiz.objects.get(id=item_id)
                elif content_type.lower() == 'exercises':
                    quiz = AdvancedExercise.objects.get(id=item_id)
                else:
                    return JsonResponse({'error': 'Invalid content type'}, status=400)

                if request.GET.get('get_blanks') == 'true':
                    # For exercises, return options; for quizzes, return correct_answers
                    if content_type.lower() == 'exercises':
                        return JsonResponse({'options': quiz.options})
                    return JsonResponse({'correct_answers': quiz.correct_answers})

                elif request.GET.get('get_hints') == 'true':
                    return JsonResponse({'hints': getattr(quiz, 'hints', [])})

                else:
                    return JsonResponse({'error': 'Invalid GET request'}, status=400)

            except (AdvancedQuiz.DoesNotExist, AdvancedExercise.DoesNotExist):
                return JsonResponse({'error': f'{content_type[:-1].capitalize()} not found'}, status=404)

        # Only allow POST for answer submission
        if request.method != 'POST':
            return JsonResponse({'error': 'Invalid method'}, status=405)

        user_answer = request.POST.get('answer')
        if not user_answer:
            return JsonResponse({'error': 'Missing answer'}, status=400)

        is_correct = False
        feedback = ''
        score = 0
        wrong_answer = False
        correct_answer = None

        try:
            level = level.lower()
            content_type = content_type.lower()

            if content_type == 'quizzes':
                if level == 'beginner':
                    quiz = BeginnerQuiz.objects.get(id=item_id)
                    user_answer_clean = user_answer.strip().lower()
                    print(f"Beginner Quiz ID: {item_id}, User Answer: {user_answer_clean}, Correct Answer: {quiz.correct_answer}")  # Debug log

                    if user_answer_clean in ['true', '1', 'yes']:
                        user_bool = True
                    elif user_answer_clean in ['false', '0', 'no']:
                        user_bool = False
                    else:
                        return JsonResponse({'error': 'Invalid answer format (must be True or False)'}, status=400)

                    is_correct = user_bool == quiz.correct_answer
                    feedback = 'Correct!' if is_correct else 'Incorrect.'
                    correct_answer = str(quiz.correct_answer) if not is_correct else None

                elif level == 'intermediate':
                    quiz = IntermediateQuiz.objects.get(id=item_id)
                    user_answer_clean = re.sub(r'\s+', ' ', user_answer.strip().lower())
                    correct_answer_clean = re.sub(r'\s+', ' ', quiz.correct_answer.strip().lower())
                    print(f"Intermediate Quiz ID: {item_id}, User Answer: {user_answer_clean}, Correct Answer: {correct_answer_clean}")  # Debug log
                    is_correct = user_answer_clean == correct_answer_clean
                    feedback = 'Correct!' if is_correct else 'Incorrect.'
                    correct_answer = quiz.correct_answer if not is_correct else None

                elif level == 'advanced':
                    quiz = AdvancedQuiz.objects.get(id=item_id)
                    user_answers = json.loads(user_answer)
                    correct_list = [re.sub(r'\s+', ' ', ans.lower().strip()) for ans in quiz.correct_answers]
                    user_list = [re.sub(r'\s+', ' ', ans.lower().strip()) for ans in user_answers]
                    print(f"Advanced Quiz ID: {item_id}, User Answers: {user_list}, Correct Answers: {correct_list}")  # Debug log
                    is_correct = user_list == correct_list
                    feedback = 'Correct!' if is_correct else 'Incorrect.'
                    correct_answer = quiz.correct_answers if not is_correct else None

                else:
                    return JsonResponse({'error': 'Invalid level type'}, status=400)

            elif content_type == 'exercises':
                if level == 'beginner':
                    quiz = BeginnerExercise.objects.get(id=item_id)
                    user_answer_clean = re.sub(r'\s+', ' ', user_answer.strip().lower())
                    correct_answer_clean = re.sub(r'\s+', ' ', quiz.correct_answer.strip().lower())
                    print(f"Beginner Exercise ID: {item_id}, User Answer: {user_answer_clean}, Correct Answer: {correct_answer_clean}")  # Debug log
                    is_correct = user_answer_clean == correct_answer_clean
                    feedback = 'Correct!' if is_correct else 'Incorrect.'
                    correct_answer = quiz.correct_answer if not is_correct else None

                elif level == 'intermediate':
                    quiz = IntermediateExercise.objects.get(id=item_id)
                    user_answer_clean = re.sub(r'\s+', ' ', user_answer.strip().lower())
                    correct_answer_clean = re.sub(r'\s+', ' ', quiz.correct_answer.strip().lower())
                    print(f"Intermediate Exercise ID: {item_id}, User Answer: {user_answer_clean}, Correct Answer: {correct_answer_clean}")  # Debug log
                    is_correct = user_answer_clean == correct_answer_clean
                    feedback = 'Correct!' if is_correct else 'Incorrect.'
                    correct_answer = quiz.correct_answer if not is_correct else None

                elif level == 'advanced':
                    quiz = AdvancedExercise.objects.get(id=item_id)
                    user_answer_clean = re.sub(r'\s+', ' ', user_answer.strip().lower())
                    correct_answer_clean = re.sub(r'\s+', ' ', quiz.correct_answer.strip().lower())
                    print(f"Advanced Exercise ID: {item_id}, User Answer: {user_answer_clean}, Correct Answer: {correct_answer_clean}")  # Debug log
                    is_correct = user_answer_clean == correct_answer_clean
                    feedback = 'Correct!' if is_correct else 'Incorrect.'
                    correct_answer = quiz.correct_answer if not is_correct else None

                else:
                    return JsonResponse({'error': 'Invalid level type'}, status=400)

            else:
                return JsonResponse({'error': 'Invalid content type'}, status=400)

            score = 10 if is_correct else 0
            wrong_answer = not is_correct

        except Exception as e:
            print(f"Error processing {content_type[:-1]} ID {item_id}: {str(e)}")  # Debug log
            return JsonResponse({'error': str(e)}, status=500)

        # Save progress
        UserQuizProgress.objects.create(
            user=request.user,
            quiz_id=quiz_key,
            is_correct=is_correct,
            score=score
        )

        response_data = {
            'is_correct': is_correct,
            'feedback': feedback,
            'score': score,
            'wrong_answer': wrong_answer
        }
        if correct_answer is not None:
            response_data['correct_answer'] = correct_answer

        return JsonResponse(response_data)

    except Exception as e:
        print(f"Server error: {str(e)}")  # Debug log
        return JsonResponse({'error': f'Server error: {str(e)}'}, status=500)
     

@login_required
def user_profile(request):
    user = request.user
    lesson_progress = UserLessonProgress.objects.filter(user=user).select_related('language')
    quiz_progress = UserQuizProgress.objects.filter(user=user).order_by('-submitted_at')

    return render(request, 'user_profile.html', {
        'user': user,
        'lesson_progress': lesson_progress,
        'quiz_progress': quiz_progress,
    })

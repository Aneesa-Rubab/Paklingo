from django.db import models

# --- Languages model ---
class Language(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name

class BeginnerLesson(models.Model):
    language = models.ForeignKey(Language, on_delete=models.CASCADE)

    word = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text="Vocabulary word (optional)"
    )
    word_translation = models.CharField(
        max_length=200,
        blank=True,
        null=True,
        help_text="Translation of the word (optional)"
    )

    sentence = models.TextField(
        blank=True,
        null=True,
        help_text="Example sentence using the word (optional)"
    )
    sentence_translation = models.TextField(
        blank=True,
        null=True,
        help_text="Translation of the sentence (optional)"
    )

    part_of_speech = models.CharField(max_length=50, blank=True)
    usage_examples = models.TextField(help_text="Provide usage examples or sentences", blank=True)
    pronunciation = models.TextField(help_text="Write how to pronounce it after breaking it down", blank=True)

    def __str__(self):
        return f"{self.word or self.sentence or 'Untitled'} - {self.language.name}"



class IntermediateLesson(models.Model):
    language = models.ForeignKey(Language, on_delete=models.CASCADE)

    word = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text="Main vocabulary word in the sentence (optional)"
    )
    word_translation = models.CharField(
        max_length=200,
        blank=True,
        null=True,
        help_text="Translation of the word (optional)"
    )

    sentence = models.TextField(
        blank=True,
        null=True,
        help_text="Sentence example (optional)"
    )
    sentence_translation = models.TextField(
        blank=True,
        null=True,
        help_text="Translation of the sentence (optional)"
    )

    paragraph = models.TextField(
        blank=True,
        null=True,
        help_text="Optional small paragraph to provide extended context"
    )
    paragraph_translation = models.TextField(
        blank=True,
        null=True,
        help_text="Translation of the paragraph (optional)"
    )

    def __str__(self):
        label = self.sentence or self.paragraph or self.word or "Untitled"
        return f"Intermediate ({self.language.name}) - {label[:30]}..."



from django.core.exceptions import ValidationError
from django.db import models

class AdvancedLesson(models.Model):
    language = models.ForeignKey(Language, on_delete=models.CASCADE)

    word = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text="Vocabulary word (optional, choose only one category)"
    )
    word_translation = models.CharField(
        max_length=200,
        blank=True,
        null=True,
        help_text="Translation of the word (optional)"
    )

    sentence = models.TextField(
        blank=True,
        null=True,
        help_text="Example sentence (optional, choose only one category)"
    )
    sentence_translation = models.TextField(
        blank=True,
        null=True,
        help_text="Translation of the sentence (optional)"
    )

    paragraph = models.TextField(
        blank=True,
        null=True,
        help_text="Paragraph for advanced learners (optional, choose only one category)"
    )
    paragraph_translation = models.TextField(
        blank=True,
        null=True,
        help_text="Translation of the paragraph (optional)"
    )

    def clean(self):
        # Ensure only one of word, sentence, or paragraph is filled
        filled = [
            bool(self.word),
            bool(self.sentence),
            bool(self.paragraph)
        ]
        if sum(filled) != 1:
            raise ValidationError("Please fill in only one of: word, sentence, or paragraph.")

    def __str__(self):
        if self.word:
            return f"Word ({self.language.name}): {self.word}"
        elif self.sentence:
            return f"Sentence ({self.language.name}): {self.sentence[:30]}..."
        elif self.paragraph:
            return f"Paragraph ({self.language.name}): {self.paragraph[:30]}..."
        return f"Advanced Lesson ({self.language.name})"



# --- Beginner Exercise Model ---
class BeginnerExercise(models.Model):
    language = models.ForeignKey(Language, on_delete=models.CASCADE)
    question = models.TextField(help_text="E.g., Translate this word or choose the correct part of speech")
    correct_answer = models.CharField(max_length=255)
    options = models.JSONField(help_text="Store multiple choice options as a list")

    def __str__(self):
        return f"Beginner Exercise ({self.language.name}) - {self.question[:30]}..."

# --- Intermediate Exercise Model ---
class IntermediateExercise(models.Model):
    language = models.ForeignKey(Language, on_delete=models.CASCADE)
    sentence = models.TextField(help_text="Sentence to be completed or translated")
    correct_answer = models.CharField(max_length=255)
    options = models.JSONField(help_text="Multiple choice or fill-in-the-blank options")

    def __str__(self):
        return f"Intermediate Exercise ({self.language.name}) - {self.sentence[:30]}..."

# --- Advanced Exercise Model ---
class AdvancedExercise(models.Model):
    language = models.ForeignKey(Language, on_delete=models.CASCADE)
    paragraph = models.TextField(help_text="Paragraph with missing words or comprehension")
    question = models.TextField(help_text="Ask about the paragraph")
    correct_answer = models.CharField(max_length=255)
    options = models.JSONField(help_text="Multiple choice options")

    def __str__(self):
        return f"Advanced Exercise ({self.language.name}) - {self.question[:30]}..."


# --- Beginner Quiz (True/False) ---
class BeginnerQuiz(models.Model):
    language = models.ForeignKey('Language', on_delete=models.CASCADE)
    question = models.TextField()
    correct_answer = models.BooleanField()  # True or False
    

    def __str__(self):
        return f"Beginner Quiz - {self.language.name}"


# --- Intermediate Quiz (Multiple Choice) ---
class IntermediateQuiz(models.Model):
    language = models.ForeignKey('Language', on_delete=models.CASCADE)
    question = models.TextField()
    options = models.JSONField()  # List of options: ["A", "B", "C", "D"]
    correct_answer = models.CharField(max_length=100)  # e.g., "B"

    def __str__(self):
        return f"Intermediate Quiz - {self.language.name}"


# --- Advanced Quiz (Fill in the Blanks) ---
class AdvancedQuiz(models.Model):
    language = models.ForeignKey('Language', on_delete=models.CASCADE)
    paragraph = models.TextField(help_text="Use ____ for blanks")
    correct_answers = models.JSONField()  # e.g., ["word1", "word2", "word3", "word4"]

    def __str__(self):
        return f"Advanced Quiz - {self.language.name}"

from django.db import models
from django.conf import settings  # ✅ Best way to reference custom user model
from .models import Language      # Assuming Language is defined in the same app
class UserLessonProgress(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    language = models.ForeignKey(Language, on_delete=models.CASCADE)
    beginner_completed = models.BooleanField(default=False)
    intermediate_completed = models.BooleanField(default=False)
    advanced_completed = models.BooleanField(default=False)

    class Meta:
        unique_together = ('user', 'language')

    def __str__(self):
        return f"{self.user.username} - {self.language.name} Progress"




from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.utils.translation import gettext_lazy as _
from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.utils.translation import gettext_lazy as _
from django.conf import settings


# -----------------------------
# Custom User Manager
# -----------------------------
class CustomUserManager(BaseUserManager):
    def create_user(self, email, username, password=None, **extra_fields):
        if not email:
            raise ValueError(_('The Email field must be set'))
        if not username:
            raise ValueError(_('The Username field must be set'))

        email = self.normalize_email(email)
        user = self.model(email=email, username=username, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, username, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError(_('Superuser must have is_staff=True.'))
        if extra_fields.get('is_superuser') is not True:
            raise ValueError(_('Superuser must have is_superuser=True.'))

        return self.create_user(email, username, password, **extra_fields)


# -----------------------------
# Custom User Model
# -----------------------------
class CustomUser(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(_('email address'), unique=True)
    username = models.CharField(_('username'), max_length=150, unique=True)
    profession = models.CharField(_('profession'), max_length=100, blank=True)
    date_of_birth = models.DateField(_('date of birth'), null=True, blank=True)
    gender = models.CharField(
        _('gender'),
        max_length=10,
        choices=[('M', 'Male'), ('F', 'Female'), ('O', 'Other')],
        blank=True
    )
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    # Required for PermissionsMixin
    groups = models.ManyToManyField(
        'auth.Group',
        related_name='customuser_set',
        blank=True,
        help_text=_('The groups this user belongs to.'),
        verbose_name=_('groups'),
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        related_name='customuser_set',
        blank=True,
        help_text=_('Specific permissions for this user.'),
        verbose_name=_('user permissions'),
    )

    objects = CustomUserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    def __str__(self):
        return self.username


# -----------------------------
# Quiz Progress Model
# -----------------------------
class UserQuizProgress(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    quiz_id = models.CharField(max_length=50)  # e.g., "beginner_5"
    is_correct = models.BooleanField(default=False)
    score = models.IntegerField(default=0)
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'quiz_id')

    def __str__(self):
        return f"{self.user.email} - Quiz {self.quiz_id}"

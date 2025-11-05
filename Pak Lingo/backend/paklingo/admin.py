from django.contrib import admin
from .models import (
    Language,
    BeginnerLesson, IntermediateLesson, AdvancedLesson,
    BeginnerQuiz, IntermediateQuiz, AdvancedQuiz
)

# ----------------- Language -----------------
@admin.register(Language)
class LanguageAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)

# ----------------- Lessons -----------------
@admin.register(BeginnerLesson)
class BeginnerLessonAdmin(admin.ModelAdmin):
    list_display = ('id', 'word', 'language', 'part_of_speech')
    list_filter = ('language', 'part_of_speech')
    search_fields = ('word', 'translation', 'usage_examples', 'pronunciation')

@admin.register(IntermediateLesson)
class IntermediateLessonAdmin(admin.ModelAdmin):
    list_display = ('id', 'sentence_short', 'language')
    list_filter = ('language',)
    search_fields = ('sentence', 'translation')

    def sentence_short(self, obj):
        return obj.sentence[:50] + "..." if obj.sentence else ""
    sentence_short.short_description = 'Sentence'

@admin.register(AdvancedLesson)
class AdvancedLessonAdmin(admin.ModelAdmin):
    list_display = ('id', 'paragraph_short', 'language')
    list_filter = ('language',)
    search_fields = ('paragraph', 'translation')

    def paragraph_short(self, obj):
        return obj.paragraph[:50] + "..." if obj.paragraph else ""
    paragraph_short.short_description = 'Paragraph'

# ----------------- Quizzes -----------------

# Beginner Quiz (True/False)
@admin.register(BeginnerQuiz)
class BeginnerQuizAdmin(admin.ModelAdmin):
    list_display = ('id', 'language', 'question', 'correct_answer')
    search_fields = ('question',)
    list_filter = ('language',)

# Intermediate Quiz (MCQs)
@admin.register(IntermediateQuiz)
class IntermediateQuizAdmin(admin.ModelAdmin):
    list_display = ('id', 'language', 'question', 'correct_answer')
    search_fields = ('question',)
    list_filter = ('language',)

# Advanced Quiz (Fill in the blanks)
@admin.register(AdvancedQuiz)
class AdvancedQuizAdmin(admin.ModelAdmin):
    list_display = ('id', 'language', 'paragraph')
    search_fields = ('paragraph',)
    list_filter = ('language',)

from django.contrib import admin
from .models import BeginnerExercise, IntermediateExercise, AdvancedExercise

@admin.register(BeginnerExercise)
class BeginnerExerciseAdmin(admin.ModelAdmin):
    list_display = ('language', 'question', 'correct_answer')
    search_fields = ('question', 'correct_answer')
    list_filter = ('language',)

@admin.register(IntermediateExercise)
class IntermediateExerciseAdmin(admin.ModelAdmin):
    list_display = ('language', 'sentence', 'correct_answer')
    search_fields = ('sentence', 'correct_answer')
    list_filter = ('language',)

@admin.register(AdvancedExercise)
class AdvancedExerciseAdmin(admin.ModelAdmin):
    list_display = ('language', 'question', 'correct_answer')
    search_fields = ('question', 'correct_answer')
    list_filter = ('language',)


from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.translation import gettext_lazy as _
from django import forms
from .models import CustomUser

# --- Forms for Custom User ---

class CustomUserCreationForm(forms.ModelForm):
    """Form for creating new users in the admin."""
    password1 = forms.CharField(label='Password', widget=forms.PasswordInput)
    password2 = forms.CharField(label='Confirm password', widget=forms.PasswordInput)

    class Meta:
        model = CustomUser
        fields = ('email', 'username', 'profession', 'date_of_birth', 'gender')

    def clean_password2(self):
        password1 = self.cleaned_data.get("password1")
        password2 = self.cleaned_data.get("password2")
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError("Passwords don’t match.")
        return password2

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password1"])
        if commit:
            user.save()
        return user


class CustomUserChangeForm(forms.ModelForm):
    """Form for updating existing users in the admin."""
    class Meta:
        model = CustomUser
        fields = ('email', 'username', 'profession', 'date_of_birth', 'gender', 'is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')


# --- Admin for Custom User ---

class CustomUserAdmin(BaseUserAdmin):
    add_form = CustomUserCreationForm
    form = CustomUserChangeForm
    model = CustomUser
    list_display = ('email', 'username', 'is_staff', 'is_active', 'gender')
    list_filter = ('is_staff', 'is_active', 'gender', 'profession')
    search_fields = ('email', 'username')
    ordering = ('email',)

    fieldsets = (
        (None, {'fields': ('email', 'username', 'password')}),
        (_('Personal info'), {'fields': ('profession', 'date_of_birth', 'gender')}),
        (_('Permissions'), {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        (_('Important dates'), {'fields': ('last_login',)}),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'username', 'profession', 'date_of_birth', 'gender', 'password1', 'password2', 'is_active', 'is_staff')}
        ),
    )


# Register the custom user
admin.site.register(CustomUser, CustomUserAdmin)

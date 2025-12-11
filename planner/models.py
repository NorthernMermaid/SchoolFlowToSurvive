# planner/models.py
from django.db import models
from django.contrib.auth import get_user_model
from django.utils import timezone
from django.core.exceptions import ValidationError

User = get_user_model()

MOODS = (
    ('great', 'Отлично'),
    ('good', 'Хорошо'),
    ('neutral', 'Нейтрально'),
    ('bad', 'Плохо'),
    ('awful', 'Ужасно'),
)

SCHOOL_TYPE_CHOICES = (
    ('school', 'Школа'),
    ('club', 'Кружок'),
    ('other', 'Другое'),
)

PRIORITY_CHOICES = (
    ('low', 'Низкий'),
    ('normal', 'Обычный'),
    ('high', 'Высокий'),
)

class StudentProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='student_profile')
    display_name = models.CharField(max_length=150, blank=True)
    notes = models.TextField(blank=True)

    def __str__(self):
        return self.display_name or self.user.get_username()

class ChildProfile(models.Model):
    parent = models.ForeignKey(User, on_delete=models.CASCADE, related_name='children')
    first_name = models.CharField(max_length=120)
    last_name = models.CharField(max_length=120, blank=True)
    birth_date = models.DateField(null=True, blank=True)
    avatar = models.ImageField(upload_to='avatars/', null=True, blank=True)
    notes = models.TextField(blank=True)

    def __str__(self):
        return f"{self.first_name} {self.last_name}".strip()

class School(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='schools')
    name = models.CharField(max_length=255)
    type = models.CharField(max_length=20, choices=SCHOOL_TYPE_CHOICES, default='school')
    color = models.CharField(max_length=7, default='#A7E8BD')  # default mint
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name

class Subject(models.Model):
    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name='subjects')
    name = models.CharField(max_length=255)

    class Meta:
        unique_together = ('school', 'name')

    def __str__(self):
        return f"{self.name} — {self.school.name}"

class Teacher(models.Model):
    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name='teachers')
    name = models.CharField(max_length=255)
    phone = models.CharField(max_length=50, blank=True)
    email = models.EmailField(blank=True)

    def __str__(self):
        return f"{self.name} ({self.school.name})"

class Lesson(models.Model):
    child = models.ForeignKey(ChildProfile, on_delete=models.CASCADE, related_name='lessons')
    school = models.ForeignKey(School, on_delete=models.CASCADE, related_name='lessons')
    subject = models.ForeignKey(Subject, on_delete=models.SET_NULL, null=True, blank=True, related_name='lessons')
    teacher = models.ForeignKey(Teacher, on_delete=models.SET_NULL, null=True, blank=True, related_name='lessons')
    title = models.CharField(max_length=255, blank=True)
    date = models.DateField()  # specific date instance of a lesson
    start_time = models.TimeField()
    end_time = models.TimeField()
    location = models.CharField(max_length=255, blank=True)
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='normal')
    is_online = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['date', 'start_time']

    def __str__(self):
        subj = self.subject.name if self.subject else self.title or "Урок"
        return f"{subj} — {self.date} {self.start_time.strftime('%H:%M')}"

    def clean(self):
        # start < end
        if self.end_time <= self.start_time:
            raise ValidationError("Время окончания должно быть позже времени начала.")

        # Conflict detection: other lessons for same child on same date with overlapping times
        conflicts = Lesson.objects.filter(
            child=self.child,
            date=self.date
        ).exclude(id=self.id).filter(
            start_time__lt=self.end_time,
            end_time__gt=self.start_time
        )
        if conflicts.exists():
            # raise ValidationError with info about conflicts
            msg = "Обнаружены пересечения с другими занятиями:\n"
            for c in conflicts:
                msg += f"- {c} ({c.start_time.strftime('%H:%M')}-{c.end_time.strftime('%H:%M')}) в {c.school.name}\n"
            raise ValidationError(msg)

class ScheduleException(models.Model):
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='exceptions')
    date = models.DateField()
    is_canceled = models.BooleanField(default=False)
    replacement_teacher = models.CharField(max_length=255, blank=True)
    replacement_room = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return f"Исключение {self.lesson} on {self.date}"

class Homework(models.Model):
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='homeworks')
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    assigned_date = models.DateField(default=timezone.now)
    due_date = models.DateField(null=True, blank=True)
    is_completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-due_date', 'title']

    def __str__(self):
        return self.title

class HomeworkFile(models.Model):
    homework = models.ForeignKey(Homework, on_delete=models.CASCADE, related_name='files')
    file = models.FileField(upload_to='homework_files/')

    def __str__(self):
        return f"Файл для {self.homework.title}"

class Grade(models.Model):
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='grades')
    date = models.DateField(default=timezone.now)
    score_number = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    score_text = models.CharField(max_length=255, blank=True)
    comment = models.TextField(blank=True)
    attachment = models.FileField(upload_to='grade_attachments/', null=True, blank=True)

    def __str__(self):
        val = self.score_number if self.score_number is not None else self.score_text or "Оценка"
        return f"{val} — {self.lesson}"

class DiaryEntry(models.Model):
    child = models.ForeignKey(ChildProfile, on_delete=models.CASCADE, related_name='diary_entries')
    date = models.DateField(default=timezone.now)
    mood = models.CharField(max_length=10, choices=MOODS, default='neutral')
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date']

    def __str__(self):
        return f"Дневник {self.child} — {self.date}"

class DiaryAttachment(models.Model):
    entry = models.ForeignKey(DiaryEntry, on_delete=models.CASCADE, related_name='attachments')
    file = models.FileField(upload_to='diary_files/')

    def __str__(self):
        return f"Вложение {self.entry}"

class Conflict(models.Model):
    lesson1 = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='conflicts_as_1')
    lesson2 = models.ForeignKey(Lesson, on_delete=models.CASCADE, related_name='conflicts_as_2')
    date_created = models.DateTimeField(auto_now_add=True)
    resolved = models.BooleanField(default=False)
    resolution_note = models.TextField(blank=True)

    def __str__(self):
        return f"Конфликт: {self.lesson1} ⇄ {self.lesson2}"

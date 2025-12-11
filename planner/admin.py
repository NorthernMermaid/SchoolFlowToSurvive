from django.contrib import admin

# planner/admin.py
from .models import (
    StudentProfile, ChildProfile, School, Subject, Teacher, Lesson,
    ScheduleException, Homework, HomeworkFile, Grade, DiaryEntry,
    DiaryAttachment, Conflict
)

@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'display_name')

@admin.register(ChildProfile)
class ChildProfileAdmin(admin.ModelAdmin):
    list_display = ('first_name', 'last_name', 'parent')
    search_fields = ('first_name', 'last_name', 'parent__username')

@admin.register(School)
class SchoolAdmin(admin.ModelAdmin):
    list_display = ('name', 'owner', 'type')
    list_filter = ('type',)
    search_fields = ('name',)

@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ('name', 'school')
    list_filter = ('school',)

@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ('name', 'school')
    list_filter = ('school',)

@admin.register(Lesson)
class LessonAdmin(admin.ModelAdmin):
    list_display = ('subject', 'school', 'child', 'date', 'start_time', 'end_time', 'priority')
    list_filter = ('school', 'date', 'priority')
    search_fields = ('subject__name', 'school__name')

class HomeworkFileInline(admin.TabularInline):
    model = HomeworkFile
    extra = 1

@admin.register(Homework)
class HomeworkAdmin(admin.ModelAdmin):
    list_display = ('title', 'lesson', 'due_date', 'is_completed')
    list_filter = ('is_completed', 'due_date')
    inlines = [HomeworkFileInline]

@admin.register(Grade)
class GradeAdmin(admin.ModelAdmin):
    list_display = ('lesson', 'date', 'score_number', 'score_text')
    list_filter = ('date',)

@admin.register(DiaryEntry)
class DiaryEntryAdmin(admin.ModelAdmin):
    list_display = ('child', 'date', 'mood')
    list_filter = ('date', 'mood')

@admin.register(DiaryAttachment)
class DiaryAttachmentAdmin(admin.ModelAdmin):
    list_display = ('entry',)

@admin.register(Conflict)
class ConflictAdmin(admin.ModelAdmin):
    list_display = ('lesson1', 'lesson2', 'resolved', 'date_created')
    list_filter = ('resolved',)

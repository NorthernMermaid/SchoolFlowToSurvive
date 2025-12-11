# planner/forms.py
from django import forms
from .models import ChildProfile, School, Subject, Teacher, Lesson, Homework, DiaryEntry, Grade
from django.forms import DateInput, TimeInput

class ChildForm(forms.ModelForm):
    class Meta:
        model = ChildProfile
        fields = ['first_name','last_name','birth_date','avatar','notes']

class SchoolForm(forms.ModelForm):
    class Meta:
        model = School
        fields = ['name','type','color','description']

class LessonForm(forms.ModelForm):
    date = forms.DateField(widget=DateInput(attrs={'type':'date'}))
    start_time = forms.TimeField(widget=TimeInput(attrs={'type':'time'}))
    end_time = forms.TimeField(widget=TimeInput(attrs={'type':'time'}))
    class Meta:
        model = Lesson
        fields = ['child','school','subject','teacher','title','date','start_time','end_time','location','priority','is_online']

class HomeworkForm(forms.ModelForm):
    due_date = forms.DateField(required=False, widget=DateInput(attrs={'type':'date'}))
    class Meta:
        model = Homework
        fields = ['lesson','title','description','assigned_date','due_date','is_completed']

class DiaryEntryForm(forms.ModelForm):
    date = forms.DateField(widget=DateInput(attrs={'type':'date'}))
    class Meta:
        model = DiaryEntry
        fields = ['child','date','mood','text']

class GradeForm(forms.ModelForm):
    date = forms.DateField(widget=DateInput(attrs={'type':'date'}))
    class Meta:
        model = Grade
        fields = ['lesson','date','score_number','score_text','comment','attachment']
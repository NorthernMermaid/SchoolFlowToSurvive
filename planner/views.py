# planner/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import ChildProfile, School, Lesson, Homework, DiaryEntry
from .forms import ChildForm, SchoolForm, LessonForm, HomeworkForm, DiaryEntryForm
from django.http import JsonResponse

def dashboard(request):
    # краткий дашборд: ближайшие уроки, невыполненные домашки
    upcoming_lessons = Lesson.objects.order_by('date','start_time')[:10]
    pending_homeworks = Homework.objects.filter(is_completed=False).order_by('due_date')[:10]
    context = {
        'upcoming_lessons': upcoming_lessons,
        'pending_homeworks': pending_homeworks,
        'app_name': 'SchoolFlowToSurvive'
    }
    return render(request, 'planner/dashboard.html', context)

# Children
def child_list(request):
    children = ChildProfile.objects.filter(parent=request.user)
    return render(request, 'planner/child_list.html', {'children': children})

def child_create(request):
    if request.method == 'POST':
        form = ChildForm(request.POST, request.FILES)
        if form.is_valid():
            child = form.save(commit=False)
            child.parent = request.user
            child.save()
            return redirect('planner:child-list')
    else:
        form = ChildForm()
    return render(request, 'planner/school_form.html', {'form': form, 'title': 'Добавить ребёнка'})

# Schools
def school_list(request):
    schools = School.objects.filter(owner=request.user)
    return render(request, 'planner/schools_list.html', {'schools': schools})

def school_create(request):
    if request.method == 'POST':
        form = SchoolForm(request.POST)
        if form.is_valid():
            school = form.save(commit=False)
            school.owner = request.user
            school.save()
            return redirect('planner:school-list')
    else:
        form = SchoolForm()
    return render(request, 'planner/school_form.html', {'form': form, 'title': 'Добавить школу/кружок'})

# Lessons
def lesson_list(request):
    lessons = Lesson.objects.all().order_by('date','start_time')
    return render(request, 'planner/lesson_list.html', {'lessons': lessons})

def lesson_create(request):
    if request.method == 'POST':
        form = LessonForm(request.POST)
        if form.is_valid():
            try:
                form.save()
                return redirect('planner:lesson-list')
            except Exception as e:
                form.add_error(None, str(e))
    else:
        form = LessonForm()
    return render(request, 'planner/lesson_form.html', {'form': form, 'title': 'Добавить урок'})

# Homework
def homework_list(request):
    homeworks = Homework.objects.select_related('lesson').all().order_by('is_completed', 'due_date')
    return render(request, 'planner/assignments_list.html', {'homeworks': homeworks})

def homework_create(request):
    if request.method == 'POST':
        form = HomeworkForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('planner:homework-list')
    else:
        form = HomeworkForm()
    return render(request, 'planner/school_form.html', {'form': form, 'title': 'Добавить домашнее задание'})

def homework_toggle(request, pk):
    hw = get_object_or_404(Homework, pk=pk)
    hw.is_completed = not hw.is_completed
    hw.save()
    if request.is_ajax():
        return JsonResponse({'success': True, 'is_completed': hw.is_completed})
    return redirect('planner:homework-list')

# Diary
def diary_list(request):
    entries = DiaryEntry.objects.all().order_by('-date')
    return render(request, 'planner/diary_list.html', {'entries': entries})

def diary_create(request):
    if request.method == 'POST':
        form = DiaryEntryForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('planner:diary-list')
    else:
        form = DiaryEntryForm()
    return render(request, 'planner/school_form.html', {'form': form, 'title': 'Добавить запись в дневник'})
from django.shortcuts import render, get_object_or_404
from django.http import HttpResponseRedirect
from django.urls import reverse
from .models import Course, Lesson, Question, Choice, Submission, Enrollment

def course_details(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    return render(request, 'onlinecourse/course_details_bootstrap.html', {'course': course})

def submit(request, course_id):
    course = get_object_or_404(Course, pk=course_id)
    if request.method == 'POST':
        # Get the enrollment for the current user and course
        enrollment = None
        if request.user.is_authenticated:
            enrollment = Enrollment.objects.filter(user=request.user, course=course).first()
            if not enrollment:
                # create enrollment if not exist for testing purposes
                enrollment = Enrollment.objects.create(user=request.user, course=course)
        else:
            # For simplicity, create a dummy user and enrollment if not logged in
            from django.contrib.auth import get_user_model
            User = get_user_model()
            dummy_user, _ = User.objects.get_or_create(username='anonymous_tester')
            enrollment, _ = Enrollment.objects.get_or_create(user=dummy_user, course=course)
            
        submission = Submission.objects.create(enrollment=enrollment)
        
        # Process the submitted choices
        for question in course.question_set.all():
            selected_choice_id = request.POST.get(f'choice_{question.id}')
            if selected_choice_id:
                selected_choice = Choice.objects.get(pk=selected_choice_id)
                submission.choices.add(selected_choice)
                
        submission.save()
        return HttpResponseRedirect(reverse('onlinecourse:show_exam_result', args=(course.id, submission.id)))
    
    return render(request, 'onlinecourse/course_details_bootstrap.html', {'course': course})

def show_exam_result(request, course_id, submission_id):
    course = get_object_or_404(Course, pk=course_id)
    submission = get_object_or_404(Submission, pk=submission_id)
    
    selected_ids = [choice.id for choice in submission.choices.all()]
    
    total_score = 0
    possible_score = 0
    
    for question in course.question_set.all():
        possible_score += question.grade
        if question.is_get_score(selected_ids):
            total_score += question.grade
            
    grade = (total_score / possible_score) * 100 if possible_score > 0 else 0
    
    context = {
        'course': course,
        'submission': submission,
        'selected_ids': selected_ids,
        'grade': total_score,
        'possible_score': possible_score,
        'score': grade
    }
    return render(request, 'onlinecourse/exam_result_bootstrap.html', context)

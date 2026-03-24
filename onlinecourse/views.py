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
        enrollment = Enrollment.objects.filter(user=request.user, course=course).first()
        if not enrollment:
            # For simplicity, create a dummy enrollment if not logged in
            enrollment = Enrollment.objects.first()
            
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
    
    # Calculate score
    total_questions = course.question_set.count()
    correct_answers = 0
    for choice in submission.choices.all():
        if choice.is_correct:
            correct_answers += 1
            
    score = (correct_answers / total_questions) * 100 if total_questions > 0 else 0
    
    context = {
        'course': course,
        'submission': submission,
        'score': score
    }
    return render(request, 'onlinecourse/exam_result_bootstrap.html', context)

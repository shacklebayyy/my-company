from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django import forms

from .models import Project, Milestone, Task, ProjectAttachment
from .forms import MilestoneForm

class ProjectAttachmentForm(forms.ModelForm):
    class Meta:
        model = ProjectAttachment
        fields = ['file', 'name', 'description']
        widgets = {
            'file': forms.FileInput(attrs={'class': 'form-input'}),
            'name': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g., Final Logo, Contract'}),
            'description': forms.Textarea(attrs={'class': 'form-input', 'rows': 2}),
        }

@login_required
def project_list(request):
    user = request.user
    if user.is_client:
        projects = Project.objects.filter(client=user).select_related('company')
    else:
        projects = Project.objects.all().select_related('client', 'company')
    return render(request, 'projects/project_list.html', {'projects': projects})

@login_required
def project_detail(request, pk):
    project = get_object_or_404(Project, pk=pk)
    user = request.user
    if user.is_client and project.client != user:
        messages.error(request, "Access denied.")
        return redirect('project_list')
    
    milestones = project.milestones.prefetch_related('tasks')
    attachments = project.attachments.all().order_by('-created_at')
    
    milestone_form = MilestoneForm(request.POST or None) if not user.is_client else None
    attachment_form = ProjectAttachmentForm() # Simple logic, handle upload via separate view or separate POST check

    if request.method == 'POST':
        # Milestone check
        if 'title' in request.POST and not user.is_client and milestone_form.is_valid():
            milestone = milestone_form.save(commit=False)
            milestone.project = project
            milestone.save()
            messages.success(request, f"Milestone '{milestone.title}' added.")
            return redirect('project_detail', pk=pk)

        # Attachment check
        if 'file' in request.FILES:
             form = ProjectAttachmentForm(request.POST, request.FILES)
             if form.is_valid():
                 attachment = form.save(commit=False)
                 attachment.project = project
                 attachment.uploader = request.user
                 attachment.save()
                 messages.success(request, "File uploaded successfully.")
                 return redirect('project_detail', pk=pk)

    return render(request, 'projects/project_detail.html', {
        'project': project,
        'milestones': milestones,
        'attachments': attachments,
        'progress': project.progress_percent,
        'milestone_form': milestone_form,
        'attachment_form': ProjectAttachmentForm(),
    })

@login_required
def milestone_update_status(request, pk):
    if request.user.is_client:
        return redirect('portal_dashboard')
    milestone = get_object_or_404(Milestone, pk=pk)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in dict(Milestone.STATUS_CHOICES):
            milestone.status = new_status
            milestone.save()
            messages.success(request, f"Milestone marked as {milestone.get_status_display()}")
    return redirect('project_detail', pk=milestone.project.pk)

@login_required
def project_update_status(request, pk):
    if request.user.is_client:
        return redirect('portal_dashboard')
    project = get_object_or_404(Project, pk=pk)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in dict(Project.STATUS_CHOICES):
            project.status = new_status
            project.save()
            messages.success(request, f"Project status updated to {project.get_status_display()}")
    return redirect('project_detail', pk=pk)

from django.contrib import admin
from .models import Project, Milestone, Task


class MilestoneInline(admin.TabularInline):
    model = Milestone
    extra = 0


class TaskInline(admin.TabularInline):
    model = Task
    extra = 0


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ['ref_number', 'name', 'client', 'company', 'status', 'start_date', 'end_date']
    list_filter = ['status', 'start_date']
    search_fields = ['ref_number', 'name', 'client__email', 'company__name']
    list_editable = ['status']
    readonly_fields = ['ref_number', 'created_at', 'updated_at']
    inlines = [MilestoneInline]


@admin.register(Milestone)
class MilestoneAdmin(admin.ModelAdmin):
    list_display = ['title', 'project', 'status', 'due_date']
    list_filter = ['status']
    inlines = [TaskInline]


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ['title', 'milestone', 'assigned_to', 'status', 'priority', 'due_date']
    list_filter = ['status', 'priority']
    list_editable = ['status', 'priority']

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone

from .models import User, Company, Notification
from .forms import LoginForm, RegisterForm, CompanySetupForm, ProfileForm, OTPForm
from services.models import ServiceRequest
from proposals.models import Invoice, PaymentTransaction
from projects.models import Project
from support.models import SupportTicket
from django.db.models import Count, Sum
from datetime import timedelta


def portal_login(request):
    if request.user.is_authenticated:
        return redirect('portal_dashboard')
    form = LoginForm(request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.get_user()
        login(request, user)
        user.last_seen = timezone.now()
        user.save(update_fields=['last_seen'])
        messages.success(request, f"Welcome back, {user.first_name or user.email}! 👋")
        return redirect(request.GET.get('next', 'portal_dashboard'))
    return render(request, 'accounts/login.html', {'form': form})


def portal_logout(request):
    logout(request)
    messages.info(request, "You've been logged out successfully.")
    return redirect('home')


def portal_register(request):
    if request.user.is_authenticated:
        return redirect('portal_dashboard')
    form = RegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        request.session['pending_user_id'] = str(user.pk)
        messages.success(request, "Account created! Please set up your company profile.")
        return redirect('company_setup')
    return render(request, 'accounts/register.html', {'form': form})


@login_required
def company_setup(request):
    if request.user.company:
        return redirect('portal_dashboard')
    form = CompanySetupForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        company = form.save()
        request.user.company = company
        request.user.save(update_fields=['company'])
        messages.success(request, "Company profile created! Welcome to your portal. 🚀")
        return redirect('portal_dashboard')
    return render(request, 'accounts/company_setup.html', {'form': form})


@login_required
def portal_dashboard(request):
    user = request.user
    ctx = {}

    if user.is_client:
        company = user.company
        ctx = {
            'requests': ServiceRequest.objects.filter(client=user).order_by('-created_at')[:5],
            'active_projects': Project.objects.filter(client=user, status='ACTIVE')[:3],
            'pending_invoices': Invoice.objects.filter(
                company=company, status__in=['UNPAID', 'PARTIAL', 'OVERDUE']
            )[:5] if company else [],
            'open_tickets': SupportTicket.objects.filter(
                client=user, status__in=['OPEN', 'IN_PROGRESS']
            ).count(),
            'total_requests': ServiceRequest.objects.filter(client=user).count(),
            'completed_projects': Project.objects.filter(client=user, status='COMPLETED').count(),
        }
    else:
        # Staff dashboard
        # 1. Project status distribution
        project_stats = Project.objects.values('status').annotate(count=Count('id'))
        project_labels = [s['status'] for s in project_stats]
        project_counts = [s['count'] for s in project_stats]

        # 2. Revenue for last 7 days
        seven_days_ago = timezone.now().date() - timedelta(days=7)
        revenue_data = []
        revenue_labels = []
        for i in range(7):
            d = seven_days_ago + timedelta(days=i+1)
            total = PaymentTransaction.objects.filter(
                created_at__date=d, status='success'
            ).aggregate(Sum('amount'))['amount__sum'] or 0
            revenue_labels.append(d.strftime('%b %d'))
            revenue_data.append(float(total))

        ctx = {
            'new_requests': ServiceRequest.objects.filter(status='PENDING').count(),
            'active_projects': Project.objects.filter(status__in=['PLANNING', 'ACTIVE', 'ON_HOLD']).count(),
            'open_tickets': SupportTicket.objects.filter(status__in=['OPEN', 'IN_PROGRESS']).count(),
            'recent_requests': ServiceRequest.objects.order_by('-created_at')[:8],
            'recent_tickets': SupportTicket.objects.filter(status='OPEN').order_by('-created_at')[:5],
            'chart_projects': {
                'labels': project_labels,
                'counts': project_counts,
            },
            'chart_revenue': {
                'labels': revenue_labels,
                'data': revenue_data,
            }
        }

    ctx['notifications'] = Notification.objects.filter(user=user, is_read=False)[:5]
    return render(request, 'accounts/dashboard.html', ctx)


@login_required
def profile(request):
    form = ProfileForm(request.POST or None, request.FILES or None, instance=request.user)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, "Profile updated successfully.")
        return redirect('portal_profile')
    return render(request, 'accounts/profile.html', {'form': form})


@login_required
def mark_notification_read(request, pk):
    notif = get_object_or_404(Notification, pk=pk, user=request.user)
    notif.is_read = True
    notif.save()
    if notif.link:
        return redirect(notif.link)
    return redirect('portal_dashboard')

@login_required
def client_list(request):
    if request.user.is_client:
        return redirect('portal_dashboard')
    clients = User.objects.filter(role='CLIENT').select_related('company').order_by('-date_joined')
    companies = Company.objects.all().annotate(member_count=Count('members'))
    return render(request, 'accounts/client_list.html', {
        'clients': clients,
        'companies': companies
    })

@login_required
def company_detail(request, pk):
    if request.user.is_client:
        return redirect('portal_dashboard')
    company = get_object_or_404(Company, pk=pk)
    members = company.members.all()
    requests = company.service_requests.all().order_by('-created_at')
    projects = company.projects.all().order_by('-created_at')
    
    # Use related_name 'invoices' from Company if available, or filter Invoice
    try:
        invoices = company.invoices.all().order_by('-created_at')
    except AttributeError:
        from proposals.models import Invoice
        invoices = Invoice.objects.filter(company=company).order_by('-created_at')
    
    return render(request, 'accounts/company_detail.html', {
        'company': company,
        'members': members,
        'requests': requests,
        'projects': projects,
        'invoices': invoices
    })

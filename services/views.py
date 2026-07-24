from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from .models import ServiceRequest, ServiceCategory, ServiceRequestComment, HostingPlan, Subscription
from .forms import ServiceRequestForm, ServiceRequestCommentForm
from accounts.models import Notification
import requests
import uuid
from django.conf import settings
from django.utils import timezone
from django.urls import reverse
from datetime import timedelta


@login_required
def request_list(request):
    user = request.user
    if user.is_client:
        reqs = ServiceRequest.objects.filter(client=user).select_related('category', 'company')
    else:
        reqs = ServiceRequest.objects.all().select_related('client', 'company', 'category')

    status_filter = request.GET.get('status', '')
    if status_filter:
        reqs = reqs.filter(status=status_filter)

    return render(request, 'services/request_list.html', {
        'requests': reqs,
        'status_filter': status_filter,
        'status_choices': ServiceRequest.STATUS_CHOICES,
    })


@login_required
def request_create(request):
    if not request.user.company:
        messages.warning(request, "Please complete your company profile first.")
        return redirect('company_setup')

    form = ServiceRequestForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        req = form.save(commit=False)
        req.client = request.user
        req.company = request.user.company
        req.save()
        # Notify admins
        from accounts.models import User
        for admin in User.objects.filter(role='ADMIN'):
            Notification.objects.create(
                user=admin,
                notification_type='request',
                title=f"New Service Request: {req.ref_number}",
                message=f"{req.client.get_full_name()} submitted a request: {req.title}",
                link=f"/portal/services/{req.pk}/",
            )
        messages.success(request, f"✅ Request {req.ref_number} submitted successfully! We'll be in touch soon.")
        return redirect('request_detail', pk=req.pk)

    categories = ServiceCategory.objects.filter(is_active=True)
    return render(request, 'services/request_form.html', {
        'form': form,
        'categories': categories,
    })


@login_required
def request_detail(request, pk):
    req = get_object_or_404(ServiceRequest, pk=pk)
    user = request.user

    # Clients can only see their own requests
    if user.is_client and req.client != user:
        messages.error(request, "You don't have access to this request.")
        return redirect('request_list')

    comment_form = ServiceRequestCommentForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and comment_form.is_valid():
        comment = comment_form.save(commit=False)
        comment.request = req
        comment.sender = user
        comment.save()
        messages.success(request, "Message sent.")
        return redirect('request_detail', pk=pk)

    comments = req.comments.select_related('sender')
    if user.is_client:
        comments = comments.filter(is_internal=False)

    return render(request, 'services/request_detail.html', {
        'req': req,
        'comments': comments,
        'comment_form': comment_form,
    })

@login_required
def request_status_update(request, pk):
    if request.user.is_client:
        return redirect('portal_dashboard')
    req = get_object_or_404(ServiceRequest, pk=pk)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in dict(ServiceRequest.STATUS_CHOICES):
            req.status = new_status
            req.save()
            messages.success(request, f"Status updated to {req.get_status_display()}")
    return redirect('request_detail', pk=pk)

@login_required
def hosting_plans(request):
    plans = HostingPlan.objects.filter(is_active=True)
    return render(request, 'services/hosting_plans.html', {
        'plans': plans,
        'paystack_public_key': settings.PAYSTACK_PUBLIC_KEY
    })

@login_required
def hosting_plan_manage(request):
    if request.user.is_client:
        return redirect('portal_dashboard')
    plans = HostingPlan.objects.all().order_by('sort_order')
    return render(request, 'services/hosting_plan_manage.html', {'plans': plans})

@login_required
def hosting_plan_edit(request, pk=None):
    if request.user.is_client:
        return redirect('portal_dashboard')
    
    plan = get_object_or_404(HostingPlan, pk=pk) if pk else None
    from .forms import HostingPlanForm
    form = HostingPlanForm(request.POST or None, instance=plan)
    
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, f"Hosting plan '{form.cleaned_data['name']}' saved successfully.")
        return redirect('hosting_plan_manage')
        
    return render(request, 'services/hosting_plan_form.html', {'form': form, 'plan': plan})

@login_required
def subscription_checkout(request, plan_id):
    plan = get_object_or_404(HostingPlan, id=plan_id)
    cycle = request.GET.get('cycle', 'MONTHLY')
    amount = plan.price_monthly if cycle == 'MONTHLY' else plan.price_yearly
    
    url = "https://api.paystack.co/transaction/initialize"
    headers = {"Authorization": f"Bearer {settings.PAYSTACK_SECRET_KEY}"}
    callback_url = request.build_absolute_uri(reverse('subscription_payment_confirm'))
    
    reference = f"SUB-{uuid.uuid4().hex[:8]}"
    data = {
        "email": request.user.email,
        "amount": int(amount * 100),
        "currency": plan.currency,
        "reference": reference,
        "callback_url": callback_url,
        "metadata": {
            "plan_id": str(plan.id),
            "cycle": cycle,
            "user_id": str(request.user.id)
        }
    }
    
    try:
        response = requests.post(url, headers=headers, json=data)
        res_data = response.json()
        if res_data.get('status'):
            return redirect(res_data['data']['authorization_url'])
        else:
            messages.error(request, f"Subscription failed: {res_data.get('message')}")
    except Exception as e:
        messages.error(request, f"Error: {str(e)}")
        
    return redirect('hosting_plans')

@login_required
def subscription_paystack_callback(request):
    reference = request.GET.get('reference')
    url = f"https://api.paystack.co/transaction/verify/{reference}"
    headers = {"Authorization": f"Bearer {settings.PAYSTACK_SECRET_KEY}"}
    
    try:
        response = requests.get(url, headers=headers)
        data = response.json()
        if data.get('status') and data['data']['status'] == 'success':
            meta = data['data']['metadata']
            plan = get_object_or_404(HostingPlan, id=meta['plan_id'])
            
            # Create the subscription
            days = 30 if meta['cycle'] == 'MONTHLY' else 365
            next_bill = timezone.now().date() + timedelta(days=days)
            
            sub = Subscription.objects.create(
                user=request.user,
                plan=plan,
                billing_cycle=meta['cycle'],
                amount=data['data']['amount'] / 100,
                next_billing_date=next_bill,
                paystack_auth_code=data['data']['authorization'].get('authorization_code'),
                status='ACTIVE'
            )
            
            # Log transaction
            from proposals.models import PaymentTransaction
            PaymentTransaction.objects.create(
                user=request.user,
                reference=reference,
                amount=data['data']['amount'] / 100,
                currency=data['data']['currency'],
                status='success',
                channel=data['data']['channel'],
                authorization_code=data['data']['authorization'].get('authorization_code'),
                raw_response=data
            )
            
            messages.success(request, f"Successfully subscribed to {plan.name}! 🚀")
            return redirect('my_subscriptions')
    except Exception as e:
        messages.error(request, f"Verification failed: {str(e)}")
        
    return redirect('hosting_plans')

@login_required
def my_subscriptions(request):
    subs = Subscription.objects.filter(user=request.user).select_related('plan')
    return render(request, 'services/my_subscriptions.html', {'subscriptions': subs})

@login_required
def subscription_list(request):
    if request.user.is_client:
        return redirect('portal_dashboard')
    
    subs = Subscription.objects.all().select_related('plan', 'user').order_by('-created_at')
    return render(request, 'services/subscription_list.html', {'subscriptions': subs})
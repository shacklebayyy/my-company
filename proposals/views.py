from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse
from django.conf import settings

from .models import Proposal, Invoice, PaymentTransaction
from .forms import ProposalForm
from services.models import ServiceRequest
from accounts.models import Notification, User
from shackle_enterprise.utils import render_to_pdf
from shackle_enterprise.emails import send_shackle_email

@login_required
def invoice_pdf(request, pk):
    invoice = get_object_or_404(Invoice, pk=pk)
    if request.user.is_client and invoice.company != request.user.company:
        return redirect('portal_dashboard')
    
    context = {'invoice': invoice}
    pdf = render_to_pdf('proposals/invoice_pdf_template.html', context)
    if pdf:
        response = HttpResponse(pdf, content_type='application/pdf')
        filename = f"Invoice_{invoice.invoice_number}.pdf"
        content = f"inline; filename={filename}"
        response['Content-Disposition'] = content
        return response
    return HttpResponse("Error generating PDF", status=400)


@login_required
def proposal_list(request):
    user = request.user
    if user.is_client:
        proposals = Proposal.objects.filter(
            request__client=user
        ).select_related('request').exclude(status='DRAFT')
    else:
        proposals = Proposal.objects.all().select_related('request__client')
    return render(request, 'proposals/proposal_list.html', {'proposals': proposals})


@login_required
def proposal_detail(request, pk):
    proposal = get_object_or_404(Proposal, pk=pk)
    user = request.user
    if user.is_client and proposal.request.client != user:
        messages.error(request, "Access denied.")
        return redirect('proposal_list')
    return render(request, 'proposals/proposal_detail.html', {'proposal': proposal})


@login_required
def proposal_accept(request, pk):
    proposal = get_object_or_404(Proposal, pk=pk)
    # Allow if user is either the client OR an admin
    if proposal.request.client != request.user and request.user.is_client:
        messages.error(request, "Access denied.")
        return redirect('proposal_list')

    if proposal.status not in ['SENT', 'DRAFT']:
        messages.warning(request, "This proposal can no longer be accepted.")
        return redirect('proposal_detail', pk=pk)

    from django.utils import timezone
    proposal.status = 'ACCEPTED'
    proposal.accepted_at = timezone.now()
    proposal.save()

    # Auto-create project
    from projects.models import Project
    project = Project.objects.create(
        proposal=proposal,
        client=proposal.request.client,
        company=proposal.request.company,
        name=proposal.title,
        description=proposal.scope_of_work,
        status='PLANNING',
    )

    # Update service request status
    proposal.request.status = 'APPROVED'
    proposal.request.save()

    # Auto-create Invoice
    from datetime import date, timedelta
    invoice = Invoice.objects.create(
        company=proposal.request.company,
        proposal=proposal,
        description=f"Initial payment for project: {project.name}",
        amount=proposal.estimated_cost,
        currency=proposal.currency,
        status='UNPAID',
        due_date=date.today() + timedelta(days=7),
        issued_by=None # System generated
    )

    messages.success(request, f"🎉 Proposal accepted! Project {project.ref_number} and Invoice {invoice.invoice_number} have been created.")
    return redirect('project_detail', pk=project.pk)


@login_required
def proposal_reject(request, pk):
    proposal = get_object_or_404(Proposal, pk=pk)
    if proposal.request.client != request.user:
        messages.error(request, "Access denied.")
        return redirect('proposal_list')
    proposal.status = 'REJECTED'
    proposal.save()
    messages.info(request, "Proposal rejected. Our team will reach out to discuss further.")
    return redirect('proposal_list')


@login_required
def invoice_list(request):
    user = request.user
    if user.is_client:
        invoices = Invoice.objects.filter(
            company=user.company
        ).select_related('company', 'proposal') if user.company else []
    else:
        invoices = Invoice.objects.all().select_related('company')
    return render(request, 'proposals/invoice_list.html', {'invoices': invoices})


@login_required
def invoice_detail(request, pk):
    invoice = get_object_or_404(Invoice, pk=pk)
    user = request.user
    if user.is_client and invoice.company != user.company:
        messages.error(request, "Access denied.")
        return redirect('invoice_list')
    return render(request, 'proposals/invoice_detail.html', {
        'invoice': invoice,
        'paystack_public_key': settings.PAYSTACK_PUBLIC_KEY
    })

@login_required
def proposal_create_for_request(request, request_id):
    if request.user.is_client:
        return redirect('portal_dashboard')
        
    req = get_object_or_404(ServiceRequest, pk=request_id)
    if getattr(req, 'proposal', None):
        messages.info(request, "A proposal already exists for this request.")
        return redirect('proposal_detail', pk=req.proposal.pk)
        
    form = ProposalForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        proposal = form.save(commit=False)
        proposal.request = req
        proposal.status = 'DRAFT'
        proposal.save()
        messages.success(request, "Proposal drafted. You can now send it to the client.")
        return redirect('proposal_detail', pk=proposal.pk)
        
    return render(request, 'proposals/proposal_form.html', {'form': form, 'req': req})

from django.utils import timezone

@login_required
def proposal_send(request, pk):
    if request.user.is_client:
        return redirect('portal_dashboard')
    proposal = get_object_or_404(Proposal, pk=pk)
    proposal.status = 'SENT'
    proposal.sent_at = timezone.now()
    proposal.save()

    # Create notification for client
    client_users = User.objects.filter(company=proposal.request.company, role='CLIENT')
    for client in client_users:
        Notification.objects.create(
            user=client,
            notification_type='proposal',
            title=f"New Proposal: {proposal.title}",
            message=f"A new service proposal is ready for your review.",
            link=f"/portal/proposals/{proposal.pk}/",
        )
        
        # Send Email
        try:
            send_shackle_email(
                subject=f"New Proposal from Shackle Enterprise: {proposal.title}",
                template_name='emails/proposal_notification.html',
                context={
                    'company_name': proposal.request.company.name,
                    'proposal_title': proposal.title,
                    'action_url': request.build_absolute_uri(f"/portal/proposals/{proposal.pk}/")
                },
                recipient_list=[client.email]
            )
        except Exception as e:
            # Log error but don't stop the flow
            print(f"Email failed: {e}")

    messages.success(request, f"Proposal sent to {proposal.request.company.name} and notifications dispatched.")
    return redirect('proposal_detail', pk=pk)

import requests
import uuid
from django.urls import reverse

@login_required
def invoice_pay_paystack(request, pk):
    invoice = get_object_or_404(Invoice, pk=pk)
    if request.user.is_client and invoice.company != request.user.company:
        messages.error(request, "Access denied.")
        return redirect('invoice_list')
        
    if invoice.status in ['PAID', 'CANCELLED']:
        messages.warning(request, "This invoice is already paid or cancelled.")
        return redirect('invoice_detail', pk=pk)
        
    url = "https://api.paystack.co/transaction/initialize"
    headers = {
        "Authorization": f"Bearer {settings.PAYSTACK_SECRET_KEY}",
        "Content-Type": "application/json"
    }
    
    # Paystack works in the lowest currency unit (Kobo, Cents), so amount * 100
    callback_url = request.build_absolute_uri(reverse('invoice_payment_confirm'))
    
    data = {
        "email": request.user.email,
        "amount": int(invoice.amount * 100),
        "currency": invoice.currency,
        "reference": f"{invoice.invoice_number}_{uuid.uuid4().hex[:8]}", # Unique reference
        "callback_url": callback_url,
        "metadata": {
            "invoice_id": str(invoice.pk)
        }
    }
    
    try:
        response = requests.post(url, headers=headers, json=data)
        response_data = response.json()
        if response_data.get('status'):
            auth_url = response_data['data']['authorization_url']
            return redirect(auth_url)
        else:
            messages.error(request, f"Payment setup failed: {response_data.get('message')}")
    except Exception as e:
        messages.error(request, f"Error connecting to payment gateway: {str(e)}")
        
    return redirect('invoice_detail', pk=pk)

@login_required
def invoice_paystack_callback(request):
    reference = request.GET.get('reference')
    if not reference:
        messages.error(request, "Invalid payment callback.")
        return redirect('invoice_list')
        
    url = f"https://api.paystack.co/transaction/verify/{reference}"
    headers = {
        "Authorization": f"Bearer {settings.PAYSTACK_SECRET_KEY}"
    }
    
    try:
        response = requests.get(url, headers=headers)
        response_data = response.json()
        if response_data.get('status') and response_data['data']['status'] == 'success':
            data = response_data['data']
            # Find invoice (if metadata fails, check reference)
            invoice_id = data.get('metadata', {}).get('invoice_id')
            if not invoice_id:
                # Fallback: reference was generated as "INV-NUMBER_RANDOM"
                inv_num = reference.split('_')[0]
                invoice = get_object_or_404(Invoice, invoice_number=inv_num)
            else:
                invoice = get_object_or_404(Invoice, pk=invoice_id)
            
            # Update Invoice
            invoice.status = 'PAID'
            invoice.amount_paid = data['amount'] / 100
            invoice.payment_reference = reference
            invoice.save()

            # Log detailed transaction
            from .models import PaymentTransaction
            auth = data.get('authorization', {})
            tx = PaymentTransaction.objects.create(
                invoice=invoice,
                user=request.user,
                reference=reference,
                amount=data['amount'] / 100,
                currency=data['currency'],
                status=data['status'],
                channel=data.get('channel', ''),
                ip_address=data.get('ip_address'),
                fees=data.get('fees', 0) / 100,
                authorization_code=auth.get('authorization_code', ''),
                card_last4=auth.get('last4', ''),
                card_type=auth.get('card_type', ''),
                card_exp_month=auth.get('exp_month', ''),
                card_exp_year=auth.get('exp_year', ''),
                raw_response=response_data
            )
            
            # Send Receipt Email
            try:
                send_shackle_email(
                    subject=f"Payment Received: Invoice {invoice.invoice_number}",
                    template_name='emails/payment_receipt.html',
                    context={
                        'currency': invoice.currency,
                        'amount': f"{invoice.amount_paid:,.2f}",
                        'invoice_number': invoice.invoice_number,
                        'reference': reference
                    },
                    recipient_list=[request.user.email]
                )
            except Exception as e:
                print(f"Receipt email failed: {e}")

            messages.success(request, f"Payment successful! Invoice {invoice.invoice_number} is now marked as Paid.")
            return redirect('invoice_detail', pk=invoice.pk)
        else:
            messages.error(request, "Payment verification failed. Please try again or contact support.")
    except Exception as e:
        messages.error(request, f"An error occurred while verifying the payment: {str(e)}")
        
    return redirect('invoice_list')

@login_required
def transaction_list(request):
    if request.user.is_client:
        return redirect('portal_dashboard')
    
    transactions = PaymentTransaction.objects.all().select_related('invoice', 'user', 'invoice__company')
    
    # Calculate totals
    from django.db.models import Sum
    success_tx = transactions.filter(status='success')
    total_gross = success_tx.aggregate(Sum('amount'))['amount__sum'] or 0
    total_fees = success_tx.aggregate(Sum('fees'))['fees__sum'] or 0
    total_net = total_gross - total_fees
    
    return render(request, 'proposals/transaction_list.html', {
        'transactions': transactions,
        'total_gross': f"{total_gross:,.2f}",
        'total_fees': f"{total_fees:,.2f}",
        'total_net': f"{total_net:,.2f}",
    })

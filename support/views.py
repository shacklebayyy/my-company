from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone

from .models import SupportTicket, TicketReply
from .forms import SupportTicketForm, TicketReplyForm
from accounts.models import Notification


@login_required
def ticket_list(request):
    user = request.user
    if user.is_client:
        tickets = SupportTicket.objects.filter(client=user).select_related('company')
    else:
        tickets = SupportTicket.objects.all().select_related('client', 'company', 'assigned_to')
    return render(request, 'support/ticket_list.html', {'tickets': tickets})


@login_required
def ticket_create(request):
    if not request.user.company:
        messages.warning(request, "Please complete your company profile first.")
        return redirect('company_setup')

    form = SupportTicketForm(request.user, request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        ticket = form.save(commit=False)
        ticket.client = request.user
        ticket.company = request.user.company
        ticket.save()
        # Notify support staff
        from accounts.models import User
        for staff in User.objects.filter(role__in=['SUPPORT', 'ADMIN']):
            Notification.objects.create(
                user=staff,
                notification_type='ticket',
                title=f"New Ticket: {ticket.ticket_number}",
                message=f"{ticket.client.get_full_name()} opened: {ticket.subject}",
                link=f"/portal/support/{ticket.pk}/",
            )
        messages.success(request, f"✅ Ticket {ticket.ticket_number} submitted! We'll respond shortly.")
        return redirect('ticket_detail', pk=ticket.pk)

    return render(request, 'support/ticket_form.html', {'form': form})


@login_required
def ticket_detail(request, pk):
    ticket = get_object_or_404(SupportTicket, pk=pk)
    user = request.user
    if user.is_client and ticket.client != user:
        messages.error(request, "Access denied.")
        return redirect('ticket_list')

    reply_form = TicketReplyForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and reply_form.is_valid():
        reply = reply_form.save(commit=False)
        reply.ticket = ticket
        reply.sender = user
        reply.save()
        # Update ticket status if staff replies
        if not user.is_client and ticket.status == 'OPEN':
            ticket.status = 'IN_PROGRESS'
            ticket.save()
        messages.success(request, "Reply sent.")
        return redirect('ticket_detail', pk=pk)

    replies = ticket.replies.select_related('sender')
    if user.is_client:
        replies = replies.filter(is_internal=False)

    return render(request, 'support/ticket_detail.html', {
        'ticket': ticket,
        'replies': replies,
        'reply_form': reply_form,
    })


@login_required
def ticket_close(request, pk):
    ticket = get_object_or_404(SupportTicket, pk=pk)
    if ticket.client != request.user and not request.user.is_staff_member:
        messages.error(request, "Access denied.")
        return redirect('ticket_list')
    ticket.status = 'CLOSED'
    ticket.resolved_at = timezone.now()
    ticket.save()
    messages.success(request, "Ticket closed.")
    return redirect('ticket_list')

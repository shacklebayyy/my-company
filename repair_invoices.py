from proposals.models import Proposal, Invoice
from projects.models import Project
from datetime import date, timedelta

# Find accepted proposals that don't have an invoice
accepted_proposals = Proposal.objects.filter(status='ACCEPTED')

count = 0
for prop in accepted_proposals:
    # Check if invoice with this proposal already exists
    if not Invoice.objects.filter(proposal=prop).exists():
        # Get project name from related project
        try:
            project_name = prop.project.name
        except:
            project_name = prop.title

        invoice = Invoice.objects.create(
            company=prop.request.company,
            proposal=prop,
            description=f"Initial payment for project: {project_name}",
            amount=prop.estimated_cost,
            currency=prop.currency,
            status='UNPAID',
            due_date=date.today() + timedelta(days=7),
            issued_by=None
        )
        count += 1
        print(f"Created Invoice {invoice.invoice_number} for Proposal: {prop.ref_number}")

if count == 0:
    print("No missing invoices found for accepted proposals.")
else:
    print(f"Repair complete! Created {count} missing invoices.")

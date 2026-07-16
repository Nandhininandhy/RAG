"""
One-off script used to generate the sample PDF documents in this folder.
You don't need to run this yourself -- the PDFs are already included.
It's kept here so you can see how the sample data was made, and so you
can regenerate or add your own documents the same way.
"""
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

styles = getSampleStyleSheet()


def make_pdf(filename, title, sections):
    doc = SimpleDocTemplate(filename, pagesize=letter)
    story = [Paragraph(title, styles["Title"]), Spacer(1, 16)]
    for heading, body in sections:
        story.append(Paragraph(heading, styles["Heading2"]))
        story.append(Spacer(1, 6))
        story.append(Paragraph(body, styles["Normal"]))
        story.append(Spacer(1, 14))
    doc.build(story)
    print(f"wrote {filename}")


make_pdf(
    "company_handbook.pdf",
    "Acme Corp Employee Handbook",
    [
        ("Working hours", "Core working hours are 10 AM to 4 PM local time, Monday through Friday. "
         "Employees may flex their remaining hours as long as they complete 8 hours per day and "
         "attend required meetings."),
        ("Remote work policy", "Employees may work remotely up to 3 days per week. Fully remote "
         "arrangements require manager approval and must be renewed every 6 months."),
        ("Paid time off", "Full-time employees accrue 20 days of paid time off per year, plus 10 "
         "company holidays. Unused PTO up to 5 days may be carried over into the next calendar year."),
        ("Expense reimbursement", "Business expenses under $100 can be submitted through the expense "
         "portal without pre-approval. Expenses over $100 require manager sign-off before purchase."),
    ],
)

make_pdf(
    "product_faq.pdf",
    "Acme Widget Pro - Frequently Asked Questions",
    [
        ("What is the battery life?", "Widget Pro has a battery life of approximately 18 hours of "
         "continuous use, or up to 3 weeks on standby."),
        ("Is it waterproof?", "Widget Pro is rated IP67, meaning it can survive brief submersion in "
         "up to 1 meter of water for 30 minutes."),
        ("How do I reset the device?", "Hold the power button and the volume-down button together "
         "for 10 seconds until the LED flashes blue. This performs a factory reset."),
        ("What is covered under warranty?", "The standard warranty covers manufacturing defects for "
         "1 year from purchase. It does not cover accidental damage, water damage beyond the IP67 "
         "rating, or unauthorized repairs."),
    ],
)

make_pdf(
    "hr_benefits_guide.pdf",
    "Acme Corp Benefits Guide",
    [
        ("Health insurance", "Acme covers 90 percent of premiums for the base health insurance plan "
         "for employees, and 60 percent for dependents. Enrollment happens within 30 days of hire "
         "or during the annual open enrollment period in November."),
        ("Retirement plan", "Acme matches 401(k) contributions up to 4 percent of salary, fully "
         "vested after 2 years of employment."),
        ("Parental leave", "Employees are eligible for 16 weeks of paid parental leave after 6 months "
         "of employment, regardless of gender or method of becoming a parent."),
    ],
)

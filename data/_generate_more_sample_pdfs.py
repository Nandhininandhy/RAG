"""
Generates 10 additional fictional sample PDFs (employee directory, vendors,
org chart, etc.) to give the RAG project richer, more varied data to test
retrieval and Q&A against. All names, companies, and figures are made up.
"""
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors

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


def make_table_pdf(filename, title, intro, headers, rows):
    doc = SimpleDocTemplate(filename, pagesize=letter)
    story = [Paragraph(title, styles["Title"]), Spacer(1, 10),
             Paragraph(intro, styles["Normal"]), Spacer(1, 16)]
    data = [headers] + rows
    table = Table(data, repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#333333")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f2f2f2")]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    story.append(table)
    doc.build(story)
    print(f"wrote {filename}")


# 1. Employee directory
make_table_pdf(
    "employee_directory.pdf",
    "Acme Corp - Employee Directory",
    "Current full-time employees as of this year, with department, role, and manager.",
    ["Employee ID", "Name", "Department", "Role", "Manager", "Email"],
    [
        ["E1001", "Priya Raman", "Engineering", "Senior Software Engineer", "Arjun Mehta", "priya.raman@acme.com"],
        ["E1002", "Arjun Mehta", "Engineering", "Engineering Manager", "Fatima Noor", "arjun.mehta@acme.com"],
        ["E1003", "Liam Chen", "Sales", "Account Executive", "Sara Ibrahim", "liam.chen@acme.com"],
        ["E1004", "Sara Ibrahim", "Sales", "Sales Director", "Fatima Noor", "sara.ibrahim@acme.com"],
        ["E1005", "Fatima Noor", "Executive", "VP of Operations", "-", "fatima.noor@acme.com"],
        ["E1006", "Diego Alvarez", "Finance", "Financial Analyst", "Ken Watanabe", "diego.alvarez@acme.com"],
        ["E1007", "Ken Watanabe", "Finance", "Finance Manager", "Fatima Noor", "ken.watanabe@acme.com"],
        ["E1008", "Grace Owusu", "HR", "HR Business Partner", "Fatima Noor", "grace.owusu@acme.com"],
        ["E1009", "Noah Kim", "Engineering", "Software Engineer", "Arjun Mehta", "noah.kim@acme.com"],
        ["E1010", "Meera Pillai", "Marketing", "Marketing Manager", "Fatima Noor", "meera.pillai@acme.com"],
    ],
)

# 2. Vendor list
make_table_pdf(
    "vendor_list.pdf",
    "Acme Corp - Approved Vendor List",
    "Vendors approved for procurement, grouped by service category.",
    ["Vendor ID", "Vendor Name", "Category", "Contact", "Annual Spend (USD)"],
    [
        ["V001", "Northwind Office Supplies", "Office Supplies", "orders@northwind.example", "18,500"],
        ["V002", "BlueWave Cloud Hosting", "IT Infrastructure", "support@bluewave.example", "142,000"],
        ["V003", "Sterling Legal Group", "Legal Services", "contact@sterlinglegal.example", "65,000"],
        ["V004", "Crestline Facilities Mgmt", "Facilities", "ops@crestline.example", "94,200"],
        ["V005", "Horizon Marketing Agency", "Marketing", "hello@horizonmktg.example", "120,000"],
        ["V006", "Peak Logistics Co.", "Shipping & Logistics", "dispatch@peaklogistics.example", "38,750"],
        ["V007", "ClearPath Insurance Brokers", "Insurance", "brokers@clearpath.example", "210,000"],
        ["V008", "Anchor IT Security", "Cybersecurity", "soc@anchorit.example", "88,400"],
    ],
)

# 3. Org chart / reporting structure
make_pdf(
    "org_chart.pdf",
    "Acme Corp - Organizational Structure",
    [
        ("Executive team", "Fatima Noor serves as VP of Operations and is the senior-most leader referenced in "
         "this document set. All department heads report directly to her."),
        ("Engineering", "Arjun Mehta leads the Engineering department as Engineering Manager. Priya Raman "
         "(Senior Software Engineer) and Noah Kim (Software Engineer) report to Arjun."),
        ("Sales", "Sara Ibrahim leads Sales as Sales Director. Liam Chen (Account Executive) reports to Sara."),
        ("Finance", "Ken Watanabe leads Finance as Finance Manager. Diego Alvarez (Financial Analyst) reports "
         "to Ken."),
        ("HR and Marketing", "Grace Owusu (HR Business Partner) and Meera Pillai (Marketing Manager) both "
         "report directly to Fatima Noor."),
    ],
)

# 4. IT asset inventory
make_table_pdf(
    "it_asset_inventory.pdf",
    "Acme Corp - IT Asset Inventory",
    "Laptops and equipment currently assigned to employees.",
    ["Asset Tag", "Type", "Assigned To", "Purchase Date", "Warranty End"],
    [
        ["AST-001", "Laptop - Dell XPS 15", "Priya Raman", "2024-03-12", "2027-03-12"],
        ["AST-002", "Laptop - MacBook Pro 14", "Arjun Mehta", "2023-11-02", "2026-11-02"],
        ["AST-003", "Laptop - Dell XPS 13", "Liam Chen", "2024-06-19", "2027-06-19"],
        ["AST-004", "Laptop - MacBook Air", "Sara Ibrahim", "2024-01-08", "2027-01-08"],
        ["AST-005", "Laptop - Dell Latitude", "Diego Alvarez", "2023-09-25", "2026-09-25"],
        ["AST-006", "Monitor - Dell 27in", "Noah Kim", "2024-04-14", "2026-04-14"],
    ],
)

# 5. Payroll bands (generic, no individual salaries)
make_pdf(
    "payroll_bands.pdf",
    "Acme Corp - Compensation Bands (Reference Only)",
    [
        ("Engineering", "Software Engineer: $85,000-$110,000. Senior Software Engineer: $115,000-$145,000. "
         "Engineering Manager: $140,000-$175,000."),
        ("Sales", "Account Executive: $70,000 base plus commission, on-target earnings $110,000-$140,000. "
         "Sales Director: $130,000-$160,000 base plus bonus."),
        ("Finance", "Financial Analyst: $75,000-$95,000. Finance Manager: $110,000-$135,000."),
        ("HR and Marketing", "HR Business Partner: $80,000-$100,000. Marketing Manager: $90,000-$115,000."),
        ("Note", "These are reference bands for budgeting purposes only and do not represent any individual's "
         "actual compensation."),
    ],
)

# 6. Vendor contracts
make_table_pdf(
    "vendor_contracts.pdf",
    "Acme Corp - Vendor Contract Schedule",
    "Contract start/end dates and renewal terms for key vendors.",
    ["Vendor Name", "Contract Start", "Contract End", "Auto-Renew", "Notice Period"],
    [
        ["BlueWave Cloud Hosting", "2024-01-01", "2026-12-31", "Yes", "90 days"],
        ["Sterling Legal Group", "2023-06-01", "2025-05-31", "No", "60 days"],
        ["Crestline Facilities Mgmt", "2024-02-15", "2027-02-14", "Yes", "60 days"],
        ["Horizon Marketing Agency", "2024-04-01", "2025-03-31", "No", "30 days"],
        ["ClearPath Insurance Brokers", "2023-01-01", "2025-12-31", "Yes", "90 days"],
        ["Anchor IT Security", "2024-07-01", "2026-06-30", "Yes", "60 days"],
    ],
)

# 7. New hire onboarding checklist
make_pdf(
    "onboarding_checklist.pdf",
    "Acme Corp - New Hire Onboarding Checklist",
    [
        ("Before day one", "HR sends the offer letter and background check consent form. IT provisions a "
         "laptop and creates accounts for email, Slack, and the HR portal."),
        ("Day one", "New hires complete I-9/tax paperwork with HR, receive their laptop and badge from IT, "
         "and have an orientation meeting with their manager."),
        ("First week", "Complete mandatory compliance training (security awareness, code of conduct, and "
         "harassment prevention), and meet with their assigned onboarding buddy."),
        ("First 30 days", "Manager sets 30-60-90 day goals with the new hire and schedules a check-in with "
         "the HR Business Partner at the end of the first month."),
    ],
)

# 8. Leave balances
make_table_pdf(
    "leave_balances.pdf",
    "Acme Corp - Sample Leave Balances (Current Quarter)",
    "Snapshot of PTO balances for illustration purposes.",
    ["Employee", "PTO Accrued", "PTO Used", "PTO Remaining", "Sick Days Remaining"],
    [
        ["Priya Raman", "15", "6", "9", "5"],
        ["Arjun Mehta", "15", "10", "5", "3"],
        ["Liam Chen", "15", "4", "11", "6"],
        ["Sara Ibrahim", "15", "12", "3", "4"],
        ["Diego Alvarez", "15", "2", "13", "6"],
        ["Grace Owusu", "15", "8", "7", "5"],
    ],
)

# 9. Supplier performance review
make_pdf(
    "supplier_performance_review.pdf",
    "Acme Corp - Supplier Performance Review Summary",
    [
        ("BlueWave Cloud Hosting", "Rated 4.5 out of 5 for uptime and support responsiveness during the last "
         "review cycle. No major incidents reported."),
        ("Peak Logistics Co.", "Rated 3.8 out of 5. Two late-delivery incidents were logged in the last "
         "quarter, both attributed to regional weather delays."),
        ("Anchor IT Security", "Rated 4.7 out of 5. Completed the annual penetration test with no critical "
         "findings and resolved all medium-severity findings within the agreed SLA."),
        ("Horizon Marketing Agency", "Rated 4.0 out of 5. Campaign deliverables were on time, though one "
         "creative revision cycle ran over the agreed timeline."),
    ],
)

# 10. Facilities & vendor site access
make_pdf(
    "facilities_vendor_access.pdf",
    "Acme Corp - Facilities Vendor Access Policy",
    [
        ("Site access approval", "All on-site vendor visits must be approved by Facilities at least 24 hours "
         "in advance through the vendor access request form."),
        ("Badge issuance", "Vendors are issued a temporary visitor badge valid for the day of their visit "
         "only. Badges must be returned at the front desk before departure."),
        ("Recurring vendors", "Vendors with recurring on-site work, such as Crestline Facilities Mgmt, may be "
         "issued a renewable 90-day vendor badge after a background check."),
        ("Escort policy", "Vendors working in server rooms or restricted areas must be escorted by an "
         "authorized employee at all times."),
    ],
)

print("\nAll 10 sample PDFs generated.")

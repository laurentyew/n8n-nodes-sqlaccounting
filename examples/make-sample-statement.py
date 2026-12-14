"""Generate a fake bank statement (PDF + Excel) and an empty Reconciliation sheet template.

Edit ROWS so the amounts and dates match payments in your demo SQL Accounting company.
Run: python examples/make-sample-statement.py   (needs: pip install reportlab openpyxl)
"""
from openpyxl import Workbook
from openpyxl.styles import Font
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

OUT = "examples/sample-bank-statement.pdf"
OUT_XLSX = "examples/sample-bank-statement.xlsx"
OUT_TEMPLATE = "examples/reconciliation-sheet-template.xlsx"
SHEET_COLUMNS = ["Run", "Status", "Bank Date", "Bank Description", "Bank In", "Bank Out",
                 "SQL Doc", "SQL Party", "SQL Date", "SQL Amount"]
OPENING_BALANCE = 25000.00

# (date, description, debit = money out, credit = money in)
ROWS = [
    ("02/10/2026", "CR TRANSFER ABC TRADING SDN BHD INV-1001", 0, 1200.00),
    ("03/10/2026", "IBG PAYMENT SUPPLIER X ENTERPRISE", 500.00, 0),
    ("05/10/2026", "CR TRANSFER LEE HARDWARE INV-1002", 0, 3450.50),
    ("06/10/2026", "CHEQUE 001245 PACIFIC PACKAGING", 1780.00, 0),
    ("07/10/2026", "CR TRANSFER GREEN VALLEY CAFE", 0, 860.00),
    ("08/10/2026", "SERVICE CHARGE", 10.00, 0),
    ("09/10/2026", "IBG PAYMENT METRO LOGISTICS", 2250.00, 0),
    ("12/10/2026", "CR TRANSFER SUNRISE TRADING", 0, 5200.00),
    ("14/10/2026", "PROFIT / INTEREST CREDIT", 0, 12.35),
    ("15/10/2026", "DUITNOW TRANSFER TNB UTILITIES", 413.20, 0),
]


def money(v):
    return f"{v:,.2f}" if v else ""


def build():
    styles = getSampleStyleSheet()
    doc = SimpleDocTemplate(OUT, pagesize=A4, leftMargin=36, rightMargin=36, topMargin=36, bottomMargin=36)
    parts = [
        Paragraph("<b>SAMPLE BANK BERHAD</b>", styles["Title"]),
        Paragraph("CURRENT ACCOUNT STATEMENT (SAMPLE - NOT A REAL BANK)", styles["Normal"]),
        Spacer(1, 10),
        Paragraph("Account name: DEMO TRADING SDN BHD<br/>Account no: 1234-5678-9012<br/>"
                  "Statement period: 01/10/2026 to 31/10/2026", styles["Normal"]),
        Spacer(1, 14),
    ]

    balance = OPENING_BALANCE
    table = [["Date", "Description", "Debit (RM)", "Credit (RM)", "Balance (RM)"],
             ["01/10/2026", "BALANCE BROUGHT FORWARD", "", "", money(balance)]]
    for date, desc, debit, credit in ROWS:
        balance += credit - debit
        table.append([date, desc, money(debit), money(credit), money(balance)])
    table.append(["31/10/2026", "CLOSING BALANCE", "", "", money(balance)])

    t = Table(table, colWidths=[62, 230, 62, 62, 70], repeatRows=1)
    t.setStyle(TableStyle([
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("ALIGN", (2, 0), (-1, -1), "RIGHT"),
        ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
    ]))
    parts.append(t)
    doc.build(parts)
    print(f"wrote {OUT}, closing balance {balance:,.2f}")


def build_xlsx():
    wb = Workbook()
    ws = wb.active
    ws.title = "Statement"
    ws.append(["Date", "Description", "Debit (RM)", "Credit (RM)", "Balance (RM)"])
    balance = OPENING_BALANCE
    ws.append(["2026-10-01", "BALANCE BROUGHT FORWARD", None, None, balance])
    for date, desc, debit, credit in ROWS:
        balance += credit - debit
        d, m, y = date.split("/")
        ws.append([f"{y}-{m}-{d}", desc, debit or None, credit or None, round(balance, 2)])
    for cell in ws[1]:
        cell.font = Font(bold=True)
    ws.column_dimensions["B"].width = 44
    for col in "CDE":
        ws.column_dimensions[col].width = 14
        for cell in ws[col][1:]:
            cell.number_format = "#,##0.00"
    wb.save(OUT_XLSX)

    tpl = Workbook()
    tws = tpl.active
    tws.title = "Reconciliation"
    tws.append(SHEET_COLUMNS)
    for cell in tws[1]:
        cell.font = Font(bold=True)
    for i, width in enumerate([34, 24, 12, 40, 10, 10, 12, 20, 12, 12]):
        tws.column_dimensions[chr(65 + i)].width = width
    tws.freeze_panes = "A2"
    tpl.save(OUT_TEMPLATE)
    print(f"wrote {OUT_XLSX}, {OUT_TEMPLATE}")


if __name__ == "__main__":
    build()
    build_xlsx()

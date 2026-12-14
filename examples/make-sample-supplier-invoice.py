"""Generate a fake supplier invoice PDF for the supplier-invoice-to-purchase-invoice demo.

The supplier and items match the demo SQL Accounting company (SUP-FWS, NUT-M6, WASH-M6, BOLT-M6).
Edit SUPPLIER and LINES to match your own test data.
Run: python examples/make-sample-supplier-invoice.py   (needs: pip install reportlab)
"""
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

OUT = "examples/sample-supplier-invoice.pdf"
SUPPLIER = "FASTENER WHOLESALE SDN. BHD."
INVOICE_NO = "FW-2026-1087"
INVOICE_DATE = "05/10/2026"

# (description as the supplier prints it, qty, unit price)
LINES = [
    ("M6 Hex Nut pkt/100", 200, 12.00),
    ("M6 Flat Washer pkt/100", 100, 8.00),
    ("M6 Hex Bolt pkt/50", 50, 18.00),
]


def money(value: float) -> str:
    return f"{value:,.2f}"


def build() -> None:
    styles = getSampleStyleSheet()
    doc = SimpleDocTemplate(OUT, pagesize=A4, leftMargin=36, rightMargin=36, topMargin=36, bottomMargin=36)
    parts = [
        Paragraph(f"<b>{SUPPLIER}</b>", styles["Title"]),
        Paragraph("TAX INVOICE (SAMPLE - NOT A REAL DOCUMENT)", styles["Normal"]),
        Spacer(1, 10),
        Paragraph(f"Invoice No: {INVOICE_NO}<br/>Invoice Date: {INVOICE_DATE}<br/>Terms: 30 Days<br/>"
                  "Bill To: DEMO TRADING SDN BHD", styles["Normal"]),
        Spacer(1, 14),
    ]

    rows = [["No", "Description", "Qty", "Unit Price (RM)", "Amount (RM)"]]
    subtotal = 0.0
    for number, (description, qty, price) in enumerate(LINES, start=1):
        amount = qty * price
        subtotal += amount
        rows.append([str(number), description, str(qty), money(price), money(amount)])
    rows.append(["", "", "", "Subtotal", money(subtotal)])
    rows.append(["", "", "", "Tax (SST)", "0.00"])
    rows.append(["", "", "", "Total", money(subtotal)])

    table = Table(rows, colWidths=[30, 230, 50, 90, 90], repeatRows=1)
    table.setStyle(TableStyle([
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("ALIGN", (2, 0), (-1, -1), "RIGHT"),
        ("GRID", (0, 0), (-1, len(LINES)), 0.25, colors.grey),
    ]))
    parts.append(table)
    doc.build(parts)
    print(f"wrote {OUT}, subtotal {money(subtotal)}")


if __name__ == "__main__":
    build()

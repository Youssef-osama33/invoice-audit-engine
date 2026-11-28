from datetime import date
from decimal import Decimal

from invoice_auditor.schemas.audit import AuditStatus
from invoice_auditor.schemas.invoice import InvoiceData, LineItem
from invoice_auditor.services.auditor import audit_invoice


def _valid_invoice() -> InvoiceData:
    return InvoiceData(
        vendor_name="Cairo Tech Supplies",
        vendor_tax_id="123-456-789",
        invoice_number="INV-2026-001",
        invoice_date=date(2026, 11, 20),
        due_date=date(2026, 12, 20),
        currency="EGP",
        line_items=[
            LineItem(
                description="USB-C Hub",
                quantity=Decimal("2"),
                unit_price=Decimal("250.00"),
                line_total=Decimal("500.00"),
            ),
            LineItem(
                description="Mechanical Keyboard",
                quantity=Decimal("1"),
                unit_price=Decimal("1500.00"),
                line_total=Decimal("1500.00"),
            ),
        ],
        subtotal=Decimal("1900.00"),
        discount=Decimal("100.00"),
        tax_amount=Decimal("266.00"),
        grand_total=Decimal("2166.00"),
        confidence_score=0.95,
    )


def test_valid_invoice_passes() -> None:
    report = audit_invoice(_valid_invoice())
    assert report.status == AuditStatus.PASSED
    assert report.issues == []


def test_rounding_within_tolerance_passes() -> None:
    invoice = _valid_invoice()
    invoice.grand_total = Decimal("2166.02")
    report = audit_invoice(invoice)
    assert report.status == AuditStatus.PASSED


def test_line_item_math_mismatch_fails() -> None:
    invoice = _valid_invoice()
    invoice.line_items[0].line_total = Decimal("550.00")
    report = audit_invoice(invoice)
    codes = [issue.code for issue in report.issues]
    assert report.status == AuditStatus.FAILED
    assert "LINE_ITEM_MATH_MISMATCH" in codes


def test_subtotal_mismatch_fails() -> None:
    invoice = _valid_invoice()
    invoice.subtotal = Decimal("1800.00")
    report = audit_invoice(invoice)
    codes = [issue.code for issue in report.issues]
    assert report.status == AuditStatus.FAILED
    assert "SUBTOTAL_MISMATCH" in codes


def test_grand_total_mismatch_fails() -> None:
    invoice = _valid_invoice()
    invoice.grand_total = Decimal("2200.00")
    report = audit_invoice(invoice)
    codes = [issue.code for issue in report.issues]
    assert report.status == AuditStatus.FAILED
    assert "GRAND_TOTAL_MISMATCH" in codes


def test_inverted_dates_fails() -> None:
    invoice = _valid_invoice()
    invoice.due_date = date(2026, 11, 10)
    report = audit_invoice(invoice)
    codes = [issue.code for issue in report.issues]
    assert report.status == AuditStatus.FAILED
    assert "INVALID_DATE_RANGE" in codes


def test_negative_line_value_fails() -> None:
    invoice = _valid_invoice()
    invoice.line_items[0].quantity = Decimal("-2")
    report = audit_invoice(invoice)
    codes = [issue.code for issue in report.issues]
    assert report.status == AuditStatus.FAILED
    assert "NEGATIVE_LINE_VALUE" in codes


def test_missing_metadata_needs_review() -> None:
    invoice = _valid_invoice()
    invoice.invoice_number = None
    report = audit_invoice(invoice)
    codes = [issue.code for issue in report.issues]
    assert report.status == AuditStatus.NEEDS_REVIEW
    assert "MISSING_REQUIRED_METADATA" in codes


def test_low_confidence_needs_review() -> None:
    invoice = _valid_invoice()
    invoice.confidence_score = 0.55
    report = audit_invoice(invoice)
    codes = [issue.code for issue in report.issues]
    assert report.status == AuditStatus.NEEDS_REVIEW
    assert "LOW_EXTRACTION_CONFIDENCE" in codes

import time
from decimal import Decimal

from invoice_auditor.config import settings
from invoice_auditor.schemas.audit import AuditIssue, AuditReport, AuditSeverity, AuditStatus
from invoice_auditor.schemas.invoice import InvoiceData


def _within_tolerance(expected: Decimal, actual: Decimal, tolerance: Decimal) -> bool:
    return abs(expected - actual) <= tolerance


def audit_invoice(
    invoice: InvoiceData,
    file_hash: str = "json-input",
    tolerance: Decimal | None = None,
) -> AuditReport:
    """Run deterministic accounting and logical checks on extracted invoice data."""
    start_time = time.perf_counter()
    tol = tolerance if tolerance is not None else settings.math_tolerance
    issues: list[AuditIssue] = []

    # 1. Line item checks
    calculated_items_sum = Decimal("0.00")
    for idx, item in enumerate(invoice.line_items, start=1):
        if item.quantity < 0 or item.unit_price < 0 or item.line_total < 0:
            issues.append(
                AuditIssue(
                    code="NEGATIVE_LINE_VALUE",
                    severity=AuditSeverity.ERROR,
                    message=f"Line {idx} ({item.description}) has a negative value.",
                    expected=">= 0",
                    actual=f"qty={item.quantity}, price={item.unit_price}",
                )
            )

        expected_line_total = item.quantity * item.unit_price
        if not _within_tolerance(expected_line_total, item.line_total, tol):
            issues.append(
                AuditIssue(
                    code="LINE_ITEM_MATH_MISMATCH",
                    severity=AuditSeverity.ERROR,
                    message=f"Line {idx} total mismatch (qty * unit_price).",
                    expected=expected_line_total,
                    actual=item.line_total,
                )
            )
        calculated_items_sum += item.line_total

    # 2. Subtotal check: sum(line_totals) - discount == subtotal
    if invoice.line_items:
        expected_subtotal = calculated_items_sum - invoice.discount
        if not _within_tolerance(expected_subtotal, invoice.subtotal, tol):
            issues.append(
                AuditIssue(
                    code="SUBTOTAL_MISMATCH",
                    severity=AuditSeverity.ERROR,
                    message="Subtotal does not match sum of line items minus discount.",
                    expected=expected_subtotal,
                    actual=invoice.subtotal,
                )
            )

    # 3. Grand total check: subtotal + tax_amount == grand_total
    expected_grand_total = invoice.subtotal + invoice.tax_amount
    if not _within_tolerance(expected_grand_total, invoice.grand_total, tol):
        issues.append(
            AuditIssue(
                code="GRAND_TOTAL_MISMATCH",
                severity=AuditSeverity.ERROR,
                message="Grand total does not equal subtotal plus tax amount.",
                expected=expected_grand_total,
                actual=invoice.grand_total,
            )
        )

    # 4. Logical & completeness checks
    if invoice.discount < 0 or invoice.tax_amount < 0 or invoice.grand_total < 0:
        issues.append(
            AuditIssue(
                code="NEGATIVE_SUMMARY_VALUE",
                severity=AuditSeverity.ERROR,
                message="Discount, tax amount, or grand total cannot be negative.",
            )
        )

    if invoice.invoice_date and invoice.due_date and invoice.due_date < invoice.invoice_date:
        issues.append(
            AuditIssue(
                code="INVALID_DATE_RANGE",
                severity=AuditSeverity.ERROR,
                message="Due date cannot be earlier than invoice date.",
                expected=f">= {invoice.invoice_date.isoformat()}",
                actual=invoice.due_date.isoformat(),
            )
        )

    if not invoice.vendor_name or not invoice.invoice_number:
        issues.append(
            AuditIssue(
                code="MISSING_REQUIRED_METADATA",
                severity=AuditSeverity.WARNING,
                message="Vendor name or invoice number is missing.",
            )
        )

    if invoice.confidence_score < settings.min_confidence_score:
        issues.append(
            AuditIssue(
                code="LOW_EXTRACTION_CONFIDENCE",
                severity=AuditSeverity.WARNING,
                message="Extraction confidence is below the configured threshold.",
                expected=str(settings.min_confidence_score),
                actual=str(invoice.confidence_score),
            )
        )

    has_errors = any(issue.severity == AuditSeverity.ERROR for issue in issues)
    has_warnings = any(issue.severity == AuditSeverity.WARNING for issue in issues)

    if has_errors:
        status = AuditStatus.FAILED
    elif has_warnings:
        status = AuditStatus.NEEDS_REVIEW
    else:
        status = AuditStatus.PASSED

    elapsed_ms = int((time.perf_counter() - start_time) * 1000)

    return AuditReport(
        file_hash=file_hash,
        status=status,
        issues=issues,
        processing_ms=elapsed_ms,
    )

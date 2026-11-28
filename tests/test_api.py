from decimal import Decimal

from fastapi.testclient import TestClient

from invoice_auditor.main import app
from invoice_auditor.schemas.invoice import InvoiceData, LineItem

client = TestClient(app)


def test_health_check() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "version": "0.1.0"}


def test_invoice_schema_uses_decimal() -> None:
    item = LineItem(
        description="Laptop Stand",
        quantity=Decimal("2"),
        unit_price=Decimal("150.50"),
        line_total=Decimal("301.00"),
    )
    invoice = InvoiceData(
        vendor_name="Tech Store",
        line_items=[item],
        subtotal=Decimal("301.00"),
        grand_total=Decimal("301.00"),
    )
    assert isinstance(invoice.grand_total, Decimal)
    assert invoice.line_items[0].line_total == Decimal("301.00")

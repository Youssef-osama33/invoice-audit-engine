from datetime import date
from decimal import Decimal

from pydantic import BaseModel, Field


class LineItem(BaseModel):
    description: str = Field(..., min_length=1)
    quantity: Decimal = Field(..., description="Item quantity")
    unit_price: Decimal = Field(..., description="Price per single unit")
    line_total: Decimal = Field(..., description="Total amount for this line")


class InvoiceData(BaseModel):
    vendor_name: str | None = None
    vendor_tax_id: str | None = None
    invoice_number: str | None = None
    invoice_date: date | None = None
    due_date: date | None = None
    currency: str = Field(default="EGP", min_length=3, max_length=3)
    line_items: list[LineItem] = Field(default_factory=list)
    subtotal: Decimal = Field(default=Decimal("0.00"))
    discount: Decimal = Field(default=Decimal("0.00"))
    tax_amount: Decimal = Field(default=Decimal("0.00"))
    grand_total: Decimal = Field(default=Decimal("0.00"))
    confidence_score: float = Field(default=0.0, ge=0.0, le=1.0)

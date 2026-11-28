from decimal import Decimal
from enum import StrEnum

from pydantic import BaseModel, Field


class AuditSeverity(StrEnum):
    ERROR = "error"
    WARNING = "warning"


class AuditStatus(StrEnum):
    PASSED = "passed"
    FAILED = "failed"
    NEEDS_REVIEW = "needs_review"


class AuditIssue(BaseModel):
    code: str = Field(..., description="Rule code, e.g. MATH_SUBTOTAL_MISMATCH")
    severity: AuditSeverity
    message: str
    expected: Decimal | str | None = None
    actual: Decimal | str | None = None


class AuditReport(BaseModel):
    file_hash: str
    status: AuditStatus
    issues: list[AuditIssue] = Field(default_factory=list)
    processing_ms: int = 0
    estimated_cost_usd: Decimal = Field(default=Decimal("0.000000"))

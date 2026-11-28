from fastapi import FastAPI

from invoice_auditor.schemas.audit import AuditReport
from invoice_auditor.schemas.invoice import InvoiceData
from invoice_auditor.services.auditor import audit_invoice

app = FastAPI(
    title="AI Invoice Auditing Engine",
    version="0.1.0",
)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok", "version": "0.1.0"}


@app.post("/audit/json", response_model=AuditReport)
def audit_invoice_json(invoice: InvoiceData) -> AuditReport:
    return audit_invoice(invoice)

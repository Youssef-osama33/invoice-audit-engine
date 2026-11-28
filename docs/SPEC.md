# Technical Specification — AI Invoice Auditing Engine (v1.0)

## 1. Problem Statement
Vision LLMs can extract fields from invoices, but they frequently hallucinate numbers or miss arithmetic discrepancies. This engine separates **probabilistic extraction (AI)** from **deterministic accounting validation (Pure Python + Decimal)**.

## 2. Architecture
```mermaid
flowchart LR
    A[PDF / Image Upload] --> B[Ingestion Service<br/>PyMuPDF + SHA-256 Hash]
    B --> C[Vision LLM Extractor<br/>Strict Pydantic Schema]
    C --> D[Accounting Auditor<br/>Pure Python + Decimal]
    D --> E[JSON Audit Report<br/>Flags + Confidence + Cost]
```
3. Core Accounting Rules (Deterministic)
All monetary values use Decimal (never float) with a configurable rounding tolerance (±0.02).
 * Line Item Check: quantity * unit_price == line_total
 * Subtotal Check: sum(line_totals) - discount == subtotal
 * Grand Total Check: subtotal + tax_amount == grand_total
 * Logical Checks: due_date >= invoice_date, non-negative quantities/prices, required fields present, and duplicate invoice detection via (vendor_tax_id, invoice_number) or file SHA-256 hash.
4. Scope Boundaries (v1.0)
 * In Scope: Arabic/English PDFs (up to 5 pages) and images, FastAPI endpoints, structured JSON audit report, unit/API tests, Docker container, benchmark metrics.
 * Out of Scope: User authentication, ERP integrations, complex frontend dashboard.

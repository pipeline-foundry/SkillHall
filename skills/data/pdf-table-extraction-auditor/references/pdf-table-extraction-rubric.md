# PDF Table Extraction Rubric

## Table of Contents

- [1. Scope and Provenance](#1-scope-and-provenance)
- [2. Structural and Geometry Checks](#2-structural-and-geometry-checks)
- [3. Numeric Fidelity and Totals](#3-numeric-fidelity-and-totals)
- [4. Anti-Patterns](#4-anti-patterns)
- [5. Severity Classes](#5-severity-classes)
- [6. Edge Cases](#6-edge-cases)

## 1. Scope and Provenance

- Record source file, page range, table identifiers, extraction mode (text layer versus OCR), target schema, and downstream use before judging any cell.
- Every table and every extracted row must carry a page locator (for example `Page 4, Table 2` or `source_page: 4`) so downstream quotes and numbers trace to source geometry.
- Reading order must follow source page order: multi-column body text, sidebars, and header/footer captions must not interleave into table rows.
- Concrete failure mode: page 2 table appended before page 1 table, or a sidebar figure caption spliced into a numeric column.

## 2. Structural and Geometry Checks

- Header row must exist with non-empty, unique column names; the Markdown separator row must have the same column count as the header.
- Every body row must have exactly the header column count. Ragged rows indicate split cells, dropped trailing columns, or merged-cell expansion failure.
- Numeric columns must remain numeric: a label, footnote marker, or shifted cell inside a numeric column indicates merged-cell misalignment.
- Wrapped rows and rows continued across a page break must be joined or explicitly flagged, never emitted as orphan fragments.
- Superscript footnote markers, footnote text, and currency/percent unit markers must remain attached to headers or notes, not fused into raw numeric cells.

## 3. Numeric Fidelity and Totals

- Compare extracted numeric cells against the source page values; never invent digits to fill empty cells.
- Where a printed total or subtotal row exists, recompute the additive columns across the section and compare within a 0.02 tolerance to catch dropped rows or decimal shifts.
- A numeric table without a declared total row must state explicitly that no printed total exists; otherwise treat the missing total as an unreconciled extraction.
- Units (currency, percent, thousands/millions, counts) must be stated in the header or a unit line attached to the table; silent unit loss invalidates comparison.

## 4. Anti-Patterns

- Silently repairing a misaligned row without listing original extracted value, source page value, and correction reason.
- Treating OCR digits from a low-confidence scanned page as authoritative without rendered-page verification.
- Leaving `TBD`, `TODO`, `FIXME`, `XXX`, or `PLACEHOLDER` in an extraction packet presented for downstream use.
- Shipping UTF-8 BOM-prefixed CSV/JSON/Markdown that breaks naive parsers and row counters.
- Summing a column that includes unit suffixes or footnote markers as if it were clean numeric data.

## 5. Severity Classes

| Class | Criteria | Gate behavior |
| :--- | :--- | :--- |
| BLOCKER | UTF-8 BOM; unresolved placeholder; missing or duplicate header; ragged row/column count; header-separator mismatch; merged-cell shift into numeric column; footnote contamination of numeric cell; missing unit label; missing total row or failed total reconciliation; missing page locator; decreasing page order | Fail closed: stop downstream use; `audit_pdf_table_extraction.py` exits 1 |
| WARN | Empty numeric cell without a declared null reason; ambiguous multi-line header; unrendered OCR confidence notes | Report with row/page evidence; resolve before publication |
| INFO | Table style notes, re-extraction recommendations, optional schema hints | Track without blocking |

## 6. Edge Cases

- Scanned page with unreadable digits: mark affected table `[UNRESOLVED]` with page reference; never guess digits.
- Merged spanning header: expand into explicit unique column names and record the expansion in the correction log.
- Page-break row continuation: join fragments only when source geometry confirms one row; otherwise tag `PAGE_BREAK_SPLIT`.
- Non-additive columns (ratios, percentages): do not force total reconciliation; mark the column non-additive in the table header note and reconcile only additive columns.
- Source PDF unavailable: audit internal consistency only and mark source verification `[UNRESOLVED]`.

# Module architecture diagnosis: order service

## 1. Module map

| Module | Responsibility | Public API | Depends on |
| --- | --- | --- | --- |
| `domain` | `Order`, `Invoice` entities and invariants | `Order`, `Invoice`, `Money` types | none |
| `orders` | order lifecycle and fulfillment | `create_order`, `get_order` | `domain` |
| `billing` | invoicing and payment capture | `Invoice` builder, `capture_payment` | `domain` |
| `http` | transport and serialization | route handlers | `orders`, `billing` |

Each module has one responsibility and a stable public API documented above. Internal storage stays private to `orders` and `billing`.

## 2. Defects

| Severity | Location | Defect | Why it breaks | Fix |
| --- | --- | --- | --- | --- |
| WARN | `http` | validation duplicated in handlers | two sources of truth | move validation into `domain` |

## 3. Dependency direction

- `domain <- orders` (allowed)
- `domain <- billing` (allowed)
- `orders <- http`, `billing <- http` (allowed)
- `orders -> billing` (forbidden)
- `http -> orders` (forbidden)

## 4. Testability

Each module is testable in isolation: `domain` is pure, `orders` and `billing` are exercised with in-memory fakes, `http` is tested against the public API only. No module is testable only by booting the whole application.

## 5. Migration plan

| Step | Change | Risk | Rollback |
| --- | --- | --- | --- |
| 1 | extract `domain` types | low | revert extraction commit |
| 2 | dual-publish `Invoice` from `billing` | medium | keep old row API |
| 3 | delete cross-module row access | low | restore adapter |

## 6. Ownership

`domain` owned by platform team; `orders` and `billing` owned by the commerce team; `http` owned by the API team.

## 7. Unresolved

- none
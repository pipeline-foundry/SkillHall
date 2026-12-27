# Canonical field registry: orders and billing merge

Canonical field registry: every source field maps to one canonical field below through an explicit alias mapping table. Canonical fields: customer_id, amount_usd, weight_kg, created_at_utc, customer_email.

Alias to canonical mapping (alias mapping is explicit; ambiguous alias collisions are guarded, many-to-one mappings are allowed only inside one canonical concept, one-to-many splits are forbidden unless a rule column separates them):

- user_id -> customer_id
- uid -> customer_id
- usr_id -> customer_id
- amount_cents -> amount_usd
- amount -> amount_usd
- gross_amount -> amount_usd
- weight_lb -> weight_kg
- weight -> weight_kg
- created_at -> created_at_utc
- ts_epoch_ms -> created_at_utc
- email_address -> customer_email

Canonical data type and type mapping: customer_id is text after key format normalization; amount_usd is decimal(18,2); weight_kg is decimal; created_at_utc is timestamptz; customer_email is text. Cast rule: cast amount_cents integer to decimal before division, cast ts_epoch_ms integer to decimal.

Unit and scale conversion: the money unit conversion is scale factor 100 cents per dollar, so the conversion divides amount_cents by 100. The weight unit conversion multiplies weight_lb by 0.45359237. Currency guard: only rows whose currency column is USD enter amount_usd totals; EUR rows stay quarantined until an FX conversion with a rate date is supplied.

Key format normalization: the key format rule trims outer whitespace, strips a usr_ prefix only where the source spec says the prefix is not part of the key, and preserves case for case-sensitive identifiers; the email domain part is case-insensitive and lowercased while the local part is preserved. Leading zeros are preserved because 00123 and 123 are distinct until the owner proves otherwise. A normalization collision check counts distinct keys before and after normalization and reports any merged keys before a join.

Timezone convention: the canonical timezone is UTC. Timezone conversion interprets naive America/New_York local timestamps in America/New_York and converts them to UTC; epoch milliseconds divide by 1000 under a magnitude guard so seconds and milliseconds are never confused.

Grain and joins: orders grain is 1 row per order and order_lines grain is 1 row per line, so order amounts are pre-aggregated or summed at order grain before any line join to prevent double-counting.

Unmapped handling: unmapped source fields go to the quarantine table with raw value, reason, owner, and review date. Production joins reject unmapped fields instead of dropping them silently.

Provenance per mapping: each registry row records source system, table, and field, owner, evidence type (data dictionary or sample distribution), transform expression, confirmation date, and confidence status.
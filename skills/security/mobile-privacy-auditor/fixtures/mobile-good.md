# Mobile privacy review: shopping app 4.2 (iOS and Android)

SDK inventory: third-party SDKs listed with versions and purposes (analytics, crash reporting, ads), each with data types, sharing, and initialization timing.
Data-flow inventory: telemetry inventory maps every event and identifier to type, purpose, sharing, and retention.
Permission purpose mapping: camera serves receipt scanning; location serves store pickup; each permission lists its feature purpose.
Consent timing: tracking permission via App Tracking Transparency is requested before any tracking identifier is read; no collection happens before consent.
Tracking disclosure: observed data types match the privacy label and Data safety responses; discrepancies flagged in the table.
Data minimization: location collected coarse-grained and only during pickup selection; identifiers rotated monthly; retention capped at 90 days.
User controls: tracking opt-out, consent withdrawal, account deletion, and data access requests each map to the flows they stop or erase.

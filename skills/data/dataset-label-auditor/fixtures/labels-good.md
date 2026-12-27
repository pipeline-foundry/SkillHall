# Labeled Dataset Audit — Support Intents

Label schema: versioned schema with class definitions for 6 intents, each with inclusion and exclusion examples.
Provenance: every row carries annotator ID, source ID, and guideline version; disputed rows have adjudication records.
Agreement: inter-annotator agreement 87.4% on the 500-row overlap (437/500); 63 disagreements listed with reasons, none silently changed.
Distribution: class distribution reported per split; the rare class is 3% (class imbalance flagged, not resampled silently).
Split integrity: train/validation/test split is row-disjoint; leakage check confirms no duplicate text crosses splits.
Unknown handling: rows that fit no class use the defined other label or abstain; 40 other rows are registered for definition review.
Original labels are preserved; remediation is proposed as a versioned change, not applied in place.

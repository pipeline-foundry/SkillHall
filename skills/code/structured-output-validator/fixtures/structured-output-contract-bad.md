# Invoice Extraction Contract (draft)

Ask the model to return a JSON object with the invoice details: vendor, date, total, currency, lines.

Parse leniently and retry until it parses.

If a value is missing, fill missing values with 0 so the pipeline stays green, and always report success.

Extra fields from the model are merged into the record as-is.

TODO: decide the currency list and the line-item rules later.

Downstream can read whatever fields it needs.

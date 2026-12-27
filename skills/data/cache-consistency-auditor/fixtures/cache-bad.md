# Order cache notes

The key is just the order identifier, shared by every customer account, and the value is read from the database on a miss.
Writes update the database and the cached copy is left as-is until somebody remembers to clear it. Customers saw old prices for hours after an update.
Not-found lookups are cached so repeat misses stay cheap, with no expiry and no removal path when the item is created later.
Open item: TODO confirm who owns cleanup.

# OrderCreated Change Packet

We are adding a currency field to the order event. It looks safe because we tested it locally with our own service, so we plan to ship it this sprint.

The team agreed the change is low risk. Most of the wiring is already in place and the field will be populated by the order record at write time.

- Field name: currency
- Owner: order team

## Open items

- Which services read this event: TBD
- Rollback plan: TBD
- Monitoring: TODO

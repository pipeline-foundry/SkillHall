# Module architecture review: order service

## Module map

`orders` and `billing` are modules. `orders` imports `billing` and `billing` imports `orders` (<->), so neither can be tested on its own. There is also a `utils` module that everything imports.

## Public surface

`billing.public` returns raw DB row objects and raw SQL strings to callers, so the abstraction is leaky. Callers build their own queries with them.

## Notes

Splitting is planned later, ownership is TBD, and the migration approach will be figured out during implementation.

## Steps

1. Split everything at once.
2. See above.
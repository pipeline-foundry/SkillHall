# Netcode Review Notes

The client sends a movement delta and the server applies it directly, which is
fine for now. We trust the client for small corrections.

Extrapolation runs indefinitely until a packet arrives.

Reconnect handling: reconnect the same socket and spawn a new player puppet.

Lag testing: TODO - QA will try it with random sleeps on their laptops later.

Some numbers still need filling in (TBD).

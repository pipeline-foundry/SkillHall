# Session cookie review: account app

Set-Cookie: session=redacted; Secure; HttpOnly; SameSite=Lax; Path=/account; Max-Age=1800
Secure attribute: present on the session cookie in every environment, verified at the TLS-terminating edge.
HttpOnly attribute: present, so script cannot read the session ID.
SameSite: Lax on the session cookie.
Expiry: Max-Age 1800 seconds on the cookie, idle timeout 15 minutes server-side, and an absolute expiry of 12 hours regardless of activity.
Rotation: session ID rotation at authentication and at privilege elevation; pre-login IDs are rejected after login (rotation defeats fixation).
Logout invalidation: logout destroys the server-side session and clears the cookie; logout invalidates refresh tokens too.
CSRF defense: synchronizer token bound to the session on every state-changing form and API call, plus SameSite; no state-changing GET endpoints.

# Rendering plan

## Routes

- `/dashboard` needs to be fast and modern.
- `/pricing` will be handled later.

We will cache the dashboard HTML at the edge for speed.

Auth is handled in the browser with the token in local storage, and the client fetches everything.
The dashboard will have a client-side filter table.

Rollout: TBD after launch.

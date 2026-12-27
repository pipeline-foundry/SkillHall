# Motion Spec: host toast after injected "Not interested" action

Surface: reused live-region toast owned by the host SPA; text updates in place without a childList event.
Host timeout: the toast is removed by the host 6000ms after the cue.

## Cue trigger

Trigger: characterData mutation on the toast node whose trimmed text signature becomes "Show fewer posts" or "This post is irrelevant", plus a childList match for the Spanish locale variant "No me interesa". One re-trigger per text signature.

## Timing budget

Entrance duration 220ms; exit duration 160ms; stagger 40ms per option chip; total run must complete well inside the 6000ms host timeout. Easing cubic-bezier(0.2, 0, 0, 1) for entrance, ease-out for exit.

## Reduced-motion fallback

When prefers-reduced-motion: reduce matches, skip motion entirely: reveal the toast in its final state with no transform and no opacity transition, keeping host text readable and host clicks unblocked.

## Interruption and cancel path

On dismissal, host timeout, SPA navigation, node reuse with a new signature, or extension unload: call animation.cancel() on the running animation, disconnect the MutationObserver, and remove any injected wrapper. A new cue during playback cancels the previous run before starting.

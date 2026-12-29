# Mobile onboarding spec: photo journal

## First value moment

The first value moment is capturing and saving the first photo entry within 60 seconds.

## Flow

Welcome with "Start first entry". Camera permission is requested at point of need, only when the user taps Capture, with a one-line rationale. Notifications are deferred until after the first save.

"Skip for now" leads to sample content. An empty state for a zero-data account reads "Take first photo".

## Denied, error, and offline states

If camera permission is denied, show "Camera access is off" with "Open settings", "Choose from library", and "Skip for now"; never show a blank camera screen.

On error or offline failure during capture, Retry preserves the draft and the typed caption.

## Completion and resume

Completion signal: "First entry saved" counts as success only once the entry persists; dismissal alone is not success.

Verification scenarios: airplane-mode offline capture, app kill during capture, temporary and permanent denial, and a later settings grant resuming at Capture.

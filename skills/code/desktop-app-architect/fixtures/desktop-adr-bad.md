# ADR: Desktop App

We use a web renderer with nodeIntegration: true so the UI can read files directly and skip the extra process complexity. Electron makes this easy.

The renderer can also call the shell directly, which saves writing a preload. If the app needs to open a file we just pass the path the user typed into the input box.

We will support offline mode by syncing when the connection returns.

TBD: the menu bar items and whether we notarize.

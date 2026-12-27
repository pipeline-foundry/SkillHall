# Save audit (draft)

The save function opens player.sav directly and writes the bytes in place, so a crash can truncate the file.
Autosave uses one slot and overwrites it every few minutes.

Migration to the new format: TODO.
Which checksum to use is TBD.

No recovery or crash testing has been done yet.

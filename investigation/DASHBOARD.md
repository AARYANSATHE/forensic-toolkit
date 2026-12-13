# Desktop dashboard

Requires Python 3.11+ with Tk installed. Check with `python -m tkinter` (some Linux distributions package Tk separately). From the investigation directory run `python -m forensic_engine.dashboard`. Optional `--root /path/to/private/workspace` selects storage.

Create a case, import a synthetic file, select it in the inventory, inspect the recorded metadata and entropy bar, and use the hex tab to navigate 256-byte pages or jump to a decimal or 0x-prefixed offset. Verify integrity to compare current stored bytes against ingestion hashes. Import and verification run on a worker thread. The displayed entropy and metadata are ingestion records, not live measurements. The hex viewer reads current stored bytes; verify before relying on them.

Manual acceptance checklist (not yet executed): create two cases; import a synthetic file into each; confirm inventory isolation; compare hex output with known bytes; verify a clean file; modify a disposable vault copy and verify mismatch; reopen the application and confirm persistence. Do not use real case evidence. The desktop app is not deployed on GitHub Pages. See README.md for integrity limitations.

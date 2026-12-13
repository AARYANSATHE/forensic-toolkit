# Public beta testing guide
Use only the bundled synthetic data or generate fresh fixtures with python -m forensic_engine.demo NEW_DIRECTORY. Record OS, architecture, package run ID and version. Do not submit real evidence or personal data.
## Acceptance checklist
- Extract archive, launch and close application; note OS warnings.
- Create synthetic case, import known.txt, verify matching hash and hex 61 62 63.
- Import image.png; check EXIF camera and 16x16 dimensions.
- Import embedded.bin; check entropy and recover image into a fresh external folder; compare offset 4096 and hash with manifest.
- Import history.sqlite; confirm authorization, choose chromium, expect one example.invalid entry.
- Import disk.raw; inspect MBR, expect start LBA 1 and 3584-byte length.
- Display timeline and audit checkpoint; export JSON and HTML to fresh external files.
- Restart and confirm case persists.
- Confirm existing output is not overwritten and unauthorized browser examination is declined.
## Feedback
Report pass/fail/not tested for each item, expected and actual results, reproducible steps and sanitized screenshots via https://github.com/AARYANSATHE/forensic-toolkit/issues/new/choose. Report security issues privately. Automated package creation is not proof of successful desktop launch; manual results are required for each platform.

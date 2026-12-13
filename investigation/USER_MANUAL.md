# Forensic Toolkit desktop user manual
Educational beta; never use real case evidence. Use a private local workspace.
## Launch
Download the matching OS archive from a successful Desktop beta packages Actions run, extract the entire directory, and run ForensicToolkit.exe on Windows or ForensicToolkit on macOS/Linux. These are unsigned portable builds, not system installers. Keep bundled libraries alongside the executable. On macOS/Linux executable permission may need restoring (chmod +x ForensicToolkit). If your OS blocks an unsigned build, prefer the source installation in BETA.md; do not disable system protections.
## First case
Click New case, enter a synthetic title and investigator, select the case, then Import evidence. Select a file from demo-data. The program copies and hashes the file; Verify integrity checks the stored copy. The overview displays ingestion metadata and entropy.
## Examination
Hex viewer: enter decimal or 0x offset, Go, Previous or Next. Artifacts and reports: Metadata, Entropy blocks, Carve candidates, SQLite schema, EXIF, Raw disk MBR. Select compatible evidence first. Recover images writes candidates to a separate directory outside the workspace. Browser history requires authorization and a supplied SQLite copy; enter chromium for the demo. Timeline shows case events. Audit checkpoint displays a hash chain; retain the head separately. Export report to a new .json or .html file outside the workspace.
## Demonstration
known.txt contains abc; compare SHA-256 with manifest.json. image.png has synthetic camera EXIF. embedded.bin contains the image at offset 4096; recovered SHA-256 should equal ground truth. history.sqlite contains one example.invalid entry at Unix epoch. disk.raw contains one primary partition starting at LBA 1, length 3584 bytes. No real user data is included. Generated hashes may differ across dependency versions; compare with the accompanying manifest.
## Limitations
No physical acquisition, full GPT/filesystem parsing, WAL recovery, fragmented carving, parser sandbox or independent forensic validation. Reports may contain sensitive data if you import it; never share real evidence. Use an offline disposable VM for untrusted files. See SECURITY.md and EXTENDED.md in the repository.

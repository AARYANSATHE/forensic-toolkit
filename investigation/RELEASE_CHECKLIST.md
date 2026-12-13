# Release gate: 0.2.0b1
- Verify exact candidate commit CI matrix, benchmark and pip-audit.
- Manually test desktop on supported operating systems with synthetic data.
- Review parser isolation, workspace permissions, crash recovery and audit checkpoint limitations.
- Review dependency advisories and record audit date.
- Tag exact verified commit as v0.2.0-beta.1 and mark release prerelease.
- Do not claim production readiness or independent forensic validation.
## Review findings
Exclusive-create cleanup previously could remove an existing file after a UUID collision; cleanup now tracks creation. Workspace symlink checks and evidence verification checks reduce accidental redirection but are not race-proof. Untrusted parser isolation, atomic evidence snapshots and OS-level permissions remain outstanding. CI now disables checkout credential persistence and runs pip-audit. Advisory review found Pillow 13.0.0 fixes several earlier-version issues (https://osv.dev/vulnerability/PYSEC-2026-4363); this is not a complete audit.

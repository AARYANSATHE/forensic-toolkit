# Digital Investigation Suite — 0.1 development prototype

A local, standard-library Python 3.11+ investigation engine. The existing browser calculators remain separate and unchanged.

## Architecture
- forensic_engine/analysis.py: streaming hashes, signature hints, Shannon byte entropy and bounded hex views.
- forensic_engine/store.py: SQLite case records, UUID evidence copies, verification and activity records.
- forensic_engine/__main__.py: command-line interface with JSON outputs.
- tests/: synthetic regression tests.

## Quick start
From the investigation directory:
```sh
python -m forensic_engine create-case "Training case" "Investigator"
python -m forensic_engine cases
python -m forensic_engine ingest CASE_UUID /path/to/synthetic-file
python -m forensic_engine inspect EVIDENCE_UUID
python -m forensic_engine verify EVIDENCE_UUID
python -m forensic_engine hex EVIDENCE_UUID --offset 0 --length 256
python -m forensic_engine manifest CASE_UUID
python -m unittest discover -s tests -v
```
Replace UUID placeholders with returned IDs. Use --root before the command to select a private case storage directory. Default is ~/.forensic-toolkit. Never commit real evidence or case data.

## Integrity model and limitations
The engine opens source files read-only, copies bytes into a local vault, compares streaming hashes with the stored copy and records source size and modification time. Reading may update source access time. This is logical file ingestion, not physical disk acquisition or a substitute for a hardware write blocker. File mode restrictions are advisory and OS-dependent. SQLite records and manifests are mutable by a privileged user; they are not cryptographically signed or tamper-proof chain-of-custody records. Source changes are checked using file metadata, which cannot prove a stable forensic snapshot. Crash recovery, disk quotas, concurrent ingestion, hostile local users and secure deletion are not yet addressed. Use only authorized synthetic or training data.

Signature matches are preliminary hints, not validated file format parsing. Entropy is descriptive, not proof of encryption. MD5 and SHA-1 are for legacy interoperability; prefer SHA-256 or SHA-512. No executable content is run.

## Roadmap
Local GUI, evidence inventory filtering, structured reports, independently validated artifact parsers, disk image support and reproducible benchmarks. No professional casework validation has been performed.

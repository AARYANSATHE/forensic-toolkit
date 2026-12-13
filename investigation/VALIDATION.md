# Scientific validation protocol (draft)
Scope: file size, four hashes, byte entropy, header and signature labels. Synthetic fixtures are not independent forensic validation. Agreement is per assertion, not a population accuracy estimate. No casework certification is claimed.

## External reference datasets
NIST CFReDS portal: https://cfreds.nist.gov/ . Select a documented dataset with known file-level truth (e.g. file carving or disk images). Dataset availability, licenses, exact downloads and published ground truth have not yet been independently verified. Do not commit dataset binaries or personal data. Record dataset title, official URL, version, acquisition date, license, published digest if available, locally calculated SHA-256, and source of each expected value. Extract only authorized files using an independently documented process. Do not derive expected values from Forensic Toolkit. Manifest format: {"dataset":"identifier","files":[{"path":"relative/file","expected":{"size":123,"hashes":{"sha256":"..."}}}]} . For hashes supply all four algorithms when using the hashes field; omit fields without documented truth. Run python -m forensic_engine.validation --root DATA --manifest MANIFEST --coreutils from investigation. External results remain pending until real datasets are acquired and evaluated.

## Independent comparisons
GNU coreutils md5sum, sha1sum, sha256sum, sha512sum: automated exact digest agreement. Record tool versions with --version. For future manual comparisons use ExifTool for supported EXIF tags, The Sleuth Kit mmls for raw MBR partition offsets (normalize sector sizes), and PhotoRec for contiguous image recovery (compare recovered content hashes, record unsupported fragmented cases separately). These latter protocols are proposed, not executed. Record tool version, command, input digest, settings, expected and observed outputs, discrepancies, unsupported cases and reviewer. Never treat another tool as infallible ground truth.

## Reproduction
python -m forensic_engine.validation --coreutils
python -m unittest discover -s tests -v
Report assertion counts and failures, dataset identity, platform, Python and tool versions. Entropy tolerance 1e-10 bits/byte. Report carving precision and recall only when a complete independently established truth set exists; distinguish unsupported inputs from failures. Preserve negative results. Timing is descriptive, not a performance guarantee. External validation and independent review are outstanding.

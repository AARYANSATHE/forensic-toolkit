# Forensic Toolkit

An early-stage, dependency-free educational web toolkit for forensic science students and researchers.

## Features
- TLC retention factor (Rf), with distance validation.
- Solution dilution using C1V1 = C2V2.
- Local SHA-256 and legacy SHA-1 file hashing (64 MiB limit).

## Run locally
Clone or download the repository, then run `python -m http.server 8000` in its directory and open http://localhost:8000. No external libraries or API keys are required. File contents are processed in the browser, not uploaded by the application.

## Manual verification examples
- Rf: spot 3 cm, front 6 cm → 0.5000. Spot 7 cm, front 6 cm → error.
- Dilution: stock 100 mg/L, target 20 mg/L, final 50 mL → 10 mL stock, dilute to 50 mL.
- SHA-256 of an empty file: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855.
- SHA-1 of an empty file: da39a3ee5e6b4b0d3255bfef95601890afd80709.

These are expected test results, not a report of executed browser tests.

## Limitations
Educational prototype, not independently validated for forensic casework. Hashes do not establish chain of custody or authenticity on their own. SHA-1 is provided for legacy comparison only. Use synthetic or non-sensitive test files.

## Contributing
Report reproducible bugs or propose calculators with formulas, academic references, units and test cases. Do not submit confidential evidence or personal data.

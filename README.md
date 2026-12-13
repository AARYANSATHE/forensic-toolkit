# Forensic Toolkit

[![MIT license](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE) [![Desktop beta](https://img.shields.io/badge/desktop-v0.2.0--beta.1-orange)](https://github.com/AARYANSATHE/forensic-toolkit/releases/tag/v0.2.0-beta.1)

Open-source educational tools for forensic science students, educators and researchers. Two complementary applications, with local processing and no API keys.

| Application | Access | Status |
| --- | --- | --- |
| Browser calculators | [Launch web toolkit](https://aaryansathe.github.io/forensic-toolkit/) | Educational web application |
| Digital Investigation Suite | [Download beta source](https://github.com/AARYANSATHE/forensic-toolkit/releases/tag/v0.2.0-beta.1) | Desktop pre-release |

## Digital Investigation Suite
Case management, verified file ingestion, cryptographic hashes, hex viewer, block entropy, EXIF, contiguous PNG/JPEG recovery, authorized browser history, primary MBR partition inspection, audit checkpoints and offline HTML/JSON reports.

### Install the tagged beta
Requires Git, Python 3.11–3.13 and Tkinter.
```sh
git clone --branch v0.2.0-beta.1 https://github.com/AARYANSATHE/forensic-toolkit.git
cd forensic-toolkit/investigation
python -m venv .venv
```
Activate the virtual environment (see [installation guide](https://github.com/AARYANSATHE/forensic-toolkit/blob/v0.2.0-beta.1/investigation/BETA.md)), then:
```sh
python -m pip install -r requirements.txt
python -m forensic_engine.dashboard
```
[Verified automated tests, benchmark and dependency audit](https://github.com/AARYANSATHE/forensic-toolkit/actions/runs/49077890538) passed on Python 3.11–3.13 on Linux. Manual cross-platform testing and independent validation remain outstanding. See [security model](https://github.com/AARYANSATHE/forensic-toolkit/blob/v0.2.0-beta.1/investigation/SECURITY.md).

## Community
[Roadmap](ROADMAP.md) · [Contribution guide](CONTRIBUTING.md) · [Report an issue](https://github.com/AARYANSATHE/forensic-toolkit/issues/new/choose)

Use synthetic or explicitly authorized data only. Neither application is independently validated for evidentiary casework.

## Browser toolkit
MIT-licensed educational web application for forensic science. No runtime dependencies or API keys. All calculations and selected file processing occur in the browser.

## Modules
- Chemistry: TLC Rf, dilution, molarity, Beer–Lambert concentration.
- Toxicology: mass concentration in mg/L (not toxicity interpretation).
- Biology: approximate dsDNA UV concentration, DNA mass and dilution.
- Statistics: likelihood ratio and two-hypothesis Bayesian posterior.
- Digital forensics: basic browser file metadata, SHA-256, SHA-512, legacy SHA-1 and expected SHA-256 comparison; 64 MiB file limit.

## Local use
Run `python -m http.server 8000` in the repository and visit http://localhost:8000. Use a modern browser. HTTPS or localhost is needed for Web Crypto.

## Tests
With Node.js 22+, run `node --test calculations.test.mjs` and `node --check app.mjs`. Tests cover formulas, invalid inputs and known hash vectors. Browser interaction and independent scientific validation remain outstanding.

## Deploy
In repository Settings → Pages, choose GitHub Actions as the source. The workflow in `.github/workflows/pages.yml` is intended to run tests before deployment. If workflow creation is restricted by integration permissions, a maintainer must add it or select Deploy from a branch, main, root. Verify deployment in the Actions tab. Expected URL: https://aaryansathe.github.io/forensic-toolkit/.

## Scientific basis and limitations
Rf is the ratio of spot and solvent-front migration distances. Dilution assumes conserved solute (C1V1=C2V2). Beer–Lambert assumes a linear absorbance range. The dsDNA conversion of 50 ng/µL per A260 unit is an approximation for pure dsDNA and a 1 cm equivalent path. Likelihood ratios compare evidence probabilities, not guilt; posterior probabilities require explicit prior assumptions. Hashes do not independently establish authenticity or chain of custody. Browser metadata is not authenticated. SHA-1 is legacy only. This software is not validated for forensic casework or clinical decisions.

## Contributing
Report reproducible bugs and propose modules with references, formulas, units and tests. Use synthetic data; never submit confidential evidence or personal information. See LICENSE for MIT terms.

# Forensic Toolkit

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

## Desktop Digital Investigation Suite (0.2.0b1 candidate)
The separate local Python desktop application supports case inventory, verified file copies, hashes, hex and entropy views, EXIF, contiguous PNG/JPEG recovery, authorized browser history, primary MBR inspection, audit checkpoints and JSON/HTML reports. See [installation](investigation/BETA.md), [security model](investigation/SECURITY.md), [extended analysis](investigation/EXTENDED.md) and [contributing](CONTRIBUTING.md). The web application is separate. This candidate is educational, not independently validated, and not yet a tagged release.

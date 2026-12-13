# 0.2.0b1 — beta candidate
Install Python 3.11–3.13 and Git. On Debian/Ubuntu install python3-tk if needed.
```sh
git clone -b develop/digital-investigation https://github.com/AARYANSATHE/forensic-toolkit.git
cd forensic-toolkit/investigation
python -m venv .venv
```
Activate with .venv/bin/activate on Unix (source it), or .venv\Scripts\Activate.ps1 on Windows PowerShell.
```sh
python -m pip install -r requirements.txt
python -m forensic_engine.dashboard
python -m unittest discover -s tests -v
python -m forensic_engine.benchmark
```
Use synthetic evidence only. New dashboard controls support authorized browser history, image recovery, raw MBR inspection and audit checkpoint display. Save the audit head outside the workspace; a regenerated chain alone cannot prove integrity. Raw images use 512-byte logical sectors and primary MBR entries only; GPT, extended partitions, E01 and filesystems are not parsed. No physical device acquisition. Outputs must be outside the workspace. No independent validation or full security audit. Release gate: all CI jobs pass, manual GUI checks, dependency audit, review limitations and tag the exact verified commit. Candidate is not a published release.

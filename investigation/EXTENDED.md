# Extended analysis
Install dependencies with python -m pip install -r requirements.txt from investigation/. Launch dashboard as before. EXIF and HTML export are available in the dashboard. Recovery and browser history are Python APIs for explicitly authorized local copies only; no live browser discovery, credentials, cookies or WAL extraction. Example:
```python
from forensic_engine.extended import recover_images, browser_history
# Use only verified synthetic or authorized copies.
recover_images("synthetic.bin", "new-output-directory")
browser_history("authorized-copy.sqlite", "chromium", authorized=True)
```
Run python -m forensic_engine.benchmark to generate temporary synthetic PNG/EXIF, embedded image and Chromium-style history fixtures, compare recovered offset/hash and record elapsed time. Timings depend on hardware; no independent validation. Recovery is contiguous PNG/JPEG only, marker-based with decoder checks, bounded to first 64 MiB, 100 attempts and 16 MiB per candidate; fragmented images and some valid files may be missed. EXIF exposes supported standard IFDs, not exhaustive vendor MakerNote decoding; values are strings capped at 4096 characters. Browser history is limited to URL/title/last-visit fields, up to 1000 rows, no deleted rows or WAL. Reports escape data and contain no scripts or remote assets. Sensitive metadata stays local; exported reports require appropriate handling. Untrusted file parsing is not sandboxed. See Pillow Image documentation https://pillow.readthedocs.io/en/stable/reference/Image.html.

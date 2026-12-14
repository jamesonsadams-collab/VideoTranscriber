# Video Transcriber

Drag a folder of video files onto the app and get a text transcript for each one,
generated locally with [faster-whisper](https://github.com/SYSTRAN/faster-whisper)
(no cloud API, no API key).

## Using the app

1. Download the right build from the [latest release](https://github.com/jamesonsadams-collab/VideoTranscriber/releases/latest):
   - Windows: `VideoTranscriber-windows` (contains `VideoTranscriber.exe`)
   - Mac with Apple Silicon (M1/M2/M3/M4): `VideoTranscriber-mac-arm64.zip`
   - Mac with an Intel chip: `VideoTranscriber-mac-intel.zip`

   Not sure which Mac you have? Apple menu > About This Mac — it lists the chip.
2. Open it. On first use it needs internet once to download the selected model
   (tiny/base/small/medium); after that it works fully offline.
3. Drag a folder containing videos (`.mp4`, `.mov`, `.m4v`, `.mkv`, `.avi`, `.webm`)
   onto the drop zone, or use "Browse Folder...".
4. Transcripts are written to a `Transcripts` subfolder inside the dropped folder,
   mirroring the original folder structure, one `.txt` per video.

macOS note: since the app isn't notarized/signed, Gatekeeper will block it on first
open. Right-click the app > Open, then confirm, once. If you pick the wrong chip
variant, macOS will refuse to open it at all with "not supported on this Mac" —
grab the other zip instead.

## Development

```
python -m venv .venv
.venv\Scripts\activate   # or: source .venv/bin/activate on macOS
pip install -r requirements.txt
python app.py
```

Use Python 3.11 or 3.12 — some dependencies (PyAV, ctranslate2) may not yet have
prebuilt wheels for the newest Python releases.

## Building standalone executables

Builds run automatically via GitHub Actions (`.github/workflows/build.yml`) on both
Windows and macOS runners, so a native Mac build doesn't require owning a Mac.
Trigger it from the Actions tab ("Run workflow") or by pushing a `v*` tag; download
the artifacts from the completed run.

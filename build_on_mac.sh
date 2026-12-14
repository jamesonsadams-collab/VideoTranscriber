#!/bin/bash
# Run this in Terminal on the Intel Mac to build VideoTranscriber.app locally.
# Requires: Python 3.11 or 3.12 (install from python.org if `python3.11` isn't found below).
set -euo pipefail

REPO_URL="https://github.com/jamesonsadams-collab/VideoTranscriber.git"
WORKDIR="$HOME/VideoTranscriberBuild"

rm -rf "$WORKDIR"
git clone "$REPO_URL" "$WORKDIR"
cd "$WORKDIR"

PYTHON_BIN="$(command -v python3.11 || command -v python3.12 || true)"
if [ -z "$PYTHON_BIN" ]; then
  echo "No python3.11/python3.12 found. Install it from https://www.python.org/downloads/macos/ then re-run this script."
  exit 1
fi

"$PYTHON_BIN" -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
pip install pyinstaller

pyinstaller --onefile --windowed --name VideoTranscriber \
  --collect-all tkinterdnd2 \
  --collect-all ctranslate2 \
  --collect-data faster_whisper \
  app.py

ditto -c -k --sequesterRsrc --keepParent dist/VideoTranscriber.app dist/VideoTranscriber-mac-intel.zip

echo ""
echo "Done. Built app is at:"
echo "  $WORKDIR/dist/VideoTranscriber.app"
echo "Zipped for sharing at:"
echo "  $WORKDIR/dist/VideoTranscriber-mac-intel.zip"

#!/bin/zsh
set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
PPTX="$DIR/UAS_Slide_ML_Kelompok_02_NOTARIS_PPAT.pptx"
PDF="$DIR/UAS_Slide_ML_Kelompok_02_NOTARIS_PPAT.pdf"
osascript <<APPLESCRIPT
with timeout of 240 seconds
  tell application "Microsoft PowerPoint"
    activate
    open POSIX file "$PPTX"
    save active presentation in POSIX file "$PDF" as save as PDF
    close active presentation saving no
  end tell
end timeout
APPLESCRIPT
echo "PDF: $PDF"

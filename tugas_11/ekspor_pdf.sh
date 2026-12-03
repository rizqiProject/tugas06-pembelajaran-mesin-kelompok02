#!/bin/zsh
set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
DOCX="$DIR/Tugas_11_Kelompok_02_NOTARIS_PPAT.docx"
PDF="$DIR/Tugas_11_Kelompok_02_NOTARIS_PPAT.pdf"
osascript <<APPLESCRIPT
tell application "Microsoft Word"
  activate
  open POSIX file "$DOCX"
  set theDoc to active document
  save as theDoc file name "$PDF" file format format PDF
  close theDoc saving no
end tell
APPLESCRIPT
echo "PDF: $PDF"

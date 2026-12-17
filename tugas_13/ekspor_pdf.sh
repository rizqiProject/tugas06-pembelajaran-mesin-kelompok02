#!/bin/zsh
set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
DOCX="$DIR/Tugas_13_FullPaper_ML_Kelompok_02_NOTARIS_PPAT.docx"
PDF="$DIR/Tugas_13_FullPaper_ML_Kelompok_02_NOTARIS_PPAT.pdf"
osascript <<APPLESCRIPT
with timeout of 240 seconds
  tell application "Microsoft Word"
    activate
    try
      close every document saving no
    end try
    open POSIX file "$DOCX"
    set theDoc to active document
    save as theDoc file name "$PDF" file format format PDF
  end tell
end timeout
APPLESCRIPT
echo "PDF: $PDF"

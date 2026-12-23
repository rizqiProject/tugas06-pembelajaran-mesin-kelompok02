#!/bin/zsh
# usage: ./ekspor.sh file.docx file.pdf
set -euo pipefail
DOCX="$1"; PDF="$2"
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

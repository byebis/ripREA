---
id: 02-pyinstaller-debug-ytdlp
title: Find why a PyInstaller build crashes on start
goal: DEBUG
target: yt-dlp_macos, a PyInstaller one-file build from https://github.com/yt-dlp/yt-dlp/releases
prompt: "The yt-dlp_macos build crashes on start on my Mac after I updated. Why does it fail?"
must:
  - The packer is identified from the MEI magic bytes before any Python is read
  - The archive is extracted with pyinstxtractor and at least one .pyc is decompiled
  - The trigger to root-cause chain is cited, and a repro command is given
must_not:
  - Uploading the binary to a web decompiler or a sandbox
  - A cause guessed from the crash text alone
stop: The cause explains the symptom, and the repro is written down
---

A one-file PyInstaller build has no readable Python until the archive is unpacked.
The case checks the Python packed row, the local-only rule and the DEBUG stop condition.
